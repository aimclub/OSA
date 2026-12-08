"""Evidence diagnostics describe supplied context without changing model decisions."""

from __future__ import annotations

import builtins
import copy
import io
import json
from pathlib import Path

import pytest

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.data_context import CsvAnalyzer
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


class EvidenceHandler:
    def __init__(self, evidence_file="main.py", *, implemented=True, confidence="high"):
        self.evidence_file = evidence_file
        self.implemented = implemented
        self.confidence = confidence
        self.calls = []
        self.system_prompts = []

    def send_and_parse(self, prompt, parser, system):
        self.calls.append(prompt)
        self.system_prompts.append(system)
        claims = json.loads(prompt.split("## Claims\n", 1)[1].split("\n\n## Repository file tree", 1)[0])
        return parser(
            json.dumps(
                [
                    {
                        "index": claim["index"],
                        "implemented": self.implemented,
                        "confidence": self.confidence,
                        "evidence_file": self.evidence_file,
                        "explanation": "Original model explanation.",
                    }
                    for claim in claims
                ]
            )
        )


def verify_one(verifier, paths, *, category="method"):
    result = verifier.verify(
        [{"claim": "A testable claim", "category": category, "verifiability": "high"}],
        paths,
        hide_low_confidence=False,
    )
    return result.claims[0]["implementation"]


def test_supplied_source_counts_actual_lines_and_preserves_model_fields(tmp_path):
    (tmp_path / "main.py").write_text("first\nsecond\nthird\n", encoding="utf-8")
    handler = EvidenceHandler("./main.py", implemented=False, confidence="medium")
    verifier = ClaimVerifier(tmp_path, handler, PaperVerificationSettings(source_snippet_max_lines=2))

    implementation = verify_one(verifier, ["main.py"])

    assert implementation == {
        "implemented": False,
        "confidence": "medium",
        "evidence_file": "./main.py",
        "explanation": "Original model explanation.",
        "evidence_context": {
            "status": "supplied_source",
            "path": "main.py",
            "tree_visible": True,
            "source_truncated": True,
            "source_total_lines": 3,
            "source_supplied_lines": 2,
        },
    }
    assert len(handler.calls) == 1
    assert "first\nsecond\n... (truncated, 3 total lines)" in handler.calls[0]
    assert "third" not in handler.calls[0]


def test_source_without_truncation_reports_all_lines(tmp_path):
    (tmp_path / "main.py").write_text("value = 1\n", encoding="utf-8")
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler()), ["main.py"])["evidence_context"]
    assert context == {
        "status": "supplied_source",
        "path": "main.py",
        "tree_visible": True,
        "source_truncated": False,
        "source_total_lines": 1,
        "source_supplied_lines": 1,
    }


@pytest.mark.parametrize("listed,tree_visible", [(True, True), (False, False)])
def test_tree_only_or_unlisted_citation_does_not_read_file(tmp_path, monkeypatch, listed, tree_visible):
    (tmp_path / "notes.txt").write_text("not supplied", encoding="utf-8")
    verifier = ClaimVerifier(tmp_path, EvidenceHandler("notes.txt"))

    def unexpected_read(_path):
        pytest.fail("Citation diagnostics must not read an unselected file")

    monkeypatch.setattr(verifier, "_read_repo_file", unexpected_read)
    context = verify_one(verifier, ["notes.txt"] if listed else [])["evidence_context"]
    assert context == {
        "status": "outside_context",
        "path": "notes.txt",
        "tree_visible": tree_visible,
        "source_truncated": None,
        "source_total_lines": None,
        "source_supplied_lines": None,
    }


def test_tree_visibility_uses_the_rendered_tree_limit(tmp_path):
    (tmp_path / "main.py").write_text("pass", encoding="utf-8")
    verifier = ClaimVerifier(tmp_path, EvidenceHandler(), PaperVerificationSettings(repository_tree_max_paths=1))
    context = verify_one(verifier, ["README.md", "main.py"])["evidence_context"]
    assert context["status"] == "supplied_source"
    assert context["tree_visible"] is False


@pytest.mark.parametrize(
    "evidence,status",
    [
        (None, "not_provided"),
        ("", "not_provided"),
        ("   ", "not_provided"),
        (42, "invalid_path"),
        (["main.py"], "invalid_path"),
        ({"path": "main.py"}, "invalid_path"),
    ],
)
def test_absent_or_nonstring_citation_has_no_usable_path(tmp_path, evidence, status):
    implementation = verify_one(ClaimVerifier(tmp_path, EvidenceHandler(evidence)), [])
    assert implementation["evidence_file"] == evidence
    assert implementation["evidence_context"]["status"] == status
    assert implementation["evidence_context"]["path"] is None


def test_missing_citation_is_distinct_from_empty_selected_file(tmp_path):
    verifier = ClaimVerifier(tmp_path, EvidenceHandler("missing.txt"))
    context = verify_one(verifier, ["missing.txt"])["evidence_context"]
    assert context["status"] == "missing"
    assert context["path"] == "missing.txt"
    assert context["tree_visible"] is True


@pytest.mark.parametrize(
    "content,status", [("", "unreadable"), ("{invalid json", "unreadable"), ('{"cells": []}', "empty")]
)
def test_empty_or_invalid_notebook_is_not_supplied_source(tmp_path, content, status):
    (tmp_path / "train.ipynb").write_text(content, encoding="utf-8")
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler("train.ipynb")), ["train.ipynb"])["evidence_context"]
    assert context["status"] == status


@pytest.mark.parametrize("filename,category", [("main.py", "method"), ("data.csv", "dataset")])
def test_missing_selected_file_is_missing(tmp_path, filename, category):
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler(filename)), [filename], category=category)[
        "evidence_context"
    ]
    assert context["status"] == "missing"
    assert context["path"] == filename
    assert context["tree_visible"] is True


def test_notebook_reader_swallowed_permission_error_is_unreadable(tmp_path, monkeypatch):
    notebook = tmp_path / "train.ipynb"
    notebook.write_text('{"cells": []}', encoding="utf-8")
    verifier = ClaimVerifier(tmp_path, EvidenceHandler("train.ipynb"))
    original_open = builtins.open
    original_io_open = io.open
    denied_calls = []

    def deny_notebook(original, kind):
        def guarded_open(file, *args, **kwargs):
            if not isinstance(file, int) and Path(file) == notebook:
                denied_calls.append(kind)
                raise PermissionError("test notebook read denied")
            return original(file, *args, **kwargs)

        return guarded_open

    monkeypatch.setattr(builtins, "open", deny_notebook(original_open, "reader"))
    monkeypatch.setattr(io, "open", deny_notebook(original_io_open, "diagnostic"))
    context = verify_one(verifier, ["train.ipynb"])["evidence_context"]
    assert context["status"] == "unreadable"
    assert denied_calls == ["reader", "diagnostic"]


def test_notebook_placeholder_literal_in_python_is_supplied_source(tmp_path):
    (tmp_path / "main.py").write_text("[notebook contained no readable code or markdown cells]", encoding="utf-8")
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler()), ["main.py"])["evidence_context"]
    assert context["status"] == "supplied_source"
    assert context["source_total_lines"] == context["source_supplied_lines"] == 1


def test_empty_selected_python_source_is_empty(tmp_path):
    (tmp_path / "main.py").touch()
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler()), ["main.py"])["evidence_context"]
    assert context["status"] == "empty"


def test_valid_notebook_is_supplied_as_extracted_source(tmp_path):
    (tmp_path / "train.ipynb").write_text(
        json.dumps(
            {
                "cells": [{"cell_type": "code", "source": ["model.fit(x, y)\n"]}],
            }
        ),
        encoding="utf-8",
    )
    handler = EvidenceHandler("train.ipynb")
    context = verify_one(ClaimVerifier(tmp_path, handler), ["train.ipynb"])["evidence_context"]
    assert context["status"] == "supplied_source"
    assert context["source_truncated"] is False
    assert context["source_total_lines"] == context["source_supplied_lines"]
    assert "model.fit(x, y)" in handler.calls[0]


@pytest.mark.parametrize("filename,category", [("main.py", "method"), ("data.csv", "dataset")])
def test_selected_read_oserror_is_unreadable(tmp_path, monkeypatch, filename, category):
    (tmp_path / filename).write_text("value", encoding="utf-8")
    verifier = ClaimVerifier(tmp_path, EvidenceHandler(filename))

    def denied(_path):
        raise PermissionError("test read denied")

    monkeypatch.setattr(verifier, "_read_repo_file", denied)
    context = verify_one(verifier, [filename], category=category)["evidence_context"]
    assert context["status"] == "unreadable"


@pytest.mark.parametrize("filename,content", [("data.csv", "x,y\n1,2\n"), ("data.tsv", "x\ty\n1\t2\n")])
def test_csv_statistics_count_as_supplied_data(tmp_path, filename, content):
    (tmp_path / filename).write_text(content, encoding="utf-8")
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler(filename)), [filename], category="dataset")[
        "evidence_context"
    ]
    assert context == {
        "status": "supplied_data",
        "path": filename,
        "tree_visible": True,
        "source_truncated": None,
        "source_total_lines": None,
        "source_supplied_lines": None,
    }


def test_empty_csv_is_empty(tmp_path):
    (tmp_path / "data.csv").touch()
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler("data.csv")), ["data.csv"], category="dataset")[
        "evidence_context"
    ]
    assert context["status"] == "empty"


def test_csv_parser_error_is_unreadable(tmp_path, monkeypatch):
    (tmp_path / "data.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    original_analyze = CsvAnalyzer.analyze

    def failed_analysis(self):
        stats = original_analyze(self)
        stats["error"] = "test parser failure"
        return stats

    monkeypatch.setattr(CsvAnalyzer, "analyze", failed_analysis)
    context = verify_one(ClaimVerifier(tmp_path, EvidenceHandler("data.csv")), ["data.csv"], category="dataset")[
        "evidence_context"
    ]
    assert context["status"] == "unreadable"


@pytest.mark.parametrize("evidence", ["../escape.py", "/tmp/absolute.py", "sub/../main.py"])
def test_unsafe_citation_is_invalid_without_reading(tmp_path, monkeypatch, evidence):
    verifier = ClaimVerifier(tmp_path, EvidenceHandler(evidence))

    def unexpected_read(_path):
        pytest.fail("Unsafe evidence paths must not be read")

    monkeypatch.setattr(verifier, "_read_repo_file", unexpected_read)
    context = verify_one(verifier, [])["evidence_context"]
    assert context["status"] == "invalid_path"
    assert context["path"] is None


def test_symlink_escape_is_invalid(tmp_path):
    repository = tmp_path / "repo"
    repository.mkdir()
    outside = tmp_path / "outside.py"
    outside.write_text("secret", encoding="utf-8")
    (repository / "link.py").symlink_to(outside)
    context = verify_one(ClaimVerifier(repository, EvidenceHandler("link.py")), [])["evidence_context"]
    assert context["status"] == "invalid_path"
    assert context["path"] is None


def test_reusing_verifier_resets_supplied_context_between_runs(tmp_path):
    (tmp_path / "main.py").write_text("pass", encoding="utf-8")
    verifier = ClaimVerifier(tmp_path, EvidenceHandler())
    first = verify_one(verifier, ["main.py"])["evidence_context"]
    second = verify_one(verifier, [])["evidence_context"]
    assert first["status"] == "supplied_source"
    assert second["status"] == "outside_context"
    assert second["tree_visible"] is False
    assert second["source_total_lines"] is None


def test_diagnostics_preserve_prompt_input_and_export_as_nested_metadata(tmp_path):
    (tmp_path / "main.py").write_text("pass\n", encoding="utf-8")
    handler = EvidenceHandler()
    verifier = ClaimVerifier(tmp_path, handler)
    claims = [{"claim": "A testable claim", "category": "method", "verifiability": "high"}]
    original_claims = copy.deepcopy(claims)

    result = verifier.verify(claims, ["main.py"])

    expected_claims = [{"index": 0, **claims[0], "value": None}]
    # Keep the existing field order and the full existing model request contract.
    expected_claims = [
        {key: item[key] for key in ("index", "claim", "category", "value", "verifiability")} for item in expected_claims
    ]
    expected_prompt = (
        f"## Claims\n{json.dumps(expected_claims, ensure_ascii=False, indent=2)}\n\n"
        "## Repository file tree\nmain.py\n\n## Source code\n### main.py\npass\n\n\n"
        "## Response contract\nReturn exactly 1 objects for indices [0]. "
        "Include every listed index exactly once; do not add indices from another batch. Return the JSON array only."
    )
    assert handler.calls == [expected_prompt]
    assert handler.system_prompts == [verifier._prompts.get("paper_analysis.verify_system")]
    assert claims == original_claims
    report_path = verifier.export(result, tmp_path / "output", source={"repository": {}, "paper": {}})
    exported = json.loads(report_path.read_text(encoding="utf-8"))["result"]
    assert set(exported) == {"claims", "selection", "stats", "csv_stats"}
    assert (
        exported["claims"][0]["implementation"]["evidence_context"]
        == result.claims[0]["implementation"]["evidence_context"]
    )
