"""Frozen prompt pairs retain native inputs; quota gates and A/A failures stay explicit."""

import json
from pathlib import Path

import pytest

from evaluation.paper_analysis.evaluate_consistent_prompt import aa_summary, choose_confirmation, validate_budget
from evaluation.paper_analysis.evaluate_prompt_grounding import SystemPrompt, prompt_text
from evaluation.paper_analysis.evaluate_relevant_context import Capture
from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier

ROOT = Path(__file__).resolve().parents[5]


def test_prompt_pair_preserves_native_user_and_parser(tmp_path):
    (tmp_path / "main.py").write_text("optimizer = Adam(parameters, lr=0.01)\n")
    claims = [{"claim_id": "claim", "claim": "Adam uses learning rate0.01."}]
    handlers, results = [], []
    for name in ("verify_structured_v1.toml", "verify_consistent_v1.toml"):
        handler = Capture()
        verifier = ClaimVerifier(
            tmp_path,
            handler,
            PaperVerificationSettings(),
            prompts=SystemPrompt(prompt_text(ROOT / "evaluation/paper_analysis/prompts" / name)),
        )
        results.append(
            verifier.verify(claims, ["main.py"], only_high_medium_verifiability=False, hide_low_confidence=False)
        )
        handlers.append(handler)
    assert len(handlers[0].requests) == len(handlers[1].requests) == 1
    assert handlers[0].requests[0]["user"] == handlers[1].requests[0]["user"]
    assert handlers[0].requests[0]["system"] != handlers[1].requests[0]["system"]
    assert results[0].model_dump() == results[1].model_dump()


@pytest.mark.parametrize("remaining,attempts,pending", [(0, 0, 12), (11, 0, 12), (50, 13, 12), (50, 0, -1)])
def test_budget_prevents_calls_outside_verified_ceiling(remaining, attempts, pending):
    with pytest.raises(RuntimeError, match="quota"):
        validate_budget(remaining, attempts, pending)


def test_budget_allows_exact_second_stage():
    assert validate_budget(12, 12, 12) is None


def test_confirmation_uses_distinct_non_pilot_papers_without_labels():
    units = [{"paper_id": str(i // 2), "batch_number": i % 2 + 1, "reference": bool(i % 2)} for i in range(20)]
    picked = choose_confirmation(units, {"0", "1"})
    assert len(picked) == len({u["paper_id"] for u in picked}) == 6
    assert not {"0", "1"} & {u["paper_id"] for u in picked}
    assert picked == choose_confirmation(list(reversed(units)), {"0", "1"})
    relabeled = [{**u, "reference": not u["reference"]} for u in units]
    assert [(u["paper_id"], u["batch_number"]) for u in picked] == [
        (u["paper_id"], u["batch_number"]) for u in choose_confirmation(relabeled, {"0", "1"})
    ]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


@pytest.mark.parametrize("failed", [False, True])
def test_aa_counts_flips_and_does_not_convert_failure_to_false(tmp_path, failed):
    dataset, old, output = tmp_path / "dataset", tmp_path / "old", tmp_path / "new"
    dataset.mkdir()
    (dataset / "claims_verdicts.csv").write_text("paper_id,claim_id,reference_implemented\np,c,False\n")
    write(output / "plan.json", {"old_run": str(old)})
    write(
        output / "pilot/plan.json",
        {"dataset": str(dataset), "plans": [{"paper_id": "p", "batch_number": 1, "claims": 1, "claim_ids": ["c"]}]},
    )
    for directory, status, value in [
        (old, "completed", False),
        (output / "pilot", "failed" if failed else "completed", True),
    ]:
        write(
            directory / "results/p-1-control.json",
            {
                "status": status,
                "claims": [] if status == "failed" else [{"claim_id": "c", "implementation": {"implemented": value}}],
            },
        )
        if status == "completed":
            write(
                directory / "requests/p-1-control/call.attempt.json",
                {"messages": [{"role": "user", "content": "identical"}]},
            )
    result = aa_summary(output)
    assert result["paired_claims"] == (0 if failed else 1)
    assert result["changed_verdicts"] == (0 if failed else 1)
    assert result["flip_rate"] == (None if failed else 1)
    if failed:
        assert result["metrics"] is None
