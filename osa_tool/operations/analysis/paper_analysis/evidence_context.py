"""Describe cited evidence without changing model decisions or reading more code."""

from __future__ import annotations

import json
from pathlib import Path, PureWindowsPath
from typing import Any


class EvidenceContext:
    """Record what was supplied and classify a citation against that record.

    A supplied source is not proof that its content supports the claim. In
    particular, its relevant lines may have been truncated. Files outside the
    supplied context are only resolved/stat'ed here, never opened.
    """

    def __init__(self, repository: Path, tree_paths: list[str]) -> None:
        self._repository = repository
        self._tree_paths = {Path(path).as_posix() for path in tree_paths}
        self._sources: dict[str, dict[str, Any]] = {}

    def _relative_path(self, value: str) -> str:
        path = Path(value)
        if "\x00" in value or path.is_absolute() or PureWindowsPath(value).anchor or ".." in path.parts:
            raise ValueError("Evidence must be a repository-relative path")
        resolved = (self._repository / path).resolve()
        if not resolved.is_relative_to(self._repository):
            raise ValueError("Evidence resolves outside the repository")
        return path.as_posix()

    @staticmethod
    def _details(status: str, *, total: int | None = None, supplied: int | None = None) -> dict[str, Any]:
        return {
            "status": status,
            "source_truncated": total > supplied if total is not None and supplied is not None else None,
            "source_total_lines": total,
            "source_supplied_lines": supplied,
        }

    def record_source(self, path: str, content: str, max_lines: int, *, unreadable: bool = False) -> None:
        """Record reader output, excluding error/empty-notebook placeholders."""
        try:
            relative = self._relative_path(path)
        except (OSError, ValueError, RuntimeError):
            return
        if unreadable:
            details = self._details("unreadable")
        elif not content:
            status = self._empty_read_status(relative)
            details = self._details(
                status, total=0 if status == "empty" else None, supplied=0 if status == "empty" else None
            )
        elif not content.strip():
            total = len(content.splitlines())
            details = self._details("empty", total=total, supplied=min(total, max_lines))
        else:
            total = len(content.splitlines())
            details = self._details("supplied_source", total=total, supplied=min(total, max_lines))
        self._sources[relative] = details

    def record_selected_lines(self, path: str, total: int, ranges: list[list[int]]) -> None:
        """Record exact selected source ranges without opening the file."""
        relative = self._relative_path(path)
        supplied = sum(end - start + 1 for start, end in ranges)
        self._sources[relative] = {
            **self._details("supplied_source", total=total, supplied=supplied),
            "source_line_ranges": ranges,
        }

    def record_data(self, path: str, stats: dict[str, Any], *, content: str | None = None) -> None:
        """Only a successfully rendered data summary counts as supplied data."""
        try:
            relative = self._relative_path(path)
        except (OSError, ValueError, RuntimeError):
            return
        status = "unreadable" if stats.get("error") else "supplied_data" if stats.get("column_count") else "empty"
        if status == "empty" and content == "":
            status = self._empty_read_status(relative)
        self._sources[relative] = self._details(status)

    def _empty_read_status(self, relative: str) -> str:
        """Disambiguate the legacy reader's empty-on-error result.

        Only already-selected, empty reader results reach this method. A
        notebook may require a diagnostic-only parse because its reader swallows
        I/O/JSON errors; the originally sent placeholder is left unchanged.
        """
        path = self._repository / relative
        try:
            if not path.is_file():
                return "missing"
            if path.suffix.lower() == ".ipynb":
                with path.open(encoding="utf-8") as handle:
                    json.load(handle)
            elif path.stat().st_size:
                return "unreadable"
        except (OSError, ValueError):
            return "unreadable"
        return "empty"

    def describe(self, evidence_file: Any) -> dict[str, Any]:
        """Classify one model-provided path, preserving its original field."""
        result = {
            **self._details("not_provided"),
            "path": None,
            "tree_visible": False,
        }
        if evidence_file is None or isinstance(evidence_file, str) and not evidence_file.strip():
            return result
        if not isinstance(evidence_file, str):
            result["status"] = "invalid_path"
            return result
        try:
            relative = self._relative_path(evidence_file)
        except (OSError, ValueError, RuntimeError):
            result["status"] = "invalid_path"
            return result
        result.update(path=relative, tree_visible=relative in self._tree_paths)
        if relative in self._sources:
            result.update(self._sources[relative])
            return result
        try:
            result["status"] = "outside_context" if (self._repository / relative).is_file() else "missing"
        except (OSError, ValueError):
            result["status"] = "unreadable"
        return result
