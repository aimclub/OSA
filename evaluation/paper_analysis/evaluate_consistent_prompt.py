"""Frozen prompt-only pilot, A/A replay check, and gated confirmation; free models only."""

import argparse
import csv
import json
from copy import deepcopy
from functools import partial
from pathlib import Path

from evaluation.paper_analysis.evaluate_evidence_recheck import LoggedClient, MODEL, free_quota, metrics
from evaluation.paper_analysis.evaluate_prompt_grounding import build_native, prompt_text, validate_inputs
from evaluation.paper_analysis.evaluate_relevant_context import capture, digest, source_hashes
from evaluation.paper_analysis.replay_evidence_context import load, save
from evaluation.paper_analysis.summarize_relevant_context import summarize
from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier

ROOT = Path(__file__).resolve().parents[2]
PROMPT = ROOT / "evaluation/paper_analysis/prompts/verify_consistent_v1.toml"
PROTOCOL = ROOT / "docs/paper-analysis/changes-006-consistent-decisions.md"
MAX_REQUESTS = 24


def hashes():
    return {
        **source_hashes(),
        **{
            str(p.relative_to(ROOT)): digest(p.read_bytes())
            for p in (
                Path(__file__).resolve(),
                PROMPT,
                ROOT / "evaluation/paper_analysis/summarize_relevant_context.py",
            )
        },
    }


def choose_confirmation(units, excluded):
    selected, papers = [], set(excluded)
    for unit in sorted(units, key=lambda u: digest(f"osa-consistency-confirm-v1:{u['paper_id']}:{u['batch_number']}")):
        if unit["paper_id"] not in papers and len(selected) < 6:
            selected.append(unit)
            papers.add(unit["paper_id"])
    return selected


def prepare(old_run, output):
    if output.exists():
        raise ValueError("New run directory required")
    old = load(old_run / "plan.json")
    dataset, snapshots = Path(old["dataset"]), Path(old["snapshots"])
    validation = validate_inputs(dataset, snapshots)
    selected = {(u["paper_id"], u["batch_number"]) for u in old["development_units"]}
    pilot = [u for u in old["plans"] if (u["paper_id"], u["batch_number"]) in selected]
    confirmation = choose_confirmation(old["plans"], {u["paper_id"] for u in pilot})
    candidate = prompt_text(PROMPT)
    stages = {}
    for stage, units in [("pilot", pilot), ("confirmation", confirmation)]:
        plans = []
        for original in units:
            pid, number = original["paper_id"], original["batch_number"]
            inputs, requests, reads, _ = capture(dataset, snapshots, pid, False)
            control = requests[number - 1]
            assert control == original["arms"]["control"] and reads == original["source_reads"]
            assert inputs == load(dataset / "papers" / pid / f"claims_{pid}.json")["claims"]
            new = {**control, "system": candidate, "sha256": digest(candidate + "\n" + control["user"])}
            assert control["user"] == new["user"] and control["system"] != new["system"]
            unit = {**deepcopy(original), "arms": {"control": control, "candidate": new}}
            unit["context_changed"] = False
            unit["context_selection"] = None
            unit["user_tokens"] = tokens(control["user"])
            unit["system_tokens"] = {a: tokens(r["system"]) for a, r in unit["arms"].items()}
            plans.append(unit)
        plan = {
            "dataset": str(dataset),
            "snapshots": str(snapshots),
            "stage": stage,
            "model": MODEL,
            "development_units": [{"paper_id": u["paper_id"], "batch_number": u["batch_number"]} for u in plans],
            "plans": plans,
            "planned_requests": len(plans) * 2,
        }
        save(output / stage / "plan.json", plan)
        stages[stage] = {
            "claims": sum(u["claims"] for u in plans),
            "requests": 2 * len(plans),
            "plan_sha256": digest((output / stage / "plan.json").read_bytes()),
        }
    frozen = {
        "old_run": str(old_run.resolve()),
        "old_plan_sha256": digest((old_run / "plan.json").read_bytes()),
        "source_sha256": hashes(),
        "protocol_sha256": digest(PROTOCOL.read_bytes()),
        "stages": stages,
        "max_new_requests": MAX_REQUESTS,
        **validation,
    }
    (output / "protocol_frozen.md").write_bytes(PROTOCOL.read_bytes())
    save(output / "plan.json", frozen)
    return frozen["stages"]


def validate_budget(remaining, global_attempts, pending):
    if pending < 0 or global_attempts + pending > MAX_REQUESTS or remaining < pending:
        raise RuntimeError("Insufficient verified free quota or frozen experiment budget")


def aa_summary(output):
    frozen = load(output / "plan.json")
    stage = output / "pilot"
    plan = load(stage / "plan.json")
    with (Path(plan["dataset"]) / "claims_verdicts.csv").open(encoding="utf-8-sig") as h:
        refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in csv.DictReader(h)}
    rows, statuses = [], []
    for unit in plan["plans"]:
        pid, batch = unit["paper_id"], unit["batch_number"]
        label = f"{pid}-{batch}-control"
        previous = load(Path(frozen["old_run"]) / "results" / f"{label}.json")
        current = load(stage / "results" / f"{label}.json")
        statuses.append({"paper_id": pid, "previous": previous["status"], "fresh": current["status"]})
        if previous["status"] != "completed" or current["status"] != "completed":
            continue
        old_request = load(Path(frozen["old_run"]) / "requests" / label / "call.attempt.json")
        new_request = load(stage / "requests" / label / "call.attempt.json")
        assert old_request["messages"] == new_request["messages"]
        values = {
            a: {c["claim_id"]: c["implementation"]["implemented"] for c in r["claims"]}
            for a, r in [("previous", previous), ("fresh", current)]
        }
        assert all(set(v) == set(unit["claim_ids"]) for v in values.values())
        rows.extend(
            {"paper_id": pid, "claim_id": cid, "reference": refs[(pid, cid)], **{a: v[cid] for a, v in values.items()}}
            for cid in unit["claim_ids"]
        )
    result = {
        "mode": "identical_request_one_repeat_not_variance_estimate",
        "planned_claims": sum(u["claims"] for u in plan["plans"]),
        "paired_claims": len(rows),
        "changed_verdicts": sum(r["previous"] != r["fresh"] for r in rows),
        "flip_rate": sum(r["previous"] != r["fresh"] for r in rows) / len(rows) if rows else None,
        "metrics": {a: metrics(rows, a) for a in ("previous", "fresh")} if rows else None,
        "coverage": statuses,
    }
    save(output / "aa_summary.json", result)
    if rows:
        with (output / "aa_predictions.csv").open("w", encoding="utf-8-sig", newline="") as h:
            writer = csv.DictWriter(h, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return result


def execute(output, stage, private_env):
    frozen = load(output / "plan.json")
    if (
        frozen["source_sha256"] != hashes()
        or digest((output / "protocol_frozen.md").read_bytes()) != frozen["protocol_sha256"]
    ):
        raise AssertionError("Frozen code/protocol changed")
    if digest((Path(frozen["old_run"]) / "plan.json").read_bytes()) != frozen["old_plan_sha256"]:
        raise AssertionError("Historical plan changed")
    for name in frozen["stages"]:
        assert digest((output / name / "plan.json").read_bytes()) == frozen["stages"][name]["plan_sha256"]
    if stage == "confirmation" and not summarize(output / "pilot")["passes_development_gate"]:
        raise RuntimeError("Pilot acceptance gate failed; confirmation prohibited")
    destination = output / stage
    plan = load(destination / "plan.json")
    validate_inputs(Path(plan["dataset"]), Path(plan["snapshots"]))
    for unit in plan["plans"]:
        for req in unit["arms"].values():
            assert digest(req["system"] + "\n" + req["user"]) == req["sha256"]
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    if not key:
        raise ValueError("Private key unavailable")
    before = free_quota(key)
    save(destination / f'quota_before_{len(list(destination.glob("quota_before_*.json"))):03d}.json', before)
    pending = sum(
        not (destination / "results" / f"{u['paper_id']}-{u['batch_number']}-{a}.json").exists()
        for u in plan["plans"]
        for a in ("control", "candidate")
    )
    attempts = len(list(output.glob("*/requests/*/call.attempt.json")))
    validate_budget(before["free_model_daily_requests"]["remaining"], attempts, pending)
    native = build_native(key, destination)
    logged = LoggedClient(native.client, destination, plan["planned_requests"])
    native.client = logged
    for number, unit in enumerate(plan["plans"]):
        for arm in (("control", "candidate") if number % 2 == 0 else ("candidate", "control")):
            label = f"{unit['paper_id']}-{unit['batch_number']}-{arm}"
            path = destination / "results" / f"{label}.json"
            if path.exists():
                continue
            req = unit["arms"][arm]
            logged.label, logged.expected = label, req
            try:
                parsed = native.send_and_parse(
                    req["user"],
                    partial(ClaimVerifier._parse_verification_batch, expected_indices=set(unit["claim_indices"])),
                    req["system"],
                )
                parsed = {c["index"]: c for c in parsed}
                report = {
                    "status": "completed",
                    "claims": [
                        {**c, "implementation": {k: v for k, v in parsed[i].items() if k != "index"}}
                        for i, c in zip(unit["claim_indices"], unit["input_claims"])
                    ],
                }
            except AssertionError:
                raise
            except Exception as error:
                report = {"status": "failed", "error_type": type(error).__name__, "claims": []}
            save(path, report)
            print(json.dumps({"stage": stage, "label": label, "status": report["status"]}), flush=True)
    result = summarize(destination)
    if stage == "pilot":
        result["aa"] = aa_summary(output)
    save(destination / "quota_after.json", free_quota(key))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old-run", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--execute", choices=["pilot", "confirmation"])
    p.add_argument("--private-env", type=Path)
    args = p.parse_args()
    if args.execute:
        if not args.private_env:
            p.error("--private-env required")
        result = execute(args.output, args.execute, args.private_env)
    else:
        if not args.old_run:
            p.error("--old-run required")
        result = prepare(args.old_run, args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
