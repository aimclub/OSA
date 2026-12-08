"""Archived-response evaluation must fail closed instead of obtaining new answers."""

import json

import pytest

from evaluation.paper_analysis.replay_evidence_context import ArchivedHandler


def archive(tmp_path, *, user=b"original\nprompt", system=b"system"):
    (tmp_path / "batch.user.txt").write_bytes(user)
    (tmp_path / "batch.system.txt").write_bytes(system)
    (tmp_path / "batch.raw.txt").write_text('[{"index": 0}]', encoding="utf-8")
    return ArchivedHandler(tmp_path)


def test_replay_preserves_response_and_refuses_duplicate_request(tmp_path):
    handler = archive(tmp_path)
    assert handler.send_and_parse("original\nprompt", json.loads, "system") == [{"index": 0}]
    handler.assert_complete()
    with pytest.raises(AssertionError, match="duplicate prompt"):
        handler.send_and_parse("original\nprompt", json.loads, "system")


@pytest.mark.parametrize("user,system", [("changed", "system"), ("original\nprompt", "changed")])
def test_replay_rejects_changed_messages(tmp_path, user, system):
    handler = archive(tmp_path)
    with pytest.raises(AssertionError, match="changed"):
        handler.send_and_parse(user, json.loads, system)


@pytest.mark.parametrize("user,system", [(b"original\r\nprompt", b"system"), (b"original\nprompt", b"system\r")])
def test_replay_does_not_normalize_archived_newlines(tmp_path, user, system):
    handler = archive(tmp_path, user=user, system=system)
    with pytest.raises(AssertionError, match="changed"):
        handler.send_and_parse("original\nprompt", json.loads, "system")


def test_replay_fails_if_archived_request_was_not_consumed(tmp_path):
    handler = archive(tmp_path)
    with pytest.raises(AssertionError, match="not replayed"):
        handler.assert_complete()
