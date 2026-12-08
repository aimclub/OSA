"""Offline invariants for the prompt-only paired verification experiment."""

import json
from pathlib import Path

import pytest
import tomli

from evaluation.paper_analysis.evaluate_prompt_grounding import choose_units, summarize, validate_budget
from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier
from osa_tool.utils.prompts_builder import PromptLoader

PROMPTS = Path(__file__).resolve().parents[5] / "evaluation" / "paper_analysis" / "prompts"


def _prompt_loader(path):
    loader = PromptLoader()
    loader.cache["paper_analysis"]["verify_system"] = tomli.loads(path.read_text())["prompts"]["verify_system"]
    return loader


class RecordingHandler:
    def __init__(self):
        self.calls = []

    def send_and_parse(self, user, parser, system):
        self.calls.append((system, user))
        claims = json.loads(user.split("## Claims\n", 1)[1].split("\n\n## Repository file tree", 1)[0])
        return parser(
            json.dumps(
                [
                    {
                        "index": claim["index"],
                        "implemented": True,
                        "confidence": "high",
                        "evidence_file": "main.py",
                        "explanation": "The supplied operation constructs Adam.",
                    }
                    for claim in claims
                ]
            )
        )


def test_prompt_only_native_pair_preserves_context_indices_and_schema(tmp_path):
    source = "optimizer = Adam(parameters, lr=0.01)\n"
    (tmp_path / "main.py").write_text(source)
    claims = [{"claim_id": "fixed-claim", "claim": "Adam is used with learning rate 0.01.", "verifiability": "high"}]
    handlers, results = [], []
    for filename in ("verify_baseline_528b166.toml", "verify_grounded_v1.toml"):
        handler = RecordingHandler()
        verifier = ClaimVerifier(
            tmp_path,
            handler,
            PaperVerificationSettings(recheck_outside_context=False),
            prompts=_prompt_loader(PROMPTS / filename),
        )
        results.append(verifier.verify(claims, ["main.py"], hide_low_confidence=False))
        handlers.append(handler)

    old_system, old_user = handlers[0].calls[0]
    new_system, new_user = handlers[1].calls[0]
    assert old_system != new_system
    assert old_user == new_user
    assert source.strip() in new_user
    assert "Return exactly 1 objects for indices [0]" in new_user
    assert all(len(handler.calls) == 1 for handler in handlers)
    assert results[0].model_dump() == results[1].model_dump()
    assert results[1].claims[0]["claim_id"] == "fixed-claim"
    assert set(results[1].claims[0]["implementation"]) == {
        "implemented",
        "confidence",
        "evidence_file",
        "explanation",
        "evidence_context",
    }
    assert "initial_implementation" not in results[1].claims[0]["implementation"]


def test_selection_is_order_independent_and_uses_distinct_papers():
    units = [
        {"paper_id": "a", "selection_sha256": "02", "reference": False},
        {"paper_id": "a", "selection_sha256": "01", "reference": True},
        {"paper_id": "b", "selection_sha256": "03", "reference": False},
        {"paper_id": "c", "selection_sha256": "04", "reference": True},
    ]
    expected = [units[1], units[2]]
    assert choose_units(units, 2) == expected
    assert choose_units(list(reversed(units)), 2) == expected
    relabeled = [{**u, "reference": not u["reference"]} for u in units]
    assert [u["selection_sha256"] for u in choose_units(relabeled, 2)] == ["01", "03"]


@pytest.mark.parametrize("count", [0, 7])
def test_selection_cannot_exceed_fixed_request_budget(count):
    with pytest.raises(ValueError, match="ceiling"):
        choose_units([], count)


@pytest.mark.parametrize("remaining,attempts,pending", [(0, 0, 12), (11, 0, 12), (12, 2, 12)])
def test_zero_or_insufficient_quota_and_prior_attempts_prevent_generations(remaining, attempts, pending):
    with pytest.raises(RuntimeError, match="quota"):
        validate_budget({"planned_live_requests": 12, "max_live_requests": 12}, remaining, attempts, pending)


def test_verified_quota_allows_exact_bounded_remaining_plan():
    assert validate_budget({"planned_live_requests": 12, "max_live_requests": 12}, 10, 2, 10) is None
    with pytest.raises(ValueError, match="ceiling"):
        validate_budget({"planned_live_requests": 14, "max_live_requests": 14}, 50, 0, 14)


def test_incomplete_pairs_are_explicit_and_never_scored_as_false(tmp_path):
    dataset, output = tmp_path / "dataset", tmp_path / "run"
    dataset.mkdir()
    (output / "results").mkdir(parents=True)
    (dataset / "claims_verdicts.csv").write_text("paper_id,claim_id,reference_implemented\na,c1,False\nb,c2,True\n")
    plan = {
        "dataset": str(dataset),
        "mode": "test",
        "planned_claims": 2,
        "plans": [
            {"paper_id": "a", "batch_number": 1, "claim_ids": ["c1"]},
            {"paper_id": "b", "batch_number": 1, "claim_ids": ["c2"]},
        ],
    }
    (output / "plan.json").write_text(json.dumps(plan))
    for pid, cid, arm, status, value in [
        ("a", "c1", "control", "completed", True),
        ("a", "c1", "candidate", "completed", False),
        ("b", "c2", "control", "completed", True),
        ("b", "c2", "candidate", "failed", None),
    ]:
        claims = [] if status == "failed" else [{"claim_id": cid, "implementation": {"implemented": value}}]
        (output / "results" / f"{pid}-{arm}.json").write_text(json.dumps({"status": status, "claims": claims}))

    summary = summarize(output)
    assert summary["planned_claims"] == 2
    assert summary["paired_complete_claims"] == 1
    assert summary["completed_pairs"] == 1
    assert summary["unit_statuses"][1]["candidate"] == "failed"
    assert summary["changed_false_positives_fixed"] == 1
    assert summary["new_false_negatives"] == 0
    matrix = summary["paired_metrics"]["candidate"]["confusion_matrix"]
    assert {label: matrix.get(label, 0) for label in ("TP", "TN", "FP", "FN")} == {"TP": 0, "TN": 1, "FP": 0, "FN": 0}
