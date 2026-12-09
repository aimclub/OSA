"""Fresh reviewer pairs only where bounded call/config source changes the frozen request."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from evaluation.paper_analysis import evaluate_positive_review as previous
from evaluation.paper_analysis.evaluate_evidence_recheck import LoggedClient, free_quota, metrics
from evaluation.paper_analysis.evaluate_prompt_grounding import build_native, validate_inputs
from evaluation.paper_analysis.evaluate_relevant_context import digest
from evaluation.paper_analysis.replay_evidence_context import load, save
from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "docs/paper-analysis/changes-010-call-context.md"
MAX_REQUESTS = 6


def hashes():
    paths = [Path(__file__).resolve(), PROTOCOL, ROOT / "osa_tool/operations/analysis/paper_analysis/call_context.py"]
    return {**previous.hashes(), **{str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in paths}}


def case(plan, unit, arm, live=None, expected=None):
    def settings(**kwargs):
        return PaperVerificationSettings(**kwargs, review_call_context=arm == "candidate")

    with patch.object(previous, "PaperVerificationSettings", settings):
        return previous.case(plan, unit, live, expected)


class ArchivedReview:
    def __init__(self, request, raw):
        self.request, self.raw = request, raw
        self.used = 0

    def send_and_parse(self, user, parser, system):
        assert (system, user) == (self.request["system"], self.request["user"])
        self.used += 1
        return parser(self.raw)


def targets(claims):
    return [c["claim_id"] for c in claims if c["implementation"].get("positive_review", {}).get("request_sha256")]


def prepare(old_run, output):
    if output.exists():
        raise ValueError("New run directory required")
    old = load(old_run / "plan.json")
    assert old["initial_arm"] == "control"
    validation = validate_inputs(Path(old["dataset"]), Path(old["snapshots"]))
    plan = {
        **old,
        "old_review_run": str(old_run.resolve()),
        "old_review_plan_sha256": digest((old_run / "plan.json").read_bytes()),
        "mode": "conditional_fresh_pairs_for_changed_review_requests_cached_identical_elsewhere",
        "source_sha256": hashes(),
        "plans": [],
        "max_new_requests": MAX_REQUESTS,
        **validation,
    }
    audit = []
    for unit in old["plans"]:
        control, a = case(old, unit, "control")
        candidate, b = case(old, unit, "candidate")
        assert a == unit["review_requests"] and len(a) == len(b) == 1
        assert targets(control) == targets(candidate)
        changed = a != b
        prior = load(old_run / "results" / f"{unit['paper_id']}.json")
        assert prior["status"] == "completed"
        replay = ArchivedReview(a[0], (old_run / "requests" / f"{unit['paper_id']}-review/call.raw.txt").read_text())
        verified, actual = case(old, unit, "control", replay, a[0])
        assert replay.used == 1 and actual == a
        for x, y in zip(verified, prior["claims"]):
            assert x["claim_id"] == y["claim_id"]
            assert all(
                x["implementation"][k] == y["implementation"][k]
                for k in ("implemented", "confidence", "evidence_file", "explanation")
            )
        new = {
            **unit,
            "requests": {"control": a[0], "candidate": b[0]},
            "context_changed": changed,
            "old_reviewer": prior,
            "old_reviewer_result_sha256": digest((old_run / "results" / f"{unit['paper_id']}.json").read_bytes()),
            "old_review_raw_sha256": digest(replay.raw),
            "review_target_ids": targets(control),
        }
        plan["plans"].append(new)
        audit.append(
            {
                "paper_id": unit["paper_id"],
                "claims": unit["claims"],
                "review_targets": len(targets(control)),
                "context_changed": changed,
                "extra_input_tokens": tokens(b[0]["system"] + "\n" + b[0]["user"])
                - tokens(a[0]["system"] + "\n" + a[0]["user"]),
                "call_context": next(
                    (
                        c["implementation"]["positive_review"].get("call_context")
                        for c in candidate
                        if c["implementation"].get("positive_review", {}).get("call_context")
                    ),
                    None,
                ),
            }
        )
    plan["planned_requests"] = 2 * sum(u["context_changed"] for u in plan["plans"])
    assert plan["planned_requests"] <= MAX_REQUESTS
    save(output / "plan.json", plan)
    save(
        output / "offline_audit.json",
        {"mode": "offline_input_audit_not_quality", "new_model_requests": 0, "units": audit},
    )
    (output / "protocol_frozen.md").write_bytes(PROTOCOL.read_bytes())
    return {
        "planned_requests": plan["planned_requests"],
        "changed_units": sum(u["context_changed"] for u in plan["plans"]),
        "claims": sum(u["claims"] for u in plan["plans"]),
        "review_targets": sum(len(u["review_target_ids"]) for u in plan["plans"]),
    }


def summarize(output):
    plan = load(output / "plan.json")
    with (Path(plan["dataset"]) / "claims_verdicts.csv").open(encoding="utf-8-sig") as h:
        reference = list(csv.DictReader(h))
    assert all(r["reference_implemented"] in {"True", "False"} for r in reference)
    refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in reference}
    assert len(refs) == len(reference)
    rows, coverage, statuses = [], [], {a: Counter() for a in ("control", "candidate")}
    for unit in plan["plans"]:
        results = {
            a: (
                load(output / "results" / f"{unit['paper_id']}-{a}.json")
                if (output / "results" / f"{unit['paper_id']}-{a}.json").exists()
                else None
            )
            for a in statuses
        }
        coverage.append(
            {
                "paper_id": unit["paper_id"],
                "fresh": unit["context_changed"],
                **{a: r["status"] if r else "pending" for a, r in results.items()},
            }
        )
        if not all(results.values()):
            continue
        values = {a: {c["claim_id"]: c for c in r["claims"]} for a, r in results.items()}
        assert all(set(v) == set(unit["claim_ids"]) and len(results[a]["claims"]) == len(v) for a, v in values.items())
        original = {c["claim_id"]: c for c in unit["initial"]["claims"]}
        archived = {c["claim_id"]: c for c in unit["old_reviewer"]["claims"]}
        for cid in unit["claim_ids"]:
            row = {
                "paper_id": unit["paper_id"],
                "claim_id": cid,
                "reference": refs[(unit["paper_id"], cid)],
                "initial": original[cid]["implementation"]["implemented"],
                "archived_review": archived[cid]["implementation"]["implemented"],
            }
            for arm, v in values.items():
                impl = v[cid]["implementation"]
                meta = impl.get("positive_review", {})
                statuses[arm][meta.get("status", "not_positive")] += 1
                row.update(
                    {
                        arm: impl["implemented"],
                        arm + "_explanation": impl["explanation"],
                        arm + "_review_status": meta.get("status", "not_positive"),
                    }
                )
            rows.append(row)
    complete = len(rows) == sum(u["claims"] for u in plan["plans"]) and all(
        c[a] == "completed" for c in coverage for a in statuses
    )
    m = {a: metrics(rows, a) for a in ("initial", "archived_review", "control", "candidate")} if rows else None
    transitions = {
        "fixed_FP": sum(r["control"] and not r["candidate"] and not r["reference"] for r in rows),
        "new_FP": sum(not r["control"] and r["candidate"] and not r["reference"] for r in rows),
        "fixed_FN": sum(not r["control"] and r["candidate"] and r["reference"] for r in rows),
        "new_FN": sum(r["control"] and not r["candidate"] and r["reference"] for r in rows),
    }
    usages = {}
    for arm in statuses:
        paths = [
            (
                output / "requests" / f"{u['paper_id']}-{arm}/call.response.json"
                if u["context_changed"]
                else Path(plan["old_review_run"]) / "requests" / f"{u['paper_id']}-review/call.response.json"
            )
            for u in plan["plans"]
        ]
        reports = [load(p) for p in paths if p.exists()]
        usages[arm] = {
            k: sum(r["usage_metadata"][k] for r in reports) if len(reports) == len(paths) else None
            for k in ("input_tokens", "output_tokens", "total_tokens")
        }
    result = {
        "mode": plan["mode"],
        "complete": complete,
        "paired_claims": len(rows),
        "coverage": coverage,
        "fresh_review_requests_planned": plan["planned_requests"],
        "cached_units": sum(not u["context_changed"] for u in plan["plans"]),
        "review_statuses": {a: dict(v) for a, v in statuses.items()},
        "metrics": m,
        "transitions": transitions,
        "changed_verdicts": sum(r["control"] != r["candidate"] for r in rows),
        "control_vs_archived_flips": sum(r["control"] != r["archived_review"] for r in rows),
        "reviewer_api_usage_mixed_fresh_and_cached": usages,
        "gate_passed": bool(
            complete
            and m["candidate"]["precision"] >= m["control"]["precision"]
            and m["candidate"]["recall"] >= m["control"]["recall"]
            and m["candidate"]["f1"] >= m["control"]["f1"] + 0.005
        ),
    }
    save(output / "summary.json", result)
    if rows:
        with (output / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as h:
            writer = csv.DictWriter(h, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return result


def execute(output, private_env):
    plan = load(output / "plan.json")
    assert hashes() == plan["source_sha256"]
    validation = validate_inputs(Path(plan["dataset"]), Path(plan["snapshots"]))
    assert all(plan[k] == v for k, v in validation.items())
    old_run = Path(plan["old_review_run"])
    assert digest((old_run / "plan.json").read_bytes()) == plan["old_review_plan_sha256"]
    for unit in plan["plans"]:
        assert (
            digest((old_run / "results" / f"{unit['paper_id']}.json").read_bytes())
            == unit["old_reviewer_result_sha256"]
        )
        assert (
            digest((old_run / "requests" / f"{unit['paper_id']}-review/call.raw.txt").read_text())
            == unit["old_review_raw_sha256"]
        )
        if not unit["context_changed"]:
            for arm in ("control", "candidate"):
                destination = output / "results" / f"{unit['paper_id']}-{arm}.json"
                if destination.exists():
                    continue
                cached = ArchivedReview(
                    unit["requests"][arm],
                    (old_run / "requests" / f"{unit['paper_id']}-review/call.raw.txt").read_text(),
                )
                claims, requests = case(plan, unit, arm, cached, unit["requests"][arm])
                assert cached.used == 1 and requests == [unit["requests"][arm]]
                save(destination, {"status": "completed", "source": "exact_archived_request", "claims": claims})
    pending = []
    for number, unit in enumerate(u for u in plan["plans"] if u["context_changed"]):
        for arm in (("control", "candidate") if number % 2 == 0 else ("candidate", "control")):
            if not (output / "results" / f"{unit['paper_id']}-{arm}.json").exists():
                pending.append((unit, arm))
    if not pending:
        return summarize(output)
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    quota = free_quota(key)
    save(output / "quota_before.json", quota)
    attempts = len(list((output / "requests").glob("*/*.attempt.json")))
    if quota["free_model_daily_requests"]["remaining"] < len(pending) or attempts + len(pending) > MAX_REQUESTS:
        raise RuntimeError("Insufficient verified free quota or frozen request budget")
    native = build_native(key, output)
    logged = LoggedClient(native.client, output, MAX_REQUESTS)
    native.client = logged
    for unit, arm in pending:
        label = f"{unit['paper_id']}-{arm}"
        if (output / "requests" / label / "call.attempt.json").exists():
            raise RuntimeError("Attempted request is not repeated")
        logged.label, logged.expected = label, unit["requests"][arm]
        claims, requests = case(plan, unit, arm, native, unit["requests"][arm])
        assert requests == [unit["requests"][arm]] and targets(claims) == unit["review_target_ids"]
        failed = any(c["implementation"].get("positive_review", {}).get("status") == "failed" for c in claims)
        save(
            output / "results" / f"{label}.json",
            {"status": "failed" if failed else "completed", "source": "fresh_review", "claims": claims},
        )
        print(
            json.dumps({"paper_id": unit["paper_id"], "arm": arm, "status": "failed" if failed else "completed"}),
            flush=True,
        )
    save(output / "quota_after.json", free_quota(key))
    return summarize(output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--old-run", type=Path)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--summarize", action="store_true")
    p.add_argument("--private-env", type=Path)
    args = p.parse_args()
    if args.execute:
        if not args.private_env:
            p.error("--private-env required")
        result = execute(args.output, args.private_env)
    elif args.summarize:
        result = summarize(args.output)
    else:
        if not args.old_run:
            p.error("--old-run required")
        result = prepare(args.old_run, args.output)
    print(json.dumps(result, indent=2))
