"""Local selection must reach late code without increasing requests or input tokens."""

import json
from types import SimpleNamespace

import pytest

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.evidence_context import EvidenceContext
from osa_tool.operations.analysis.paper_analysis.relevant_context import merge_ranges, select_snippets, tokens
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def source():
    return "\n".join(
        [f"padding_{i} = {i}" for i in range(300)]
        + [
            "@decorate",
            "def adam_optimizer(parameters):",
            "    return Adam(parameters, lr=0.01)",
            "",
            *[f"unused_{i} = {i}" for i in range(100)],
            "def partition_indices(dataset):",
            "    return split(dataset, train_fraction=0.8)",
        ]
    )


def baseline(path, text, lines=40):
    return f"### {path}\n{ClaimVerifier._truncate(text, lines)}"


def test_selects_late_whole_function_and_keeps_source_order_and_budget():
    text = source()
    original = [baseline("train.py", text)]
    revised, details = select_snippets(
        [{"claim": "Adam optimizer uses learning rate 0.01"}], {"train.py": text}, original, head_lines=40
    )
    assert "@decorate\ndef adam_optimizer(parameters):\n    return Adam" in revised[0]
    assert tokens(revised[0]) <= tokens(original[0])
    assert details[0]["path"] == "train.py"
    ranges = details[0]["source_line_ranges"]
    assert any(start <= 301 and end >= 303 for start, end in ranges)
    assert ranges == sorted(ranges)
    assert all(ranges[i][1] + 1 < ranges[i + 1][0] for i in range(len(ranges) - 1))


@pytest.mark.parametrize("claims", [[], [{"claim": "quasar nebula"}], [{"claim": "the model is used"}]])
def test_no_informative_match_returns_original_bytes(claims):
    text = source()
    original = [baseline("main.py", text)]
    revised, details = select_snippets(claims, {"main.py": text}, original, head_lines=40)
    assert revised == original and details == []


def test_complete_file_and_unreadable_placeholder_are_unchanged():
    text = "def adam_optimizer():\n    return Adam()\n"
    snippets = [baseline("main.py", text), "### other.py\n[could not read: unavailable]"]
    assert select_snippets([{"claim": "Adam optimizer"}], {"main.py": text}, snippets, head_lines=250) == (snippets, [])


@pytest.mark.parametrize("suffix", ["py", "ipynb", "yaml"])
def test_windows_handle_non_python_and_syntax_error_without_execution(suffix):
    text = (
        "this is not valid Python\n"
        + "\n".join(f"padding_{i}: {i}" for i in range(300))
        + "\npartition_indices: [train, test]\n"
    )
    path = f"main.{suffix}"
    original = [baseline(path, text)]
    revised, details = select_snippets([{"claim": "partition_indices"}], {path: text}, original, head_lines=40)
    assert "partition_indices: [train, test]" in revised[0]
    assert details and tokens(revised[0]) <= tokens(original[0])


def test_long_relevant_line_that_cannot_fit_does_not_inflate_context():
    text = "short = 1\n" * 100 + "needle = '" + "verylongvalue " * 10000 + "'\n"
    original = [baseline("main.py", text, 10)]
    revised, details = select_snippets([{"claim": "needle"}], {"main.py": text}, original, head_lines=10)
    assert revised == original and details == []


def test_literal_special_tokens_and_unknown_encoder_are_counted_locally():
    assert tokens("<|endoftext|> café", "unknown-encoder") == tokens("<|endoftext|> café")
    assert merge_ranges([(5, 9), (1, 5), (11, 12), (10, 10)]) == [(1, 12)]


@pytest.mark.parametrize("text", ["needle\n" * 20_001, "needle = '" + "x" * 2_000_000 + "'"])
def test_oversized_source_keeps_original_head(text):
    original = [baseline("main.py", text, 10)]
    assert select_snippets([{"claim": "needle"}], {"main.py": text}, original, head_lines=10) == (original, [])


class Handler:
    def __init__(self, path="main.py"):
        self.calls = []
        self.path = path
        self.model_settings = SimpleNamespace(encoder="cl100k_base")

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


def run(tmp_path, enabled, claims, **settings):
    handler = Handler()
    verifier = ClaimVerifier(
        tmp_path,
        handler,
        PaperVerificationSettings(
            claim_relevant_context=enabled, source_snippet_max_lines=40, candidate_file_limit=1, **settings
        ),
    )
    reads = []
    reader = verifier._read_repo_file

    def read(path):
        reads.append(path)
        return reader(path)

    verifier._read_repo_file = read
    result = verifier.verify(
        claims, ["main.py", "other.py"], only_high_medium_verifiability=False, hide_low_confidence=False
    )
    return result, handler, reads, verifier


def test_per_batch_selection_has_same_calls_files_and_bounded_whole_messages(tmp_path):
    (tmp_path / "main.py").write_text(source())
    (tmp_path / "other.py").write_text("MUST NOT BE READ")
    claims = [{"claim_id": "a", "claim": "adam_optimizer"}, {"claim_id": "b", "claim": "partition_indices"}]
    old, h0, r0, _ = run(tmp_path, False, claims, batch_size=1)
    new, h1, r1, _ = run(tmp_path, True, claims, batch_size=1)
    assert len(h0.calls) == len(h1.calls) == 2
    assert r0 == r1 == ["main.py"]
    for (sys0, u0), (sys1, u1) in zip(h0.calls, h1.calls):
        assert sys0 == sys1 and tokens(u1) <= tokens(u0)
        assert u0.split("\n\n## Repository", 1)[0] == u1.split("\n\n## Repository", 1)[0]
        assert "MUST NOT BE READ" not in u1
    assert "def adam_optimizer" in h1.calls[0][1]
    assert "def partition_indices" in h1.calls[1][1]
    for c in new.claims:
        impl = c["implementation"]
        meta = impl["context_selection"]
        assert meta["selected_user_tokens"] <= meta["baseline_user_tokens"]
        ranges = impl["evidence_context"]["source_line_ranges"]
        assert ranges == meta["files"][0]["source_line_ranges"]
        assert impl["evidence_context"]["source_supplied_lines"] == sum(b - a + 1 for a, b in ranges)
        assert impl["evidence_context"]["source_truncated"] is True
    assert (
        new.claims[0]["implementation"]["evidence_context"]["source_line_ranges"]
        != new.claims[1]["implementation"]["evidence_context"]["source_line_ranges"]
    )
    assert "context_selection" not in old.claims[0]["implementation"]


def test_enabled_fallback_preserves_prompt_bytes_and_diagnostics(tmp_path):
    (tmp_path / "main.py").write_text(source())
    claims = [{"claim": "quasar nebula"}]
    old, h0, _, _ = run(tmp_path, False, claims)
    new, h1, _, verifier = run(tmp_path, True, claims)
    assert h0.calls == h1.calls
    assert new.claims[0]["implementation"]["context_selection"]["strategy"] == "head_fallback"
    assert new.claims[0]["implementation"]["evidence_context"] == old.claims[0]["implementation"]["evidence_context"]
    verifier.verify([], [], only_high_medium_verifiability=False)
    assert verifier._source_documents == {}


def test_whole_message_guard_falls_back_when_candidate_exceeds_budget(tmp_path, monkeypatch):
    (tmp_path / "main.py").write_text(source())
    from osa_tool.operations.analysis.paper_analysis import verifier as module

    monkeypatch.setattr(module, "select_snippets", lambda *a, **k: (["HUGE " * 10000], [{"bad": "metadata"}]))
    claims = [{"claim": "adam_optimizer"}]
    _, h0, _, _ = run(tmp_path, False, claims)
    result, h1, _, _ = run(tmp_path, True, claims)
    assert h0.calls == h1.calls
    assert result.claims[0]["implementation"]["context_selection"]["files"] == []


def test_recheck_combination_records_actual_inner_selection(tmp_path):
    (tmp_path / "main.py").write_text(source())
    (tmp_path / "extra.txt").write_text("extra content")
    handler = Handler()
    native = handler.send_and_parse

    def respond(user, parser, system):
        handler.path = "extra.txt" if not handler.calls else "main.py"
        return native(user, parser, system)

    handler.send_and_parse = respond
    verifier = ClaimVerifier(
        tmp_path,
        handler,
        PaperVerificationSettings(
            claim_relevant_context=True,
            source_snippet_max_lines=40,
            candidate_file_limit=1,
            recheck_outside_context=True,
        ),
    )
    result = verifier.verify(
        [{"claim": "adam_optimizer"}],
        ["main.py", "extra.txt"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    impl = result.claims[0]["implementation"]
    assert len(handler.calls) == 2 and impl["recheck"]["status"] == "completed"
    assert impl["initial_implementation"]["evidence_context"]["status"] == "outside_context"
    assert impl["evidence_context"]["source_line_ranges"]
    assert impl["context_selection"]["selected_user_tokens"] <= impl["context_selection"]["baseline_user_tokens"]
