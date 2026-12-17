import hashlib
import json

import pytest

from osa_tool.operations.analysis.paper_claims.claim_coverage_recovery import bind_sources, extract_window

UNITS = [
    {
        "id": "text:p1",
        "text": "We train with batch size 32. Prior work X ignores captions.",
        "pages": [1],
        "start": 0,
        "end": 58,
    }
]


def row(claim, category, verifiability):
    return {
        "claim": claim,
        "source_ids": ["text:p1"],
        "source_type": "text",
        "observation": "",
        "category": category,
        "verifiability": verifiability,
    }


def test_assertions_keep_their_category_and_other_work_is_not_checked_against_code():
    bound = bind_sources(
        [
            row("Training uses batch size 32.", "training_procedure", "high"),
            row("Prior work X ignores captions.", "source_assertion", "medium"),
        ],
        UNITS,
        [],
        "w",
    )
    assert [(b["category"], b["verifiability"]) for b in bound] == [
        ("training_procedure", "high"),
        ("source_assertion", "low"),
    ]


def test_assertion_without_category_is_rejected():
    bad = row("Training uses batch size 32.", "training_procedure", "high")
    del bad["category"]
    with pytest.raises(ValueError):
        bind_sources([bad], UNITS, [], "w")


class ImageHandler:
    def __init__(self, response):
        self.response = response

    async def async_request_with_images(self, prompt, system_message=None, *, images):
        return self.response


@pytest.mark.asyncio
async def test_extracted_dataset_assertion_reaches_the_verifier_categories(tmp_path):
    image = tmp_path / "page1.png"
    image.write_bytes(b"page image")
    page = {
        "page": 1,
        "text": "The CSV has 1200 rows.",
        "image_path": str(image),
        "sha256": hashlib.sha256(b"page image").hexdigest(),
    }
    response = json.dumps(
        [
            {
                "claim": "The dataset has 1200 rows.",
                "source_ids": ["text:p1"],
                "source_type": "text",
                "observation": "",
                "category": "dataset",
                "verifiability": "high",
            }
        ]
    )
    (claim,) = await extract_window(ImageHandler(response), [page])
    assert claim.category.value == "dataset" and claim.verifiability.value == "high"


class RecordingImageHandler(ImageHandler):
    async def async_request_with_images(self, prompt, system_message=None, *, images):
        self.prompt = json.loads(prompt)
        return self.response


def two_pages(tmp_path, second_text):
    pages = []
    for number, text in ((1, "Setup on page one."), (2, second_text)):
        image = tmp_path / f"page{number}.png"
        image.write_bytes(f"page image {number}".encode())
        pages.append(
            {
                "page": number,
                "text": text,
                "image_path": str(image),
                "sha256": hashlib.sha256(image.read_bytes()).hexdigest(),
            }
        )
    return pages


@pytest.mark.asyncio
async def test_claim_is_attributed_to_the_page_it_cites_not_the_window_start(tmp_path):
    response = json.dumps(
        [
            {
                "claim": "Batch size is 32.",
                "source_ids": ["text:p2"],
                "source_type": "text",
                "observation": "",
                "category": "training_procedure",
                "verifiability": "high",
            }
        ]
    )
    (claim,) = await extract_window(ImageHandler(response), two_pages(tmp_path, "Batch size is 32."))
    assert claim.section_id == "source:p2"
    assert claim.sources[0].section_id == "source:p2"
    assert claim.sources[0].metadata["pages"] == [2]


@pytest.mark.asyncio
async def test_scanned_page_without_text_is_offered_only_as_an_image(tmp_path):
    response = json.dumps(
        [
            {
                "claim": "Figure 2 shows a rising curve.",
                "source_ids": ["image:p2"],
                "source_type": "visual",
                "observation": "A curve rises left to right.",
                "category": "source_assertion",
                "verifiability": "low",
            }
        ]
    )
    handler = RecordingImageHandler(response)
    (claim,) = await extract_window(handler, two_pages(tmp_path, "   "))
    assert [u["id"] for u in handler.prompt["source_units"]] == ["text:p1"]
    assert claim.original_text.endswith("A curve rises left to right.")
    assert claim.section_id == "source:p2"


@pytest.mark.asyncio
async def test_mixed_claim_citing_a_missing_text_layer_is_rejected_not_crashing(tmp_path):
    response = json.dumps(
        [
            {
                "claim": "Figure 2 shows a rising curve.",
                "source_ids": ["text:p2", "image:p2"],
                "source_type": "mixed",
                "observation": "A curve rises left to right.",
                "category": "source_assertion",
                "verifiability": "low",
            }
        ]
    )
    with pytest.raises(ValueError, match="Unknown source ID"):
        await extract_window(ImageHandler(response), two_pages(tmp_path, ""))
