"""Paper context is traceable, bounded, and cannot evict original source snippets."""

from osa_tool.operations.analysis.paper_analysis.paper_context import add_paper_context, normalized
from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens


def user():
    return (
        "## Claims\n[]\n\n## Repository file tree\nmain.py\n\n## Source code\n### main.py\n"
        + "x = 1\n" * 100
        + "\n## Response contract\nJSON only"
    )


def test_exact_paper_match_preserves_all_original_code_and_global_claim_indices():
    original = user()
    paper = "PAGE 1 Intro. PAGE 2 We select the affine grid. Weighted loss uses inverse Hessian."
    new, meta = add_paper_context(
        "system", original, [{"claim": "We select the affine grid.", "pages": [2]}], paper, [50]
    )
    assert "Weighted loss uses inverse Hessian" in new
    assert original.split("## Repository file tree\n", 1)[1] == new.split("## Repository file tree\n", 1)[1]
    assert new.startswith("## Claims\n[]\n\n")
    assert meta["selected_claim_indices"] == [50]
    assert meta["augmented_full_input_tokens"] <= 2 * meta["original_full_input_tokens"]
    for start, end in meta["normalized_char_ranges"]:
        assert normalized(paper)[start:end] in new


def test_ambiguous_match_is_skipped_but_page_hint_disambiguates():
    paper = "PAGE 1 Claim repeats. PAGE 2 Claim repeats."
    old = user()
    assert add_paper_context("sys", old, [{"claim": "Claim repeats."}], paper)[0] == old
    new, meta = add_paper_context("sys", old, [{"claim": "Claim repeats.", "pages": [2]}], paper)
    assert new != old and meta["matched_claims"] == 1


def test_no_match_does_not_invent_or_paraphrase_context():
    old = user()
    new, meta = add_paper_context("sys", old, [{"claim": "Different sentence"}], "PAGE 1 unrelated text")
    assert new == old and meta["skipped"] == [{"index": 0, "reason": "no_exact_match"}]


def test_large_overlapping_windows_remain_under_two_times_whole_input():
    paper = "PAGE 1 " + " filler " * 500 + "Needle alpha. " + " filler " * 500 + "Needle beta. " + " filler " * 500
    old = user()
    new, meta = add_paper_context("system", old, [{"claim": "Needle alpha."}, {"claim": "Needle beta."}], paper)
    assert tokens("system\n" + new) <= 2 * tokens("system\n" + old)
    ranges = meta["normalized_char_ranges"]
    assert all(ranges[i][1] < ranges[i + 1][0] for i in range(len(ranges) - 1))


def test_model_window_can_skip_additions_without_truncating_original():
    old = user()
    new, meta = add_paper_context("sys", old, [{"claim": "Needle."}], "PAGE 1 Needle.", max_input_tokens=1)
    assert new == old
    assert meta["skipped"] == [{"index": 0, "reason": "token_budget"}]


def test_original_text_used_without_mutating_claims():
    claim = {"claim": "paraphrase", "original_text": "We use Adam.", "pages": None}
    new, meta = add_paper_context("sys", user(), [claim], "PAGE 1 We use Adam. Nearby definition.")
    assert "Nearby definition" in new
    assert meta["selected_claim_indices"] == [0]
    assert claim == {"claim": "paraphrase", "original_text": "We use Adam.", "pages": None}
