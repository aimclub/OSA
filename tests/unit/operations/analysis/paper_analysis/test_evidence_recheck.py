"""Bounded evidence rereads retain the initial model decision for audit."""

from __future__ import annotations

import copy
import json
import math

import pytest
from pydantic import ValidationError

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def decision(path="details.txt", *, implemented=True, confidence="high", explanation="Initial explanation"):
    return {
        "implemented": implemented,
        "confidence": confidence,
        "evidence_file": path,
        "explanation": explanation,
    }


class RecheckHandler:
    def __init__(self, initial, *, batch_size=25, revised=None, failure=None):
        self.initial = initial
        self.initial_batches = math.ceil(len(initial) / batch_size)
        self.revised = revised or {}
        self.failure = failure
        self.calls = []
        self.systems = []
        self.indices = []
        self.request_indices = []

    def send_and_parse(self, prompt, parser, system):
        self.calls.append(prompt)
        self.systems.append(system)
        claims = json.loads(prompt.split("## Claims\n", 1)[1].split("\n\n## Repository file tree", 1)[0])
        indices = [int(claim["claim"].removeprefix("Claim ")) for claim in claims]
        self.indices.append(indices)
        self.request_indices.append([claim["index"] for claim in claims])
        rechecking = len(self.calls) > self.initial_batches
        if rechecking and self.failure:
            raise self.failure
        output = [
            {
                "index": claim["index"],
                **(self.revised.get(index, self.initial[index]) if rechecking else self.initial[index]),
            }
            for claim, index in zip(claims, indices)
        ]
        return parser(json.dumps(output))


def run(
    tmp_path,
    initial,
    *,
    revised=None,
    failure=None,
    hide_low_confidence=False,
    enabled=True,
    inventory=None,
    **settings,
):
    configuration = PaperVerificationSettings(recheck_outside_context=enabled, **settings)
    handler = RecheckHandler(initial, batch_size=configuration.batch_size, revised=revised, failure=failure)
    verifier = ClaimVerifier(tmp_path, handler, configuration)
    claims = [
        {"claim": f"Claim {index}", "category": "method", "verifiability": "high"} for index in range(len(initial))
    ]
    paths = inventory
    if paths is None:
        paths = (["main.py"] if (tmp_path / "main.py").is_file() else []) + sorted(
            path.relative_to(tmp_path).as_posix()
            for path in tmp_path.rglob("*")
            if path.is_file() and path.suffix in {".txt", ".ipynb"}
        )
    result = verifier.verify(claims, paths, hide_low_confidence=hide_low_confidence)
    return result, handler, verifier


def test_recheck_is_opt_in_and_initial_request_is_unchanged(tmp_path):
    (tmp_path / "details.txt").write_text("targeted source", encoding="utf-8")
    initial = [decision()]
    disabled, original_handler, _ = run(tmp_path, initial, enabled=False)
    enabled, handler, _ = run(tmp_path, initial)

    assert PaperVerificationSettings().recheck_outside_context is False
    assert len(original_handler.calls) == 1
    assert handler.calls[0] == original_handler.calls[0]
    assert handler.systems == [original_handler.systems[0]] * 2
    assert "targeted source" not in handler.calls[0]
    assert "targeted source" in handler.calls[1]
    assert "recheck" not in disabled.claims[0]["implementation"]
    assert enabled.claims[0]["implementation"]["recheck"]["status"] == "completed"


def test_recheck_replaces_decision_and_preserves_original_fields(tmp_path):
    (tmp_path / "details.txt").write_text("one\ntwo\nthree\n", encoding="utf-8")
    initial = decision("./details.txt")
    revised = decision("details.txt", implemented=False, confidence="medium", explanation="Revised explanation")
    result, handler, _ = run(tmp_path, [initial], revised={0: revised}, source_snippet_max_lines=2)
    implementation = result.claims[0]["implementation"]

    assert {key: implementation[key] for key in revised} == revised
    assert {key: implementation["initial_implementation"][key] for key in initial} == initial
    assert implementation["initial_implementation"]["evidence_context"]["status"] == "outside_context"
    assert implementation["evidence_context"]["status"] == "supplied_source"
    assert implementation["evidence_context"]["source_total_lines"] == 3
    assert implementation["evidence_context"]["source_supplied_lines"] == 2
    assert implementation["recheck"]["evidence_path"] == "details.txt"
    assert "one\ntwo\n... (truncated, 3 total lines)" in handler.calls[1]
    assert result.stats.not_implemented == 1


def test_recheck_only_touches_positive_outside_context_claims(tmp_path):
    (tmp_path / "main.py").write_text("base source", encoding="utf-8")
    (tmp_path / "details.txt").write_text("extra source", encoding="utf-8")
    initial = [decision(), decision(implemented=False), decision("main.py"), decision("missing.txt")]
    result, handler, _ = run(tmp_path, initial)

    assert handler.indices == [[0, 1, 2, 3], [0]]
    assert "base source" in handler.calls[1]
    for index in (1, 2, 3):
        implementation = result.claims[index]["implementation"]
        assert {key: implementation[key] for key in initial[index]} == initial[index]
        assert "recheck" not in implementation
        assert "initial_implementation" not in implementation


@pytest.mark.parametrize("batch_size,file_limit,max_batches,expected", [(2, 6, 1, [[0, 1]]), (3, 1, 2, [[0], [1]])])
def test_recheck_obeys_claim_file_and_request_budgets(tmp_path, batch_size, file_limit, max_batches, expected):
    initial = [decision(f"evidence{index}.txt") for index in range(4)]
    for index in range(4):
        (tmp_path / f"evidence{index}.txt").write_text(f"source {index}", encoding="utf-8")
    result, handler, _ = run(
        tmp_path, initial, batch_size=batch_size, recheck_file_limit=file_limit, recheck_max_batches=max_batches
    )

    assert handler.indices[handler.initial_batches :] == expected
    selected = {index for batch in expected for index in batch}
    for index, claim in enumerate(result.claims):
        assert claim["implementation"]["recheck"]["status"] == ("completed" if index in selected else "skipped_budget")


def test_shared_citation_counts_once_toward_file_budget(tmp_path):
    (tmp_path / "details.txt").write_text("shared source", encoding="utf-8")
    result, handler, _ = run(tmp_path, [decision(), decision()], batch_size=2, recheck_file_limit=1)
    assert handler.indices == [[0, 1], [0, 1]]
    assert all(claim["implementation"]["recheck"]["status"] == "completed" for claim in result.claims)


@pytest.mark.parametrize("failure", [ValueError("Malformed response"), RuntimeError("Network unavailable")])
def test_failed_recheck_retains_original_decision(tmp_path, failure):
    (tmp_path / "details.txt").write_text("extra source", encoding="utf-8")
    initial = decision()
    result, handler, _ = run(tmp_path, [initial], failure=failure)
    implementation = result.claims[0]["implementation"]

    assert len(handler.calls) == 2
    assert {key: implementation[key] for key in initial} == initial
    assert implementation["evidence_context"]["status"] == "outside_context"
    assert implementation["initial_implementation"]["evidence_context"]["status"] == "outside_context"
    assert implementation["recheck"]["status"] == "failed"
    assert implementation["recheck"]["error_type"] == type(failure).__name__


@pytest.mark.parametrize("content", ["", "   \n"])
def test_empty_reread_skips_model_call_and_preserves_decision(tmp_path, content):
    (tmp_path / "details.txt").write_text(content, encoding="utf-8")
    initial = decision()
    result, handler, _ = run(tmp_path, [initial])
    implementation = result.claims[0]["implementation"]
    assert len(handler.calls) == 1
    assert {key: implementation[key] for key in initial} == initial
    assert implementation["evidence_context"]["status"] == "outside_context"
    assert implementation["recheck"]["status"] == "skipped_unreadable"


def test_unreadable_reread_skips_model_call(tmp_path, monkeypatch):
    (tmp_path / "details.txt").write_text("extra source", encoding="utf-8")
    original_reader = ClaimVerifier._read_repo_file

    def denied(self, path):
        if path == "details.txt":
            raise PermissionError("read denied")
        return original_reader(self, path)

    monkeypatch.setattr(ClaimVerifier, "_read_repo_file", denied)
    result, handler, _ = run(tmp_path, [decision()])
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["recheck"]["status"] == "skipped_unreadable"


@pytest.mark.parametrize("path", ["../escape.txt", "/tmp/absolute.txt", "sub/../details.txt", "missing.txt", None])
def test_invalid_or_missing_citation_is_never_reread(tmp_path, monkeypatch, path):
    def unexpected_read(*args):
        pytest.fail("Unsafe and missing citations must not be read")

    monkeypatch.setattr(ClaimVerifier, "_read_repo_file", unexpected_read)
    result, handler, _ = run(tmp_path, [decision(path)])
    assert len(handler.calls) == 1
    assert "recheck" not in result.claims[0]["implementation"]


def test_symlink_escape_is_never_reread(tmp_path, monkeypatch):
    repository = tmp_path / "repo"
    repository.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("private source", encoding="utf-8")
    (repository / "link.txt").symlink_to(outside)

    def unexpected_read(*args):
        pytest.fail("Symlink escape must not be read")

    monkeypatch.setattr(ClaimVerifier, "_read_repo_file", unexpected_read)
    result, handler, _ = run(repository, [decision("link.txt")])
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["evidence_context"]["status"] == "invalid_path"


def test_expanded_source_is_isolated_per_batch_and_untargeted_claim(tmp_path):
    (tmp_path / "first.txt").write_text("FIRST EXTRA", encoding="utf-8")
    (tmp_path / "second.txt").write_text("SECOND EXTRA", encoding="utf-8")
    initial = [decision("first.txt"), decision("second.txt"), decision("first.txt", implemented=False)]
    revised = {1: decision("first.txt")}
    result, handler, _ = run(tmp_path, initial, revised=revised, batch_size=1, recheck_max_batches=2)

    assert handler.request_indices == [[0], [1], [2], [0], [0]]
    assert "FIRST EXTRA" in handler.calls[3]
    assert "SECOND EXTRA" not in handler.calls[3]
    assert "SECOND EXTRA" in handler.calls[4]
    assert "FIRST EXTRA" not in handler.calls[4]
    assert result.claims[0]["implementation"]["evidence_context"]["status"] == "supplied_source"
    assert result.claims[1]["implementation"]["evidence_context"]["status"] == "outside_context"
    assert result.claims[2]["implementation"]["evidence_context"]["status"] == "outside_context"
    assert "recheck" not in result.claims[2]["implementation"]


def test_new_outside_context_citation_does_not_trigger_recursive_recheck(tmp_path):
    (tmp_path / "details.txt").write_text("first extra source", encoding="utf-8")
    (tmp_path / "another.txt").write_text("second extra source", encoding="utf-8")
    result, handler, _ = run(tmp_path, [decision()], revised={0: decision("another.txt")}, recheck_max_batches=4)
    assert len(handler.calls) == 2
    assert result.claims[0]["implementation"]["evidence_context"]["status"] == "outside_context"
    assert result.claims[0]["implementation"]["recheck"]["status"] == "completed"


def test_recheck_precedes_confidence_filter_and_exports_audit(tmp_path):
    (tmp_path / "details.txt").write_text("extra source", encoding="utf-8")
    initial = [decision(confidence="low"), decision()]
    revised = {0: decision(confidence="high"), 1: decision(confidence="low")}
    result, handler, verifier = run(tmp_path, initial, revised=revised, hide_low_confidence=True)
    assert len(handler.calls) == 2
    assert [claim["claim"] for claim in result.claims] == ["Claim 0"]
    assert result.stats.hidden_low_confidence == 1
    assert result.stats.scored_total == 2
    implementation = copy.deepcopy(result.claims[0]["implementation"])
    output = verifier.export(result, tmp_path / "report", source={"repository": {}, "paper": {}})
    exported = json.loads(output.read_text(encoding="utf-8"))["result"]
    assert exported["claims"][0]["implementation"] == implementation
    assert implementation["initial_implementation"]["confidence"] == "low"


def test_unreadable_citation_does_not_consume_request_budget(tmp_path):
    (tmp_path / "empty.txt").touch()
    (tmp_path / "readable.txt").write_text("usable source", encoding="utf-8")
    result, handler, _ = run(
        tmp_path, [decision("empty.txt"), decision("readable.txt")], batch_size=1, recheck_max_batches=1
    )
    assert handler.indices == [[0], [1], [1]]
    assert result.claims[0]["implementation"]["recheck"]["status"] == "skipped_unreadable"
    assert result.claims[1]["implementation"]["recheck"]["status"] == "completed"


def test_empty_notebook_placeholder_is_not_treated_as_reread_source(tmp_path):
    (tmp_path / "main.py").write_text("base source", encoding="utf-8")
    (tmp_path / "details.ipynb").write_text('{"cells": []}', encoding="utf-8")
    result, handler, _ = run(tmp_path, [decision("details.ipynb")], candidate_file_limit=1)
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["recheck"]["status"] == "skipped_unreadable"


@pytest.mark.parametrize("invalid_fields", [{"implemented": "yes"}, {"confidence": "unknown"}])
def test_invalid_recheck_response_is_failed_without_losing_initial_answer(tmp_path, invalid_fields):
    (tmp_path / "details.txt").write_text("extra source", encoding="utf-8")
    initial = decision()
    result, handler, _ = run(tmp_path, [initial], revised={0: {**initial, **invalid_fields}})
    implementation = result.claims[0]["implementation"]
    assert len(handler.calls) == 2
    assert {key: implementation[key] for key in initial} == initial
    assert implementation["recheck"]["status"] == "failed"


@pytest.mark.parametrize(
    "settings",
    [{"recheck_max_batches": -1}, {"recheck_max_batches": 51}, {"recheck_file_limit": 0}, {"recheck_file_limit": 51}],
)
def test_recheck_configuration_rejects_unbounded_or_negative_limits(settings):
    with pytest.raises(ValidationError):
        PaperVerificationSettings(**settings)


def test_recheck_configuration_defaults_and_zero_request_budget(tmp_path):
    configuration = PaperVerificationSettings()
    assert configuration.recheck_max_batches == 1
    assert configuration.recheck_file_limit == 6
    assert configuration.candidate_file_limit == 6
    assert configuration.source_snippet_max_lines == 250
    (tmp_path / "details.txt").write_text("extra source", encoding="utf-8")
    initial = decision()
    result, handler, _ = run(tmp_path, [initial], recheck_max_batches=0)
    implementation = result.claims[0]["implementation"]
    assert len(handler.calls) == 1
    assert {key: implementation[key] for key in initial} == initial
    assert implementation["recheck"]["status"] == "skipped_budget"


def test_existing_but_unlisted_citation_is_skipped_without_read(tmp_path, monkeypatch):
    (tmp_path / "details.txt").write_text("unlisted source", encoding="utf-8")

    def unexpected_read(*args):
        pytest.fail("Existing files outside the repository inventory must not be read")

    monkeypatch.setattr(ClaimVerifier, "_read_repo_file", unexpected_read)
    initial = decision()
    result, handler, _ = run(tmp_path, [initial], inventory=[])
    implementation = result.claims[0]["implementation"]
    assert len(handler.calls) == 1
    assert {key: implementation[key] for key in initial} == initial
    assert implementation["initial_implementation"]["evidence_context"]["status"] == "outside_context"
    assert implementation["recheck"]["status"] == "skipped_unlisted"


def test_full_inventory_permits_reread_beyond_rendered_tree_limit(tmp_path):
    (tmp_path / "details.txt").write_text("targeted source", encoding="utf-8")
    inventory = [f"entry{index}.txt" for index in range(300)] + ["details.txt"]
    result, handler, _ = run(tmp_path, [decision()], inventory=inventory)
    implementation = result.claims[0]["implementation"]
    assert len(handler.calls) == 2
    assert implementation["recheck"]["status"] == "completed"
    assert implementation["evidence_context"]["status"] == "supplied_source"
    assert implementation["evidence_context"]["tree_visible"] is False


def test_failed_reads_are_bounded_by_total_distinct_file_budget(tmp_path, monkeypatch):
    paths = [f"evidence{index}.txt" for index in range(6)]
    for path in paths:
        (tmp_path / path).write_text("unreadable source", encoding="utf-8")
    reads = []

    def denied(self, path):
        reads.append(path)
        raise PermissionError("test read denied")

    monkeypatch.setattr(ClaimVerifier, "_read_repo_file", denied)
    result, handler, _ = run(tmp_path, [decision(path) for path in paths], recheck_max_batches=2, recheck_file_limit=2)
    assert len(handler.calls) == 1
    assert reads == paths[:4]
    assert [claim["implementation"]["recheck"]["status"] for claim in result.claims] == (
        ["skipped_unreadable"] * 4 + ["skipped_budget"] * 2
    )


def test_oversized_cited_file_is_not_read(tmp_path, monkeypatch):
    (tmp_path / "details.txt").write_text("x" * (ClaimVerifier._RECHECK_MAX_FILE_BYTES + 1), encoding="utf-8")

    def unexpected_read(*args):
        pytest.fail("Oversized cited files must be rejected before the reader")

    monkeypatch.setattr(ClaimVerifier, "_read_repo_file", unexpected_read)
    result, handler, _ = run(tmp_path, [decision()])
    assert len(handler.calls) == 1
    assert result.claims[0]["implementation"]["recheck"]["status"] == "skipped_unreadable"


def test_cited_content_with_nul_is_not_sent_to_model(tmp_path):
    (tmp_path / "details.txt").write_bytes(b"not text\x00private bytes")
    result, handler, _ = run(tmp_path, [decision()])
    assert len(handler.calls) == 1
    assert all("private bytes" not in prompt for prompt in handler.calls)
    assert result.claims[0]["implementation"]["recheck"]["status"] == "skipped_unreadable"
