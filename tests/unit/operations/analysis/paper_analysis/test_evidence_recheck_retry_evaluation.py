"""Offline protocol checks for the separately reported technical retry runner."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from evaluation.paper_analysis import retry_evidence_recheck_failures as runner

SYNTHETIC_HASHES = {"synthetic.py": "frozen-synthetic-source"}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def claim(claim_id, implemented=False, status="failed"):
    return {"claim_id": claim_id, "implementation": {"implemented": implemented, "recheck": {"status": status}}}


def test_prepare_selects_only_transport_failures_and_preserves_original_files(tmp_path, monkeypatch):
    primary, output = tmp_path / "primary", tmp_path / "supplement"
    monkeypatch.setattr(runner, "source_hashes", lambda: SYNTHETIC_HASHES)
    plans = []
    for paper_id, errors in (("paper-a", ("APIConnectionError", "ValueError")), ("paper-b", ("APITimeoutError", None))):
        requests = {}
        for arm, error in zip(("control", "candidate"), errors):
            request = {"sha256": f"{paper_id}-{arm}-frozen-prompt"}
            requests[arm] = [request]
            write_json(primary / arm / paper_id / "claim_verification.json", {"claims": [claim("claim-1")]})
            if error:
                folder = primary / "requests" / f"{paper_id}-{arm}"
                write_json(folder / "call.error.json", {"error_type": error})
                write_json(folder / "call.attempt.json", {"request_sha256": request["sha256"]})
        plans.append({"paper_id": paper_id, "arms": requests})
    write_json(primary / "plan.json", {"source_sha256": SYNTHETIC_HASHES, "plans": plans})
    write_json(primary / "summary.json", {"original": "unchanged"})
    originals = {path.relative_to(primary): path.read_bytes() for path in primary.rglob("*") if path.is_file()}

    result = runner.prepare(primary, output)

    assert result["planned_requests"] == 2
    assert {(item["paper_id"], item["arm"], item["technical_error"]) for item in result["selected"]} == {
        ("paper-a", "control", "APIConnectionError"),
        ("paper-b", "control", "APITimeoutError"),
    }
    frozen = runner.load(output / "plan.json")
    assert frozen["planned_requests"] == 2
    assert set(frozen["primary_files_sha256"]) == {str(path) for path in originals}
    for selected in frozen["selected"]:
        assert selected["claim_ids"] == ["claim-1"]
        assert selected["request"]["sha256"] == f'{selected["paper_id"]}-{selected["arm"]}-frozen-prompt'
    frozen_plan = (output / "plan.json").read_bytes()
    with pytest.raises(ValueError, match="new directory"):
        runner.prepare(primary, output)
    assert (output / "plan.json").read_bytes() == frozen_plan
    assert {path.relative_to(primary): path.read_bytes() for path in primary.rglob("*") if path.is_file()} == originals


def test_summary_overlays_only_completed_predictions_and_keeps_all_denominators(tmp_path):
    primary, output = tmp_path / "primary", tmp_path / "supplement"
    primary.mkdir()
    original_summary = {"original_metric": "preserved"}
    write_json(primary / "summary.json", original_summary)
    rows = [
        dict(
            paper_id="paper-a",
            claim_id="one",
            reference=True,
            historical=False,
            control=False,
            candidate=False,
            targeted=True,
            control_status="failed",
            candidate_status="failed",
        ),
        dict(
            paper_id="paper-a",
            claim_id="two",
            reference=False,
            historical=True,
            control=True,
            candidate=True,
            targeted=True,
            control_status="failed",
            candidate_status="completed",
        ),
        dict(
            paper_id="paper-a",
            claim_id="three",
            reference=False,
            historical=False,
            control=False,
            candidate=False,
            targeted=False,
            control_status="not_targeted",
            candidate_status="not_targeted",
        ),
    ]
    with (primary / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    original_predictions = (primary / "predictions.csv").read_bytes()
    supplemental = {
        "mode": "synthetic_supplement",
        "selected": [{"paper_id": "paper-a", "arm": "control"}, {"paper_id": "paper-a", "arm": "candidate"}],
    }
    write_json(
        output / "control" / "paper-a" / "claim_verification.json",
        {"claims": [claim("one", True, "completed"), claim("two", False, "completed")]},
    )
    write_json(
        output / "candidate" / "paper-a" / "claim_verification.json",
        {"claims": [claim("one", True, "failed"), claim("two", False, "failed")]},
    )

    result = runner.summarize(primary, output, supplemental)

    assert result["original_summary"] == original_summary
    assert result["paired_complete_claims"] == 1
    assert result["paired_incomplete_claims"] == 1
    for arm in ("historical", "control", "candidate"):
        assert result["full_hybrid_population"][arm]["claims"] == 3
        assert result["paired_target_population"][arm]["claims"] == 2
        assert result["paired_complete_population"][arm]["claims"] == 1
    assert result["full_hybrid_population"]["control"]["accuracy"] == 1
    assert result["full_hybrid_population"]["candidate"]["accuracy"] == pytest.approx(1 / 3)
    with (output / "predictions_overlay.csv").open(encoding="utf-8-sig") as handle:
        overlaid = list(csv.DictReader(handle))
    assert [(row["control"], row["candidate"]) for row in overlaid] == [
        ("True", "False"),
        ("False", "True"),
        ("False", "False"),
    ]
    assert (primary / "predictions.csv").read_bytes() == original_predictions
    assert runner.load(primary / "summary.json") == original_summary


@pytest.mark.parametrize("started_file", ["execution_started.json", "requests/paper-a-control/call.attempt.json"])
def test_started_supplement_refuses_before_secrets_replay_or_api(tmp_path, monkeypatch, started_file):
    output, primary = tmp_path / "supplement", tmp_path / "primary"
    private_env = tmp_path / "must-not-read-private-env.json"
    monkeypatch.setattr(runner, "source_hashes", lambda: SYNTHETIC_HASHES)
    write_json(
        output / "plan.json",
        {
            "primary": str(primary),
            "source_sha256": SYNTHETIC_HASHES,
            "supplemental_script_sha256": runner.sha(Path(runner.__file__)),
            "primary_files_sha256": {},
        },
    )
    write_json(output / started_file, {})
    real_load = runner.load
    loaded = []

    def checked_load(path):
        loaded.append(Path(path))
        if Path(path) == private_env:
            pytest.fail("A started supplement must refuse before loading secrets")
        return real_load(path)

    def forbidden(*args, **kwargs):
        pytest.fail("A started supplement must refuse before replay, quota checks, or generation")

    monkeypatch.setattr(runner, "load", checked_load)
    for name in ("replay", "free_quota", "verify_case"):
        monkeypatch.setattr(runner, name, forbidden)
    with pytest.raises(RuntimeError, match="already started"):
        runner.execute(output, private_env)
    assert loaded == [output / "plan.json"]
