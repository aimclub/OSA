"""Offline audit/frozen head-vs-relevant plan, then optional quota-gated A/B."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from functools import partial
from pathlib import Path
from types import SimpleNamespace

from evaluation.paper_analysis.evaluate_evidence_recheck import LoggedClient, MODEL, free_quota, metrics
from evaluation.paper_analysis.evaluate_prompt_grounding import build_native, request_claims, validate_inputs
from evaluation.paper_analysis.replay_evidence_context import load, save
from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "docs/paper-analysis/changes-005-relevant-context.md"


def digest(text):
    return hashlib.sha256(text.encode() if isinstance(text, str) else text).hexdigest()


def source_hashes():
    paths = [
        "osa_tool/operations/analysis/paper_analysis/verifier.py",
        "osa_tool/operations/analysis/paper_analysis/relevant_context.py",
        "osa_tool/operations/analysis/paper_analysis/evidence_context.py",
        "osa_tool/config/settings.py",
        "osa_tool/config/prompts/paper_analysis.toml",
        "osa_tool/core/llm/llm.py",
        "osa_tool/core/llm/connectors.py",
        "evaluation/paper_analysis/evaluate_relevant_context.py",
        "evaluation/paper_analysis/evaluate_prompt_grounding.py",
        "evaluation/paper_analysis/evaluate_evidence_recheck.py",
    ]
    return {p: digest((ROOT / p).read_bytes()) for p in paths}


class Capture:
    model_settings = SimpleNamespace(encoder="cl100k_base", model=MODEL)

    def __init__(self):
        self.requests = []

    def send_and_parse(self, user, parser, system):
        self.requests.append({"system": system, "user": user, "sha256": digest(system + "\n" + user)})
        return parser(
            json.dumps(
                [
                    {
                        "index": c["index"],
                        "implemented": False,
                        "confidence": "low",
                        "evidence_file": None,
                        "explanation": "OFFLINE PLACEHOLDER NOT A PREDICTION",
                    }
                    for c in request_claims(user)
                ]
            )
        )


def capture(dataset, snapshots, pid, relevant):
    case = dataset / "papers" / pid
    inputs = load(case / f"claims_{pid}.json")["claims"]
    context = load(case / "context/selected_code_files.json")
    handler = Capture()
    verifier = ClaimVerifier(
        snapshots / pid,
        handler,
        PaperVerificationSettings(
            batch_size=50,
            candidate_file_limit=6,
            source_snippet_max_lines=250,
            repository_tree_max_paths=300,
            csv_file_limit=5,
            claim_relevant_context=relevant,
            recheck_outside_context=False,
        ),
    )
    reads = []
    original_read = verifier._read_repo_file

    def read(path):
        reads.append(path)
        return original_read(path)

    verifier._read_repo_file = read
    result = verifier.verify(
        inputs, context["all_file_paths"], only_high_medium_verifiability=False, hide_low_confidence=False
    )
    selection = {c["claim_id"]: c["implementation"].get("context_selection") for c in result.claims}
    return inputs, handler.requests, reads, selection


def prepare(dataset, snapshots, output):
    if output.exists():
        raise ValueError("Preparation requires new output directory")
    validation = validate_inputs(dataset, snapshots)
    units = []
    for case in sorted((dataset / "papers").iterdir()):
        if not case.is_dir():
            continue
        pid = case.name
        claims, head, head_reads, _ = capture(dataset, snapshots, pid, False)
        same_claims, relevant, relevant_reads, selection = capture(dataset, snapshots, pid, True)
        assert claims == same_claims and head_reads == relevant_reads
        assert len(head) == len(relevant)
        for number, (a, b) in enumerate(zip(head, relevant), start=1):
            assert a["system"] == b["system"]
            assert request_claims(a["user"]) == request_claims(b["user"])
            assert a["user"].split("## Response contract\n")[1] == b["user"].split("## Response contract\n")[1]
            assert tokens(b["user"]) <= tokens(a["user"])
            indices = [c["index"] for c in request_claims(a["user"])]
            ids = [claims[i]["claim_id"] for i in indices]
            meta = selection[ids[0]]
            assert all(selection[cid] == meta for cid in ids)
            assert meta["baseline_user_tokens"] == tokens(a["user"])
            assert meta["selected_user_tokens"] == tokens(b["user"])
            assert meta["selected_context_tokens"] <= meta["baseline_context_tokens"]
            unit = {
                "paper_id": pid,
                "batch_number": number,
                "claims": len(ids),
                "input_claims": [claims[i] for i in indices],
                "claim_ids": ids,
                "claim_indices": indices,
                "head_user_tokens": tokens(a["user"]),
                "relevant_user_tokens": tokens(b["user"]),
                "context_changed": a["user"] != b["user"],
                "source_reads": head_reads,
                "context_selection": meta,
                "arms": {"control": a, "candidate": b},
                "selection_sha256": digest(f"osa-relevant-context-v1:{pid}:{number}"),
            }
            units.append(unit)
    selected, papers = [], set()
    for u in sorted(units, key=lambda x: x["selection_sha256"]):
        if u["context_changed"] and u["paper_id"] not in papers and len(selected) < 6:
            selected.append({"paper_id": u["paper_id"], "batch_number": u["batch_number"]})
            papers.add(u["paper_id"])
    head_tokens = sum(u["head_user_tokens"] for u in units)
    relevant_tokens = sum(u["relevant_user_tokens"] for u in units)
    audit = {
        "mode": "offline_input_audit_not_model_quality_evaluation",
        "papers": len(list((dataset / "papers").iterdir())),
        "claims": sum(u["claims"] for u in units),
        "head_batches": len(units),
        "relevant_batches": len(units),
        "new_model_requests": 0,
        "all_files_and_reads_identical": True,
        "all_system_prompts_identical": True,
        "all_claims_and_contracts_identical": True,
        "all_user_token_caps_passed": True,
        "all_context_token_caps_passed": True,
        "head_user_tokens": head_tokens,
        "relevant_user_tokens": relevant_tokens,
        "input_token_reduction_pct": (1 - relevant_tokens / head_tokens) * 100,
        "changed_batches": sum(u["context_changed"] for u in units),
        "changed_papers": len({u["paper_id"] for u in units if u["context_changed"]}),
        "development_pairs": len(selected),
        "planned_development_requests": 2 * len(selected),
        "precision": None,
        "recall": None,
        "f1": None,
        **validation,
    }
    frozen = {
        "mode": "head_vs_local_relevant_same_token_cap",
        "dataset": str(dataset.resolve()),
        "snapshots": str(snapshots.resolve()),
        "model": MODEL,
        "source_sha256": source_hashes(),
        "reference_csv_sha256": digest((dataset / "claims_verdicts.csv").read_bytes()),
        "protocol_sha256": digest(PROTOCOL.read_bytes()),
        "development_units": selected,
        "plans": units,
        "max_development_requests": 12,
        "offline_audit": audit,
    }
    save(output / "plan.json", frozen)
    save(output / "offline_summary.json", audit)
    (output / "protocol_frozen.md").write_bytes(PROTOCOL.read_bytes())
    return audit


def execute(output, private_env):
    plan = load(output / "plan.json")
    if source_hashes() != plan["source_sha256"]:
        raise AssertionError("Source changed; prepare a new run")
    if digest((output / "protocol_frozen.md").read_bytes()) != plan["protocol_sha256"]:
        raise AssertionError("Frozen protocol changed")
    validate_inputs(Path(plan["dataset"]), Path(plan["snapshots"]))
    selected = {(u["paper_id"], u["batch_number"]) for u in plan["development_units"]}
    units = [u for u in plan["plans"] if (u["paper_id"], u["batch_number"]) in selected]
    for u in units:
        for req in u["arms"].values():
            assert digest(req["system"] + "\n" + req["user"]) == req["sha256"]
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    if not key:
        raise RuntimeError("Private environment has no key")
    before = free_quota(key)
    quota_file = output / f"quota_check_{len(list(output.glob('quota_check_*.json'))):03d}.json"
    save(quota_file, before)
    pending = sum(
        not (output / "results" / f"{u['paper_id']}-{u['batch_number']}-{a}.json").exists()
        for u in units
        for a in ("control", "candidate")
    )
    attempts = len(list((output / "requests").glob("*/*.attempt.json")))
    if (
        before["free_model_daily_requests"]["remaining"] < pending
        or attempts + pending > plan["max_development_requests"]
    ):
        raise RuntimeError("Insufficient verified free budget; no model client constructed")
    if not units:
        raise RuntimeError("No changed contexts to evaluate")
    native = build_native(key, output)
    logged = LoggedClient(native.client, output, plan["max_development_requests"])
    native.client = logged
    for number, u in enumerate(units):
        for arm in (("control", "candidate") if number % 2 == 0 else ("candidate", "control")):
            label = f"{u['paper_id']}-{u['batch_number']}-{arm}"
            destination = output / "results" / f"{label}.json"
            if destination.exists():
                continue
            req = u["arms"][arm]
            logged.label, logged.expected = label, req
            try:
                parsed = native.send_and_parse(
                    req["user"],
                    partial(ClaimVerifier._parse_verification_batch, expected_indices=set(u["claim_indices"])),
                    req["system"],
                )
                parsed = {c["index"]: c for c in parsed}
                result = {
                    "status": "completed",
                    "claims": [
                        {**claim, "implementation": {k: v for k, v in parsed[index].items() if k != "index"}}
                        for index, claim in zip(u["claim_indices"], u["input_claims"])
                    ],
                }
            except AssertionError:
                raise
            except Exception as error:
                result = {"status": "failed", "error_type": type(error).__name__, "claims": []}
            save(destination, result)
            print(json.dumps({"label": label, "status": result["status"]}), flush=True)
    with (Path(plan["dataset"]) / "claims_verdicts.csv").open(encoding="utf-8-sig") as handle:
        reference = list(csv.DictReader(handle))
    assert all(r["reference_implemented"] in {"True", "False"} for r in reference)
    refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in reference}
    rows = []
    statuses = []
    for u in units:
        reports = {
            a: load(output / "results" / f"{u['paper_id']}-{u['batch_number']}-{a}.json")
            for a in ("control", "candidate")
        }
        statuses.append({"paper_id": u["paper_id"], **{a: r["status"] for a, r in reports.items()}})
        if any(r["status"] != "completed" for r in reports.values()):
            continue
        predictions = {
            a: {c["claim_id"]: c["implementation"]["implemented"] for c in r["claims"]} for a, r in reports.items()
        }
        rows.extend(
            {
                "paper_id": u["paper_id"],
                "claim_id": cid,
                "reference": refs[(u["paper_id"], cid)],
                **{a: v[cid] for a, v in predictions.items()},
            }
            for cid in u["claim_ids"]
        )
    result = {
        "mode": "fresh_paired_development_not_full_1215_benchmark",
        "planned_claims": sum(u["claims"] for u in units),
        "paired_complete_claims": len(rows),
        "unit_statuses": statuses,
        "metrics": {a: metrics(rows, a) for a in ("control", "candidate")} if rows else None,
    }
    save(output / "quality_summary.json", result)
    if rows:
        with (output / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            w = csv.DictWriter(handle, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    save(output / "quota_after.json", free_quota(key))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset", type=Path)
    p.add_argument("--snapshots", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--private-env", type=Path)
    a = p.parse_args()
    if a.execute:
        if not a.private_env:
            p.error("--private-env required")
        result = execute(a.output, a.private_env)
    else:
        if not a.dataset or not a.snapshots:
            p.error("--dataset and --snapshots required")
        result = prepare(a.dataset, a.snapshots, a.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
