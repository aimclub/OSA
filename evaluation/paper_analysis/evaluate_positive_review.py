"""Frozen conditional positive-review pilot; prepare offline before quota-gated execution."""

import argparse
import csv
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

from evaluation.paper_analysis.evaluate_evidence_recheck import LoggedClient, free_quota, metrics
from evaluation.paper_analysis.evaluate_prompt_grounding import build_native, request_claims, validate_inputs
from evaluation.paper_analysis.evaluate_relevant_context import digest, source_hashes
from evaluation.paper_analysis.replay_evidence_context import load, save
from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "docs/paper-analysis/changes-009-positive-review.md"
MAX_REQUESTS = 6


def hashes():
    paths = [
        Path(__file__).resolve(),
        PROTOCOL,
        ROOT / "osa_tool/operations/analysis/paper_analysis/positive_review.py",
        ROOT / "osa_tool/operations/analysis/paper_analysis/paper_context.py",
    ]
    return {**source_hashes(), **{str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in paths}}


class ReplayAndReview:
    def __init__(self, unit, initial, live=None, expected=None):
        self.unit, self.initial, self.live = unit, initial, live
        self.expected = expected
        self.requests = []
        self.matched_initial = 0
        self.protocol_error = False
        self.model_settings = type(
            "OfflineSettings", (), {"encoder": "cl100k_base", "context_window": 1000000, "max_tokens": 16000}
        )()

    def send_and_parse(self, user, parser, system):
        if "## Positive decisions\n" in user:
            request = {"system": system, "user": user, "sha256": digest(system + "\n" + user)}
            self.requests.append(request)
            if self.live is not None:
                if request != self.expected:
                    self.protocol_error = True
                    raise AssertionError("Review request differs from the frozen plan")
                return self.live.send_and_parse(user, parser, system)
            items = json.JSONDecoder().raw_decode(user.split("## Positive decisions\n", 1)[1])[0]
            return parser(
                json.dumps(
                    [
                        {
                            "index": c["index"],
                            "decision": "keep",
                            "confidence": "low",
                            "claim_quote": "",
                            "code_quote": "",
                            "evidence_file": None,
                            "explanation": "OFFLINE PLACEHOLDER NOT A PREDICTION",
                        }
                        for c in items
                    ]
                )
            )
        if (system, user) == (
            self.unit["arms"][self.unit["initial_arm"]]["system"],
            self.unit["arms"][self.unit["initial_arm"]]["user"],
        ):
            self.matched_initial += 1
            return parser(
                json.dumps(
                    [
                        {
                            "index": i,
                            **{
                                k: c["implementation"][k]
                                for k in ("implemented", "confidence", "evidence_file", "explanation")
                            },
                        }
                        for i, c in zip(self.unit["claim_indices"], self.initial["claims"])
                    ]
                )
            )
        # Other batches of this paper are only used to recover the correct global indexing.
        # They do not enter the pilot output or score, and have no positive targets.
        return parser(
            json.dumps(
                [
                    {
                        "index": c["index"],
                        "implemented": False,
                        "confidence": "low",
                        "evidence_file": None,
                        "explanation": "OUTSIDE PILOT PLACEHOLDER NOT A PREDICTION",
                    }
                    for c in request_claims(user)
                ]
            )
        )


def case(plan, unit, live=None, expected=None):
    dataset, snapshots = Path(plan["dataset"]), Path(plan["snapshots"])
    pid = unit["paper_id"]
    paper = dataset / "papers" / pid
    inputs = load(paper / f"claims_{pid}.json")["claims"]
    context = load(paper / "context/selected_code_files.json")
    initial = unit["initial"]
    assert initial["status"] == "completed"
    assert [c["claim_id"] for c in initial["claims"]] == unit["claim_ids"]
    assert all(c["claim"] == inputs[i]["claim"] for i, c in zip(unit["claim_indices"], initial["claims"]))
    handler = ReplayAndReview(unit, initial, live, expected)
    result = ClaimVerifier(
        snapshots / pid,
        handler,
        PaperVerificationSettings(
            batch_size=50,
            candidate_file_limit=6,
            source_snippet_max_lines=250,
            repository_tree_max_paths=300,
            csv_file_limit=5,
            include_paper_context=unit["initial_arm"] == "candidate",
            review_positive_claims=True,
            positive_review_max_batches=1,
            claim_relevant_context=False,
            recheck_outside_context=False,
        ),
    ).verify(
        inputs,
        context["all_file_paths"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
        paper_text=(paper / f"paper_{pid}.txt").read_text(),
    )
    if handler.matched_initial != 1 or handler.protocol_error:
        raise AssertionError("The exact frozen initial request was not replayed once")
    selected = [result.claims[i] for i in unit["claim_indices"]]
    assert [c["claim_id"] for c in selected] == unit["claim_ids"]
    return selected, handler.requests


def prepare(old_run, output, initial_arm="control"):
    if output.exists():
        raise ValueError("New run directory required")
    old = load(old_run / "pilot/plan.json")
    validation = validate_inputs(Path(old["dataset"]), Path(old["snapshots"]))
    plan = {
        "mode": "conditional_frozen_initial_predictions",
        "initial_arm": initial_arm,
        "old_run": str(old_run.resolve()),
        "dataset": old["dataset"],
        "snapshots": old["snapshots"],
        "source_sha256": hashes(),
        "max_new_requests": MAX_REQUESTS,
        "plans": [],
        **validation,
    }
    audit = []
    for original in old["plans"]:
        unit = deepcopy(original)
        unit["initial_arm"] = initial_arm
        label = f"{unit['paper_id']}-{unit['batch_number']}-{initial_arm}"
        path = old_run / "pilot/results" / f"{label}.json"
        unit["initial"] = load(path)
        unit["initial_result_sha256"] = digest(path.read_bytes())
        claims, requests = case(plan, unit)
        assert len(requests) <= 1
        unit["review_requests"] = requests
        plan["plans"].append(unit)
        statuses = dict(
            Counter(c["implementation"].get("positive_review", {}).get("status", "not_positive") for c in claims)
        )
        review_tokens = sum(tokens(r["system"] + "\n" + r["user"]) for r in requests)
        base_tokens = tokens(unit["arms"]["control"]["system"] + "\n" + unit["arms"]["control"]["user"])
        initial_tokens = tokens(unit["arms"][initial_arm]["system"] + "\n" + unit["arms"][initial_arm]["user"])
        assert initial_tokens + review_tokens <= 2 * base_tokens
        audit.append(
            {
                "paper_id": unit["paper_id"],
                "claims": len(claims),
                "initial_positives": sum(c["implementation"]["implemented"] for c in claims),
                "planned_review_claims": statuses.get("kept", 0),
                "planning_statuses": {("planned_review" if k == "kept" else k): v for k, v in statuses.items()},
                "before_paper_input_tokens": base_tokens,
                "initial_input_tokens": initial_tokens,
                "review_input_tokens": review_tokens,
                "combined_input_ratio_to_before_paper": (initial_tokens + review_tokens) / base_tokens,
            }
        )
    plan["planned_requests"] = sum(len(u["review_requests"]) for u in plan["plans"])
    assert plan["planned_requests"] <= MAX_REQUESTS
    save(output / "plan.json", plan)
    save(
        output / "offline_audit.json",
        {"mode": "offline_preparation_not_predictions", "new_model_requests": 0, "units": audit},
    )
    (output / "protocol_frozen.md").write_bytes(PROTOCOL.read_bytes())
    return {
        "planned_requests": plan["planned_requests"],
        "claims": sum(u["claims"] for u in plan["plans"]),
        "initial_positives": sum(u["initial_positives"] for u in audit),
        "planned_review_claims": sum(u["planned_review_claims"] for u in audit),
    }


def summarize(output):
    plan = load(output / "plan.json")
    with (Path(plan["dataset"]) / "claims_verdicts.csv").open(encoding="utf-8-sig") as h:
        reference_rows = list(csv.DictReader(h))
    if any(r["reference_implemented"] not in {"True", "False"} for r in reference_rows):
        raise ValueError("Reference labels must be explicit booleans")
    refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in reference_rows}
    if len(refs) != len(reference_rows):
        raise ValueError("Duplicate reference IDs")
    rows, coverage, statuses = [], [], Counter()
    for unit in plan["plans"]:
        path = output / "results" / f"{unit['paper_id']}.json"
        if not path.exists():
            coverage.append({"paper_id": unit["paper_id"], "status": "pending"})
            continue
        result = load(path)
        coverage.append({"paper_id": unit["paper_id"], "status": result["status"]})
        initial = {c["claim_id"]: c for c in unit["initial"]["claims"]}
        assert len(result["claims"]) == len(initial)
        assert set(c["claim_id"] for c in result["claims"]) == set(initial)
        for c in result["claims"]:
            impl = c["implementation"]
            statuses[impl.get("positive_review", {}).get("status", "not_positive")] += 1
            rows.append(
                {
                    "paper_id": unit["paper_id"],
                    "claim_id": c["claim_id"],
                    "reference": refs[(unit["paper_id"], c["claim_id"])],
                    "control": initial[c["claim_id"]]["implementation"]["implemented"],
                    "candidate": impl["implemented"],
                    "review_status": impl.get("positive_review", {}).get("status", "not_positive"),
                    "initial_explanation": initial[c["claim_id"]]["implementation"]["explanation"],
                    "final_explanation": impl["explanation"],
                }
            )
    complete = len(rows) == sum(u["claims"] for u in plan["plans"]) and all(
        c["status"] == "completed" for c in coverage
    )
    m = {a: metrics(rows, a) for a in ("control", "candidate")} if rows else None
    transitions = {
        "fixed_FP": sum(r["control"] and not r["candidate"] and not r["reference"] for r in rows),
        "new_FN": sum(r["control"] and not r["candidate"] and r["reference"] for r in rows),
    }
    result = {
        "mode": plan["mode"],
        "complete": complete,
        "paired_claims": len(rows),
        "planned_claims": sum(u["claims"] for u in plan["plans"]),
        "coverage": coverage,
        "review_statuses": dict(statuses),
        "metrics": m,
        "transitions": transitions,
        "gate_passed": bool(
            complete
            and transitions["fixed_FP"] >= 3
            and transitions["new_FN"] <= 3
            and m["candidate"]["precision"] >= m["control"]["precision"] + 0.02
            and m["candidate"]["f1"] >= m["control"]["f1"]
        ),
    }

    def usage(paths):
        reports = [load(p) for p in paths if p.exists()]
        values = {
            k: [r.get("usage_metadata", {}).get(k) for r in reports]
            for k in ("input_tokens", "output_tokens", "total_tokens")
        }
        return {
            "response_metadata_files": len(reports),
            **{k: sum(v) if reports and all(type(x) is int for x in v) else None for k, v in values.items()},
        }

    historical = {}
    for arm in ("control", "candidate"):
        historical[arm] = usage(
            [
                Path(plan["old_run"])
                / "pilot/requests"
                / f"{u['paper_id']}-{u['batch_number']}-{arm}"
                / "call.response.json"
                for u in plan["plans"]
            ]
        )
    reviewer_usage = usage(list((output / "requests").glob("*/call.response.json")))
    result["api_usage"] = {
        "historical_before_paper": historical["control"],
        "historical_paper_context": historical["candidate"],
        "new_reviewer": reviewer_usage,
        "note": "Combined historical+new usage is a conditional estimate, not a fresh full-run bill.",
    }
    base, initial, extra = (
        v["total_tokens"] for v in (historical["control"], historical[plan["initial_arm"]], reviewer_usage)
    )
    result["api_usage"]["combined_total_ratio_to_before_paper"] = (
        (initial + extra) / base if complete and base and initial is not None and extra is not None else None
    )
    save(output / "summary.json", result)
    if rows:
        with (output / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as h:
            writer = csv.DictWriter(h, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return result


def execute(output, private_env):
    plan = load(output / "plan.json")
    if hashes() != plan["source_sha256"]:
        raise AssertionError("Source/protocol changed after freeze")
    validation = validate_inputs(Path(plan["dataset"]), Path(plan["snapshots"]))
    if any(plan[k] != value for k, value in validation.items()):
        raise AssertionError("Frozen dataset/reference/snapshot validation changed")
    for unit in plan["plans"]:
        original = (
            Path(plan["old_run"])
            / "pilot/results"
            / f"{unit['paper_id']}-{unit['batch_number']}-{unit['initial_arm']}.json"
        )
        if digest(original.read_bytes()) != unit["initial_result_sha256"] or load(original) != unit["initial"]:
            raise AssertionError("Frozen initial predictions changed")
    pending = [u for u in plan["plans"] if not (output / "results" / f"{u['paper_id']}.json").exists()]
    if not pending:
        return summarize(output)
    secrets = load(private_env)
    key = secrets.get("OPENAI_API_KEY") or secrets.get("LLM_SERVICE_KEY")
    quota = free_quota(key)
    save(output / "quota_before.json", quota)
    attempts = len(list((output / "requests").glob("*/*.attempt.json")))
    needed = sum(len(u["review_requests"]) for u in pending)
    if quota["free_model_daily_requests"]["remaining"] < needed or attempts + needed > MAX_REQUESTS:
        raise RuntimeError("Insufficient verified free quota or frozen request budget")
    native = build_native(key, output)
    logged = LoggedClient(native.client, output, MAX_REQUESTS)
    native.client = logged
    for unit in pending:
        requests = unit["review_requests"]
        if requests:
            label = unit["paper_id"] + "-review"
            if (output / "requests" / label / "call.attempt.json").exists():
                raise RuntimeError("Refusing to repeat an attempted review")
            logged.label, logged.expected = label, requests[0]
        claims, actual = case(plan, unit, native, requests[0] if requests else None)
        if actual != requests:
            raise AssertionError("Frozen requests differ")
        failed = any(c["implementation"].get("positive_review", {}).get("status") == "failed" for c in claims)
        save(
            output / "results" / f"{unit['paper_id']}.json",
            {"status": "failed" if failed else "completed", "claims": claims},
        )
        print(json.dumps({"paper_id": unit["paper_id"], "status": "failed" if failed else "completed"}), flush=True)
    save(output / "quota_after.json", free_quota(key))
    return summarize(output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old-run", type=Path)
    p.add_argument("--initial-arm", choices=["control", "candidate"], default="control")
    p.add_argument("--output", type=Path, required=True)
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
        result = prepare(args.old_run, args.output, args.initial_arm)
    print(json.dumps(result, indent=2))
