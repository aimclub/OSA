"""Paired conditional evaluation of evidence rechecking (not a fresh end-to-end benchmark).

Prepare first without network; use --execute on the same output directory to run
only the frozen follow-up requests. Historical initial responses remain fixed.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from unittest.mock import patch
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any

from evaluation.paper_analysis.replay_evidence_context import ArchivedHandler, load, replay, save
from osa_tool.config.settings import ModelSettings, PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier

MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"
FIELDS = ("implemented", "confidence", "evidence_file", "explanation")


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class ControlVerifier(ClaimVerifier):
    """Keep the production target selection, but remove newly read text in control."""

    def _recheck_outside_context(self, annotated, flat_paths, snippets, csv_section, on_progress):
        super()._recheck_outside_context(annotated, flat_paths, snippets, csv_section, on_progress)
        for claim in annotated:
            impl = claim["implementation"]
            if impl.get("recheck", {}).get("status") == "completed":
                impl["evidence_context"] = self._evidence_context.describe(impl.get("evidence_file"))

    def _verify_batches(self, claims, flat_paths, snippets, csv_section, on_progress):
        if not hasattr(self, "_original_snippets"):
            self._original_snippets = list(snippets)
        return super()._verify_batches(claims, flat_paths, self._original_snippets, csv_section, on_progress)


class PairedHandler:
    def __init__(self, archived: ArchivedHandler, live=None, expected=None):
        self.archived, self.live = archived, live
        self.expected = list(expected or [])
        self.requests: list[dict] = []
        self.protocol_error = False

    def send_and_parse(self, prompt, parser, system):
        if (system, prompt) in self.archived._responses:
            return self.archived.send_and_parse(prompt, parser, system)
        request = {"system": system, "user": prompt, "sha256": digest(system + "\n" + prompt)}
        if self.live is not None:
            if not self.expected or request != self.expected[0]:
                self.protocol_error = True
                raise AssertionError("Follow-up prompt differs from the frozen evaluation plan")
            self.expected.pop(0)
            self.requests.append(request)
            try:
                return self.live.send_and_parse(prompt, parser, system)
            except AssertionError:
                self.protocol_error = True
                raise
        self.requests.append(request)
        claims = json.loads(prompt.split("## Claims\n", 1)[1].split("\n\n##", 1)[0])
        # Planning-only placeholders; never exported as predictions or metrics.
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


def verify_case(dataset, snapshots, pid, arm, live=None, expected=None):
    case = dataset / "papers" / pid
    context = load(case / "context/selected_code_files.json")
    handler = PairedHandler(ArchivedHandler(case / "osa034_raw"), live, expected)
    settings = PaperVerificationSettings(
        batch_size=50,
        candidate_file_limit=6,
        source_snippet_max_lines=250,
        repository_tree_max_paths=300,
        csv_file_limit=5,
        recheck_outside_context=True,
        recheck_max_batches=1,
        recheck_file_limit=6,
    )
    cls = ControlVerifier if arm == "control" else ClaimVerifier
    result = cls(snapshots / pid, handler, settings).verify(
        deepcopy(load(case / f"claims_{pid}.json")["claims"]),
        context["all_file_paths"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    handler.archived.assert_complete()
    if handler.protocol_error:
        raise AssertionError(
            "Evaluation protocol mismatch (the optional production follow-up retained its original verdict)"
        )
    if live is not None and handler.expected:
        raise AssertionError("Frozen follow-up requests were not all used")
    return result, handler.requests


def source_hashes():
    root = Path(__file__).resolve().parents[2]
    names = [
        "osa_tool/operations/analysis/paper_analysis/verifier.py",
        "osa_tool/operations/analysis/paper_analysis/evidence_context.py",
        "osa_tool/config/settings.py",
        "osa_tool/config/prompts/paper_analysis.toml",
        "osa_tool/core/llm/llm.py",
        "osa_tool/core/llm/connectors.py",
        "evaluation/paper_analysis/evaluate_evidence_recheck.py",
        "docs/paper-analysis/changes-002-evidence-recheck.md",
    ]
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names}


def prepare(dataset, snapshots, output):
    if output.exists():
        raise ValueError("Preparation requires a new output directory")
    baseline = replay(dataset, snapshots, output / "baseline")
    plans, statuses = [], Counter()
    for case in sorted((dataset / "papers").iterdir()):
        if not case.is_dir():
            continue
        pid = case.name
        arms = {}
        subsets = {}
        for arm in ("control", "candidate"):
            result, requests = verify_case(dataset, snapshots, pid, arm)
            arms[arm] = requests
            subsets[arm] = [
                c["claim_id"]
                for c in result.claims
                if c["implementation"].get("recheck", {}).get("status") == "completed"
            ]
            if arm == "candidate":
                statuses.update(
                    c["implementation"].get("recheck", {}).get("status", "not_targeted") for c in result.claims
                )
        if subsets["control"] != subsets["candidate"] or len(arms["control"]) != len(arms["candidate"]):
            raise AssertionError("Paired arms select different populations")
        for first, second in zip(arms["control"], arms["candidate"]):
            if (
                first["system"] != second["system"]
                or first["user"].split("\n\n##", 1)[0] != second["user"].split("\n\n##", 1)[0]
            ):
                raise AssertionError("Paired arms have different instructions or claims")
        plans.append({"paper_id": pid, "claim_ids": subsets["candidate"], "arms": arms})
    total_calls = sum(len(reqs) for plan in plans for reqs in plan["arms"].values())
    if total_calls > 40:
        raise ValueError(f"Plan exceeds the 40-request ceiling: {total_calls}")
    manifest = {
        "mode": "paired_conditional_historical_initial_responses_not_fresh_end_to_end",
        "model": MODEL,
        "max_live_requests": 40,
        "planned_live_requests": total_calls,
        "dataset": str(dataset.resolve()),
        "snapshots": str(snapshots.resolve()),
        "input_manifest_sha256": baseline["input_manifest_sha256"],
        "reference_csv_sha256": baseline["reference_csv_sha256"],
        "source_sha256": source_hashes(),
        "baseline": {
            k: baseline[k] for k in ("claims", "papers", "confusion_matrix", "accuracy", "precision", "recall", "f1")
        },
        "target_plan_status_counts": dict(statuses),
        "protocol": "Freeze 35 historical initial responses. Recheck the same positive outside-context claims twice: original context control and additional cited source candidate. No labels enter requests. Full-population metrics retain historical predictions elsewhere. One logical follow-up batch per paper, <=6 extra files and <=50 claims; first250 source lines. No retries, fallback, recursive recheck or relabeling. Parse/API failures retain initial verdict. Alternate arm order by sorted paper index. Report all failures and unchanged claims.",
        "plans": plans,
    }
    save(output / "plan.json", manifest)
    return {"planned_live_requests": total_calls, "target_plan_status_counts": dict(statuses)}


def free_quota(key):
    import httpx

    with httpx.Client(timeout=40) as client:
        response = client.get("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {key}"})
        response.raise_for_status()
        quota = response.json()["data"].get("free_model_daily_requests")
        response = client.get("https://openrouter.ai/api/v1/models")
        response.raise_for_status()
        model = next((m for m in response.json()["data"] if m["id"] == MODEL), None)
    if not model or any(float(model["pricing"][k]) != 0 for k in ("prompt", "completion")):
        raise RuntimeError("The fixed model is unavailable or not free")
    if not isinstance(quota, dict) or not isinstance(quota.get("remaining"), (int, float)):
        raise RuntimeError("Free daily request quota is unavailable")
    return {"free_model_daily_requests": quota, "model": MODEL, "pricing": model["pricing"]}


class LoggedClient:
    def __init__(self, client, output, budget):
        self.client, self.output, self.budget = client, output, budget

    def invoke(self, messages):
        attempts = len(list((self.output / "requests").glob("*/*.attempt.json")))
        if attempts >= self.budget:
            raise RuntimeError("Evaluation request ceiling reached")
        prefix = self.output / "requests" / self.label / "call"
        prefix.parent.mkdir(parents=True, exist_ok=True)
        if prefix.with_suffix(".attempt.json").exists():
            raise RuntimeError("Refusing to repeat a previously attempted request")
        normalized = []
        for message in messages:
            normalized.append(
                message
                if isinstance(message, dict)
                else {"role": "system" if message.type == "system" else "user", "content": message.content}
            )
        actual = {m["role"]: m["content"] for m in normalized}
        if actual != {"system": self.expected["system"], "user": self.expected["user"]}:
            raise AssertionError("Native connector would alter/truncate frozen request")
        save(prefix.with_suffix(".attempt.json"), {"request_sha256": self.expected["sha256"], "messages": normalized})
        try:
            response = self.client.invoke(messages)
        except Exception as error:
            save(prefix.with_suffix(".error.json"), {"error_type": type(error).__name__})
            raise
        prefix.with_suffix(".raw.txt").write_text(response.content, encoding="utf-8")
        save(
            prefix.with_suffix(".response.json"),
            {
                "usage_metadata": response.usage_metadata,
                "response_metadata": response.response_metadata,
                "id": response.id,
            },
        )
        return response


def metrics(rows, arm):
    counts = Counter(("TP" if r["reference"] else "FP") if r[arm] else ("FN" if r["reference"] else "TN") for r in rows)
    tp, tn, fp, fn = (counts[k] for k in ("TP", "TN", "FP", "FN"))
    return {
        "claims": len(rows),
        "confusion_matrix": dict(counts),
        "accuracy": (tp + tn) / len(rows),
        "precision": tp / (tp + fp) if tp + fp else 0,
        "recall": tp / (tp + fn) if tp + fn else 0,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0,
    }


def execute(output, private_env):
    plan = load(output / "plan.json")
    if source_hashes() != plan["source_sha256"]:
        raise AssertionError("Source code changed since plan freeze; prepare a new run")
    dataset, snapshots = Path(plan["dataset"]), Path(plan["snapshots"])
    # Revalidate immutable inputs before inference, without replacing frozen plan.
    validation = output / f"validation-{len(list(output.glob('validation-*'))):03d}"
    replay(dataset, snapshots, validation)
    if hashlib.sha256((dataset / "files_manifest.json").read_bytes()).hexdigest() != plan["input_manifest_sha256"]:
        raise AssertionError("Dataset manifest changed")
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    if not key:
        raise RuntimeError("Private environment has no configured API key")
    quota = free_quota(key)
    save(output / "quota_before.json", quota)
    attempts = len(list((output / "requests").glob("*/*.attempt.json")))
    remaining_calls = sum(
        len(p["arms"][a])
        for p in plan["plans"]
        for a in ("candidate", "control")
        if not (output / a / p["paper_id"] / "claim_verification.json").exists()
    )
    if (
        quota["free_model_daily_requests"]["remaining"] < remaining_calls
        or attempts + remaining_calls > plan["max_live_requests"]
    ):
        raise RuntimeError("Insufficient verified free quota for the complete remaining paired plan")
    os.environ["OPENAI_API_KEY"] = key
    os.environ["LLM_SERVICE_KEY"] = key
    from osa_tool.core.llm.llm import ModelHandlerFactory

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
    if native.client.root_client.max_retries != 0:
        raise AssertionError("SDK retries must be disabled")
    native.client.request_timeout = 300
    native.client.seed = 42
    native.client = native.client.bind(extra_body={"reasoning": {"enabled": False}})
    save(
        output / "generation_settings.json",
        {
            "settings": settings.model_dump(mode="json"),
            "seed": 42,
            "sdk_retries": 0,
            "reasoning": {"enabled": False},
            "tokenizer_adapter": "count literal special-token strings as ordinary source text (disallowed_special=()); no text edits",
        },
    )
    # Research source may contain literal tokenizer sentinel strings. Count them
    # as ordinary text; LoggedClient proves the messages sent remain byte-exact.
    import tiktoken

    def literal_count(text, encoding_name="cl100k_base"):
        return len(tiktoken.get_encoding(encoding_name).encode(text, disallowed_special=())) if text else 0

    original_prepare = native._prepare_messages

    def literal_prepare(prompt, system):
        with patch("osa_tool.core.llm.llm.count_tokens", literal_count):
            return original_prepare(prompt, system)

    native._prepare_messages = literal_prepare
    logged = LoggedClient(native.client, output, plan["max_live_requests"])
    native.client = logged
    for index, paper in enumerate(plan["plans"]):
        pid = paper["paper_id"]
        for arm in (("control", "candidate") if index % 2 == 0 else ("candidate", "control")):
            destination = output / arm / pid / "claim_verification.json"
            if destination.exists():
                continue
            requests = paper["arms"][arm]
            if len(requests) > 1:
                raise AssertionError("This experiment permits one follow-up per arm and paper")
            if requests:
                logged.label, logged.expected = f"{pid}-{arm}", requests[0]
            result, _ = verify_case(dataset, snapshots, pid, arm, native, requests)
            save(destination, result.model_dump(mode="json"))
            print(
                json.dumps(
                    {
                        "paper_id": pid,
                        "arm": arm,
                        "recheck_status": dict(
                            Counter(
                                c["implementation"].get("recheck", {}).get("status", "not_targeted")
                                for c in result.claims
                            )
                        ),
                    }
                ),
                flush=True,
            )
    refs = {
        (r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True"
        for r in csv.DictReader((dataset / "claims_verdicts.csv").open(encoding="utf-8-sig"))
    }
    rows, statuses = [], {"control": Counter(), "candidate": Counter()}
    for paper in plan["plans"]:
        pid = paper["paper_id"]
        reports = {
            arm: {
                c["claim_id"]: c["implementation"]
                for c in load(output / arm / pid / "claim_verification.json")["claims"]
            }
            for arm in ("control", "candidate")
        }
        for claim in load(output / "baseline/papers" / pid / "claim_verification.json")["claims"]:
            cid = claim["claim_id"]
            row = {
                "paper_id": pid,
                "claim_id": cid,
                "reference": refs[(pid, cid)],
                "historical": claim["implementation"]["implemented"],
                "targeted": cid in paper["claim_ids"],
            }
            for arm in reports:
                impl = reports[arm][cid]
                row[arm] = impl["implemented"]
                row[f"{arm}_status"] = impl.get("recheck", {}).get("status", "not_targeted")
                statuses[arm].update([row[f"{arm}_status"]])
            rows.append(row)
    summary = {
        "mode": plan["mode"],
        "model": MODEL,
        "initial_requests_replayed_not_generated": 35,
        "live_requests_attempted": len(list((output / "requests").glob("*/*.attempt.json"))),
        "targeted_claims": sum(r["targeted"] for r in rows),
        "recheck_status": {a: dict(v) for a, v in statuses.items()},
        "full_hybrid_population": {a: metrics(rows, a) for a in ("historical", "control", "candidate")},
        "paired_target_population": {
            a: metrics([r for r in rows if r["targeted"]], a) for a in ("historical", "control", "candidate")
        },
    }
    save(output / "summary.json", summary)
    with (output / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    save(output / "quota_after.json", free_quota(key))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path)
    parser.add_argument("--snapshots", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--private-env", type=Path)
    args = parser.parse_args()
    if args.execute:
        if not args.private_env:
            parser.error("--execute requires --private-env")
        result = execute(args.output, args.private_env)
    else:
        if not args.dataset or not args.snapshots:
            parser.error("Preparation requires --dataset and --snapshots")
        result = prepare(args.dataset, args.snapshots, args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
