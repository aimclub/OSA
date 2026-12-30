"""Caption geometry and graph fallback, including W2995962548 pages 14 and 22."""

import pytest

from osa_tool.operations.analysis.repository_validation.paper_parsing import build_document_graph
from osa_tool.operations.analysis.repository_validation.paper_parsing.doc_geometry import caption_target


def element(name, x1, y1, x2, y2, page=0, **extra):
    return dict(name=name, box=dict(x1=x1, y1=y1, x2=x2, y2=y2), page_num=page, **extra)


def stacked_figures():
    return [
        element("figure", 264, 1099, 1394, 1473),
        element("figure", 270, 1623, 1391, 2012),
        element("figure_caption", 381, 1536, 1272, 1574, text="FIGURE 5. Node augmentation"),
        element("figure_caption", 298, 2071, 1361, 2145, text="FIGURE 6. Embedding"),
    ]


def test_graph_resolves_stacked_captions_and_their_references_without_layout_links():
    report = stacked_figures() + [element("plain text", 0, 0, 900, 50, text="See Figure 5 and Figure 6.")]
    edges = build_document_graph(report)["edges"]
    assert {(e["source"], e["target"]) for e in edges if e["edge_type"] == "caption_of"} == {
        ("elem_2", "elem_0"),
        ("elem_3", "elem_1"),
    }
    assert {(e["reference_number"], e["target"]) for e in edges if e["edge_type"] == "text_references"} == {
        (5, "elem_0"),
        (6, "elem_1"),
    }


def test_around_search_requires_matching_type_page_column_and_distance():
    caption = element("figure_caption", 10, 100, 100, 110)
    targets = [
        element("table", 0, 0, 100, 99),
        element("figure", 0, 0, 100, 99, page=1),
        element("figure", 105, 0, 205, 99),
        element("figure", 0, 0, 100, 25),
    ]
    assert caption_target(caption, targets) is None
    assert not any(e["edge_type"] == "caption_of" for e in build_document_graph([caption, *targets])["edges"])
    # Above a figure is valid when there is no better match below one.
    assert caption_target(caption, targets + [element("figure", 0, 115, 100, 200)]) == 4


def test_table_headers_and_side_equation_numbers():
    tables = [element("table", 0, 0, 200, 90), element("table", 0, 125, 200, 250)]
    assert caption_target(element("table_caption", 10, 100, 180, 110), tables) == 1
    assert caption_target(element("table_footnote", 10, 100, 180, 110), tables) == 0
    equation = element("isolate_formula", 363, 737, 1290, 781)
    assert caption_target(element("formula_caption", 195, 740, 259, 776), [equation]) == 0


def test_layout_folds_each_crop_once_and_preserves_unmatched_text():
    pytest.importorskip("doclayout_yolo")
    import numpy as np

    from osa_tool.operations.analysis.repository_validation.paper_parsing import LayoutExtractor, paper_utils

    extractor = object.__new__(LayoutExtractor)
    report = stacked_figures() + [
        element("plain text", 381, 1536, 1272, 1574),
        element("plain text", 381, 1490, 1272, 1520),
        element("figure_caption", 0, 0, 200, 20, page=1),
    ]
    for idx, item in enumerate(report):
        item.update(
            bbox_idx=idx, ignore=False, image_bytes=paper_utils.encode_bbox(np.full((24, 24, 3), idx * 30, np.uint8))
        )
    extractor.bbox_json = report
    extractor._find_closest_bboxes()
    extractor._merge_related_bboxes()
    assert [item["ignore"] for item in report] == [False, False, True, True, True, False, False]
    for idx in (0, 1):
        assert report[idx]["captions"] == [idx + 2]
        assert report[idx + 2]["caption_for"] == idx
        crop = paper_utils.readb64(report[idx]["image_bytes"])
        assert crop.shape == (48, 24, 3)
        assert crop[:24].mean() == pytest.approx((idx + 2) * 30, abs=1)
        assert crop[24:].mean() == pytest.approx(idx * 30, abs=1)
