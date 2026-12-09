"""Static argument-chain retrieval must add actual source without running it."""

import json

import pytest
from types import SimpleNamespace

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.call_context import add_call_context, call_bundles
from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def document():
    return "\n".join(
        [
            "class Model:",
            "    def __init__(self, layers=3):",
            "        self.layers = layers",
            *["padding = 0"] * 260,
            'if __name__ == "__main__":',
            "    parser = argparse.ArgumentParser()",
            '    parser.add_argument("--depth", dest="layers", type=int, default=5)',
            "    args = parser.parse_args()",
            "    model = Model(layers=args.layers)",
            '    raise RuntimeError("DO NOT EXECUTE")',
        ]
    )


def test_finds_constructor_call_and_cli_value_beyond_original_head():
    text = document()
    visible = "\n".join(text.splitlines()[:250])
    old = "Original claim and source remain intact.\n" + visible
    new, fragments, meta = add_call_context(
        "sys",
        old,
        {"train.py": visible},
        {"train.py": "Model.__init__ uses 5 layers"},
        {"train.py": text},
        encoding="cl100k_base",
        token_budget=tokens("sys\n" + old) + 800,
    )
    assert new.startswith(old)
    assert 'dest="layers", type=int, default=5' in new
    assert "model = Model(layers=args.layers)" in new
    assert "args = parser.parse_args()" in new
    assert meta["status"] == "added"
    assert fragments["train.py"]
    for a, b in meta["files"][0]["source_line_ranges"]:
        assert "\n".join(text.splitlines()[a - 1 : b]) in new


def test_dictionary_configuration_alias_is_included_with_call():
    text = "def build_model(layers=3):\n    return layers\n" + "padding = 0\n" * 260
    text += 'settings = {"layers": 5}\nconfig = settings\nmodel = build_model(**config)\n'
    bundles, status = call_bundles("main.py", text, "\n".join(text.splitlines()[:250]), "build_model uses 5 layers")
    assert status == "candidates"
    selected = "\n".join("\n".join(text.splitlines()[a - 1 : b]) for a, b in bundles[0]["ranges"])
    assert 'settings = {"layers": 5}' in selected and "config = settings" in selected
    assert "model = build_model(**config)" in selected


def test_no_budget_or_no_new_information_preserves_exact_input():
    text = document()
    visible = "\n".join(text.splitlines()[:250])
    for budget in (0, 1):
        new, fragments, meta = add_call_context(
            "sys",
            visible,
            {"train.py": visible},
            {"train.py": "Model"},
            {"train.py": text},
            encoding="cl100k_base",
            token_budget=budget,
        )
        assert new == visible and fragments == {} and meta["status"] == "unchanged"
    assert call_bundles("train.py", text, text, "Model")[0] == []


def test_unsupported_invalid_and_unrelated_sources_do_not_invent_connections():
    assert call_bundles("x.ipynb", document(), "", "Model")[1] == "unsupported_source"
    assert call_bundles("x.py", "not valid Python!", "", "Model")[1] == "unparseable_source"
    assert call_bundles("x.py", document(), "", "UnrelatedSymbol")[1] == "no_named_symbol"
    assert call_bundles("x.py", "x=0\n" * 20001, "", "Model")[1] == "oversized_source"


class Handler:
    def __init__(self):
        self.calls = []
        self.model_settings = SimpleNamespace(encoder="cl100k_base", context_window=100000, max_tokens=1000)

    def send_and_parse(self, user, parser, system):
        self.calls.append((system, user))
        if "## Positive decisions\n" in user:
            items = json.JSONDecoder().raw_decode(user.split("## Positive decisions\n", 1)[1])[0]
            return parser(
                json.dumps(
                    [
                        {
                            "index": c["index"],
                            "decision": "keep",
                            "confidence": "high",
                            "claim_quote": "",
                            "code_quote": "",
                            "evidence_file": None,
                            "explanation": "No contradiction.",
                        }
                        for c in items
                    ]
                )
            )
        items = json.JSONDecoder().raw_decode(user.split("## Claims\n", 1)[1])[0]
        return parser(
            json.dumps(
                [
                    {
                        "index": c["index"],
                        "implemented": True,
                        "confidence": "high",
                        "evidence_file": "train.py",
                        "explanation": "Model.__init__ sets layers.",
                    }
                    for c in items
                ]
            )
        )


def verify(tmp_path, enabled):
    (tmp_path / "train.py").write_text(document())
    (tmp_path / "model.py").write_text("unrelated_parameter = 0\n" * 150)
    handler = Handler()
    verifier = ClaimVerifier(
        tmp_path, handler, PaperVerificationSettings(review_positive_claims=True, review_call_context=enabled)
    )
    reads = []
    reader = verifier._read_repo_file

    def read(path):
        reads.append(path)
        return reader(path)

    verifier._read_repo_file = read
    result = verifier.verify(
        [{"claim": "We use five layers."}],
        ["train.py", "model.py"],
        only_high_medium_verifiability=False,
        hide_low_confidence=False,
    )
    return result, handler, reads


def test_production_option_changes_only_reviewer_context_without_reads_or_extra_calls(tmp_path):
    old, h0, r0 = verify(tmp_path, False)
    new, h1, r1 = verify(tmp_path, True)
    assert r0 == r1 == ["train.py", "model.py"]
    assert len(h0.calls) == len(h1.calls) == 2
    assert h0.calls[0] == h1.calls[0]
    assert h0.calls[1][0] == h1.calls[1][0]
    assert h1.calls[1][1].startswith(h0.calls[1][1])
    assert "model = Model(layers=args.layers)" in h1.calls[1][1]
    meta = new.claims[0]["implementation"]["positive_review"]["call_context"]
    assert meta["status"] == "added" and meta["after_input_tokens"] - meta["before_input_tokens"] <= 800
    assert "call_context" not in old.claims[0]["implementation"]["positive_review"]


def test_assignments_in_other_functions_are_not_linked_by_shared_variable_name():
    text = "def build_model(layers=3):\n    return layers\n" + "padding = 0\n" * 260
    text += 'def unrelated():\n    config = {"layers": 999}\n    return config\n\n'
    text += 'config = {"layers": 5}\nmodel = build_model(**config)\n'
    bundles, _ = call_bundles("main.py", text, "\n".join(text.splitlines()[:250]), "build_model")
    selected = "\n".join("\n".join(text.splitlines()[a - 1 : b]) for a, b in bundles[0]["ranges"])
    assert 'config = {"layers": 5}' in selected
    assert "999" not in selected


@pytest.mark.parametrize(
    "code_quote, expected",
    [
        ('parser.add_argument("--depth", dest="layers", type=int, default=5)', "rejected"),
        (
            'parser.add_argument("--depth", dest="layers", type=int, default=5)\n    model = Model(layers=args.layers)',
            "retained_invalid_evidence",
        ),
    ],
)
def test_contradiction_can_quote_added_source_but_not_across_disjoint_windows(tmp_path, code_quote, expected):
    from osa_tool.operations.analysis.paper_analysis.positive_review import review_positives

    text = document().replace(
        "    model = Model(layers=args.layers)", "    padding = 0\n" * 50 + "    model = Model(layers=args.layers)"
    )
    visible = "\n".join(text.splitlines()[:250])
    claim = {
        "claim": "The model uses three layers.",
        "implementation": {
            "implemented": True,
            "confidence": "high",
            "evidence_file": "train.py",
            "explanation": "Model has three layers.",
            "evidence_context": {"path": "train.py", "status": "supplied_source"},
        },
    }
    context = {
        id(claim): {
            "snippets": ["### train.py\n" + visible],
            "request_sha256": "initial",
            "before_paper_tokens": 10000,
            "initial_input_tokens": 10000,
            "encoding": "cl100k_base",
        }
    }

    class Reviewer:
        model_settings = SimpleNamespace(encoder="cl100k_base")

        def send_and_parse(self, user, parser, system):
            assert "default=5" in user
            return parser(
                json.dumps(
                    [
                        {
                            "index": 0,
                            "decision": "contradicted",
                            "confidence": "high",
                            "claim_quote": "three layers",
                            "code_quote": code_quote,
                            "evidence_file": "train.py",
                            "explanation": "The shown CLI passes five layers.",
                        }
                    ]
                )
            )

    review_positives([claim], context, Reviewer(), "system", max_batches=1, call_documents={"train.py": text})
    assert claim["implementation"]["positive_review"]["status"] == expected
    assert claim["implementation"]["implemented"] is (expected != "rejected")
    assert claim["implementation"]["positive_review"]["call_context"]["status"] == "added"
    if expected == "rejected":
        assert claim["implementation"]["positive_review"]["before_review"]["implemented"] is True


def test_call_context_flag_alone_does_not_enable_review_or_retain_full_sources(tmp_path):
    (tmp_path / "train.py").write_text(document())
    handler = Handler()
    verifier = ClaimVerifier(tmp_path, handler, PaperVerificationSettings(review_call_context=True))
    result = verifier.verify([{"claim": "We use five layers."}], ["train.py"], only_high_medium_verifiability=False)
    assert len(handler.calls) == 1
    assert verifier._source_documents == {}
    assert "positive_review" not in result.claims[0]["implementation"]


def test_source_recheck_retains_new_file_for_call_context_without_another_read(tmp_path):
    (tmp_path / "train.py").write_text("padding = 0\n" * 200)
    (tmp_path / "extra.py").write_text(document())
    handler = Handler()
    native = handler.send_and_parse

    def cite_extra(user, parser, system):
        if "## Positive decisions\n" in user:
            return native(user, parser, system)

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
        PaperVerificationSettings(
            review_positive_claims=True, review_call_context=True, recheck_outside_context=True, candidate_file_limit=1
        ),
    )
    reads = []
    reader = verifier._read_repo_file

    def read(path):
        reads.append(path)
        return reader(path)

    verifier._read_repo_file = read
    result = verifier.verify(
        [{"claim": "We use five layers."}], ["train.py", "extra.py"], only_high_medium_verifiability=False
    )
    assert reads == ["train.py", "extra.py"] and len(handler.calls) == 3
    impl = result.claims[0]["implementation"]
    assert impl["recheck"]["status"] == "completed"
    assert impl["positive_review"]["call_context"]["status"] == "added"
    assert "model = Model(layers=args.layers)" in handler.calls[-1][1]
