import json
import subprocess

import pytest

from osa_tool.operations.analysis.paper_claims.claim_extractor import ClaimExtractor
from osa_tool.operations.analysis.paper_claims.contradiction_checker import ContradictionChecker
from osa_tool.operations.analysis.paper_claims.contradiction_checker import attach_contradiction_links
from osa_tool.operations.analysis.paper_claims.io import load_claims_json
from tests.unit.operations.analysis.paper_claims.fixtures import (
    FakeAsyncHandler,
    make_extracted_claim,
    make_paper_section,
)


def checker(handler):
    return ContradictionChecker(ClaimExtractor(handler, max_retries=1, show_progress=False)._request_validated)


def claims():
    return [
        make_extracted_claim(
            "a", "The model achieves 90 percent accuracy on validation.", original_text="Accuracy was 90."
        ),
        make_extracted_claim(
            "b", "The model achieves 95 percent accuracy on validation.", original_text="Accuracy was 95."
        ),
    ]


@pytest.mark.asyncio
async def test_section_pipeline_sends_pinned_source_to_pair_reviewer(tmp_path, monkeypatch):
    from unittest.mock import AsyncMock
    from osa_tool.operations.analysis.paper_claims.models import PipelineOptions
    from osa_tool.operations.analysis.paper_claims.section_extractor import extract_claims_from_sections

    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()

    git("init", "-q")
    source = tmp_path / "evaluation.py"
    source.write_text("accuracy = 0.90\n", encoding="utf8")
    git("add", "evaluation.py")
    git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "fixture")
    revision = git("rev-parse", "HEAD")
    source.write_text("accuracy = 0.12\n", encoding="utf8")
    monkeypatch.setattr(ClaimExtractor, "_step_1_select_sections", AsyncMock(return_value=["s001"]))
    monkeypatch.setattr(ClaimExtractor, "_step_2_extract_claims", AsyncMock(return_value=claims()))
    monkeypatch.setattr(
        ClaimExtractor, "_step_3_deduplicate_claims", AsyncMock(side_effect=lambda marked: (marked, []))
    )
    evidence_id = f"{revision}:evaluation.py:1"
    decision = dict(
        pair_id="p0000",
        status="contradiction",
        finding_kind="direct_conflict",
        finding_support="fully_supported",
        issue_type="numerical",
        reason="Same conditions.",
        evidence_ids=["a#source0", "b#source0", evidence_id],
        left_claim_quote="90 percent",
        right_claim_quote="95 percent",
    )
    handler = FakeAsyncHandler([json.dumps([decision])])
    result = await extract_claims_from_sections(
        handler, [make_paper_section()], PipelineOptions(check_contradictions=True, contradiction_repository=tmp_path)
    )
    pair = result.contradiction_analysis["candidate_pairs"][0]
    assert pair["repository_context"][0]["snippet"] == "accuracy = 0.90"
    assert pair["repository_context"][0]["evidence_id"] == evidence_id
    assert result.claims[0].contradicts_claim_ids == ["b"]


def test_source_component_links_connect_calls_without_shared_words():
    items = [
        make_extracted_claim(
            "declaration", "The algorithm uses a decoder.", original_text="Input: encoder E, decoder D"
        ),
        make_extracted_claim(
            "caption", "Figure 2 shows a component.", original_text="Figure 2: Context block in Decoder."
        ),
        make_extracted_claim("diagram", "The Context block labels its inputs u and v."),
        make_extracted_claim("call", "The result is D(z, u, v)."),
        make_extracted_claim("other", "The result is E(z, u, v)."),
        make_extracted_claim("substring", "The result is RED(z, u, v)."),
        make_extracted_claim("caption_only", "Figure 2 depicts the Context block."),
    ]
    c = checker(FakeAsyncHandler([]))
    before = [x.model_dump() for x in items]
    rows, coverage = c.plan(items)
    linked = [r for r in rows if r.get("retrieval_route") == "source_component_link"]
    assert [(r["left"]["claim_id"], r["right"]["claim_id"]) for r in linked] == [("diagram", "call")]
    assert {r["relation"] for r in linked[0]["relation_context"]} == {"part_of", "alias"}
    assert coverage["relation_candidates"] == 1
    assert before == [x.model_dump() for x in items]
    c.use_component_links = False
    assert not c.plan(items)[1]["relation_candidates"]


def test_ambiguous_symbols_and_ungrounded_claim_links_are_not_expanded():
    items = [
        make_extracted_claim("a", "Input: decoder D", original_text="No symbol declaration."),
        make_extracted_claim("b", "Figure 2: Context block in Decoder.", original_text="No caption."),
        make_extracted_claim("c", "The Context block labels its inputs u and v."),
        make_extracted_claim("d", "The result is D(z, u, v)."),
    ]
    c = checker(FakeAsyncHandler([]))
    assert c.plan(items)[1]["relation_candidates"] == 0
    items[0].original_text = "Input: decoder D, discriminator D"
    items[1].original_text = "Figure 2: Context block in Decoder."
    assert c.plan(items)[1]["relation_candidates"] == 0


def test_component_link_quota_leaves_room_for_lexical_pairs():
    items = [
        make_extracted_claim("declaration", "An algorithm.", original_text="Input: decoder D"),
        make_extracted_claim("caption", "A caption.", original_text="Figure 2: Context block in Decoder."),
        make_extracted_claim("diagram", "The Context block labels its inputs u and v."),
        *[make_extracted_claim(f"call{i}", f"At step {i}, the result is D(z, u, v).") for i in range(5)],
        *claims(),
    ]
    c = checker(FakeAsyncHandler([]))
    c.max_pairs = 4
    rows, coverage = c.plan(items)
    assert len(rows) == 4
    assert coverage["relation_selected"] == 2
    assert coverage["relation_omitted_by_quota"] == 3
    assert any("relation_context" not in row for row in rows)


def test_different_values_reach_checker_and_cap_is_reported():
    c = checker(FakeAsyncHandler([]))
    rows, _ = c.plan(claims())
    assert len(rows) == 1
    many = [make_extracted_claim(str(i), f"The model achieves {i} percent accuracy on validation.") for i in range(10)]
    c.max_pairs = 2
    rows, coverage = c.plan(many)
    assert len(rows) == 2 and coverage["omitted_by_cap"] > 0


@pytest.mark.asyncio
async def test_alert_requires_two_sources_and_preserves_claims():
    h = FakeAsyncHandler(
        [
            json.dumps(
                [
                    dict(
                        pair_id="p0000",
                        status="contradiction",
                        finding_kind="direct_conflict",
                        finding_support="fully_supported",
                        issue_type="numerical",
                        reason="Same validation result differs.",
                        evidence_ids=["a#source0", "b#source0"],
                        left_claim_quote="90 percent accuracy",
                        right_claim_quote="95 percent accuracy",
                    )
                ]
            )
        ]
    )
    items = claims()
    before = [x.model_dump() for x in items]
    result = await checker(h).check(items)
    assert result["decisions"][0]["status"] == "contradiction"
    assert [x.model_dump() for x in items] == before


@pytest.mark.asyncio
async def test_unknown_evidence_does_not_become_a_clean_bill_of_health():
    h = FakeAsyncHandler(
        [
            json.dumps(
                [
                    dict(
                        pair_id="p0000",
                        status="contradiction",
                        finding_kind="direct_conflict",
                        finding_support="fully_supported",
                        issue_type="numerical",
                        reason="Different.",
                        evidence_ids=["fabricated"],
                    )
                ]
            )
        ]
    )
    result = await checker(h).check(claims())
    assert result["failed_batches"] and not result["decisions"]
    assert not result["complete_for_selected_pairs"]


@pytest.mark.asyncio
async def test_transport_failure_retains_unchecked_pair():
    result = await checker(FakeAsyncHandler([RuntimeError("unavailable")])).check(claims())
    assert len(result["candidate_pairs"]) == 1 and result["failed_batches"]


@pytest.mark.asyncio
async def test_source_only_quote_cannot_anchor_alert_to_claim():
    h = FakeAsyncHandler(
        [
            json.dumps(
                [
                    dict(
                        pair_id="p0000",
                        status="contradiction",
                        finding_kind="direct_conflict",
                        finding_support="fully_supported",
                        issue_type="numerical",
                        reason="Different.",
                        evidence_ids=["a#source0", "b#source0"],
                        left_claim_quote="Accuracy was 90.",
                        right_claim_quote="95 percent accuracy",
                    )
                ]
            )
        ]
    )
    result = await checker(h).check(claims())
    assert result["failed_batches"] and not result["decisions"]


@pytest.mark.asyncio
async def test_figure_context_is_scoped_cited_and_non_destructive():
    items = [
        make_extracted_claim("a", "Figure 4 compares the generated motions."),
        make_extracted_claim("b", "Figure 6 compares the generated motions."),
    ]
    h = FakeAsyncHandler(
        [
            json.dumps(
                [
                    dict(
                        pair_id="p0000",
                        status="potential_inconsistency",
                        finding_kind="unclear_description",
                        finding_support="partially_supported",
                        issue_type="reference_mismatch",
                        reason="Figure 6 is not located by the scan.",
                        evidence_ids=["a#source0", "b#source0", "inventory"],
                        left_claim_quote="Figure 4",
                        right_claim_quote="Figure 6",
                    )
                ]
            )
        ]
    )
    c = ContradictionChecker(
        ClaimExtractor(h, max_retries=1)._request_validated,
        figure_context=[
            dict(id="inventory", text="Captions 1–4; text-layer only"),
            dict(id="f4", text="Motion comparison", figure_numbers=["4"]),
            dict(id="f99", text="Other", figure_numbers=["99"]),
        ],
    )
    before = [x.model_dump() for x in items]
    result = await c.check(items)
    assert {x["id"] for x in result["candidate_pairs"][0]["figure_context"]} == {"inventory", "f4"}
    assert result["decisions"][0]["issue_type"] == "reference_mismatch"
    assert [x.model_dump() for x in items] == before


@pytest.mark.asyncio
async def test_optional_stage_runs_before_dedup(monkeypatch):
    extractor = ClaimExtractor(FakeAsyncHandler([]), check_contradictions=True)
    original, surviving = claims(), claims()[:1]

    async def select(_):
        return ["s1"]

    async def extract(*_):
        return original

    async def dedup(_):
        return surviving, []

    async def check(self, received):
        assert received is original
        return {"decisions": [], "tested": True}

    monkeypatch.setattr(extractor, "_step_1_select_sections", select)
    monkeypatch.setattr(extractor, "_step_2_extract_claims", extract)
    monkeypatch.setattr(extractor, "_step_3_deduplicate_claims", dedup)
    monkeypatch.setattr(ContradictionChecker, "check", check)
    result = await extractor.extract([make_paper_section()])
    assert result.contradiction_analysis["tested"]
    assert "contradiction_analysis" in result.to_legacy_dict()


def test_link_projection_is_symmetric_and_drops_stale_partners():
    items = [make_extracted_claim(k, "An assertion.") for k in "abcd"]
    items[-1].contradiction = True
    items[-1].contradicts_claim_ids = ["deleted"]
    pairs = [("a", "c"), ("a", "b"), ("b", "a"), ("a", "d")]
    analysis = {
        "candidate_pairs": [
            {"pair_id": str(i), "left": {"claim_id": a}, "right": {"claim_id": b}} for i, (a, b) in enumerate(pairs)
        ],
        "decisions": [
            {"pair_id": str(i), "status": "contradiction" if i < 3 else "potential_inconsistency"} for i in range(4)
        ],
    }
    linked = attach_contradiction_links(items, analysis)
    assert [c.contradicts_claim_ids for c in linked] == [["b", "c"], ["a"], ["a"], []]
    assert all(c.contradiction for c in linked)
    assert attach_contradiction_links(linked, analysis) == linked
    assert items[0].contradicts_claim_ids == []


@pytest.mark.asyncio
async def test_links_reach_serialized_claims_and_resumed_reader(tmp_path, monkeypatch):
    from osa_tool.operations.analysis.paper_claims.models import ExtractedClaim

    decision = dict(
        pair_id="p0000",
        status="contradiction",
        finding_kind="direct_conflict",
        finding_support="fully_supported",
        issue_type="numerical",
        reason="Same metric and conditions.",
        evidence_ids=["a#source0", "b#source0"],
        left_claim_quote="90 percent",
        right_claim_quote="95 percent",
    )
    keep_only_a = [{"claim_id": "a", "claim": claims()[0].claim, "contradiction": False}]
    extractor = ClaimExtractor(
        FakeAsyncHandler([json.dumps([decision]), json.dumps(keep_only_a)]), check_contradictions=True
    )
    from unittest.mock import AsyncMock

    monkeypatch.setattr(extractor, "_step_1_select_sections", AsyncMock(return_value=["s001"]))
    monkeypatch.setattr(extractor, "_step_2_extract_claims", AsyncMock(return_value=claims()))
    result = await extractor.extract([make_paper_section()])
    for name, payload in [("typed", result.model_dump(mode="json")), ("legacy", result.to_legacy_dict())]:
        path = tmp_path / f"{name}.json"
        path.write_text(json.dumps(payload), encoding="utf8")
        rows = load_claims_json(path).claims
        assert [r["contradicts_claim_ids"] for r in rows] == [["b"], ["a"]]
        assert all(r["contradiction"] for r in rows)
    old = claims()[0].model_dump(exclude={"contradicts_claim_ids"})
    assert ExtractedClaim.model_validate(old).contradicts_claim_ids == []


@pytest.mark.asyncio
async def test_similarity_keeps_confirmed_endpoint_ids_even_with_identical_text():
    endpoints = claims()
    for i, endpoint in enumerate(endpoints):
        endpoint.contradiction = True
        endpoint.contradicts_claim_ids = [endpoints[1 - i].claim_id]
    duplicate = endpoints[0].model_copy(
        update={"claim_id": "copy", "contradiction": False, "contradicts_claim_ids": []}
    )
    ex = ClaimExtractor(FakeAsyncHandler([]), similarity_deduplication=True, show_progress=False)

    async def decide(prompt, system, adapter, validate, **kwargs):
        from osa_tool.operations.analysis.paper_claims.similarity_deduplicator import MergeReview, PairDecision

        pairs = json.loads(prompt)["pairs"]
        if kwargs["request_name"].startswith("Semantic merge review"):
            return [MergeReview(pair_id=p["pair_id"], retain="either", reason="Test deletion attempt") for p in pairs]
        return [PairDecision(pair_id=p["pair_id"], relation="duplicate") for p in pairs]

    ex._deduplicator._request_validated = decide
    kept, _ = await ex._step_3_deduplicate_claims([duplicate, *endpoints])
    by_id = {c.claim_id: c for c in kept}
    assert by_id["a"].contradicts_claim_ids == ["b"]
    assert by_id["b"].contradicts_claim_ids == ["a"]
    assert not ex._deduplicator.audit["failed_batches"]


@pytest.mark.asyncio
async def test_window_candidates_cite_real_endpoints_and_record_failures():
    from unittest.mock import AsyncMock

    items = claims()
    items.append(make_extracted_claim("unrelated", "Sky brightness."))
    handler = FakeAsyncHandler([json.dumps([{"left_id": "a", "right_id": "unrelated"}])])
    c = ContradictionChecker(ClaimExtractor(handler, max_retries=1)._request_validated, inspect_windows=True)
    pairs = []
    assert await c._supplement_candidates(items, pairs) == []
    assert [(p["left"]["claim_id"], p["right"]["claim_id"]) for p in pairs] == [("a", "unrelated")]
    c.request_validated = AsyncMock(side_effect=ValueError("failed"))
    failures = await c._supplement_candidates(items, pairs)
    assert failures[0]["first_id"] == "a" and len(pairs) == 1


@pytest.mark.asyncio
async def test_dedup_can_retain_more_specific_second_claim_verbatim():
    from osa_tool.operations.analysis.paper_claims.similarity_deduplicator import (
        MergeReview,
        PairDecision,
        RemovalCheck,
    )

    broad = make_extracted_claim("a", "The model quantizes weights and activations.")
    specific = make_extracted_claim("b", "The model quantizes weights and input activations.")
    extractor = ClaimExtractor(FakeAsyncHandler([]), similarity_deduplication=True, show_progress=False)

    async def review(prompt, system, adapter, validate, **kwargs):
        if kwargs["request_name"] == "Check retained assertion":
            return [RemovalCheck(preserved=True, reason="Both weights and activations remain in the text.")]
        pid = json.loads(prompt)["pairs"][0]["pair_id"]
        if kwargs["request_name"].startswith("Semantic merge review"):
            rows = [MergeReview(pair_id=pid, retain="right", reason="The second text preserves the input qualifier.")]
        else:
            rows = [PairDecision(pair_id=pid, relation="duplicate")]
        validate(rows)
        return rows

    extractor._deduplicator._request_validated = review
    kept, _ = await extractor._step_3_deduplicate_claims([broad, specific])
    assert [(c.claim_id, c.claim) for c in kept] == [("b", specific.claim)]
    assert {s.claim_id for s in kept[0].sources} == {"a", "b"}


@pytest.mark.asyncio
async def test_reporting_gap_is_supported_without_creating_a_contradiction(tmp_path):
    from osa_tool.operations.analysis.paper_claims.models import summarize_pair_reviews
    from osa_tool.operations.analysis.paper_claims.io import export_loaded_claims

    items = [
        make_extracted_claim("a", "The study tested 25 datasets."),
        make_extracted_claim("b", "The results table lists 24 datasets."),
    ]
    decision = dict(
        pair_id="p0000",
        status="potential_inconsistency",
        issue_type="numerical",
        finding_kind="reporting_gap",
        finding_support="fully_supported",
        reason="One tested dataset has no reported row.",
        evidence_ids=["a#source0", "b#source0"],
        left_claim_quote="25 datasets",
        right_claim_quote="24 datasets",
    )
    c = checker(FakeAsyncHandler([json.dumps([decision])]))
    pair = {
        "pair_id": "p0000",
        **{
            side: {"claim_id": item.claim_id, "claim": item.claim, "evidence": c.evidence(item)}
            for side, item in zip(("left", "right"), items)
        },
    }
    c.plan = lambda _: ([pair], {})
    analysis = await c.check(items)
    assert not analysis["failed_batches"]
    marked = attach_contradiction_links(items, analysis)
    assert all(not item.contradicts_claim_ids for item in marked)
    rows = [item.model_dump(mode="json") for item in marked]
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"claims": rows, "contradiction_analysis": analysis}))
    restored = load_claims_json(export_loaded_claims(load_claims_json(path), tmp_path / "resumed"))
    (review,) = summarize_pair_reviews(restored.claims, restored.contradiction_analysis)
    assert (review.finding_kind, review.finding_support) == ("reporting_gap", "fully_supported")
    assert [review.left.claim_id, review.right.claim_id] == ["a", "b"]


@pytest.mark.parametrize(
    "target,roles",
    [
        ("left", ["affected_claim", "supporting_context"]),
        ("right", ["supporting_context", "affected_claim"]),
        ("undetermined", ["review_context", "review_context"]),
    ],
)
def test_reporting_issue_localization_survives_resume(tmp_path, target, roles):
    pair = {
        "pair_id": "p",
        "left": {"claim_id": "raw", "claim": "19% gain"},
        "right": {"claim_id": "table", "claim": "score 59.8"},
    }
    decision = dict(
        pair_id="p",
        status="compatible",
        finding_kind="comparison_scope",
        finding_support="fully_supported",
        reason="The baseline implies a smaller gain.",
        left_claim_quote="19%",
        right_claim_quote="59.8",
        evidence_ids=["raw#0", "table#0"],
    )
    if target != "undetermined":
        decision["finding_target"] = target
    payload = {
        "claims": [{"claim_id": "kept", "sources": [{"claim_id": "raw"}]}, {"claim_id": "table"}],
        "contradiction_analysis": {"candidate_pairs": [pair], "decisions": [decision]},
    }
    path = tmp_path / "claims.json"
    path.write_text(json.dumps(payload))
    restored = load_claims_json(path)
    assert [c["review_comments"][0]["role"] for c in restored.claims] == roles
    assert all(c["review_comments"][0]["category"] == "reporting_issue" for c in restored.claims)
    kept, table = (c["review_comments"][0] for c in restored.claims)
    # Each mark names the other claim (after and before deduplication) and carries the finding.
    assert (kept["other_claim_id"], kept["other_source_claim_id"]) == ("table", "table")
    assert (table["other_claim_id"], table["other_source_claim_id"]) == ("kept", "raw")
    assert {kept["finding_kind"], table["finding_kind"]} == {"comparison_scope"}
    assert kept["comment"] == table["comment"] == "The baseline implies a smaller gain."
    assert not any(c.get("contradicts_claim_ids") for c in restored.claims)


def test_warning_follows_merged_source_only_while_two_endpoints_exist():
    from osa_tool.operations.analysis.paper_claims.models import review_annotations

    pair = {"pair_id": "p", "left": {"claim_id": "a", "claim": "A"}, "right": {"claim_id": "b", "claim": "B"}}
    analysis = {
        "candidate_pairs": [pair],
        "decisions": [
            {"pair_id": "p", "status": "potential_inconsistency", "reason": "Unclear mapping.", "evidence_ids": []}
        ],
    }
    kept = {"claim_id": "representative", "sources": [{"claim_id": "a"}]}
    projected = review_annotations([kept, {"claim_id": "b"}], analysis)
    assert [c["potential_inconsistency_claim_ids"] for c in projected.values()] == [["b"], ["representative"]]
    mark = projected["b"]["review_comments"][0]
    assert (mark.category, mark.role, mark.other_claim_id, mark.other_source_claim_id) == (
        "potential_inconsistency",
        "participant",
        "representative",
        "a",
    )
    kept["sources"].append({"claim_id": "b"})
    assert review_annotations([kept], analysis)["representative"] == {
        "review_comments": [],
        "potential_inconsistency_claim_ids": [],
    }


def _with_page_evidence(claim, evidence):
    from osa_tool.operations.analysis.paper_claims.models import ClaimSource

    source = ClaimSource(
        claim_id=claim.claim_id,
        claim=claim.claim,
        original_text=claim.original_text,
        section_id="source:p3",
        section_name="Recovered source assertion",
        metadata={"pages": [3], "evidence": evidence},
    )
    return claim.model_copy(update={"sources": [source]})


def test_reviewer_evidence_keeps_the_visual_observation_of_a_mixed_claim():
    claim = _with_page_evidence(
        make_extracted_claim("m", "Figure 2 shows accuracy rising to 0.9.", original_text="Accuracy rises (Figure 2)."),
        [
            {"id": "text:p3", "kind": "verbatim_text", "text": "Accuracy rises (Figure 2).", "pages": [3]},
            {"id": "image:p3", "kind": "image", "pages": [3], "observation": "The blue curve ends at 0.9."},
        ],
    )
    evidence = ContradictionChecker.evidence(claim)
    assert [e["id"] for e in evidence] == ["m#source0", "m#visual1"]
    assert evidence[0]["text"] == "Accuracy rises (Figure 2)."
    assert "The blue curve ends at 0.9." in evidence[1]["text"]
    assert "page 3" in evidence[1]["text"] and "not a verbatim quotation" in evidence[1]["text"]


def test_reviewer_evidence_does_not_repeat_an_observation_already_in_the_quote():
    observation = "The blue curve ends at 0.9."
    claim = _with_page_evidence(
        make_extracted_claim(
            "v", "The curve ends at 0.9.", original_text="[Visual observation, not a verbatim quotation] " + observation
        ),
        [{"id": "image:p3", "kind": "image", "pages": [3], "observation": observation}],
    )
    assert [e["id"] for e in ContradictionChecker.evidence(claim)] == ["v#source0"]


@pytest.mark.asyncio
async def test_failed_code_lookup_for_one_pair_does_not_stop_the_review():
    items = claims() + [
        make_extracted_claim(
            "c", "The model achieves 97 percent accuracy on validation.", original_text="Accuracy was 97."
        )
    ]
    handler = FakeAsyncHandler([])
    review = checker(handler)
    pairs, coverage = review.plan(items)
    assert len(pairs) >= 2
    calls = []

    def lookup(query):
        calls.append(query)
        if len(calls) == 1:
            raise subprocess.CalledProcessError(128, ["git", "grep"])
        return [{"evidence_id": f"code:{len(calls)}", "path": "eval.py", "line": 3, "snippet": "accuracy = 0.95"}]

    review.repository_lookup = lookup
    handler.responses = iter(
        [
            json.dumps(
                [
                    dict(
                        pair_id=p["pair_id"],
                        status="compatible",
                        issue_type="none",
                        finding_kind="none",
                        finding_support="not_supported",
                        reason="Different runs.",
                        evidence_ids=[],
                    )
                    for p in pairs
                ]
            )
        ]
    )
    result = await review.review_pairs(pairs, coverage)
    assert len(calls) == len(pairs)
    assert result["coverage"]["repository_context_failures"][0]["pair_id"] == pairs[0]["pair_id"]
    assert pairs[0]["repository_context"] == [] and pairs[1]["repository_context"]
    assert len(result["decisions"]) == len(pairs) and result["complete_for_selected_pairs"]


@pytest.mark.asyncio
async def test_similarity_keeps_both_sides_of_a_potential_inconsistency_with_identical_text():
    text = "The model achieves 90 percent accuracy on validation."
    left = make_extracted_claim("a", text, original_text="Accuracy was 90 (main run).")
    right = make_extracted_claim("b", text, original_text="Accuracy was 90 (ablation).")
    left.potential_inconsistency_claim_ids = ["b"]
    right.potential_inconsistency_claim_ids = ["a"]
    ex = ClaimExtractor(FakeAsyncHandler([]), similarity_deduplication=True, show_progress=False)

    async def decide(prompt, system, adapter, validate, **kwargs):
        from osa_tool.operations.analysis.paper_claims.similarity_deduplicator import MergeReview, PairDecision

        pairs = json.loads(prompt)["pairs"]
        if kwargs["request_name"].startswith("Semantic merge review"):
            return [MergeReview(pair_id=p["pair_id"], retain="either", reason="Test deletion attempt") for p in pairs]
        return [PairDecision(pair_id=p["pair_id"], relation="duplicate") for p in pairs]

    ex._deduplicator._request_validated = decide
    kept, _ = await ex._step_3_deduplicate_claims([left, right])
    by_id = {c.claim_id: c for c in kept}
    assert set(by_id) == {"a", "b"}
    assert by_id["a"].potential_inconsistency_claim_ids == ["b"]
    assert ["a", "b"] in ex._deduplicator.audit["protected_merge_rejections"]


@pytest.mark.asyncio
@pytest.mark.parametrize("flagged", [False, True])
async def test_similarity_does_not_semantically_merge_a_flagged_pair(flagged):
    left = make_extracted_claim("a", "The model achieves 90 percent accuracy on validation.")
    right = make_extracted_claim("b", "The model achieves 90 percent accuracy on the validation set.")
    if flagged:
        left.potential_inconsistency_claim_ids = ["b"]
        right.potential_inconsistency_claim_ids = ["a"]
    ex = ClaimExtractor(FakeAsyncHandler([]), similarity_deduplication=True, show_progress=False)

    async def decide(prompt, system, adapter, validate, **kwargs):
        from osa_tool.operations.analysis.paper_claims.similarity_deduplicator import (
            MergeReview,
            PairDecision,
            RemovalCheck,
        )

        if kwargs["request_name"] == "Check retained assertion":
            return [RemovalCheck(preserved=True, reason="Same assertion.")]
        pairs = json.loads(prompt)["pairs"]
        if kwargs["request_name"].startswith("Semantic merge review"):
            return [MergeReview(pair_id=p["pair_id"], retain="either", reason="Test deletion attempt") for p in pairs]
        return [PairDecision(pair_id=p["pair_id"], relation="duplicate") for p in pairs]

    ex._deduplicator._request_validated = decide
    kept, _ = await ex._step_3_deduplicate_claims([left, right])
    # Unflagged, the two wordings are merged; flagged as a potential inconsistency, both sides survive.
    assert len(kept) == (2 if flagged else 1)
    assert bool(ex._deduplicator.audit["protected_merge_rejections"]) == flagged
