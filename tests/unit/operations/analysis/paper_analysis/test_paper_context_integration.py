"""Opt-in paper input must preserve default requests and avoid extra model calls."""

import hashlib
import json
from copy import deepcopy
from types import SimpleNamespace

import pytest

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


class Recorder:
    def __init__(self):
        self.calls = []
        self.path = "main.py"
        self.model_settings = SimpleNamespace(encoder="cl100k_base", context_window=100000, max_tokens=1000)

    def send_and_parse(self, user, parser, system):
        self.calls.append((system, user))
        claims = json.JSONDecoder().raw_decode(user.split("## Claims\n", 1)[1])[0]
        return parser(
            json.dumps(
                [
                    {
                        "index": c["index"],
                        "implemented": True,
                        "confidence": "high",
                        "evidence_file": self.path,
                        "explanation": "test response",
                    }
                    for c in claims
                ]
            )
        )


def make(tmp_path, **settings):
    (tmp_path / "main.py").write_text("x = 1\n" * 100)
    handler = Recorder()
    return ClaimVerifier(tmp_path, handler, PaperVerificationSettings(**settings)), handler


def verify(verifier, claims, **kwargs):
    return verifier.verify(
        claims, ["main.py", "extra.txt"], only_high_medium_verifiability=False, hide_low_confidence=False, **kwargs
    )


def test_default_does_not_read_configured_path_or_change_requests(tmp_path):
    verifier, handler = make(tmp_path, paper_context_path=tmp_path / "missing.txt")
    claims = [{"claim": "We use Adam."}]
    old = verify(verifier, claims)
    new = verify(verifier, claims, paper_text="PAGE 1 We use Adam. Extra context.")
    assert handler.calls[0] == handler.calls[1]
    assert old == new
    assert "paper_context" not in new.claims[0]["implementation"]


def test_per_batch_original_sentences_and_auditable_source(tmp_path):
    claims = [
        {"claim": "Adam", "original_text": "We use Adam."},
        {"claim": "split", "original_text": "We split samples."},
    ]
    untouched = deepcopy(claims)
    paper = "PAGE 1 We use Adam. Definition. PAGE 2 We split samples. Details."
    baseline, h0 = make(tmp_path, batch_size=1)
    verify(baseline, claims)
    verifier, h1 = make(tmp_path, batch_size=1, include_paper_context=True)
    result = verify(verifier, claims, paper_text=paper)
    assert claims == untouched and len(h0.calls) == len(h1.calls) == 2
    for i, ((s0, u0), (s1, u1)) in enumerate(zip(h0.calls, h1.calls)):
        assert s0 == s1
        assert u0.split("## Repository file tree\n", 1)[1] == u1.split("## Repository file tree\n", 1)[1]
        meta = result.claims[i]["implementation"]["paper_context"]
        assert meta["selected_claim_indices"] == [i]
        assert meta["source"]["sha256"] == hashlib.sha256(paper.encode()).hexdigest()
        assert meta["augmented_full_input_tokens"] <= 2 * meta["original_full_input_tokens"]
    report = verifier.export(
        result, tmp_path / "report", source={"repository": str(tmp_path), "paper": {"kind": "text"}}
    )
    assert json.loads(report.read_text())["result"]["claims"][1]["implementation"]["paper_context"]


def test_direct_config_file_and_reuse_reset_state(tmp_path):
    path = tmp_path / "paper.txt"
    path.write_text("We use Adam. Definition.")
    verifier, handler = make(tmp_path, include_paper_context=True, paper_context_path=path)
    result = verify(verifier, [{"claim": "We use Adam."}])
    assert result.claims[0]["implementation"]["paper_context"]["source"]["kind"] == "text_file"
    path.write_text("Other paper.")
    result = verify(verifier, [{"claim": "We use Adam."}])
    assert "## Paper context\n" not in handler.calls[-1][1]
    assert result.claims[0]["implementation"]["paper_context"]["matched_claims"] == 0
    path.write_text("")
    with pytest.raises(ValueError, match="empty"):
        verify(verifier, [{"claim": "We use Adam."}])
    assert len(handler.calls) == 2


def test_missing_source_fails_before_reads_or_model(tmp_path, monkeypatch):
    verifier, handler = make(tmp_path, include_paper_context=True)
    monkeypatch.setattr(verifier, "_read_candidate_code", lambda *a: pytest.fail("must fail before reading code"))
    with pytest.raises(ValueError, match="paper_text"):
        verify(verifier, [{"claim": "We use Adam."}])
    assert not handler.calls


def test_paper_context_and_source_selection_survive_evidence_recheck(tmp_path):
    (tmp_path / "extra.txt").write_text("extra content")
    verifier, handler = make(
        tmp_path,
        include_paper_context=True,
        claim_relevant_context=True,
        recheck_outside_context=True,
        candidate_file_limit=1,
    )
    native = handler.send_and_parse

    def respond(user, parser, system):
        handler.path = "extra.txt" if not handler.calls else "main.py"
        return native(user, parser, system)

    handler.send_and_parse = respond
    result = verify(verifier, [{"claim": "We use Adam."}], paper_text="We use Adam. Definition.")
    impl = result.claims[0]["implementation"]
    assert len(handler.calls) == 2 and impl["recheck"]["status"] == "completed"
    assert impl["initial_implementation"]["paper_context"]["selected_claim_indices"] == [0]
    assert impl["paper_context"]["selected_claim_indices"] == [0]
    assert all("## Paper context\n" in u for s, u in handler.calls)
