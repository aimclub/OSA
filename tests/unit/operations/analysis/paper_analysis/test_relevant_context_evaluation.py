"""The offline comparison must expose new errors and incomplete pairs."""

import csv
import json

from evaluation.paper_analysis.summarize_relevant_context import summarize


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


def fixture_run(tmp_path, *, failed=False):
    run, dataset = tmp_path / "run", tmp_path / "dataset"
    dataset.mkdir()
    with (dataset / "claims_verdicts.csv").open("w", newline="") as h:
        writer = csv.DictWriter(h, fieldnames=["paper_id", "claim_id", "reference_implemented"])
        writer.writeheader()
        for i, ref in enumerate([False, True, True, False]):
            writer.writerow({"paper_id": "paper", "claim_id": str(i), "reference_implemented": str(ref)})
    unit = {"paper_id": "paper", "batch_number": 1, "claims": 4, "claim_ids": ["0", "1", "2", "3"]}
    write(run / "plan.json", {"dataset": str(dataset), "development_units": [unit], "plans": [unit]})
    for arm, decisions in [("control", [True, True, False, False]), ("candidate", [False, False, True, False])]:
        write(
            run / "results" / f"paper-1-{arm}.json",
            {
                "status": "failed" if failed and arm == "candidate" else "completed",
                "claims": [
                    {"claim_id": str(i), "claim": f"claim {i}", "implementation": {"implemented": decision}}
                    for i, decision in enumerate(decisions)
                ],
            },
        )
    return run


def test_reports_fp_fixed_new_fn_and_cost_unavailable(tmp_path):
    result = summarize(fixture_run(tmp_path))
    assert result["paired_claims"] == 4
    assert result["transitions"] == {"FP->TN": 1, "TP->FN": 1, "FN->TP": 1, "TN->TN": 1}
    assert result["metrics"]["control"]["confusion_matrix"] == {"FP": 1, "TP": 1, "FN": 1, "TN": 1}
    assert result["metrics"]["candidate"]["precision"] == 1
    assert result["passes_development_gate"] is True
    assert result["usage"]["candidate"]["reported_cost_usd"] is None


def test_failed_pair_is_missing_coverage_not_false_prediction(tmp_path):
    result = summarize(fixture_run(tmp_path, failed=True))
    assert result["planned_claims"] == 4 and result["paired_claims"] == 0
    assert result["metrics"] is None and result["acceptance_gates"] is None
    assert result["passes_development_gate"] is False
    assert result["coverage"][0]["candidate"] == "failed"
