"""Offline native opt-in request parity against a frozen paper-context experiment; no API calls."""

import argparse
import json
from pathlib import Path

from evaluation.paper_analysis.evaluate_relevant_context import Capture
from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def audit(run):
    checks = []
    for stage in ("pilot", "confirmation"):
        plan = json.loads((run / stage / "plan.json").read_text())
        dataset, snapshots = Path(plan["dataset"]), Path(plan["snapshots"])
        for unit in plan["plans"]:
            pid = unit["paper_id"]
            case = dataset / "papers" / pid
            claims = json.loads((case / f"claims_{pid}.json").read_text())["claims"]
            context = json.loads((case / "context/selected_code_files.json").read_text())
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
                    include_paper_context=True,
                    claim_relevant_context=False,
                    recheck_outside_context=False,
                ),
            )
            verifier.verify(
                claims,
                context["all_file_paths"],
                only_high_medium_verifiability=False,
                hide_low_confidence=False,
                paper_text=(case / f"paper_{pid}.txt").read_text(),
            )
            actual = handler.requests[unit["batch_number"] - 1]
            assert actual == unit["arms"]["candidate"], (stage, pid)
            checks.append(
                {
                    "stage": stage,
                    "paper_id": pid,
                    "batch_number": unit["batch_number"],
                    "claims": unit["claims"],
                    "candidate_request_sha256": actual["sha256"],
                    "native_request_equals_frozen_candidate": True,
                }
            )
    report = {
        "mode": "offline_native_request_parity_not_quality_evaluation",
        "new_model_requests": 0,
        "compared_units": len(checks),
        "compared_claims": sum(x["claims"] for x in checks),
        "checks": checks,
    }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen-run", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, default=Path("evaluation/paper_analysis/paper_context_option_parity.json")
    )
    args = parser.parse_args()
    result = audit(args.frozen_run)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "checks"}))
