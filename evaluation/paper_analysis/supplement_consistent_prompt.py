"""Post-hoc syntax-only supplement; never alters canonical failures or acceptance gates."""

import argparse
import csv
from collections import Counter
from pathlib import Path

from evaluation.paper_analysis.evaluate_evidence_recheck import metrics
from evaluation.paper_analysis.evaluate_relevant_context import digest
from evaluation.paper_analysis.replay_evidence_context import load, save
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def supplement(run):
    frozen, plan = load(run / "plan.json"), load(run / "pilot/plan.json")
    repair_dir = run / "supplemental_syntax_repair"
    log = load(repair_dir / "repair_log.json")
    raw = (run / log["source"]).read_text()
    fixed = (repair_dir / "gMLQwKDY3N-1-control.fixed.txt").read_text()
    assert digest(raw) == log["source_sha256"] and digest(fixed) == log["fixed_sha256"]
    assert len(log["edits"]) == 1
    edit = log["edits"][0]
    pos = edit["offset_zero_based"]
    assert raw[pos : pos + 1] == edit["old"] == '"' and edit["new"] == ""
    assert fixed == raw[:pos] + raw[pos + 1 :]
    parsed = ClaimVerifier._parse_verification_batch(fixed, expected_indices=set(range(50)))
    recovered = {c["index"]: c["implemented"] for c in parsed}
    with (Path(plan["dataset"]) / "claims_verdicts.csv").open(encoding="utf-8-sig") as h:
        refs = {(r["paper_id"], r["claim_id"]): r["reference_implemented"] == "True" for r in csv.DictReader(h)}
    rows = []
    for unit in plan["plans"]:
        pid, batch = unit["paper_id"], unit["batch_number"]
        previous = load(Path(frozen["old_run"]) / "results" / f"{pid}-{batch}-control.json")
        assert previous["status"] == "completed"
        values = {"previous": {c["claim_id"]: c["implementation"]["implemented"] for c in previous["claims"]}}
        for arm in ("control", "candidate"):
            report = load(run / "pilot/results" / f"{pid}-{batch}-{arm}.json")
            if pid == "gMLQwKDY3N" and arm == "control":
                assert report["status"] == "failed" and report["claims"] == []
                values[arm] = {cid: recovered[i] for i, cid in zip(unit["claim_indices"], unit["claim_ids"])}
            else:
                assert report["status"] == "completed", "Supplement requires remaining canonical pairs completed"
                values[arm] = {c["claim_id"]: c["implementation"]["implemented"] for c in report["claims"]}
        assert all(set(v) == set(unit["claim_ids"]) for v in values.values())
        for cid in unit["claim_ids"]:
            ref = refs[(pid, cid)]
            row = {
                "paper_id": pid,
                "claim_id": cid,
                "reference": ref,
                "control_syntax_repaired": pid == "gMLQwKDY3N",
                **{a: v[cid] for a, v in values.items()},
            }
            assert all(isinstance(row[a], bool) for a in values)
            row["transition"] = ("TP" if ref else "FP") if row["control"] else ("FN" if ref else "TN")
            row["transition"] += "->" + (("TP" if ref else "FP") if row["candidate"] else ("FN" if ref else "TN"))
            rows.append(row)
    result = {
        "mode": "posthoc_syntax_repair_supplement_not_acceptance",
        "planned_claims": sum(u["claims"] for u in plan["plans"]),
        "paired_claims": len(rows),
        "repaired_responses": 1,
        "model_requests": 0,
        "metrics": {a: metrics(rows, a) for a in ("previous", "control", "candidate")},
        "transitions": dict(Counter(r["transition"] for r in rows)),
        "aa_changed_verdicts": sum(r["previous"] != r["control"] for r in rows),
        "aa_flip_rate": sum(r["previous"] != r["control"] for r in rows) / len(rows),
        "per_paper": {
            pid: {
                a: metrics([r for r in rows if r["paper_id"] == pid], a) for a in ("previous", "control", "candidate")
            }
            for pid in sorted({r["paper_id"] for r in rows})
        },
    }
    save(repair_dir / "supplemental_summary.json", result)
    with (repair_dir / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as h:
        writer = csv.DictWriter(h, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    args = p.parse_args()
    import json

    print(json.dumps(supplement(args.run), indent=2))
