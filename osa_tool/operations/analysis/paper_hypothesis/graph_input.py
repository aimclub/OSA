"""Section views over the existing paper_parsing graph, without PDF dependencies."""

from __future__ import annotations

import re
from typing import Any

from .models import SectionDecision, SectionFilter, SectionRole, SourceCoverage

_ROLES: list[tuple[SectionRole, str]] = [
    ("references", r"references|bibliography|литератур|список.*источник"),
    ("acknowledgments", r"acknowledg|благодарност"),
    ("metadata", r"article info|информация о статье|keywords|ключевые слова"),
    ("abstract", r"abstract|аннотаци|резюме"),
    ("introduction", r"introduction|введение"),
    ("discussion", r"discussion|обсуждени|limitations|ограничени|\bconsiderations?\b"),
    ("conclusion", r"conclusion|заключени|выводы"),
    ("related_work", r"related work|background|literature review|обзор"),
    (
        "method",
        r"method|approach|architectur|algorithm|implementation|ontolog|dataset (?:creation|construction)|"
        r"\bpublishing\b|\b(?:main )?contributions?\b|онтолог|метод|архитектур|алгоритм",
    ),
    ("results", r"result|experiment|evaluation|benchmark|testbed|результат|эксперимент"),
]
_NUMBER = re.compile(r"^\s*(\d+(?:\.\d+)*|[IVXLCDM]+|[A-Z])(?:[.)]|\s)\s*", re.I)
_BIBLIOGRAPHY = re.compile(r"(?im)^\s*(?:references|bibliography|литература|список литературы)\s*[:.]?\s*$")


def _bibliography_block(text: str) -> bool:
    """Detect reference lists whose heading was lost by layout recognition."""
    if not re.match(r"^\s*\d+[.)]\s+", text):
        return False
    entries = re.findall(r"(?m)^\s*\d+[.)]\s+(.+)$", text)
    dated = sum(bool(re.search(r"\b(?:19|20)\d{2}\b", entry)) for entry in entries)
    markers = len(re.findall(r"doi\s*:|arxiv\s*:|https?://doi\.|\s//\s", text, re.I))
    return len(entries) >= 2 and dated >= 2 and markers >= 2


def section_role(heading: str) -> SectionRole:
    # Mixed headings such as Discussion and Limitations remain eligible.
    for role, pattern in _ROLES:
        if re.search(pattern, heading, re.I):
            return role
    return "unknown"


def index_graph(graph: dict[str, Any]) -> dict[str, dict[str, Any]]:
    if not isinstance(graph.get("nodes"), list) or not isinstance(graph.get("edges"), list):
        raise ValueError("Document graph must contain nodes and edges lists")
    nodes: dict[str, dict[str, Any]] = {}
    for node in graph["nodes"]:
        node_id = node.get("node_id")
        if not isinstance(node_id, str) or not node_id or node_id in nodes:
            raise ValueError("Graph node IDs must be nonempty and unique")
        nodes[node_id] = node
    for edge in graph["edges"]:
        if edge.get("source") not in nodes or edge.get("target") not in nodes:
            raise ValueError("Graph edge references an unknown node")
    return nodes


def _selection(
    node_id: str, heading: str, role: SectionRole, options: SectionFilter, parent: SectionDecision | None = None
) -> tuple[bool, bool]:
    excluded = (
        node_id in options.exclude_ids
        or role in options.exclude_roles
        or any(re.search(p, heading, re.I) for p in options.exclude_heading_patterns)
        or (parent is not None and parent.reason == "excluded" and options.include_descendants)
    )
    selected = not excluded and (
        node_id in options.include_ids
        or role in options.include_roles
        or any(re.search(p, heading, re.I) for p in options.include_heading_patterns)
        or (parent is not None and parent.selected and options.include_descendants)
        or (role == "unknown" and options.unknown_section_policy == "retain")
    )
    return selected, excluded


def select_sections(
    graph: dict[str, Any], options: SectionFilter
) -> tuple[list[SectionDecision], dict[str, dict[str, Any]], list[str]]:
    nodes = index_graph(graph)
    ordered = sorted(
        (n for n in nodes.values() if n.get("node_type") == "element" and not n.get("ignore")),
        key=lambda n: (n.get("reading_rank", 0), n["node_id"]),
    )
    membership: dict[str, list[str]] = {}
    for edge in graph["edges"]:
        if edge.get("edge_type") == "section_member":
            membership.setdefault(edge["source"], []).append(edge["target"])
    decisions: list[SectionDecision] = []
    diagnostics: list[str] = []
    assigned: set[str] = set()
    numbered: dict[str, SectionDecision] = {}
    for node in ordered:
        if node.get("name") != "title":
            continue
        node_id = node["node_id"]
        heading = str(node.get("text") or "").strip()
        role = section_role(heading)
        number = _NUMBER.match(heading)
        numbering = number.group(1) if number else ""
        parent = None
        if "." in numbering:
            parent = numbered.get(numbering.rsplit(".", 1)[0])
        if parent and role == "unknown" and options.include_descendants:
            role = parent.role
        selected, excluded = _selection(node_id, heading, role, options, parent)
        members = list(
            dict.fromkeys(
                ident
                for ident in membership.get(node_id, [])
                if nodes[ident].get("node_type") == "element" and not nodes[ident].get("ignore")
            )
        )
        members.sort(key=lambda ident: (nodes[ident].get("reading_rank", 0), ident))
        assigned.update(members)
        decision = SectionDecision(
            section_id=node_id,
            heading=heading,
            role=role,
            node_ids=members,
            selected=selected,
            reason=(
                "excluded"
                if excluded
                else "included" if selected else "unclassified" if role == "unknown" else "role_not_selected"
            ),
        )
        decisions.append(decision)
        if numbering:
            numbered[numbering] = decision
        if not members:
            diagnostics.append(f"empty_section:{node_id}")
        if role == "unknown" and options.unknown_section_policy == "report":
            diagnostics.append(f"unknown_section:{node_id}")
    orphans = [n["node_id"] for n in ordered if n.get("name") == "plain text" and n["node_id"] not in assigned]
    if orphans:
        selected, excluded = _selection("__unassigned__", "", "unknown", options)
        decisions.append(
            SectionDecision(
                section_id="__unassigned__",
                heading="",
                role="unknown",
                node_ids=orphans,
                selected=selected,
                reason="excluded" if excluded else "included" if selected else "unassigned",
            )
        )
        diagnostics.extend(f"unassigned_node:{ident}" for ident in orphans)
    known_ids = {d.section_id for d in decisions}
    invalid_ids = set(options.include_ids + options.exclude_ids) - known_ids
    if invalid_ids:
        raise ValueError(f"Unknown section IDs: {sorted(invalid_ids)}")
    return decisions, nodes, diagnostics


def source_chunks(
    decisions: list[SectionDecision], nodes: dict[str, dict[str, Any]], *, max_chars: int
) -> tuple[list[dict[str, Any]], list[str]]:
    """Keep source offsets exact; trim detected bibliography tails without mutating nodes."""
    chunks: list[dict[str, Any]] = []
    diagnostics: list[str] = []
    seen: set[str] = set()
    for section in decisions:
        if not section.selected:
            continue
        for node_id in section.node_ids:
            if node_id in seen:
                continue
            seen.add(node_id)
            node = nodes[node_id]
            # Figures may have both OCR text and a generated visual description.
            for field in ("text", "description"):
                if field == "description" and node.get("name") not in {"figure", "table", "isolate_formula"}:
                    continue
                text = node.get(field)
                if not isinstance(text, str) or not text.strip():
                    continue
                boundary = _BIBLIOGRAPHY.search(text)
                if boundary:
                    text = text[: boundary.start()]
                    diagnostics.append(f"bibliography_tail_removed:{node_id}:{field}")
                if _bibliography_block(text):
                    diagnostics.append(f"bibliography_block_removed:{node_id}:{field}")
                    continue
                overlap = min(128, max_chars // 4)
                for start in range(0, len(text), max_chars - overlap):
                    end = min(len(text), start + max_chars)
                    if not text[start:end].strip():
                        continue
                    chunks.append(
                        dict(
                            node_id=node_id,
                            field=field,
                            start=start,
                            end=end,
                            text=text[start:end],
                            section_id=section.section_id,
                            section_role=section.role,
                            heading=section.heading,
                            page_num=node.get("page_num"),
                        )
                    )
    return chunks, diagnostics


def source_coverage(
    decisions: list[SectionDecision], nodes: dict[str, dict[str, Any]], selected_chunks: list[dict[str, Any]]
) -> SourceCoverage:
    """Measure graph-field coverage, counting overlapping chunks/claims only once.

    References, acknowledgments and metadata are outside the denominator unless
    explicitly selected. This measures readable graph content, not PDF completeness.
    """
    all_sections = [
        section.model_copy(update={"selected": True})
        for section in decisions
        if section.selected or section.role not in {"references", "acknowledgments", "metadata"}
    ]
    available, _ = source_chunks(all_sections, nodes, max_chars=2**63 - 1)

    def lengths(chunks: list[dict]) -> dict[tuple[str, str], int]:
        intervals: dict[tuple[str, str], list[tuple[int, int]]] = {}
        for chunk in chunks:
            intervals.setdefault((chunk["node_id"], chunk["field"]), []).append((chunk["start"], chunk["end"]))
        result = {}
        for key, spans in intervals.items():
            total, previous_end = 0, 0
            for start, end in sorted(spans):
                total += max(0, end - max(start, previous_end))
                previous_end = max(previous_end, end)
            result[key] = total
        return result

    selected_lengths = lengths(selected_chunks)
    available_lengths = lengths(available)
    selected_count = sum(selected_lengths.values())
    available_count = sum(available_lengths.values())
    omitted = {
        chunk["section_id"]
        for chunk in available
        if selected_lengths.get((chunk["node_id"], chunk["field"]), 0)
        < available_lengths[(chunk["node_id"], chunk["field"])]
    }
    return SourceCoverage(
        status="none" if not selected_count else "complete" if selected_count == available_count else "partial",
        available_characters=available_count,
        selected_characters=selected_count,
        omitted_section_ids=[section.section_id for section in decisions if section.section_id in omitted],
    )
