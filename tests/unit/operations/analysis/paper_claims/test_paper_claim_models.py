import pytest
from pydantic import ValidationError

from osa_tool.operations.analysis.paper_claims.models import (
    ClaimExtractionResult,
    DedupSelection,
    ExtractedClaim,
    ExtractionMetadata,
    MarkerOptions,
    PipelineOptions,
)


def make_extraction_result() -> ClaimExtractionResult:
    return ClaimExtractionResult(
        claims=[
            ExtractedClaim(
                claim_id="c0001",
                claim="A claim.",
                original_text="A claim.",
                category="dataset",
                value=None,
                verifiability="high",
                section_id="s001",
                section_name="Method",
                section_heading_raw="1. Method",
            )
        ],
        deduplication=[DedupSelection(claim_id="c0001", claim="A claim.", contradiction=False)],
        selected_section_ids=["s001"],
        meta=ExtractionMetadata(
            source="paper.pdf",
            model="test",
            filtered_claims=1,
            step3_input_count=1,
            step3_output_count=1,
        ),
    )


def test_legacy_serialization_hides_debug_by_default():
    result = make_extraction_result()

    legacy = result.to_legacy_dict()

    assert set(legacy) == {"result", "meta"}
    assert legacy["result"][0]["claim_id"] == "c0001"
    assert "section_id" not in legacy["result"][0]
    assert "step3_selection" not in legacy
    assert "debug" not in legacy


def test_legacy_serialization_can_include_debug_step3_selection():
    result = make_extraction_result()

    legacy = result.to_legacy_dict(include_debug=True)

    assert set(legacy) == {"result", "meta", "debug"}
    assert legacy["debug"]["step3_selection"] == [{"claim_id": "c0001", "claim": "A claim.", "contradiction": False}]


def test_pipeline_options_reject_dedup_batch_size_below_two():
    with pytest.raises(ValidationError):
        PipelineOptions(dedup_batch_size=1)


def test_pipeline_options_use_the_conservative_pdf_defaults():
    options = PipelineOptions()

    assert options.pages_per_chunk == 5
    assert options.pdf_parser == "mistral-ocr"
    assert options.force_parser_refresh is False
    assert options.dedup_batch_size == 50
    assert options.marker == MarkerOptions(low_vram=True, process_isolation=True)


def test_pair_reviews_read_old_claims_with_null_sources():
    from osa_tool.operations.analysis.paper_claims.models import summarize_pair_reviews

    claims = [{"claim_id": "a", "sources": None}, {"claim_id": "b", "sources": None}]
    assert summarize_pair_reviews(claims, {}) == []
    assert summarize_pair_reviews(claims, None) == []
    side = {"claim_id": "a", "claim": "A"}
    analysis = {
        "candidate_pairs": [{"pair_id": "p", "left": side, "right": {"claim_id": "b", "claim": "B"}}],
        "decisions": [{"pair_id": "p", "status": "compatible", "reason": "Same run.", "evidence_ids": []}],
    }
    (review,) = summarize_pair_reviews(claims, analysis)
    assert (review.left.claim_id, review.right.claim_id) == ("a", "b")
