"""Compare the Markdown produced by several PDF parsers on the same documents."""

from __future__ import annotations

import argparse
import csv
import hashlib
import html.parser
import itertools
import re
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from osa_tool.operations.analysis.paper_claims.exceptions import SectionParsingError
from osa_tool.operations.analysis.paper_claims.models import PaperSection
from osa_tool.operations.analysis.paper_claims.section_parser import MarkdownSectionParser

DEFAULT_PARSERS = ("marker", "mistral-ocr", "cloudflare-ai", "ocr")
CHUNK_COMMENT_RE = re.compile(r"^\s*<!--\s*chunk:.*?-->\s*$", re.IGNORECASE)
FILE_WRAPPER_RE = re.compile(r"^\s*<file\s+name=(?:\"[^\"]*\"|'[^']*')\s*>\s*$", re.IGNORECASE)
FILE_CLOSE_RE = re.compile(r"^\s*</file\s*>\s*$", re.IGNORECASE)
PAGE_NUMBER_RE = re.compile(r"^\s*\d+\s*$")
WORD_RE = re.compile(r"\w+", re.UNICODE)
ARTIFACT_HEADING_RE = re.compile(r"^(?:document\.pdf|metadata|contents|page\s+\d+)$", re.IGNORECASE)
SECTION_FIELDS = [
    "document_id", "parser", "reference", "match_type",
    "parser_section_index", "reference_section_index",
    "parser_section_name", "reference_section_name",
    "parser_numbering", "reference_numbering", "numbering_differs",
    "parser_heading_level", "reference_heading_level", "heading_level_differs",
    "parser_word_count", "reference_word_count", "word_edit_distance", "wer",
    "character_edit_distance", "reference_character_count", "cer",
]
SUMMARY_FIELDS = [
    "document_id", "parser", "reference", "pdf_file", "pdf_sha256", "parser_file", "reference_file",
    "parser_sha256", "reference_sha256", "parser_sections", "reference_sections",
    "exact_titles", "normalized_titles", "exact_heading_f1", "normalized_heading_f1",
    "exact_order_lcs", "normalized_order_lcs", "numbering_diffs", "level_diffs",
    "exact_body_pairs", "scored_body_pairs", "empty_reference_body_pairs",
    "body_wer", "body_cer", "whole_wer", "whole_cer",
    "unmatched_parser", "unmatched_reference",
    "artifact_headings_parser", "artifact_headings_reference",
]


@dataclass(frozen=True)
class Document:
    path: Path
    sha256: str
    markdown: str
    sections: list[PaperSection]


@dataclass(frozen=True)
class SectionPair:
    parser_index: int | None
    reference_index: int | None
    match_type: str


@dataclass(frozen=True)
class ErrorCounts:
    word_edits: int = 0
    reference_words: int = 0
    char_edits: int = 0
    reference_chars: int = 0
    parser_words: int = 0

    @property
    def wer(self) -> float | None:
        return self.word_edits / self.reference_words if self.reference_words else None

    @property
    def cer(self) -> float | None:
        return self.char_edits / self.reference_chars if self.reference_chars else None

    def add(self, other: ErrorCounts, *, skip_empty_reference: bool = False) -> ErrorCounts:
        return ErrorCounts(
            self.word_edits + (other.word_edits if other.reference_words or not skip_empty_reference else 0),
            self.reference_words + other.reference_words,
            self.char_edits + (other.char_edits if other.reference_chars or not skip_empty_reference else 0),
            self.reference_chars + other.reference_chars,
            self.parser_words + other.parser_words,
        )


class _VisibleTextParser(html.parser.HTMLParser):
    """Collect text rendered from Markdown, separating block elements."""

    _BLOCK_TAGS = {
        "address", "blockquote", "br", "caption", "dd", "div", "dl", "dt",
        "h1", "h2", "h3", "h4", "h5", "h6", "hr", "li", "ol", "p",
        "pre", "table", "tbody", "td", "th", "thead", "tr", "ul",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in self._BLOCK_TAGS:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self._BLOCK_TAGS:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def clean_markdown(markdown: str) -> str:
    """Remove known parser wrappers and isolated page numbers from a copy."""
    kept = []
    for line in markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if CHUNK_COMMENT_RE.fullmatch(line) or FILE_WRAPPER_RE.fullmatch(line) or FILE_CLOSE_RE.fullmatch(line):
            continue
        if PAGE_NUMBER_RE.fullmatch(line):
            continue
        kept.append(line)
    return "\n".join(kept)


def normalize_title(title: str) -> str:
    return " ".join(title.casefold().split())


def _lcs_pairs(left: list[str], right: list[str]) -> list[tuple[int, int]]:
    """Return deterministic index pairs for a longest common subsequence."""
    rows, columns = len(left), len(right)
    table = [[0] * (columns + 1) for _ in range(rows + 1)]
    for i in range(rows - 1, -1, -1):
        for j in range(columns - 1, -1, -1):
            if left[i] == right[j]:
                table[i][j] = 1 + table[i + 1][j + 1]
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    pairs = []
    i = j = 0
    while i < rows and j < columns:
        if left[i] == right[j] and table[i][j] == 1 + table[i + 1][j + 1]:
            pairs.append((i, j))
            i += 1
            j += 1
        elif table[i][j + 1] >= table[i + 1][j]:
            j += 1
        else:
            i += 1
    return pairs


def _pair_sections(parser_sections: list[PaperSection], reference_sections: list[PaperSection]) -> list[SectionPair]:
    """Prefer exact headings in order, then pair remaining title occurrences."""
    pairs: list[SectionPair] = []
    used_parser: set[int] = set()
    used_reference: set[int] = set()

    for i, j in _lcs_pairs([s.name for s in parser_sections], [s.name for s in reference_sections]):
        pairs.append(SectionPair(i, j, "exact"))
        used_parser.add(i)
        used_reference.add(j)

    for key, match_type in ((lambda name: name, "exact"), (normalize_title, "normalized")):
        reference_by_title: dict[str, list[int]] = defaultdict(list)
        for j, section in enumerate(reference_sections):
            if j not in used_reference:
                reference_by_title[key(section.name)].append(j)
        for i, section in enumerate(parser_sections):
            if i in used_parser:
                continue
            candidates = reference_by_title.get(key(section.name), [])
            if candidates:
                j = min(candidates, key=lambda value: (abs(value - i), value))
                candidates.remove(j)
                pairs.append(SectionPair(i, j, match_type))
                used_parser.add(i)
                used_reference.add(j)

    pairs.extend(SectionPair(i, None, "parser_only") for i in range(len(parser_sections)) if i not in used_parser)
    pairs.extend(SectionPair(None, j, "reference_only") for j in range(len(reference_sections)) if j not in used_reference)
    pairs.sort(key=lambda pair: (
        pair.parser_index if pair.parser_index is not None else len(parser_sections) + (pair.reference_index or 0),
        pair.reference_index if pair.reference_index is not None else len(reference_sections),
    ))
    return pairs


def _visible_text(markdown: str) -> str:
    from markdown_it import MarkdownIt

    parser = _VisibleTextParser()
    parser.feed(MarkdownIt().enable("table").render(markdown))
    parser.close()
    return unicodedata.normalize("NFC", " ".join("".join(parser.parts).split()))


def _error_counts(parser_text: str, reference_text: str) -> ErrorCounts:
    try:
        from rapidfuzz.distance import Levenshtein
    except ImportError as exc:
        raise RuntimeError("Text scoring requires RapidFuzz. Install the paper-claims-lite extra.") from exc

    hypothesis = _visible_text(parser_text)
    reference = _visible_text(reference_text)
    hypothesis_words = WORD_RE.findall(hypothesis)
    reference_words = WORD_RE.findall(reference)
    return ErrorCounts(
        word_edits=Levenshtein.distance(hypothesis_words, reference_words),
        reference_words=len(reference_words),
        char_edits=Levenshtein.distance(hypothesis, reference),
        reference_chars=len(reference),
        parser_words=len(hypothesis_words),
    )


def _rate(value: float | None) -> str:
    return f"{value:.2%}" if value is not None else "n/a"


def _macro_rate(group: list[dict], key: str, metric: str) -> float | None:
    values = [getattr(result[key], metric) for result in group]
    defined = [value for value in values if value is not None]
    return sum(defined) / len(defined) if defined else None


def _heading_f1(parser_count: int, reference_count: int, matches: int) -> float | None:
    if not parser_count and not reference_count:
        return None
    return 2 * matches / (parser_count + reference_count)


def _load_document(path: Path, parser: MarkdownSectionParser) -> Document:
    raw = path.read_bytes()
    markdown = clean_markdown(raw.decode("utf-8"))
    try:
        sections = parser.parse(markdown)
    except SectionParsingError as exc:
        if "no usable headings" not in str(exc):
            raise RuntimeError(f"Could not parse {path}: {exc}") from exc
        sections = []
    return Document(path, hashlib.sha256(raw).hexdigest(), markdown, sections)


def _artifact_heading_count(sections: list[PaperSection]) -> int:
    """Count Cloudflare-style wrapper headings only when the wrapper is present."""
    if not sections or sections[0].name.casefold() != "document.pdf":
        return 0
    return sum(bool(ARTIFACT_HEADING_RE.fullmatch(section.name)) for section in sections)


def _document_result(document_id: str, parser_name: str, reference_name: str,
                     parser_doc: Document, reference_doc: Document) -> dict:
    parser_sections = parser_doc.sections
    reference_sections = reference_doc.sections
    exact_lcs = _lcs_pairs([s.name for s in parser_sections], [s.name for s in reference_sections])
    normalized_lcs = _lcs_pairs(
        [normalize_title(s.name) for s in parser_sections],
        [normalize_title(s.name) for s in reference_sections],
    )
    pairs = _pair_sections(parser_sections, reference_sections)
    exact = sum(pair.match_type == "exact" for pair in pairs)
    normalized = sum(pair.match_type in {"exact", "normalized"} for pair in pairs)
    body_totals = ErrorCounts()
    exact_body_pairs = scored_body_pairs = empty_reference_pairs = 0
    numbering_diffs = level_diffs = 0
    rows = []
    for pair in pairs:
        left = parser_sections[pair.parser_index] if pair.parser_index is not None else None
        right = reference_sections[pair.reference_index] if pair.reference_index is not None else None
        matched = pair.match_type in {"exact", "normalized"}
        numbering_differs = bool(matched and left and right and left.heading_meta.numbering != right.heading_meta.numbering)
        level_differs = bool(matched and left and right and left.heading_meta.level != right.heading_meta.level)
        numbering_diffs += numbering_differs
        level_diffs += level_differs

        body = None
        if pair.match_type == "exact" and left is not None and right is not None:
            body = _error_counts(left.text, right.text)
            exact_body_pairs += 1
            if not body.reference_chars:
                empty_reference_pairs += 1
            else:
                scored_body_pairs += 1
            body_totals = body_totals.add(body, skip_empty_reference=True)

        rows.append({
            "document_id": document_id, "parser": parser_name, "reference": reference_name,
            "match_type": pair.match_type,
            "parser_section_index": pair.parser_index + 1 if pair.parser_index is not None else "",
            "reference_section_index": pair.reference_index + 1 if pair.reference_index is not None else "",
            "parser_section_name": left.name if left else "",
            "reference_section_name": right.name if right else "",
            "parser_numbering": left.heading_meta.numbering or "" if left else "",
            "reference_numbering": right.heading_meta.numbering or "" if right else "",
            "numbering_differs": numbering_differs if matched else "",
            "parser_heading_level": left.heading_meta.level if left else "",
            "reference_heading_level": right.heading_meta.level if right else "",
            "heading_level_differs": level_differs if matched else "",
            "parser_word_count": body.parser_words if body else "",
            "reference_word_count": body.reference_words if body else "",
            "word_edit_distance": body.word_edits if body else "",
            "wer": body.wer if body and body.wer is not None else "",
            "character_edit_distance": body.char_edits if body else "",
            "reference_character_count": body.reference_chars if body else "",
            "cer": body.cer if body and body.cer is not None else "",
        })

    return {
        "document_id": document_id, "parser": parser_name, "reference": reference_name,
        "parser_file": parser_doc.path, "reference_file": reference_doc.path,
        "parser_sha256": parser_doc.sha256, "reference_sha256": reference_doc.sha256,
        "parser_sections": len(parser_sections), "reference_sections": len(reference_sections),
        "exact_titles": exact, "normalized_titles": normalized,
        "exact_heading_f1": _heading_f1(len(parser_sections), len(reference_sections), exact),
        "normalized_heading_f1": _heading_f1(len(parser_sections), len(reference_sections), normalized),
        "exact_order_lcs": len(exact_lcs), "normalized_order_lcs": len(normalized_lcs),
        "numbering_diffs": numbering_diffs, "level_diffs": level_diffs,
        "exact_body_pairs": exact_body_pairs, "scored_body_pairs": scored_body_pairs,
        "empty_reference_body_pairs": empty_reference_pairs,
        "body_totals": body_totals,
        "whole": _error_counts(parser_doc.markdown, reference_doc.markdown),
        "unmatched_parser": len(parser_sections) - normalized,
        "unmatched_reference": len(reference_sections) - normalized,
        "artifact_headings_parser": _artifact_heading_count(parser_sections),
        "artifact_headings_reference": _artifact_heading_count(reference_sections),
        "rows": rows,
    }


def _summary_row(result: dict, root: Path) -> dict:
    row = {field: result[field] for field in SUMMARY_FIELDS if field in result}
    row.update({
        "parser_file": result["parser_file"].relative_to(root),
        "reference_file": result["reference_file"].relative_to(root),
        "body_wer": result["body_totals"].wer,
        "body_cer": result["body_totals"].cer,
        "whole_wer": result["whole"].wer,
        "whole_cer": result["whole"].cer,
    })
    return row


def _aggregate(group: list[dict]) -> dict:
    body = ErrorCounts()
    whole = ErrorCounts()
    for result in group:
        body = body.add(result["body_totals"])
        whole = whole.add(result["whole"])
    totals = {field: sum(result[field] for result in group) for field in (
        "parser_sections", "reference_sections", "exact_titles", "normalized_titles",
        "exact_order_lcs", "normalized_order_lcs", "numbering_diffs", "level_diffs",
        "exact_body_pairs", "scored_body_pairs", "empty_reference_body_pairs",
        "unmatched_parser", "unmatched_reference",
    )}
    totals["exact_heading_f1"] = _heading_f1(totals["parser_sections"], totals["reference_sections"], totals["exact_titles"])
    totals["normalized_heading_f1"] = _heading_f1(totals["parser_sections"], totals["reference_sections"], totals["normalized_titles"])
    totals["body_totals"] = body
    totals["whole"] = whole
    return totals


def _make_report(results: list[dict], parsers: tuple[str, ...], root: Path) -> str:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    artifact_counts: dict[str, int] = defaultdict(int)
    for result in results:
        groups[(result["parser"], result["reference"])].append(result)
        artifact_counts[result["parser"]] = max(artifact_counts[result["parser"]], result["artifact_headings_parser"])
        artifact_counts[result["reference"]] = max(artifact_counts[result["reference"]], result["artifact_headings_reference"])

    lines = [
        "# PDF parser comparison", "",
        f"Documents: **{len({r['document_id'] for r in results})}**. Parsers: **{', '.join(parsers)}**. "
        f"Pairwise comparisons: **{len(groups)}**.", "",
        "These numbers measure agreement between parser outputs, not accuracy. The right-hand parser in each pair "
        "is only the denominator for WER and CER; no output has been verified against the PDF. "
        "The input Markdown and PDF files are not changed.", "",
        "OSA's `MarkdownSectionParser` supplies sections. The script removes chunk comments, `<file>` wrapper "
        "lines, and standalone integer lines from comparison copies. Title matches are one-to-one: exact "
        "names first, then casefolded whitespace-normalized names. Exact matches in the same order are paired "
        "first. Heading F1 is `2 × matched titles / (parser sections + reference sections)`. "
        "Order counts use a longest common subsequence of heading titles.", "",
        "Body WER/CER compare rendered text between headings for **exact-title pairs only**. "
        "Empty reference bodies and unmatched or normalized-only headings are excluded from pooled body rates. "
        "Whole-document WER/CER compare all rendered text, including heading text. Rates may exceed 100% "
        "when the parser inserts much more text than the reference. Word edits use Unicode word tokens; "
        "character edits use NFC normalization and collapsed whitespace.", "",
    ]
    for parser, count in sorted(artifact_counts.items()):
        if count:
            lines.append(
                f"- **{parser}** has up to {count} document metadata or page headings in one paper. "
                "OSA counts them as sections; inspect the heading rows before interpreting its heading F1."
            )
    if any(artifact_counts.values()):
        lines.append("")

    lines.extend([
        "## Overall by parser pair", "",
        "| Parser → reference | Sections | Exact / normalized titles | Heading F1 exact / normalized | "
        "Exact body pairs scored | Pooled body WER / CER | Whole text WER / CER |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for (parser, reference), group in groups.items():
        total = _aggregate(group)
        lines.append(
            f"| {parser} → {reference} | {total['parser_sections']} / {total['reference_sections']} | "
            f"{total['exact_titles']} / {total['normalized_titles']} | "
            f"{_rate(total['exact_heading_f1'])} / {_rate(total['normalized_heading_f1'])} | "
            f"{total['scored_body_pairs']} / {total['exact_body_pairs']} | "
            f"{_rate(total['body_totals'].wer)} / {_rate(total['body_totals'].cer)} | "
            f"{_rate(total['whole'].wer)} / {_rate(total['whole'].cer)} |"
        )
    lines.extend([
        "", "Pooled rates weight longer papers more. These macro rates give each paper equal weight:", "",
        "| Parser → reference | Mean body WER / CER | Mean whole WER / CER |",
        "|---|---:|---:|",
    ])
    for (parser, reference), group in groups.items():
        lines.append(
            f"| {parser} → {reference} | "
            f"{_rate(_macro_rate(group, 'body_totals', 'wer'))} / "
            f"{_rate(_macro_rate(group, 'body_totals', 'cer'))} | "
            f"{_rate(_macro_rate(group, 'whole', 'wer'))} / "
            f"{_rate(_macro_rate(group, 'whole', 'cer'))} |"
        )
    lines.extend(["", "## Per document", "",
        "| Document | Parser → reference | Sections | Exact / normalized titles | Exact order LCS | "
        "Unmatched parser / reference | Body WER / CER | Whole WER / CER |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for result in results:
        body = result["body_totals"]
        whole = result["whole"]
        lines.append(
            f"| {result['document_id']} | {result['parser']} → {result['reference']} | "
            f"{result['parser_sections']} / {result['reference_sections']} | "
            f"{result['exact_titles']} / {result['normalized_titles']} | {result['exact_order_lcs']} | "
            f"{result['unmatched_parser']} / {result['unmatched_reference']} | "
            f"{_rate(body.wer)} / {_rate(body.cer)} | {_rate(whole.wer)} / {_rate(whole.cer)} |"
        )
    lines.extend(["", "## Files", "",
        "`summary.csv` has one row per paper and parser pair, including PDF and Markdown SHA-256 hashes "
        "and metric counts. "
        "`sections.csv` has matched and unmatched heading rows with body edit counts. "
        f"Both are in `{root.name}/`.", "",
    ])
    return "\n".join(lines)


def _parser_pairs(parsers: tuple[str, ...]) -> list[tuple[str, str]]:
    pairs = []
    for first, second in itertools.combinations(parsers, 2):
        pairs.append((second, first) if first == "marker" else (first, second))
    return pairs


def _source_path(directory: Path, parser: str) -> Path:
    path = directory / f"{parser}.md"
    if parser == "marker" and not path.is_file():
        legacy = directory / "thesis.md"
        if legacy.is_file():
            return legacy
    return path


def compare(root: Path, parsers: tuple[str, ...] = DEFAULT_PARSERS) -> list[dict]:
    root = root.resolve()
    if len(parsers) < 2 or len(parsers) != len(set(parsers)):
        raise ValueError("Select at least two distinct parsers")
    if any(not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name) for name in parsers):
        raise ValueError("Parser names must use lowercase letters, digits, and hyphens")
    if not root.is_dir():
        raise ValueError(f"Comparison folder not found: {root}")
    directories = sorted(
        directory for directory in root.iterdir()
        if directory.is_dir() and any(_source_path(directory, name).is_file() for name in parsers)
    )
    if not directories:
        raise ValueError(f"No document folders with parser Markdown found in {root}")

    section_parser = MarkdownSectionParser()
    results = []
    for directory in directories:
        pdf_path = directory / "thesis.pdf"
        pdf_sha256 = hashlib.sha256(pdf_path.read_bytes()).hexdigest() if pdf_path.is_file() else ""
        paths = {name: _source_path(directory, name) for name in parsers}
        missing = [path.name for path in paths.values() if not path.is_file()]
        if missing:
            raise ValueError(f"Missing parser output in {directory}: {', '.join(missing)}")
        loaded = {name: _load_document(path, section_parser) for name, path in paths.items()}
        for parser_name, reference_name in _parser_pairs(parsers):
            result = _document_result(
                directory.name, parser_name, reference_name,
                loaded[parser_name], loaded[reference_name],
            )
            result["pdf_file"] = pdf_path.relative_to(root) if pdf_sha256 else ""
            result["pdf_sha256"] = pdf_sha256
            results.append(result)

    with (root / "sections.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=SECTION_FIELDS)
        writer.writeheader()
        for result in results:
            writer.writerows(result["rows"])
    with (root / "summary.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(_summary_row(result, root) for result in results)
    (root / "comparison.md").write_text(_make_report(results, parsers, root), encoding="utf-8")
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parent / "marker-vs-ocr-vs-mistral",
        help="Folder containing one subfolder per PDF with parser Markdown files.",
    )
    parser.add_argument(
        "--parsers", nargs="+", default=DEFAULT_PARSERS, metavar="NAME",
        help="Markdown basenames to compare (default: marker mistral-ocr cloudflare-ai ocr).",
    )
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        results = compare(args.root, tuple(args.parsers))
    except Exception as exc:
        print(f"Comparison failed: {exc}", file=sys.stderr)
        return 2
    print(
        f"Compared {len({r['document_id'] for r in results})} documents across "
        f"{len(_parser_pairs(tuple(args.parsers)))} parser pairs. "
        f"Wrote {args.root / 'comparison.md'}, summary.csv, and sections.csv."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
