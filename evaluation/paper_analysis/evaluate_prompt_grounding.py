"""Frozen prompt-only paired evaluation using native OSA requests and parsing.

Preparation is offline. Execution requires an explicitly supplied private key file,
uses only the fixed free model, and never retries a request already attempted.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from copy import deepcopy
from functools import partial
from pathlib import Path
from unittest.mock import patch

import tomli

from evaluation.paper_analysis.evaluate_evidence_recheck import LoggedClient, MODEL, free_quota, metrics
from evaluation.paper_analysis.replay_evidence_context import ArchivedHandler, load, save
from osa_tool.config.settings import ModelSettings, PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier

ROOT = Path(__file__).resolve().parents[2]
BASELINE_PROMPT = Path(__file__).parent / "prompts/verify_baseline_528b166.toml"
SELECTION_SALT = "osa-prompt-grounding-v1:"
MAX_LIVE_REQUESTS = 12
PROTOCOL_DOCUMENT = ROOT / "docs/paper-analysis/changes-003-grounded-prompt.md"


def digest(value: str | bytes) -> str:
    return hashlib.sha256(value.encode("utf-8") if isinstance(value, str) else value).hexdigest()


def prompt_text(path: Path) -> str:
    with path.open("rb") as handle:
        return tomli.load(handle)["prompts"]["verify_system"]


class SystemPrompt:
    def __init__(self, value: str):
        self.value = value

    def get(self, key: str) -> str:
        if key != "paper_analysis.verify_system":
            raise AssertionError(f"Unexpected prompt key: {key}")
        return self.value


class CaptureHandler:
    """Record native messages; placeholder verdicts are never exported or scored."""

    def __init__(self):
        self.requests = []

    def send_and_parse(self, prompt, parser, system):
        claims = request_claims(prompt)
        self.requests.append({"system": system, "user": prompt, "sha256": digest(system + "\n" + prompt)})
        return parser(
            json.dumps(
                [
                    {
                        "index": c["index"],
                        "implemented": False,
                        "confidence": "high",
                        "evidence_file": None,
                        "explanation": "OFFLINE PLAN PLACEHOLDER",
                    }
                    for c in claims
                ]
            )
        )


def request_claims(user: str) -> list[dict]:
    return json.JSONDecoder().raw_decode(user.split("## Claims\n", 1)[1])[0]


def validate_inputs(dataset: Path, snapshots: Path) -> dict:
    """Validate complete dataset and all pinned source files without using labels."""
    artifacts = load(dataset / "files_manifest.json")
    for item in artifacts:
        path = (dataset / item["path"]).resolve()
        if not path.is_relative_to(dataset.resolve()) or digest(path.read_bytes()) != item["sha256"]:
            raise ValueError(f"Dataset manifest mismatch: {item['path']}")
    source_files = 0
    for case in sorted((dataset / "papers").iterdir()):
        if not case.is_dir():
            continue
        manifest = load(case / "context/source_manifest.json")
        for entry in manifest["files"] if isinstance(manifest, dict) else manifest:
            if entry.get("source_origin", entry.get("origin")) != "repo_snapshot":
                continue
            root = (snapshots / case.name).resolve()
            source = (root / entry["path"]).resolve()
            if not source.is_relative_to(root) or digest(source.read_bytes()) != entry["sha256"]:
                raise ValueError(f"Snapshot manifest mismatch: {case.name}/{entry['path']}")
            source_files += 1
    return {
        "input_manifest_sha256": digest((dataset / "files_manifest.json").read_bytes()),
        "reference_csv_sha256": digest((dataset / "claims_verdicts.csv").read_bytes()),
        "verified_dataset_artifacts": len(artifacts),
        "verified_snapshot_files": source_files,
    }


def capture_paper(dataset: Path, snapshots: Path, pid: str, system: str) -> list[dict]:
    case = dataset / "papers" / pid
    context = load(case / "context/selected_code_files.json")
    settings = PaperVerificationSettings(
        batch_size=50,
        candidate_file_limit=6,
        source_snippet_max_lines=250,
        repository_tree_max_paths=300,
        csv_file_limit=5,
        recheck_outside_context=False,
    )
    if ClaimVerifier._candidate_files(context["all_file_paths"], 6) != context["selected_files"]:
        raise AssertionError(f"Native file selection changed: {pid}")
    handler = CaptureHandler()
    ClaimVerifier(snapshots / pid, handler, settings, prompts=SystemPrompt(system)).verify(
        deepcopy(load(case / f"claims_{pid}.json")["claims"]),
        context["all_file_paths"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    archive = ArchivedHandler(case / "osa034_raw")
    if {(system, r["user"]) for r in handler.requests} != set(archive._responses):
        raise AssertionError(f"Native initial requests differ from frozen original inputs: {pid}")
    return handler.requests


def source_hashes() -> dict:
    names = [
        "osa_tool/operations/analysis/paper_analysis/verifier.py",
        "osa_tool/operations/analysis/paper_analysis/evidence_context.py",
        "osa_tool/config/settings.py",
        "osa_tool/core/llm/llm.py",
        "osa_tool/config/prompts/paper_analysis.toml",
        "osa_tool/core/llm/connectors.py",
        "evaluation/paper_analysis/evaluate_prompt_grounding.py",
        "evaluation/paper_analysis/evaluate_evidence_recheck.py",
    ]
    return {name: digest((ROOT / name).read_bytes()) for name in names}


def choose_units(units: list[dict], pairs: int) -> list[dict]:
    if not 1 <= pairs <= MAX_LIVE_REQUESTS // 2:
        raise ValueError("Pairs must fit the fixed 12-request ceiling")
    selected, seen = [], set()
    for unit in sorted(units, key=lambda u: u["selection_sha256"]):
        if unit["paper_id"] in seen:
            continue
        seen.add(unit["paper_id"])
        selected.append(unit)
        if len(selected) == pairs:
            return selected
    raise ValueError("Insufficient distinct papers for requested pairs")


def validate_budget(plan: dict, remaining: int, attempts: int, pending: int) -> None:
    if not 0 <= pending <= plan["planned_live_requests"] <= plan["max_live_requests"] <= MAX_LIVE_REQUESTS:
        raise ValueError("Frozen plan exceeds the fixed request ceiling")
    if attempts + pending > plan["max_live_requests"] or remaining < pending:
        raise RuntimeError("Insufficient verified free quota for complete remaining frozen plan")


def prepare(dataset: Path, snapshots: Path, output: Path, candidate_prompt: Path, pairs: int = 6) -> dict:
    if output.exists():
        raise ValueError("Preparation requires a new output directory")
    validation = validate_inputs(dataset, snapshots)
    baseline, candidate = prompt_text(BASELINE_PROMPT), prompt_text(candidate_prompt)
    if baseline == candidate:
        raise ValueError("Candidate and baseline prompts are identical")
    units = []
    for case in sorted((dataset / "papers").iterdir()):
        if not case.is_dir():
            continue
        claims = load(case / f"claims_{case.name}.json")["claims"]
        for number, request in enumerate(capture_paper(dataset, snapshots, case.name, baseline), start=1):
            indices = [c["index"] for c in request_claims(request["user"])]
            units.append(
                {
                    "paper_id": case.name,
                    "batch_number": number,
                    "selection_sha256": digest(f"{SELECTION_SALT}{case.name}:{number}"),
                    "claim_indices": indices,
                    "claim_ids": [claims[i]["claim_id"] for i in indices],
                    "input_claims": [claims[i] for i in indices],
                    "arms": {
                        "control": request,
                        "candidate": {
                            "system": candidate,
                            "user": request["user"],
                            "sha256": digest(candidate + "\n" + request["user"]),
                        },
                    },
                }
            )
    selected = choose_units(units, pairs)
    plan = {
        "mode": "fresh_paired_prompt_only_selected_batches",
        "model": MODEL,
        "dataset": str(dataset.resolve()),
        "snapshots": str(snapshots.resolve()),
        "max_live_requests": MAX_LIVE_REQUESTS,
        "planned_live_requests": pairs * 2,
        "planned_claims": sum(len(u["claim_ids"]) for u in selected),
        "selection_salt": SELECTION_SALT,
        "candidate_pool_batches": len(units),
        "candidate_pool_papers": len({u["paper_id"] for u in units}),
        "selection_order": [
            {"paper_id": u["paper_id"], "batch_number": u["batch_number"], "selection_sha256": u["selection_sha256"]}
            for u in sorted(units, key=lambda x: x["selection_sha256"])
        ],
        "source_sha256": source_hashes(),
        **validation,
        "prompt_files": {
            str(path.resolve()): digest(path.read_bytes()) for path in (BASELINE_PROMPT, candidate_prompt)
        },
        "protocol_document_sha256": digest(PROTOCOL_DOCUMENT.read_bytes()),
        "protocol": "Freeze deterministic SHA256-ranked batches from distinct papers, without reference labels or historical errors. Same native user requests, settings, claims and parsing in both arms; only system prompt changes. Recheck disabled. No fallback, parse or SDK retries; no relabeling. Alternate arm order. Score only claims with both arms successfully parsed; report failures and exact denominator. No extrapolation to all 1215 claims. The existing model-generated reference is not independent human gold.",
        "plans": selected,
    }
    save(output / "plan.json", plan)
    (output / "protocol_frozen.md").write_bytes(PROTOCOL_DOCUMENT.read_bytes())
    for arm, text in (("control", baseline), ("candidate", candidate)):
        (output / f"{arm}.system.txt").write_text(text, encoding="utf-8")
    return {k: plan[k] for k in ("planned_live_requests", "planned_claims", "candidate_pool_batches")}


def build_native(key: str, output: Path):
    """Native factory and explicit historical decoding settings; no fallback."""
    from osa_tool.core.llm.llm import ModelHandlerFactory
    import tiktoken

    os.environ["OPENAI_API_KEY"] = key
    os.environ["LLM_SERVICE_KEY"] = key
    settings = ModelSettings(
        api="openai",
        rate_limit=1,
        base_url="https://openrouter.ai/api/v1",
        encoder="cl100k_base",
        host_name="http://localhost",
        localhost="http://localhost",
        model=MODEL,
        fallback_models=[],
        path="",
        temperature=0,
        max_tokens=16000,
        context_window=1000000,
        top_p=0.95,
        max_retries=1,
        allowed_providers=[],
        system_prompt="",
    )
    native = ModelHandlerFactory.build(settings)
    native.client.max_retries = 0
    native.client.root_client.max_retries = 0
    native.client.request_timeout = 300
    native.client.seed = 42
    native.client = native.client.bind(extra_body={"reasoning": {"enabled": False}})
    original_prepare = native._prepare_messages

    def literal_count(text, encoding_name="cl100k_base"):
        return len(tiktoken.get_encoding(encoding_name).encode(text, disallowed_special=())) if text else 0

    def literal_prepare(prompt, system):
        with patch("osa_tool.core.llm.llm.count_tokens", literal_count):
            return original_prepare(prompt, system)

    native._prepare_messages = literal_prepare
    save(
        output / "generation_settings.json",
        {
            "settings": settings.model_dump(mode="json"),
            "seed": 42,
            "sdk_retries": 0,
            "reasoning": {"enabled": False},
            "tokenizer_adapter": "Treat literal special-token strings as ordinary source text; no message edits",
        },
    )
    return native


def summarize(output: Path) -> dict:
    plan = load(output / "plan.json")
    dataset = Path(plan["dataset"])
    with (dataset / "claims_verdicts.csv").open(encoding="utf-8-sig") as handle:
        reference_rows = list(csv.DictReader(handle))
    if any(r["reference_implemented"] not in {"True", "False"} for r in reference_rows):
        raise ValueError("Reference labels must be explicit booleans")
    refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in reference_rows}
    if len(refs) != len(reference_rows):
        raise ValueError("Duplicate reference IDs")
    rows, statuses = [], []
    for unit in plan["plans"]:
        reports = {arm: load(output / "results" / f"{unit['paper_id']}-{arm}.json") for arm in ("control", "candidate")}
        statuses.append(
            {
                "paper_id": unit["paper_id"],
                "batch_number": unit["batch_number"],
                "claims": len(unit["claim_ids"]),
                **{arm: r["status"] for arm, r in reports.items()},
            }
        )
        if any(r["status"] != "completed" for r in reports.values()):
            continue
        predictions = {
            arm: {c["claim_id"]: c["implementation"]["implemented"] for c in r["claims"]} for arm, r in reports.items()
        }
        for cid in unit["claim_ids"]:
            rows.append(
                {
                    "paper_id": unit["paper_id"],
                    "claim_id": cid,
                    "reference": refs[(unit["paper_id"], cid)],
                    **{arm: pred[cid] for arm, pred in predictions.items()},
                }
            )
    summary = {
        "mode": plan["mode"],
        "model": MODEL,
        "planned_claims": plan["planned_claims"],
        "paired_complete_claims": len(rows),
        "planned_pairs": len(plan["plans"]),
        "completed_pairs": sum(s["control"] == s["candidate"] == "completed" for s in statuses),
        "attempted_requests": len(list((output / "requests").glob("*/*.attempt.json"))),
        "unit_statuses": statuses,
        "paired_metrics": {arm: metrics(rows, arm) for arm in ("control", "candidate")} if rows else None,
        "changed_false_positives_fixed": sum(not r["reference"] and r["control"] and not r["candidate"] for r in rows),
        "new_false_positives": sum(not r["reference"] and not r["control"] and r["candidate"] for r in rows),
        "false_negatives_fixed": sum(r["reference"] and not r["control"] and r["candidate"] for r in rows),
        "new_false_negatives": sum(r["reference"] and r["control"] and not r["candidate"] for r in rows),
    }
    save(output / "summary.json", summary)
    if rows:
        with (output / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return summary


def execute(output: Path, private_env: Path) -> dict:
    plan = load(output / "plan.json")
    if source_hashes() != plan["source_sha256"]:
        raise AssertionError("Evaluation source changed since preparation")
    if digest((output / "protocol_frozen.md").read_bytes()) != plan["protocol_document_sha256"]:
        raise AssertionError("Frozen evaluation protocol changed")
    for path, expected_hash in plan["prompt_files"].items():
        if digest(Path(path).read_bytes()) != expected_hash:
            raise AssertionError("A frozen prompt input changed")
    validation = validate_inputs(Path(plan["dataset"]), Path(plan["snapshots"]))
    if any(validation[k] != plan[k] for k in validation):
        raise AssertionError("Frozen dataset inputs changed")
    # Reconstruct every selected user request with native code before inference.
    for unit in plan["plans"]:
        requests = capture_paper(
            Path(plan["dataset"]), Path(plan["snapshots"]), unit["paper_id"], unit["arms"]["control"]["system"]
        )
        if requests[unit["batch_number"] - 1] != unit["arms"]["control"]:
            raise AssertionError("Frozen native request changed")
        if unit["arms"]["candidate"]["user"] != unit["arms"]["control"]["user"]:
            raise AssertionError("A/B user contexts differ")
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    if not key:
        raise RuntimeError("Private environment has no configured key")
    quota = free_quota(key)
    save(output / "quota_before.json", quota)
    pending = sum(
        not (output / "results" / f"{u['paper_id']}-{arm}.json").exists()
        for u in plan["plans"]
        for arm in ("control", "candidate")
    )
    attempts = len(list((output / "requests").glob("*/*.attempt.json")))
    validate_budget(plan, quota["free_model_daily_requests"]["remaining"], attempts, pending)
    native = build_native(key, output)
    logged = LoggedClient(native.client, output, plan["max_live_requests"])
    native.client = logged
    for number, unit in enumerate(plan["plans"]):
        for arm in (("control", "candidate") if number % 2 == 0 else ("candidate", "control")):
            destination = output / "results" / f"{unit['paper_id']}-{arm}.json"
            if destination.exists():
                continue
            request = unit["arms"][arm]
            logged.label, logged.expected = f"{unit['paper_id']}-{arm}", request
            if digest(request["system"] + "\n" + request["user"]) != request["sha256"]:
                raise AssertionError("Frozen request checksum mismatch")
            try:
                parsed = native.send_and_parse(
                    request["user"],
                    partial(ClaimVerifier._parse_verification_batch, expected_indices=set(unit["claim_indices"])),
                    request["system"],
                )
                parsed = {c["index"]: c for c in parsed}
                claims = [
                    {**claim, "implementation": {key: value for key, value in parsed[index].items() if key != "index"}}
                    for index, claim in zip(unit["claim_indices"], unit["input_claims"])
                ]
                result = {"status": "completed", "claims": claims}
            except AssertionError:
                # A protocol violation is a hard stop, never an ordinary failed arm.
                raise
            except Exception as error:
                # Never turn an API/parse failure into an implemented=false label.
                result = {"status": "failed", "error_type": type(error).__name__, "claims": []}
            save(destination, result)
            print(json.dumps({"paper_id": unit["paper_id"], "arm": arm, "status": result["status"]}), flush=True)
    summary = summarize(output)
    save(output / "quota_after.json", free_quota(key))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path)
    parser.add_argument("--snapshots", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate-prompt", type=Path)
    parser.add_argument("--pairs", type=int, default=6)
    parser.add_argument("--prepare", action="store_true", help="Offline preparation (default)")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--private-env", type=Path)
    args = parser.parse_args()
    if args.execute:
        if args.prepare or not args.private_env:
            parser.error("--execute requires --private-env and cannot combine with --prepare")
        result = execute(args.output, args.private_env)
    else:
        if not args.dataset or not args.snapshots or not args.candidate_prompt:
            parser.error("Preparation requires --dataset, --snapshots and --candidate-prompt")
        result = prepare(args.dataset, args.snapshots, args.output, args.candidate_prompt, args.pairs)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
