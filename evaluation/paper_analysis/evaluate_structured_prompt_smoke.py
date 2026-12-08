"""One structural-prompt smoke request against an exact cached control."""

import argparse
import csv
import hashlib
import json
from functools import partial
from pathlib import Path

from evaluation.paper_analysis.evaluate_prompt_grounding import (
    build_native,
    capture_paper,
    prompt_text,
    validate_inputs,
)
from evaluation.paper_analysis.evaluate_evidence_recheck import LoggedClient, free_quota, metrics
from evaluation.paper_analysis.replay_evidence_context import load, save
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(prior, output, candidate, protocol):
    if output.exists():
        raise ValueError("Output must be new")
    prior = prior.resolve()
    plan = load(prior / "plan.json")
    unit = plan["plans"][0]  # First pre-existing hash-ranked unit, never outcome-selected.
    dataset, snapshots = Path(plan["dataset"]), Path(plan["snapshots"])
    validate_inputs(dataset, snapshots)
    original = unit["arms"]["control"]
    assert capture_paper(dataset, snapshots, unit["paper_id"], original["system"])[unit["batch_number"] - 1] == original
    revised = prompt_text(candidate)
    # Every old instruction and the literal example survive unchanged.
    for sentence in original["system"].splitlines():
        for part in sentence.split("implemented=false when no evidence found. "):
            if part:
                assert part in revised, f"Original instruction changed: {part}"
    request = {
        "system": revised,
        "user": original["user"],
        "sha256": hashlib.sha256((revised + "\n" + original["user"]).encode()).hexdigest(),
    }
    files = [
        prior / "plan.json",
        prior / "generation_settings.json",
        prior / "results" / f"{unit['paper_id']}-control.json",
        prior / "requests" / f"{unit['paper_id']}-control" / "call.raw.txt",
        prior / "requests" / f"{unit['paper_id']}-control" / "call.response.json",
        candidate.resolve(),
        protocol.resolve(),
        Path(__file__).resolve(),
        dataset / "files_manifest.json",
        dataset / "claims_verdicts.csv",
    ]
    frozen = {
        "mode": "structural_prompt_smoke_cached_control_not_full_benchmark",
        "dataset": str(dataset),
        "snapshots": str(snapshots),
        "prior": str(prior),
        "unit": unit,
        "request": request,
        "file_sha256": {str(p): sha(p) for p in files},
    }
    save(output / "plan.json", frozen)
    (output / "protocol_frozen.md").write_bytes(protocol.read_bytes())
    return {"paper_id": unit["paper_id"], "claims": len(unit["claim_ids"]), "new_requests": 1}


def execute(output, private_env):
    plan = load(output / "plan.json")
    for name, digest in plan["file_sha256"].items():
        if sha(Path(name)) != digest:
            raise AssertionError(f"Frozen artifact changed: {name}")
    if list((output / "requests").glob("*/*.attempt.json")):
        raise RuntimeError("The single request was already attempted")
    dataset, snapshots = Path(plan["dataset"]), Path(plan["snapshots"])
    validate_inputs(dataset, snapshots)
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    if not key:
        raise RuntimeError("No configured key")
    before = free_quota(key)
    save(output / "quota_before.json", before)
    if before["free_model_daily_requests"]["remaining"] < 1:
        raise RuntimeError("No verified free request remains")
    native = build_native(key, output)
    assert load(output / "generation_settings.json") == load(Path(plan["prior"]) / "generation_settings.json")
    logged = LoggedClient(native.client, output, 1)
    native.client = logged
    unit, request = plan["unit"], plan["request"]
    logged.label, logged.expected = "candidate", request
    try:
        parsed = native.send_and_parse(
            request["user"],
            partial(ClaimVerifier._parse_verification_batch, expected_indices=set(unit["claim_indices"])),
            request["system"],
        )
    except Exception as error:
        save(output / "failure.json", {"error_type": type(error).__name__})
        raise
    by_index = {v["index"]: v for v in parsed}
    claims = [
        {**claim, "implementation": {k: v for k, v in by_index[i].items() if k != "index"}}
        for i, claim in zip(unit["claim_indices"], unit["input_claims"])
    ]
    save(output / "candidate.json", {"status": "completed", "claims": claims})
    control = load(Path(plan["prior"]) / "results" / f"{unit['paper_id']}-control.json")
    assert control["status"] == "completed"
    baseline = {c["claim_id"]: c["implementation"]["implemented"] for c in control["claims"]}
    with (dataset / "claims_verdicts.csv").open(encoding="utf-8-sig") as handle:
        references = list(csv.DictReader(handle))
    assert all(r["reference_implemented"] in {"True", "False"} for r in references)
    truth = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in references}
    rows = [
        {
            "paper_id": unit["paper_id"],
            "claim_id": c["claim_id"],
            "reference": truth[(unit["paper_id"], c["claim_id"])],
            "control": baseline[c["claim_id"]],
            "candidate": c["implementation"]["implemented"],
        }
        for c in claims
    ]
    result = {
        "mode": plan["mode"],
        "paper_id": unit["paper_id"],
        "claims": len(rows),
        "new_requests": 1,
        "cached_control_requests": 1,
        "metrics": {a: metrics(rows, a) for a in ("control", "candidate")},
        "verdicts_changed": sum(r["control"] != r["candidate"] for r in rows),
    }
    a, b = result["metrics"]["control"], result["metrics"]["candidate"]
    result["smoke_acceptance_passed"] = all(b[k] >= a[k] for k in ("precision", "recall", "f1"))
    save(output / "summary.json", result)
    with (output / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    save(output / "quota_after.json", free_quota(key))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--prior", type=Path)
    p.add_argument("--candidate", type=Path)
    p.add_argument("--protocol", type=Path)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--private-env", type=Path)
    a = p.parse_args()
    if a.execute:
        if not a.private_env:
            p.error("--private-env required")
        result = execute(a.output, a.private_env)
    else:
        if not all((a.prior, a.candidate, a.protocol)):
            p.error("--prior, --candidate, --protocol required")
        result = prepare(a.prior, a.output, a.candidate, a.protocol)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
