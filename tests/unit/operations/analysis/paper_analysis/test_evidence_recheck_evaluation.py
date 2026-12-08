"""Offline checks for the paired evaluation's population and prompt guards."""

import json
from types import SimpleNamespace

import pytest

from evaluation.paper_analysis.evaluate_evidence_recheck import ControlVerifier, PairedHandler, metrics
from osa_tool.config.settings import PaperVerificationSettings


def test_frozen_prompt_mismatch_records_protocol_error():
    archive = SimpleNamespace(_responses={})
    handler = PairedHandler(archive, SimpleNamespace(), [{"system": "expected", "user": "original", "sha256": "x"}])
    with pytest.raises(AssertionError, match="frozen"):
        handler.send_and_parse("changed", json.loads, "expected")
    assert handler.protocol_error is True
    assert len(handler.expected) == 1


def test_control_removes_extra_source_and_preserves_original_diagnostics(tmp_path):
    (tmp_path / "train.py").write_text("train()")
    (tmp_path / "other.py").write_text("evidence()")
    prompts = []

    class Handler:
        def send_and_parse(self, prompt, parser, system):
            prompts.append(prompt)
            return parser(
                json.dumps(
                    [
                        {
                            "index": 0,
                            "implemented": True,
                            "confidence": "high",
                            "evidence_file": "other.py",
                            "explanation": "test",
                        }
                    ]
                )
            )

    verifier = ControlVerifier(
        tmp_path,
        Handler(),
        PaperVerificationSettings(
            candidate_file_limit=1, recheck_outside_context=True, recheck_max_batches=1, recheck_file_limit=1
        ),
    )
    result = verifier.verify(
        [{"claim_id": "c", "claim": "Training is implemented"}],
        ["train.py", "other.py"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    assert len(prompts) == 2
    assert all("evidence()" not in prompt for prompt in prompts)
    impl = result.claims[0]["implementation"]
    assert impl["recheck"]["status"] == "completed"
    assert impl["evidence_context"]["status"] == "outside_context"
    assert impl["initial_implementation"]["evidence_context"]["status"] == "outside_context"


def test_hybrid_metrics_use_every_row_and_explicit_boolean_reference():
    rows = [
        {"reference": True, "candidate": True},
        {"reference": False, "candidate": True},
        {"reference": True, "candidate": False},
        {"reference": False, "candidate": False},
    ]
    result = metrics(rows, "candidate")
    assert result["claims"] == 4
    assert result["confusion_matrix"] == {"TP": 1, "FP": 1, "FN": 1, "TN": 1}
    assert result["f1"] == 0.5
