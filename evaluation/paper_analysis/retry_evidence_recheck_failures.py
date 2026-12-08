"""One bounded supplemental attempt for transport failures, retaining the primary run.

Prepare offline with --primary and --output; then --execute with --private-env.
Selection is based solely on APIConnectionError/APITimeoutError, never on labels.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from evaluation.paper_analysis.evaluate_evidence_recheck import (
    MODEL,
    LoggedClient,
    free_quota,
    metrics,
    source_hashes,
    verify_case,
)
from evaluation.paper_analysis.replay_evidence_context import load, replay, save
from osa_tool.config.settings import ModelSettings

TECHNICAL_ERRORS = {"APIConnectionError", "APITimeoutError"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(primary, output):
    if output.exists():
        raise ValueError("Supplemental output must be a new directory")
    primary = primary.resolve()
    plan = load(primary / "plan.json")
    # The complete primary result is required before choosing a technical retry.
    load(primary / "summary.json")
    if source_hashes() != plan["source_sha256"]:
        raise AssertionError("Primary source/protocol hashes changed")
    selected = []
    for paper in plan["plans"]:
        pid = paper["paper_id"]
        for arm in ("control", "candidate"):
            report = load(primary / arm / pid / "claim_verification.json")
            failed = [
                c["claim_id"]
                for c in report["claims"]
                if c["implementation"].get("recheck", {}).get("status") == "failed"
            ]
            error = primary / "requests" / f"{pid}-{arm}" / "call.error.json"
            if not failed or not error.exists() or load(error).get("error_type") not in TECHNICAL_ERRORS:
                continue
            requests = paper["arms"][arm]
            if len(requests) != 1:
                raise AssertionError("Supplement permits exactly one previously failed request per arm")
            attempt = load(error.with_name("call.attempt.json"))
            if attempt["request_sha256"] != requests[0]["sha256"]:
                raise AssertionError("Failed request does not match frozen original plan")
            selected.append(
                {
                    "paper_id": pid,
                    "arm": arm,
                    "claim_ids": failed,
                    "request": requests[0],
                    "technical_error": load(error)["error_type"],
                }
            )
    if len(selected) > 4:
        raise ValueError("More than four eligible failures; explicit new protocol needed")
    # Freeze all original predictions and evidence, not merely the selected arm.
    files = [
        p
        for p in primary.rglob("*")
        if p.is_file()
        and (
            p.name in {"plan.json", "summary.json", "predictions.csv", "claim_verification.json"}
            or "requests" in p.relative_to(primary).parts
        )
    ]
    frozen = {str(p.relative_to(primary)): sha(p) for p in files}
    supplemental = {
        "mode": "supplemental_single_technical_retry_paired_conditional_hybrid",
        "primary": str(primary),
        "source_sha256": source_hashes(),
        "supplemental_script_sha256": sha(Path(__file__)),
        "primary_files_sha256": frozen,
        "max_requests": 4,
        "planned_requests": len(selected),
        "selected": selected,
        "protocol": "One additional attempt per APIConnectionError/APITimeoutError arm, at most four overall. Exact original prompts, same model and settings. No parse retries, fallback, reference-based selection or source changes. Preserve original run. Overlay only completed supplemental reports for separately named metrics; report original metrics and incomplete pairs.",
    }
    save(output / "plan.json", supplemental)
    return {
        "planned_requests": len(selected),
        "selected": [{k: v for k, v in s.items() if k != "request"} for s in selected],
    }


def summarize(primary, output, supplemental):
    # Labels enter only this post-inference scoring stage.
    original_rows = list(csv.DictReader((primary / "predictions.csv").open(encoding="utf-8-sig")))
    rows = []
    replacements = {}
    for chosen in supplemental["selected"]:
        pid, arm = chosen["paper_id"], chosen["arm"]
        path = output / arm / pid / "claim_verification.json"
        if path.exists():
            replacements[(pid, arm)] = {c["claim_id"]: c["implementation"] for c in load(path)["claims"]}
    for original in original_rows:
        row = dict(original)
        for key in ("reference", "historical", "control", "candidate", "targeted"):
            if row[key] not in {"True", "False"}:
                raise ValueError("Scoring requires explicit boolean values")
            row[key] = row[key] == "True"
        for arm in ("control", "candidate"):
            impl = replacements.get((row["paper_id"], arm), {}).get(row["claim_id"])
            if impl and impl.get("recheck", {}).get("status") == "completed":
                row[arm] = impl["implemented"]
                row[f"{arm}_status"] = "completed"
        rows.append(row)
    complete = [
        r for r in rows if r["targeted"] and all(r[f"{a}_status"] == "completed" for a in ("control", "candidate"))
    ]
    result = {
        "mode": supplemental["mode"],
        "original_summary": load(primary / "summary.json"),
        "supplemental_attempts": len(list((output / "requests").glob("*/*.attempt.json"))),
        "selected_technical_failures": len(supplemental["selected"]),
        "paired_complete_claims": len(complete),
        "paired_incomplete_claims": sum(r["targeted"] for r in rows) - len(complete),
        "full_hybrid_population": {a: metrics(rows, a) for a in ("historical", "control", "candidate")},
        "paired_target_population": {
            a: metrics([r for r in rows if r["targeted"]], a) for a in ("historical", "control", "candidate")
        },
        "paired_complete_population": (
            {a: metrics(complete, a) for a in ("historical", "control", "candidate")} if complete else {}
        ),
        "recheck_status": {a: dict(Counter(r[f"{a}_status"] for r in rows)) for a in ("control", "candidate")},
    }
    save(output / "summary.json", result)
    with (output / "predictions_overlay.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return result


def execute(output, private_env):
    supplemental = load(output / "plan.json")
    primary = Path(supplemental["primary"])
    if supplemental["source_sha256"] != source_hashes() or supplemental["supplemental_script_sha256"] != sha(
        Path(__file__)
    ):
        raise AssertionError("Code or protocol changed after supplemental freeze")
    for relative, expected in supplemental["primary_files_sha256"].items():
        path = (primary / relative).resolve()
        if not path.is_relative_to(primary) or sha(path) != expected:
            raise AssertionError("Primary evidence changed after supplemental freeze")
    if (output / "execution_started.json").exists() or list((output / "requests").glob("*/*.attempt.json")):
        raise RuntimeError("Supplement already started; refusing a second attempt for any arm")
    plan = load(primary / "plan.json")
    dataset, snapshots = Path(plan["dataset"]), Path(plan["snapshots"])
    replay(dataset, snapshots, output / "validation")
    if not supplemental["selected"]:
        return summarize(primary, output, supplemental)
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    if not key:
        raise RuntimeError("Private environment has no configured key")
    before = free_quota(key)
    save(output / "quota_before.json", before)
    if before["free_model_daily_requests"]["remaining"] < supplemental["planned_requests"]:
        raise RuntimeError("Insufficient verified free quota for supplemental plan")
    os.environ["OPENAI_API_KEY"] = key
    os.environ["LLM_SERVICE_KEY"] = key
    from osa_tool.core.llm.llm import ModelHandlerFactory
    import tiktoken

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
    if native.client.root_client.max_retries != 0:
        raise AssertionError("SDK retries must be zero")
    native.client = native.client.bind(extra_body={"reasoning": {"enabled": False}})
    original_prepare = native._prepare_messages

    def literal_count(text, encoding_name="cl100k_base"):
        return len(tiktoken.get_encoding(encoding_name).encode(text, disallowed_special=())) if text else 0

    def literal_prepare(prompt, system):
        with patch("osa_tool.core.llm.llm.count_tokens", literal_count):
            return original_prepare(prompt, system)

    native._prepare_messages = literal_prepare
    logged = LoggedClient(native.client, output, supplemental["max_requests"])
    native.client = logged
    save(
        output / "generation_settings.json",
        {
            "settings": settings.model_dump(mode="json"),
            "seed": 42,
            "reasoning": {"enabled": False},
            "sdk_retries": 0,
            "literal_token_counting": True,
        },
    )
    save(output / "execution_started.json", {"planned_requests": supplemental["planned_requests"]})
    for item in supplemental["selected"]:
        pid, arm = item["paper_id"], item["arm"]
        logged.label, logged.expected = f"{pid}-{arm}", item["request"]
        result, _ = verify_case(dataset, snapshots, pid, arm, native, [item["request"]])
        save(output / arm / pid / "claim_verification.json", result.model_dump(mode="json"))
        print(
            json.dumps(
                {
                    "paper_id": pid,
                    "arm": arm,
                    "supplemental_status": dict(
                        Counter(
                            c["implementation"].get("recheck", {}).get("status", "not_targeted") for c in result.claims
                        )
                    ),
                }
            ),
            flush=True,
        )
    result = summarize(primary, output, supplemental)
    save(output / "quota_after.json", free_quota(key))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--private-env", type=Path)
    args = parser.parse_args()
    if args.execute:
        if not args.private_env:
            parser.error("--execute requires --private-env")
        result = execute(args.output, args.private_env)
    else:
        if not args.primary:
            parser.error("Preparation requires --primary")
        result = prepare(args.primary, args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
