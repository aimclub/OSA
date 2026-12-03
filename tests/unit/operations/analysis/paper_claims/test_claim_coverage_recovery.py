import hashlib
import json

import pytest

from osa_tool.operations.analysis.paper_claims.claim_coverage_recovery import bind_sources, extract_window

UNITS = [{"id": "text:p1", "text": "We train with batch size 32. Prior work X ignores captions.", "pages": [1],
          "start": 0, "end": 58}]


def row(claim, category, verifiability):
    return {"claim": claim, "source_ids": ["text:p1"], "source_type": "text", "observation": "",
            "category": category, "verifiability": verifiability}


def test_assertions_keep_their_category_and_other_work_is_not_checked_against_code():
    bound = bind_sources([row("Training uses batch size 32.", "training_procedure", "high"),
                          row("Prior work X ignores captions.", "source_assertion", "medium")], UNITS, [], "w")
    assert [(b["category"], b["verifiability"]) for b in bound] == [("training_procedure", "high"),
                                                                     ("source_assertion", "low")]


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
    page = {"page": 1, "text": "The CSV has 1200 rows.", "image_path": str(image),
            "sha256": hashlib.sha256(b"page image").hexdigest()}
    response = json.dumps([{"claim": "The dataset has 1200 rows.", "source_ids": ["text:p1"], "source_type": "text",
                            "observation": "", "category": "dataset", "verifiability": "high"}])
    claim, = await extract_window(ImageHandler(response), [page])
    assert claim.category.value == "dataset" and claim.verifiability.value == "high"
