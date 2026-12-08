"""Replay archived verifier responses offline; fail if any request or verdict changes.

This evaluation entry point never constructs an LLM client or reads API keys.
Invoke from the checkout with PYTHONPATH=. so the current sources are evaluated.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.paper_analysis.verifier import ClaimVerifier


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


class ArchivedHandler:
    """Supply only byte-identical archived requests to the native batch parser."""

    def __init__(self, directory: Path) -> None:
        self._responses: dict[tuple[str, str], str] = {}
        self._used: set[tuple[str, str]] = set()
        for path in directory.glob("*.user.txt"):
            stem = path.name.removesuffix(".user.txt")
            system = (directory / f"{stem}.system.txt").read_bytes().decode("utf-8")
            user = path.read_bytes().decode("utf-8")
            raw = (directory / f"{stem}.raw.txt").read_text(encoding="utf-8")
            key = system, user
            if key in self._responses:
                raise ValueError(f"Duplicate archived request: {path}")
            self._responses[key] = raw
        self.request_hashes: list[str] = []

    def send_and_parse(self, prompt, parser, system):
        key = system, prompt
        if key not in self._responses or key in self._used:
            raise AssertionError("Verifier requested a changed, extra, or duplicate prompt; no inference was attempted")
        self._used.add(key)
        self.request_hashes.append(hashlib.sha256((system + "\n" + prompt).encode()).hexdigest())
        return parser(self._responses[key])

    def assert_complete(self) -> None:
        if set(self._responses) != self._used:
            raise AssertionError("Some archived batches were not replayed")


def replay(dataset: Path, snapshots: Path, output: Path) -> dict[str, Any]:
    if output.exists():
        raise ValueError("Output must be a new directory; previous runs are never overwritten")
    # Validate immutable dataset artifacts before using their inputs/reference.
    for item in load(dataset / "files_manifest.json"):
        path = (dataset / item["path"]).resolve()
        if not path.is_relative_to(dataset.resolve()):
            raise ValueError("Manifest path leaves dataset")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Dataset artifact hash mismatch: {item['path']}")
    reference_rows = list(csv.DictReader((dataset / "claims_verdicts.csv").open(encoding="utf-8-sig")))
    if any(row["reference_implemented"] not in {"True", "False"} for row in reference_rows):
        raise ValueError("Every reference label must be an explicit boolean")
    reference = {(row["paper_id"], row["claim_id"]): row["reference_implemented"] == "True" for row in reference_rows}
    if len(reference) != len(reference_rows):
        raise ValueError("Duplicate reference IDs")
    rows: list[dict[str, Any]] = []
    papers = []
    verified_snapshot_files = 0
    for case in sorted((dataset / "papers").iterdir()):
        if not case.is_dir():
            continue
        pid = case.name
        claims = load(case / f"claims_{pid}.json")["claims"]
        archived = load(case / f"osa034_review_{pid}.json")["claim_verification"]
        expected = {claim["claim_id"]: claim["implementation"] for claim in archived["claims"]}
        expected_inputs = {
            claim["claim_id"]: {key: value for key, value in claim.items() if key != "implementation"}
            for claim in archived["claims"]
        }
        if len(expected) != len(claims) or set(expected) != {claim["claim_id"] for claim in claims}:
            raise ValueError(f"Input/verdict IDs do not match: {pid}")
        source_manifest = load(case / "context/source_manifest.json")
        # Snapshot manifests may be list or entries envelope; hash only the actual pinned-source origin.
        entries = source_manifest["files"] if isinstance(source_manifest, dict) else source_manifest
        for entry in entries:
            if entry.get("source_origin", entry.get("origin")) != "repo_snapshot":
                continue
            relative = entry["path"]
            digest = entry["sha256"]
            snapshot_file = (snapshots / pid / relative).resolve()
            if not snapshot_file.is_relative_to((snapshots / pid).resolve()):
                raise ValueError(f"Snapshot manifest path escapes its repository: {pid}/{relative}")
            if hashlib.sha256(snapshot_file.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Snapshot hash mismatch: {pid}/{relative}")
            verified_snapshot_files += 1
        context = load(case / "context/selected_code_files.json")
        settings = PaperVerificationSettings(
            batch_size=50,
            candidate_file_limit=6,
            source_snippet_max_lines=context["source_snippet_max_lines"],
            repository_tree_max_paths=context["repository_tree_max_paths"],
            csv_file_limit=5,
        )
        paths = context["all_file_paths"]
        if ClaimVerifier._candidate_files(paths, settings.candidate_file_limit) != context["selected_files"]:
            raise AssertionError(f"Candidate selection changed: {pid}")
        handler = ArchivedHandler(case / "osa034_raw")
        verifier = ClaimVerifier(snapshots / pid, handler, settings)
        result = verifier.verify(claims, paths, only_high_medium_verifiability=False, hide_low_confidence=False)
        handler.assert_complete()
        baseline_stats = archived["stats"]
        if result.stats.model_dump() != baseline_stats:
            raise AssertionError(f"Reported population/statistics changed: {pid}")
        for claim in result.claims:
            cid = claim["claim_id"]
            if {key: value for key, value in claim.items() if key != "implementation"} != expected_inputs[cid]:
                raise AssertionError(f"Input claim fields changed: {pid}/{cid}")
            implementation = claim["implementation"]
            original = {key: value for key, value in implementation.items() if key != "evidence_context"}
            if original != expected[cid]:
                raise AssertionError(f"Original model fields changed: {pid}/{cid}")
            pred = implementation["implemented"]
            truth = reference[(pid, cid)]
            label = ("TP" if truth else "FP") if pred else ("FN" if truth else "TN")
            rows.append(
                {
                    "paper_id": pid,
                    "claim_id": cid,
                    "implemented": pred,
                    "reference_implemented": truth,
                    "confusion_class": label,
                    "evidence_file": implementation["evidence_file"],
                    **implementation["evidence_context"],
                }
            )
        save(output / "papers" / pid / "claim_verification.json", result.model_dump(mode="json"))
        papers.append({"paper_id": pid, "claims": len(claims), "replayed_request_sha256": handler.request_hashes})
    if {(row["paper_id"], row["claim_id"]) for row in rows} != set(reference):
        raise AssertionError("Replay does not cover the exact reference population")
    confusion = Counter(row["confusion_class"] for row in rows)
    tp, tn, fp, fn = (confusion[key] for key in ("TP", "TN", "FP", "FN"))
    summary = {
        "mode": "offline_archived_response_replay_not_new_model_evaluation",
        "papers": len(papers),
        "claims": len(rows),
        "replayed_batches": sum(len(p["replayed_request_sha256"]) for p in papers),
        "new_model_requests": 0,
        "verified_snapshot_files": verified_snapshot_files,
        "all_prompts_identical": True,
        "all_input_claims_identical": True,
        "all_original_model_fields_identical": True,
        "all_population_statistics_identical": True,
        "confusion_matrix": dict(confusion),
        "accuracy": (tp + tn) / len(rows),
        "precision": tp / (tp + fp),
        "recall": tp / (tp + fn),
        "f1": 2 * tp / (2 * tp + fp + fn),
        "evidence_context_counts": dict(Counter(row["status"] for row in rows)),
        "positive_evidence_context_counts": dict(Counter(row["status"] for row in rows if row["implemented"])),
        "positive_context_by_class": {
            status: dict(
                Counter(row["confusion_class"] for row in rows if row["implemented"] and row["status"] == status)
            )
            for status in sorted({row["status"] for row in rows if row["implemented"]})
        },
        "cited_source_snippets_truncated": sum(row["source_truncated"] is True for row in rows),
        "input_manifest_sha256": hashlib.sha256((dataset / "files_manifest.json").read_bytes()).hexdigest(),
        "reference_csv_sha256": hashlib.sha256((dataset / "claims_verdicts.csv").read_bytes()).hexdigest(),
        "source_files_sha256": {
            name: hashlib.sha256((Path(__file__).resolve().parents[2] / name).read_bytes()).hexdigest()
            for name in (
                "osa_tool/operations/analysis/paper_analysis/verifier.py",
                "osa_tool/operations/analysis/paper_analysis/evidence_context.py",
                "osa_tool/config/prompts/paper_analysis.toml",
                "osa_tool/operations/analysis/paper_analysis/pipeline.py",
                "evaluation/paper_analysis/replay_evidence_context.py",
            )
        },
        "papers_audit": papers,
    }
    save(output / "summary.json", summary)
    with (output / "claim_diagnostics.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--snapshots", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    summary = replay(args.dataset, args.snapshots, args.output)
    print(json.dumps({key: value for key, value in summary.items() if key != "papers_audit"}, indent=2))


if __name__ == "__main__":
    main()
