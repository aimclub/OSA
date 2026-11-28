import copy
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from osa_tool.operations.analysis.paper_hypothesis import (
    ConstructionFilter,
    HypothesisExtractionError,
    HypothesisOptions,
    PaperHypothesisPipeline,
    SectionFilter,
)
from osa_tool.operations.analysis.paper_hypothesis.graph_input import select_sections, source_chunks
from osa_tool.operations.analysis.repository_validation.paper_parsing.models import PaperParsingResult

FIXTURES = Path(__file__).parent / "fixtures"
GRAPH_PATH = FIXTURES / "W2598816345.graph.json"
CLAIMS_PATH = FIXTURES / "W2598816345.claims.json"


class FakeHandler:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.requests = []

    async def async_request(self, prompt, system_message=None):
        self.requests.append((prompt, system_message))
        response = next(self.responses)
        return json.dumps(response, ensure_ascii=False) if not isinstance(response, str) else response


@pytest.fixture
def graph():
    return json.loads(GRAPH_PATH.read_text())


def candidate(graph, node_id="elem_44", **changes):
    text = next(n["text"] for n in graph["nodes"] if n["node_id"] == node_id)
    quote = text.split(". ")[0] + "."
    result = dict(
        statement="Семантический анализ потоковых данных позволяет отслеживать состояния электрической сети.",
        kind="capability",
        origin="synthesized",
        research_role="prediction",
        attribution=dict(relation="paper_contribution", rationale="The cited passage describes the proposed system."),
        subject="Система мониторинга",
        mechanism="Семантический анализ потоковых данных",
        expected_outcome="Отслеживание состояний электрической сети",
        comparator=None,
        conditions=[],
        operationalization=dict(metric=None, acceptance_criterion=None, missing_details=[]),
        source_spans=[dict(node_id=node_id, field="text", start=0, end=len(quote), quote=quote)],
    )
    return {**result, **changes}


def atomic_options(**construction):
    return HypothesisOptions(construction=ConstructionFilter(allow_compound=False, **construction))


def test_real_graph_retains_claim_excluded_sections_and_reports_empty_abstract(graph):
    decisions, nodes, diagnostics = select_sections(graph, SectionFilter())
    by_id = {d.section_id: d for d in decisions}
    assert by_id["elem_7"].selected and by_id["elem_7"].role == "abstract"
    assert by_id["elem_16"].selected and by_id["elem_16"].role == "introduction"
    assert by_id["elem_26"].selected and by_id["elem_26"].role == "method"
    assert by_id["elem_51"].selected and by_id["elem_51"].role == "conclusion"
    assert "empty_section:elem_17" in diagnostics
    chunks, content_diagnostics = source_chunks(decisions, nodes, max_chars=10000)
    assert any(c["node_id"] == "elem_44" for c in chunks)
    assert "bibliography_block_removed:elem_55:text" in content_diagnostics
    assert not any(c["node_id"] == "elem_55" for c in chunks)


def test_independent_section_and_construction_filters(graph):
    options = HypothesisOptions(
        sections=SectionFilter(include_roles=["conclusion"]),
        construction=ConstructionFilter(allowed_kinds=["comparative"]),
    )
    handler = FakeHandler([candidate(graph)])
    result = PaperHypothesisPipeline(handler).run(graph, options)
    assert not result.hypotheses
    assert result.rejected_candidates[0].reasons == ["kind_not_allowed"]
    payload = json.loads(handler.requests[0][0])
    assert {c["section_role"] for c in payload["sources"]} == {"conclusion"}


def test_real_claim_alignment_uses_text_instead_of_section_ids(graph, tmp_path):
    quote = json.loads(CLAIMS_PATH.read_text())["claims"][0]["original_text"]
    item = candidate(
        graph, "elem_18", source_spans=[dict(node_id="elem_18", field="text", start=0, end=len(quote), quote=quote)]
    )
    handler = FakeHandler([item])
    result = PaperHypothesisPipeline(handler).run(graph, atomic_options(), claims_path=CLAIMS_PATH)
    assert len(result.hypotheses) == 1
    links = result.propositions[0].claim_links
    assert {link.claim_id for link in links} == {"c0001", "c0002", "c0003"}
    assert all(link.relation == "context" and link.source_artifact == str(CLAIMS_PATH) for link in links)
    assert result.claims_hash and result.document_hash
    assert result.unmatched_claim_ids == []
    output = PaperHypothesisPipeline.export(result, tmp_path)
    assert json.loads(output.read_text())["hypotheses"][0]["hypothesis_id"] == "h0001"
    report = json.loads((tmp_path / "report.json").read_text())
    assert report["schema_version"] == "1.0"
    assert report["meta"]["source"]["paper"]["hash"] == result.document_hash


def test_unknown_claim_sources_remain_unmatched(graph, tmp_path):
    path = tmp_path / "claims.json"
    path.write_text(json.dumps([dict(claim_id="foreign", original_text="Not in this paper.")]))
    result = PaperHypothesisPipeline(FakeHandler([candidate(graph)])).run(graph, atomic_options(), claims_path=path)
    assert result.unmatched_claim_ids == ["foreign"]
    assert result.propositions[0].claim_links == []


@pytest.mark.parametrize(
    "bad_change",
    [
        {"source_spans": [dict(node_id="invented", field="text", start=0, end=8, quote="invented")]},
        {"operationalization": dict(metric="accuracy", acceptance_criterion="95%", missing_details=[])},
    ],
)
def test_repairs_invented_evidence_and_metrics(graph, bad_change):
    good = candidate(graph)
    handler = FakeHandler([{**good, **bad_change}], [good])
    result = PaperHypothesisPipeline(handler).run(graph, atomic_options())
    assert len(result.hypotheses) == 1
    assert "Validation error:" in handler.requests[1][0]
    if "operationalization" in bad_change:
        assert "Invalid metric='accuracy'" in handler.requests[1][0]


def test_bad_json_is_repaired(graph):
    handler = FakeHandler("no JSON here", [candidate(graph)])
    assert PaperHypothesisPipeline(handler).run(graph, atomic_options()).hypotheses


def test_metric_repair_reports_all_invalid_values_together(graph):
    first = candidate(graph)
    second = candidate(graph, "elem_18", statement="Другой результат.")
    invalid = copy.deepcopy([first, second])
    invalid[0]["operationalization"]["metric"] = "AUC ROC"
    invalid[1]["operationalization"]["metric"] = "mixing time T"
    handler = FakeHandler(invalid, [first, second])
    result = PaperHypothesisPipeline(handler).run(graph, atomic_options())
    assert len(result.hypotheses) == 2
    assert "AUC ROC" in handler.requests[1][0] and "mixing time T" in handler.requests[1][0]


def test_model_cannot_cite_excluded_node(graph):
    options = HypothesisOptions(sections=SectionFilter(include_roles=["abstract"]), max_retries=1)
    with pytest.raises(HypothesisExtractionError, match="does not match supplied evidence"):
        PaperHypothesisPipeline(FakeHandler([candidate(graph)])).run(graph, options)


def test_filters_explicit_only_outcomes_and_required_links(graph):
    options = atomic_options(allow_synthesized=False, require_claim_links=True)
    result = PaperHypothesisPipeline(FakeHandler([candidate(graph, expected_outcome=None)])).run(graph, options)
    assert set(result.rejected_candidates[0].reasons) == {
        "synthesis_disabled",
        "missing_testable_outcome",
        "missing_claim_links",
    }


def test_constructs_compound_hypothesis_without_losing_conditions(graph):
    first = candidate(graph, conditions=["Существующая инфраструктура счетчиков"])
    second = candidate(graph, "elem_18", statement="Статические и потоковые RDF-данные интегрируются.")
    group = dict(
        proposition_ids=["p0001", "p0002"],
        composition="all_of",
    )
    handler = FakeHandler([first, second], [group])
    result = PaperHypothesisPipeline(handler).run(graph)
    evidence = json.loads(handler.requests[1][0])["propositions"]
    assert [p["source_spans"][0]["quote"] for p in evidence] == [p["source_spans"][0]["quote"] for p in (first, second)]
    assert len(result.hypotheses) == 1
    hypothesis = result.hypotheses[0]
    assert hypothesis.statement == f"({first['statement']}) ∧ ({second['statement']})"
    assert hypothesis.origin == "synthesized" and hypothesis.composition == "all_of"
    assert hypothesis.subhypotheses[0].conditions == first["conditions"]


def test_constructor_cannot_drop_or_invent_propositions(graph):
    handler = FakeHandler(
        [candidate(graph), candidate(graph, "elem_18", statement="Другой результат.")],
        [dict(proposition_ids=["p0001"], composition=None)],
    )
    with pytest.raises(HypothesisExtractionError, match="partition"):
        PaperHypothesisPipeline(handler).run(graph, HypothesisOptions(max_retries=1))


def test_claims_mode_only_receives_matched_claim_spans(graph):
    handler = FakeHandler([])
    result = PaperHypothesisPipeline(handler).run(graph, atomic_options(mode="claims"), claims_path=CLAIMS_PATH)
    assert "claims_only_source_coverage" in result.diagnostics
    payload = json.loads(handler.requests[0][0])
    quotes = {c["original_text"] for c in json.loads(CLAIMS_PATH.read_text())["claims"]}
    assert all(s["text"] in quotes for s in payload["sources"])


def test_passages_mode_does_not_include_claim_context(graph):
    handler = FakeHandler([])
    PaperHypothesisPipeline(handler).run(graph, atomic_options(mode="passages"), claims_path=CLAIMS_PATH)
    assert json.loads(handler.requests[0][0])["claims"] == []


def test_claims_mode_requires_claim_artifact_before_requests(graph):
    handler = FakeHandler()
    with pytest.raises(ValueError, match="requires claims_path"):
        PaperHypothesisPipeline(handler).run(graph, atomic_options(mode="claims"))
    assert handler.requests == []


def test_duplicate_propositions_merge_source_provenance(graph):
    first = candidate(graph)
    second = candidate(graph, "elem_18")
    result = PaperHypothesisPipeline(FakeHandler([first, second])).run(graph, atomic_options())
    assert len(result.propositions) == 1
    assert {s.node_id for s in result.propositions[0].source_spans} == {"elem_44", "elem_18"}


def test_generated_description_requires_synthesized_origin(graph):
    node = next(n for n in graph["nodes"] if n["node_id"] == "elem_44")
    node["name"] = "figure"
    node["description"] = "Generated interpretation."
    item = candidate(
        graph,
        origin="explicit",
        source_spans=[
            dict(
                node_id="elem_44",
                field="description",
                start=0,
                end=len(node["description"]),
                quote=node["description"],
            )
        ],
    )
    with pytest.raises(HypothesisExtractionError, match="synthesized origin"):
        PaperHypothesisPipeline(FakeHandler([item])).run(graph, HypothesisOptions(max_retries=1))


def test_exact_quote_resolves_wrong_offsets_with_provenance(graph):
    item = candidate(graph)
    item["source_spans"][0]["end"] += 100
    result = PaperHypothesisPipeline(FakeHandler([item])).run(graph, atomic_options())
    span = result.propositions[0].source_spans[0]
    text = next(n["text"] for n in graph["nodes"] if n["node_id"] == span.node_id)
    assert text[span.start : span.end] == span.quote and span.offsets_resolved
    assert "resolved_source_offsets:1" in result.diagnostics


def test_ambiguous_quote_does_not_resolve_wrong_offsets(graph):
    node = next(n for n in graph["nodes"] if n["node_id"] == "elem_44")
    node["text"] = "Repeated. Repeated."
    item = candidate(graph)
    item["source_spans"][0].update(start=1, end=8, quote="Repeated.")
    with pytest.raises(HypothesisExtractionError, match="ambiguous"):
        PaperHypothesisPipeline(FakeHandler([item])).run(graph, HypothesisOptions(max_retries=1))


def test_paragraph_summary_is_not_supplied_as_article_evidence(graph):
    node = next(n for n in graph["nodes"] if n["node_id"] == "elem_44")
    node["description"] = "A generated paragraph summary."
    sections, nodes, _ = select_sections(graph, SectionFilter())
    chunks, _ = source_chunks(sections, nodes, max_chars=10000)
    assert not any(c["node_id"] == "elem_44" and c["field"] == "description" for c in chunks)


def test_saved_graph_and_parsing_result_have_same_document_hash(graph):
    pipeline = PaperHypothesisPipeline(FakeHandler([], []))
    saved = pipeline.run(GRAPH_PATH)
    parsed = pipeline.run(PaperParsingResult(source_path=Path("paper.pdf"), markdown="", graph=graph))
    assert saved.document_hash == parsed.document_hash


def test_import_does_not_load_optional_pdf_dependencies():
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sys
from osa_tool.operations.analysis.paper_hypothesis import PaperHypothesisPipeline
assert 'cv2' not in sys.modules
assert 'doclayout_yolo' not in sys.modules
assert 'torch' not in sys.modules
""",
        ],
        check=True,
    )


def test_bibliography_contamination_is_trimmed_without_mutating_graph(graph):
    original = copy.deepcopy(graph)
    node = next(n for n in graph["nodes"] if n["node_id"] == "elem_44")
    node["text"] += "\nЛитература\n1. Background paper. 2020. doi:10.1/a\n2. Second paper. 2021. doi:10.1/b"
    before = copy.deepcopy(graph)
    sections, nodes, _ = select_sections(graph, SectionFilter())
    chunks, diagnostics = source_chunks(sections, nodes, max_chars=10000)
    assert "bibliography_tail_removed:elem_44:text" in diagnostics
    assert not any("Background paper" in c["text"] for c in chunks)
    assert any(c["node_id"] == "elem_44" and "В настоящей работе" in c["text"] for c in chunks)
    assert graph == before and graph != original


def test_numbered_descendants_respect_explicit_exclusion():
    graph = {
        "nodes": [
            dict(node_id="a", node_type="element", name="title", text="1 Introduction", reading_rank=0),
            dict(node_id="b", node_type="element", name="title", text="1.1 Motivation", reading_rank=1),
        ],
        "edges": [],
    }
    decisions, _, _ = select_sections(graph, SectionFilter(exclude_ids=["a"], include_ids=["b"]))
    assert not any(d.selected for d in decisions)


def test_unknown_and_unassigned_text_can_be_retained():
    graph = {
        "nodes": [dict(node_id="a", node_type="element", name="plain text", text="An unheaded abstract.")],
        "edges": [],
    }
    decisions, _, diagnostics = select_sections(graph, SectionFilter(unknown_section_policy="retain"))
    assert decisions[0].selected
    assert "unassigned_node:a" in diagnostics


def test_unknown_section_id_is_rejected(graph):
    with pytest.raises(ValueError, match="Unknown section IDs"):
        select_sections(graph, SectionFilter(include_ids=["s001"]))


def test_large_source_is_split_with_exact_non_ascii_offsets():
    graph = {
        "nodes": [
            dict(node_id="h", node_type="element", name="title", text="Abstract", reading_rank=0),
            dict(node_id="p", node_type="element", name="plain text", text="Система работает. " * 400, reading_rank=1),
        ],
        "edges": [dict(source="h", target="p", edge_type="section_member")],
    }

    class ExtractEveryChunk(FakeHandler):
        async def async_request(self, prompt, system_message=None):
            self.requests.append((prompt, system_message))
            source = json.loads(prompt)["sources"][0]
            return json.dumps(
                [
                    dict(
                        statement="Система работает.",
                        kind="capability",
                        origin="explicit",
                        research_role="prediction",
                        attribution=dict(relation="paper_contribution", rationale="The source describes this system."),
                        subject="Система",
                        expected_outcome="Работа",
                        source_spans=[
                            dict(
                                node_id="p",
                                field="text",
                                start=source["start"],
                                end=source["end"],
                                quote=source["text"],
                            )
                        ],
                    )
                ]
            )

    handler = ExtractEveryChunk()
    result = PaperHypothesisPipeline(handler).run(
        graph,
        HypothesisOptions(
            max_input_chars=6000,
            construction=ConstructionFilter(allow_compound=False),
        ),
    )
    assert len(handler.requests) > 1
    assert len(result.propositions) == 1
    text = graph["nodes"][1]["text"]
    for span in result.propositions[0].source_spans:
        assert text[span.start : span.end] == span.quote
    sections, nodes, _ = select_sections(graph, SectionFilter())
    chunks, _ = source_chunks(sections, nodes, max_chars=3000)
    assert chunks[0]["start"] == 0 and chunks[-1]["end"] == len(text)
    assert all(right["start"] < left["end"] for left, right in zip(chunks, chunks[1:]))


def test_model_context_budget_is_enforced_before_request(graph):
    handler = FakeHandler()
    handler.model_settings = SimpleNamespace(context_window=300, max_tokens=200, encoder="cl100k_base")
    with pytest.raises(HypothesisExtractionError, match="cannot fit"):
        PaperHypothesisPipeline(handler).run(graph)
    assert handler.requests == []


@pytest.mark.asyncio
async def test_sync_wrapper_rejects_active_event_loop(graph):
    with pytest.raises(RuntimeError, match="await arun"):
        PaperHypothesisPipeline(FakeHandler()).run(graph)


def test_empty_selection_makes_no_requests(graph):
    handler = FakeHandler()
    result = PaperHypothesisPipeline(handler).run(graph, HypothesisOptions(sections=SectionFilter(include_roles=[])))
    assert result.hypotheses == [] and handler.requests == []
    assert "no_selected_source_content" in result.diagnostics


def simple_graph(text="Our proposed method improves accuracy.", heading="Abstract"):
    return {
        "nodes": [
            dict(node_id="h", node_type="element", name="title", text=heading, reading_rank=0),
            dict(node_id="p", node_type="element", name="plain text", text=text, reading_rank=1),
        ],
        "edges": [dict(source="h", target="p", edge_type="section_member")],
    }


@pytest.mark.parametrize("raw", ["[", '[{"statement":"X","conditions":[]', '[{"conditions":[]}] trailing', "[] []"])
def test_incomplete_or_ambiguous_json_requires_retry(raw):
    handler = FakeHandler(raw, [])
    result = PaperHypothesisPipeline(handler).run(simple_graph())
    assert len(handler.requests) == 2
    assert "Validation error:" in handler.requests[1][0]
    assert result.empty_result_reason == "no_accepted_propositions"


def test_truncated_response_cannot_finish_as_empty_success():
    with pytest.raises(HypothesisExtractionError, match="after 1 attempts"):
        PaperHypothesisPipeline(FakeHandler('[{"conditions":[]')).run(simple_graph(), HypothesisOptions(max_retries=1))


def test_complete_fenced_json_remains_supported():
    handler = FakeHandler("```json\n[]\n```")
    assert PaperHypothesisPipeline(handler).run(simple_graph()).hypotheses == []
    assert len(handler.requests) == 1


def test_token_bounded_batches_leave_room_for_actual_validation_feedback():
    from osa_tool.utils.token_counter import count_tokens

    handler = FakeHandler("not JSON", *([[]] * 100))
    pipeline = PaperHypothesisPipeline(handler)
    system = pipeline.prompts.get("paper_hypothesis.extraction_system")
    handler.model_settings = SimpleNamespace(
        context_window=count_tokens(system) + 1250, max_tokens=100, encoder="cl100k_base"
    )
    options = HypothesisOptions()
    result = pipeline.run(simple_graph("Our method improves accuracy. " * 500), options)
    assert result.coverage.status == "complete"
    assert len(handler.requests) > 2
    assert "Validation error:" in handler.requests[1][0]
    assert all(pipeline._fits(prompt, system, options) for prompt, system in handler.requests)


@pytest.mark.parametrize("mode", ["hybrid", "claims"])
@pytest.mark.parametrize("oversized_summary", [False, True])
def test_long_claims_do_not_prevent_complete_source_batching(tmp_path, mode, oversized_summary):
    text = "Наш метод повышает точность. " * 450
    graph = simple_graph(text)
    path = tmp_path / "claims.json"
    path.write_text(
        json.dumps(
            [
                dict(
                    claim_id="c1",
                    original_text=text,
                    claim="A" * 20000 if oversized_summary else "The method improves accuracy.",
                )
            ]
        )
    )
    handler = FakeHandler(*([[]] * 100))
    options = HypothesisOptions(max_input_chars=7000, construction=ConstructionFilter(mode=mode))
    pipeline = PaperHypothesisPipeline(handler)
    result = pipeline.run(graph, options, claims_path=path)
    assert len(handler.requests) > 1
    assert result.coverage.selected_characters == len(text)
    assert result.coverage.status == "complete"
    assert result.unmatched_claim_ids == []
    payloads = [json.loads(prompt) for prompt, _ in handler.requests]
    supplied = set()
    for payload in payloads:
        for source in payload["sources"]:
            assert text[source["start"] : source["end"]] == source["text"]
            supplied.update(range(source["start"], source["end"]))
        for claim in payload["claims"]:
            assert "original_text" not in claim
            for span in claim["source_spans"]:
                source = payload["sources"][span["source_index"]]
                assert source["start"] <= span["start"] < span["end"] <= source["end"]
    assert len(supplied) == len(text)
    if oversized_summary:
        assert all(p["claim_context_omitted_count"] == 1 for p in payloads)
        assert any(d.startswith("claim_context_omitted:") for d in result.diagnostics)
    else:
        assert any(p["claims"] for p in payloads)
    assert all(pipeline._fits(prompt, system, options) for prompt, system in handler.requests)


@pytest.mark.parametrize(
    "options, selected",
    [
        (SectionFilter(include_ids=["__unassigned__"]), True),
        (SectionFilter(unknown_section_policy="retain", exclude_ids=["__unassigned__"]), False),
        (SectionFilter(include_ids=["__unassigned__"], exclude_ids=["__unassigned__"]), False),
        (SectionFilter(include_roles=["unknown"]), True),
        (SectionFilter(include_ids=["__unassigned__"], exclude_roles=["unknown"]), False),
        (SectionFilter(include_heading_patterns=["^$"]), True),
        (SectionFilter(unknown_section_policy="retain", exclude_heading_patterns=["^$"]), False),
    ],
)
def test_unassigned_section_uses_the_same_filter_precedence(options, selected):
    graph = {"nodes": [simple_graph()["nodes"][1]], "edges": []}
    decisions, _, _ = select_sections(graph, options)
    assert decisions[0].selected is selected


@pytest.mark.parametrize(
    "heading, role",
    [
        ("2 Dataset Creation", "method"),
        ("3 Ontologies", "method"),
        ("4 Publishing", "method"),
        ("III. Main Contribution", "method"),
        ("IV. Consideration", "discussion"),
        ("V. The testbed progress", "results"),
        ("B. Semantic Graph Evaluation", "results"),
    ],
)
def test_contribution_and_empirical_sections_are_selected_by_default(heading, role):
    decisions, _, _ = select_sections(simple_graph(heading=heading), SectionFilter())
    assert decisions[0].selected and decisions[0].role == role


def test_partial_coverage_is_reported_even_for_empty_output(tmp_path):
    graph = simple_graph()
    graph["nodes"].extend(
        [
            dict(node_id="h2", node_type="element", name="title", text="Unclassified Topic", reading_rank=2),
            dict(node_id="p2", node_type="element", name="plain text", text="Unselected content.", reading_rank=3),
            dict(node_id="refs", node_type="element", name="title", text="References", reading_rank=4),
            dict(node_id="r", node_type="element", name="plain text", text="A citation.", reading_rank=5),
        ]
    )
    graph["edges"].extend(
        [
            dict(source="h2", target="p2", edge_type="section_member"),
            dict(source="refs", target="r", edge_type="section_member"),
        ]
    )
    result = PaperHypothesisPipeline(FakeHandler([])).run(graph)
    assert result.coverage.status == "partial"
    assert result.coverage.omitted_section_ids == ["h2"]
    assert result.coverage.available_characters == len(graph["nodes"][1]["text"]) + len(graph["nodes"][3]["text"])
    assert result.empty_result_reason == "incomplete_source_coverage"
    PaperHypothesisPipeline.export(result, tmp_path)
    assert json.loads((tmp_path / "report.json").read_text())["result"]["coverage"]["status"] == "partial"


def test_no_selected_content_is_distinct_from_no_hypotheses():
    handler = FakeHandler()
    result = PaperHypothesisPipeline(handler).run(simple_graph(heading="Unclassified Topic"))
    assert result.coverage.status == "none"
    assert result.coverage.available_characters > 0
    assert result.empty_result_reason == "no_source_content"
    assert not handler.requests


def test_claims_coverage_counts_overlapping_quotes_once(tmp_path):
    graph = simple_graph("abcdefghij")
    path = tmp_path / "claims.json"
    path.write_text(
        json.dumps([dict(claim_id="c1", original_text="abcdef"), dict(claim_id="c2", original_text="defgh")])
    )
    result = PaperHypothesisPipeline(FakeHandler([])).run(graph, atomic_options(mode="claims"), claims_path=path)
    assert result.coverage.available_characters == 10
    assert result.coverage.selected_characters == 8
    assert result.coverage.omitted_section_ids == ["h"]
    assert result.empty_result_reason == "incomplete_source_coverage"


@pytest.mark.parametrize("relation", ["background", "uncertain"])
def test_background_and_uncertain_attribution_are_rejected(graph, relation):
    attribution = dict(relation=relation, rationale="This describes existing RDF technology, not the proposed system.")
    result = PaperHypothesisPipeline(FakeHandler([candidate(graph, attribution=attribution)])).run(graph)
    assert not result.propositions and not result.hypotheses
    assert result.rejected_candidates[0].reasons == ["not_attributed_to_paper"]
    assert result.rejected_candidates[0].attribution.rationale == attribution["rationale"]


def test_missing_attribution_requires_repair(graph):
    item = candidate(graph)
    del item["attribution"]
    handler = FakeHandler([item], [candidate(graph)])
    result = PaperHypothesisPipeline(handler).run(graph, atomic_options())
    assert result.hypotheses
    assert "requires contribution attribution" in handler.requests[1][0]


def test_disjoint_claim_in_same_node_does_not_satisfy_required_link(graph):
    result = PaperHypothesisPipeline(FakeHandler([candidate(graph, "elem_18")])).run(
        graph,
        atomic_options(require_claim_links=True),
        claims_path=CLAIMS_PATH,
    )
    assert result.rejected_candidates[0].reasons == ["missing_claim_links"]
    assert not result.hypotheses


def test_benchmark_extension_is_rejected_even_with_verbatim_author_quote():
    text = "The benchmark could assess spatial reasoning by expanding its question categories."
    graph = simple_graph(text)
    item = candidate(
        graph,
        "p",
        research_role="other",
        statement="The benchmark assesses spatial reasoning.",
        source_spans=[dict(node_id="p", field="text", start=0, end=len(text), quote=text)],
    )
    result = PaperHypothesisPipeline(FakeHandler([item])).run(graph)
    assert result.rejected_candidates[0].reasons == ["not_scientific_hypothesis"]
    assert not result.hypotheses


@pytest.mark.parametrize("invalid", [None, "unknown", "duplicate", "swapped", "explicit"])
def test_synthesis_records_only_claims_used_as_premises(tmp_path, invalid):
    quotes = [
        "We vary the sampling interval to study its effect on error.",
        "We expect error to increase with longer intervals.",
    ]
    graph = simple_graph(" ".join(quotes))
    path = tmp_path / "claims.json"
    premises = [dict(claim_id=f"c{i}", quote=q) for i, q in enumerate(quotes)]
    path.write_text(json.dumps([dict(claim_id=p["claim_id"], original_text=p["quote"]) for p in premises]))
    spans = [dict(node_id="p", field="text", quote=q, start=0, end=len(q)) for q in quotes]
    if invalid == "unknown":
        premises[1]["claim_id"] = "absent"
    elif invalid == "duplicate":
        premises[1]["claim_id"] = "c0"
    elif invalid == "swapped":
        premises.reverse()
        premises[0]["quote"], premises[1]["quote"] = quotes
    synthesis = dict(
        premises=premises, idea="The first claim defines the comparison and the second predicts its direction."
    )
    item = candidate(
        graph,
        "p",
        statement="Longer sampling intervals increase error.",
        source_spans=spans,
        origin="explicit" if invalid == "explicit" else "synthesized",
        claim_synthesis=synthesis,
    )
    pipeline = PaperHypothesisPipeline(FakeHandler([item]))
    options = HypothesisOptions(max_retries=1)
    if invalid:
        with pytest.raises(HypothesisExtractionError, match="Premise|Claim synthesis"):
            pipeline.run(graph, options, claims_path=path)
    else:
        result = pipeline.run(graph, options, claims_path=path)
        saved = json.loads(pipeline.export(result, tmp_path).read_text())
        assert saved["hypotheses"][0]["subhypotheses"][0]["claim_synthesis"] == synthesis
