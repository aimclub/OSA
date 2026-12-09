"""Positive review is opt-in, grounded in exact supplied text, and failure-safe."""

import json
from copy import deepcopy
from types import SimpleNamespace

import pytest

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.positive_review import parse_reviews
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


class Handler:
    def __init__(self, decision="contradicted", **changes):
        self.calls = []
        self.decision = decision
        self.changes = changes
        self.model_settings = SimpleNamespace(encoder="cl100k_base", context_window=100000, max_tokens=1000)

    def send_and_parse(self, user, parser, system):
        self.calls.append((system, user))
        if "## Positive decisions\n" in user:
            if self.decision == "error":
                raise RuntimeError("must not export this sensitive error message")
            items = json.JSONDecoder().raw_decode(user.split("## Positive decisions\n", 1)[1])[0]
            return parser(
                json.dumps(
                    [
                        {
                            "index": item["index"],
                            "decision": self.decision,
                            "confidence": "high",
                            "claim_quote": "learning rate 0.01",
                            "code_quote": "lr = 0.001",
                            "evidence_file": "train.py",
                            "explanation": "The configured rate differs.",
                            **self.changes,
                        }
                        for item in items
                    ]
                )
            )
        items = json.JSONDecoder().raw_decode(user.split("## Claims\n", 1)[1])[0]
        return parser(
            json.dumps(
                [
                    {
                        "index": item["index"],
                        "implemented": "negative" not in item["claim"],
                        "confidence": "high",
                        "evidence_file": "train.py",
                        "explanation": "Original explanation.",
                    }
                    for item in items
                ]
            )
        )


def run(tmp_path, enabled=True, handler=None, **settings):
    (tmp_path / "train.py").write_text("lr = 0.001\n" + "padding = 1\n" * 200)
    (tmp_path / "model.py").write_text("unrelated_parameter = 0\n" * 150)
    handler = handler or Handler()
    verifier = ClaimVerifier(tmp_path, handler, PaperVerificationSettings(review_positive_claims=enabled, **settings))
    claims = [{"claim": "We use a learning rate 0.01."}, {"claim": "negative control"}]
    original = deepcopy(claims)
    result = verifier.verify(
        claims, ["train.py", "model.py"], only_high_medium_verifiability=False, hide_low_confidence=False
    )
    assert claims == original
    return result, handler, verifier


def test_exact_contradiction_revises_only_positive_and_keeps_initial_answer(tmp_path):
    result, handler, verifier = run(tmp_path)
    assert len(handler.calls) == 2
    first, negative = result.claims
    impl = first["implementation"]
    assert impl["implemented"] is False
    review = impl["positive_review"]
    assert review["status"] == "rejected"
    assert review["before_review"]["implemented"] is True
    assert review["before_review"]["explanation"] == "Original explanation."
    assert review["review_input_tokens"] + review["original_input_tokens"] <= 2 * review["before_paper_input_tokens"]
    assert "positive_review" not in negative["implementation"]
    report = verifier.export(result, tmp_path / "report", source={"repository": str(tmp_path), "paper": {}})
    assert json.loads(report.read_text())["result"]["claims"][0]["implementation"]["positive_review"] == review


@pytest.mark.parametrize(
    "decision,changes,status",
    [
        ("keep", {}, "kept"),
        ("insufficient_context", {}, "retained_insufficient_context"),
        ("contradicted", {"code_quote": "lr = 0.002"}, "retained_invalid_evidence"),
        ("contradicted", {"evidence_file": "../train.py"}, "retained_invalid_evidence"),
        ("contradicted", {"claim_quote": "learning rate 0.02"}, "retained_invalid_evidence"),
        ("contradicted", {"confidence": "low"}, "retained_low_confidence"),
        ("error", {}, "failed"),
    ],
)
def test_missing_or_unreliable_contradiction_preserves_answer(tmp_path, decision, changes, status):
    result, _, _ = run(tmp_path, handler=Handler(decision, **changes))
    impl = result.claims[0]["implementation"]
    assert impl["implemented"] is True and impl["explanation"] == "Original explanation."
    assert impl["positive_review"]["status"] == status
    assert "sensitive" not in json.dumps(impl)


def test_disabled_mode_has_no_extra_call_or_metadata(tmp_path):
    result, handler, _ = run(tmp_path, enabled=False)
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["implemented"] is True
    assert "positive_review" not in result.claims[0]["implementation"]


def test_request_limit_and_no_eligible_claims_do_not_call_model(tmp_path):
    result, handler, verifier = run(tmp_path, positive_review_max_batches=0)
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["positive_review"]["status"] == "skipped_request_budget"
    verifier.verify([], [], only_high_medium_verifiability=False)
    assert verifier._positive_review_contexts == {} and len(handler.calls) == 1


def test_tight_token_budget_does_not_send_partial_or_over_budget_context(tmp_path):
    handler = Handler()
    handler.model_settings.context_window = 1001
    result, handler, _ = run(tmp_path, handler=handler)
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["positive_review"]["status"] == "skipped_token_budget"


@pytest.mark.parametrize(
    "payload",
    [
        [],
        [{"index": 0}],
        [
            {
                "index": 1,
                "decision": "keep",
                "confidence": "high",
                "claim_quote": "",
                "code_quote": "",
                "evidence_file": None,
                "explanation": "ok",
            }
        ],
    ],
)
def test_review_parser_rejects_missing_or_wrong_indices_and_schema(payload):
    with pytest.raises(ValueError):
        parse_reviews(json.dumps(payload), {0})


def test_multiple_original_batches_respect_global_review_cap(tmp_path):
    result, handler, _ = run(tmp_path, batch_size=1)
    assert len(handler.calls) == 3  # Two initial requests, one review; negative receives none.
    assert result.claims[0]["implementation"]["positive_review"]["status"] == "rejected"
    assert "positive_review" not in result.claims[1]["implementation"]


def test_paper_context_combination_preserves_total_input_budget(tmp_path):
    (tmp_path / "train.py").write_text("lr = 0.001\n" + "padding = 1\n" * 200)
    (tmp_path / "model.py").write_text("padding = 1\n" * 150)
    handler = Handler()
    verifier = ClaimVerifier(
        tmp_path, handler, PaperVerificationSettings(include_paper_context=True, review_positive_claims=True)
    )
    result = verifier.verify(
        [{"claim": "We use a learning rate 0.01."}],
        ["train.py", "model.py"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
        paper_text="We use a learning rate 0.01. Definition of the optimizer.",
    )
    impl = result.claims[0]["implementation"]
    assert impl["paper_context"]["selected_claim_indices"] == [0]
    review = impl["positive_review"]
    assert review["status"] == "rejected"
    assert review["original_input_tokens"] > review["before_paper_input_tokens"]
    assert review["original_input_tokens"] + review["review_input_tokens"] <= 2 * review["before_paper_input_tokens"]
    assert "## Paper context\n" not in handler.calls[-1][1]


def test_reviewer_does_not_read_an_unseen_cited_file(tmp_path):
    (tmp_path / "train.py").write_text("lr = 0.001\n" * 100)
    (tmp_path / "extra.py").write_text('print("must not execute or read")')
    handler = Handler()
    native = handler.send_and_parse

    def cite_unseen(user, parser, system):
        def change_path(raw):
            value = json.loads(raw)
            for item in value:
                item["evidence_file"] = "extra.py"
            return parser(json.dumps(value))

        return native(user, change_path, system)

    handler.send_and_parse = cite_unseen
    verifier = ClaimVerifier(
        tmp_path, handler, PaperVerificationSettings(review_positive_claims=True, candidate_file_limit=1)
    )
    reads = []
    reader = verifier._read_repo_file

    def read(path):
        reads.append(path)
        return reader(path)

    verifier._read_repo_file = read
    result = verifier.verify(
        [{"claim": "We use a learning rate 0.01."}], ["train.py", "extra.py"], only_high_medium_verifiability=False
    )
    assert reads == ["train.py"] and len(handler.calls) == 1
    assert result.claims[0]["implementation"]["positive_review"]["status"] == "skipped_no_supplied_source"


def test_two_positive_batches_allow_only_one_review(tmp_path):
    _, handler, verifier = run(tmp_path, batch_size=1)
    handler.calls.clear()
    result = verifier.verify(
        [{"claim": "We use a learning rate 0.01."}, {"claim": "A learning rate 0.01 is used."}],
        ["train.py", "model.py"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    assert len(handler.calls) == 3
    assert result.claims[0]["implementation"]["positive_review"]["status"] == "rejected"
    assert result.claims[1]["implementation"]["positive_review"]["status"] == "skipped_request_budget"
    assert result.claims[1]["implementation"]["implemented"] is True


def test_review_after_evidence_recheck_uses_the_expanded_context(tmp_path):
    (tmp_path / "train.py").write_text("padding = 1\n" * 200)
    (tmp_path / "extra.py").write_text("lr = 0.001\n" * 100)
    handler = Handler()
    native = handler.send_and_parse

    def cite_extra(user, parser, system):
        def change_path(raw):
            value = json.loads(raw)
            for item in value:
                item["evidence_file"] = "extra.py"
            return parser(json.dumps(value))

        return native(user, change_path, system)

    handler.send_and_parse = cite_extra
    verifier = ClaimVerifier(
        tmp_path,
        handler,
        PaperVerificationSettings(review_positive_claims=True, candidate_file_limit=1, recheck_outside_context=True),
    )
    result = verifier.verify(
        [{"claim": "We use a learning rate 0.01."}],
        ["train.py", "extra.py"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    impl = result.claims[0]["implementation"]
    assert len(handler.calls) == 3
    assert impl["implemented"] is False
    assert impl["positive_review"]["status"] == "rejected"
    assert impl["positive_review"]["supplied_files"] == ["extra.py"]
    assert impl["positive_review"]["before_review"]["recheck"]["status"] == "completed"
    assert impl["initial_implementation"]["evidence_context"]["status"] == "outside_context"
