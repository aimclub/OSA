"""Summarize frozen paired results, transitions and reported API usage offline."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from evaluation.paper_analysis.evaluate_evidence_recheck import metrics
from evaluation.paper_analysis.replay_evidence_context import load, save


def summarize(run):
    plan = load(run / "plan.json")
    selected = {(u["paper_id"], u["batch_number"]) for u in plan["development_units"]}
    units = [u for u in plan["plans"] if (u["paper_id"], u["batch_number"]) in selected]
    with (Path(plan["dataset"]) / "claims_verdicts.csv").open(encoding="utf-8-sig") as h:
        refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in csv.DictReader(h)}
    rows, coverage, usage = [], [], []
    for unit in units:
        pid, batch = unit["paper_id"], unit["batch_number"]
        reports = {}
        for arm in ("control", "candidate"):
            label = f"{pid}-{batch}-{arm}"
            path = run / "results" / f"{label}.json"
            report = load(path) if path.exists() else {"status": "missing", "claims": []}
            reports[arm] = report
            metadata = run / "requests" / label / "call.response.json"
            if metadata.exists():
                raw = load(metadata)
                usage.append(
                    {
                        "paper_id": pid,
                        "batch_number": batch,
                        "arm": arm,
                        "usage": raw.get("usage_metadata"),
                        "cost": raw.get("response_metadata", {}).get("token_usage", {}).get("cost"),
                        "model": raw.get("response_metadata", {}).get("model_name"),
                    }
                )
        coverage.append(
            {
                "paper_id": pid,
                "batch_number": batch,
                "claims": unit["claims"],
                **{arm: r["status"] for arm, r in reports.items()},
            }
        )
        if any(r["status"] != "completed" for r in reports.values()):
            continue
        predictions = {}
        for arm, report in reports.items():
            predictions[arm] = {c["claim_id"]: c for c in report["claims"]}
            assert len(report["claims"]) == len(predictions[arm]) == len(unit["claim_ids"])
            assert set(predictions[arm]) == set(unit["claim_ids"])
        for cid in unit["claim_ids"]:
            ref = refs[(pid, cid)]
            decisions = {a: p[cid]["implementation"]["implemented"] for a, p in predictions.items()}
            assert all(isinstance(v, bool) for v in decisions.values())
            row = {
                "paper_id": pid,
                "batch_number": batch,
                "claim_id": cid,
                "claim": predictions["control"][cid]["claim"],
                "reference": ref,
                **decisions,
            }
            for arm, prediction in predictions.items():
                impl = prediction[cid]["implementation"]
                row[f"{arm}_class"] = ("TP" if ref else "FP") if decisions[arm] else ("FN" if ref else "TN")
                row[f"{arm}_evidence_file"] = impl.get("evidence_file")
                row[f"{arm}_explanation"] = impl.get("explanation")
            row["transition"] = row["control_class"] + "->" + row["candidate_class"]
            rows.append(row)
    totals = {}
    for arm in ("control", "candidate"):
        items = [r for r in usage if r["arm"] == arm]
        totals[arm] = {"responses": len(items)}
        for name in ("input_tokens", "output_tokens", "total_tokens"):
            values = [(r.get("usage") or {}).get(name) for r in items]
            totals[arm][name] = sum(values) if values and all(isinstance(v, int) for v in values) else None
        values = [r["cost"] for r in items]
        totals[arm]["reported_cost_usd"] = (
            sum(values) if values and all(isinstance(v, (int, float)) for v in values) else None
        )
    measurements = {a: metrics(rows, a) for a in ("control", "candidate")} if rows else None
    complete = bool(units) and all(c["control"] == c["candidate"] == "completed" for c in coverage)
    gates = None
    if measurements:
        before, after = measurements["control"], measurements["candidate"]
        gates = {
            "all_pairs_completed": complete,
            "precision_not_lower": after["precision"] >= before["precision"],
            "f1_improved": after["f1"] > before["f1"],
            "recall_loss_at_most_1pp": after["recall"] >= before["recall"] - 0.01,
        }
    result = {
        "mode": "fresh_paired_development_not_full_benchmark",
        "planned_papers": len({u["paper_id"] for u in units}),
        "planned_claims": sum(u["claims"] for u in units),
        "paired_claims": len(rows),
        "coverage": coverage,
        "metrics": measurements,
        "transitions": dict(Counter(r["transition"] for r in rows)),
        "acceptance_gates": gates,
        "passes_development_gate": bool(gates) and all(gates.values()),
        "usage": totals,
        "response_usage": usage,
        "per_paper": {
            pid: {a: metrics([r for r in rows if r["paper_id"] == pid], a) for a in ("control", "candidate")}
            for pid in sorted({r["paper_id"] for r in rows})
        },
    }
    save(run / "analysis_summary.json", result)
    if rows:
        with (run / "claim_transitions.csv").open("w", encoding="utf-8-sig", newline="") as h:
            writer = csv.DictWriter(h, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(args.run), indent=2))
