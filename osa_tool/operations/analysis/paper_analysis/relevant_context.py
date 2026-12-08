"""Deterministic local source selection; no model, file reads, or execution."""

from __future__ import annotations

import ast
import math
import re
from collections import Counter
from pathlib import Path

from osa_tool.utils.token_counter import _get_encoder

_STOP = frozenset(
    "a an and are as at be been by can do for from has have in into is it its of on or our that the their these this to use used using we were which with model models paper proposed method approach implement implementation code".split()
)
_MAX_SOURCE_BYTES = 2_000_000
_MAX_SOURCE_LINES = 20_000


def tokens(text: str, encoding: str = "cl100k_base") -> int:
    """Count literal source strings with OSA's configured/fallback encoder."""
    return len(_get_encoder(encoding).encode(text, disallowed_special=()))


def terms(text: str) -> set[str]:
    separated = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    words = re.findall(r"[A-Za-z][A-Za-z0-9]*", text) + re.findall(r"[A-Za-z][A-Za-z0-9]*", separated)
    return {w.lower() for w in words if len(w) >= 2 and w.lower() not in _STOP}


def merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def render(path: str, lines: list[str], ranges: list[tuple[int, int]]) -> str:
    parts = [f"### {path}"]
    for start, end in merge_ranges(ranges):
        parts.append(f"[Source lines {start}-{end}; {len(lines)} total lines]\n" + "\n".join(lines[start - 1 : end]))
    return "\n".join(parts)


def blocks(path: str, lines: list[str]) -> list[tuple[int, int, bool]]:
    result = {(start + 1, min(start + 40, len(lines)), False) for start in range(0, len(lines), 30)}
    if Path(path).suffix.lower() == ".py":
        try:
            tree = ast.parse("\n".join(lines))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.end_lineno:
                    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
                    result.add((start, node.end_lineno, True))
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            pass  # Non-Python/malformed input still has bounded line windows.
    return sorted(result)


def select_snippets(
    claims: list[dict],
    documents: dict[str, str],
    snippets: list[str],
    *,
    head_lines: int,
    encoding: str = "cl100k_base",
) -> tuple[list[str], list[dict]]:
    """Replace only truncated files, respecting each original snippet's token cap.

    Returned ranges refer to original source-reader text (extracted notebook
    lines, not notebook JSON). Headers and separators are included in the cap.
    A later whole-user-message check protects token boundaries across snippets.
    """
    query = terms(" ".join(c["claim"] for c in claims if isinstance(c.get("claim"), str)))
    if not query:
        return list(snippets), []
    candidates = []
    for position, snippet in enumerate(snippets):
        for path, content in documents.items():
            if not snippet.startswith(f"### {path}\n"):
                continue
            lines = content.splitlines()
            if (
                len(lines) <= head_lines
                or len(lines) > _MAX_SOURCE_LINES
                or len(content.encode("utf-8")) > _MAX_SOURCE_BYTES
            ):
                break
            for start, end, whole in blocks(path, lines):
                matched = terms("\n".join(lines[start - 1 : end])) & query
                if matched:
                    candidates.append((position, path, lines, start, end, whole, matched))
            break
    frequency = Counter(term for candidate in candidates for term in candidate[-1])
    ranked = sorted(
        candidates,
        key=lambda c: (
            -sum(1 + math.log((len(candidates) + 1) / (frequency[t] + 1)) for t in sorted(c[-1])),
            not c[5],
            c[4] - c[3],
            c[0],
            c[3],
        ),
    )
    output = list(snippets)
    selected: dict[int, list[tuple[int, int]]] = {}
    info = {}
    probes = Counter()
    budgets = {position: tokens(snippet, encoding) for position, snippet in enumerate(snippets)}
    for position, path, lines, start, end, whole, matched in ranked:
        if probes[position] >= 64:
            continue
        probes[position] += 1
        ranges = merge_ranges(selected.get(position, []) + [(start, end)])
        text = render(path, lines, ranges)
        if tokens(text, encoding) <= budgets[position]:
            selected[position] = ranges
            output[position] = text
            info[position] = (path, lines)
    details = []
    for position in sorted(selected):
        path, lines = info[position]
        ranges = selected[position]
        # Preserve a little setup/import context when it also fits the same cap.
        with_setup = merge_ranges(ranges + [(1, min(20, len(lines)))])
        text = render(path, lines, with_setup)
        if tokens(text, encoding) <= budgets[position]:
            ranges, output[position] = with_setup, text
        details.append(
            {"path": path, "source_total_lines": len(lines), "source_line_ranges": [list(pair) for pair in ranges]}
        )
    return output, details
