"""Graph-backed hypothesis extraction and construction, independent of verification."""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol, TypeVar

from pydantic import BaseModel, TypeAdapter

from osa_tool.operations.analysis.artifacts import StageReportMetadata, model_provenance, write_stage_report
from osa_tool.operations.analysis.repository_validation.paper_parsing.models import PaperParsingResult
from osa_tool.utils.prompts_builder import PromptLoader

from .graph_input import select_sections, source_chunks, source_coverage
from .models import (
    ClaimLink,
    GroundedProposition,
    Hypothesis,
    HypothesisOptions,
    HypothesisResult,
    Proposition,
    PropositionGroup,
    RejectedCandidate,
)

T = TypeVar("T", bound=BaseModel)
_REPAIR_CHARS = 600
_REPAIR_TOKENS = 256


class AsyncModelHandler(Protocol):
    async def async_request(self, prompt: str, system_message: str | None = None) -> str: ...


class HypothesisExtractionError(RuntimeError):
    """A request, response, or input bound prevented a complete extraction."""


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _hash(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


class PaperHypothesisPipeline:
    """Consume a PaperParsingResult or saved graph with an injected OSA async handler.

    No layout model, PDF conversion, repository access, or scientific verification
    is performed. A saved graph is sufficient; document.md is not required.
    """

    def __init__(self, handler: AsyncModelHandler, *, prompts: PromptLoader | None = None) -> None:
        self.handler = handler
        self.prompts = prompts or PromptLoader()

    def _fits(self, prompt: str, system: str, options: HypothesisOptions, *, reserve_repair: bool = False) -> bool:
        reserve_repair = reserve_repair and options.max_retries > 1
        if len(prompt) + len(system) + (_REPAIR_CHARS if reserve_repair else 0) > options.max_input_chars:
            return False
        settings = getattr(self.handler, "model_settings", None)
        window = getattr(settings, "context_window", None)
        output = getattr(settings, "max_tokens", None)
        if isinstance(window, int) and isinstance(output, int):
            from osa_tool.utils.token_counter import count_tokens

            return count_tokens(
                prompt + "\n" + system, getattr(settings, "encoder", "cl100k_base")
            ) <= window - output - 256 - (_REPAIR_TOKENS if reserve_repair else 0)
        return True

    def _repair_feedback(self, error: Exception) -> str:
        detail = str(error)[:500]
        settings = getattr(self.handler, "model_settings", None)
        while True:
            feedback = "\nValidation error: " + detail + "\nReturn a corrected JSON array."
            if not isinstance(getattr(settings, "context_window", None), int):
                return feedback
            from osa_tool.utils.token_counter import count_tokens

            # Leave a few tokens for changes at the prompt/feedback boundary.
            if count_tokens(feedback, getattr(settings, "encoder", "cl100k_base")) <= _REPAIR_TOKENS - 8:
                return feedback
            detail = detail[: len(detail) // 2]

    @staticmethod
    def _parse_response(raw: str) -> Any:
        # Do not repair truncated roots or search inside them: a nested [] can
        # otherwise masquerade as a complete, successful empty extraction.
        text = raw.strip()
        fence = re.fullmatch(r"```(?:json)?\s*\n(.*?)\n?```", text, flags=re.DOTALL | re.IGNORECASE)
        if fence:
            text = fence.group(1).strip()
        return json.loads(text)

    async def _request(
        self,
        payload: Any,
        system: str,
        model: type[T],
        options: HypothesisOptions,
        validate: Callable[[list[T]], None],
    ) -> list[T]:
        original = _json(payload)
        prompt = original
        adapter = TypeAdapter(list[model])
        last_error: Exception | None = None
        for attempt in range(options.max_retries):
            if not self._fits(prompt, system, options, reserve_repair=attempt == 0):
                raise HypothesisExtractionError(
                    "Request exceeds input budget; reduce batch size or increase max_input_chars"
                )
            try:
                raw = await self.handler.async_request(prompt, system)
            except Exception as exc:
                raise HypothesisExtractionError(
                    f"Hypothesis model request failed ({type(exc).__name__}): {exc}"
                ) from exc
            try:
                items = adapter.validate_python(self._parse_response(str(raw)))
                validate(items)
                return items
            except (ValueError, TypeError) as exc:
                last_error = exc
                if attempt + 1 == options.max_retries:
                    break
                # Keep the original bounded input; never feed a potentially huge
                # invalid response back to the model or truncate source evidence.
                prompt = original + self._repair_feedback(exc)
                if not self._fits(prompt, system, options):
                    raise HypothesisExtractionError(f"No room for response repair: {exc}") from exc
        raise HypothesisExtractionError(
            f"Invalid hypothesis response after {options.max_retries} attempts: {last_error}"
        )

    def _extraction_payload(
        self, chunks: list[dict], claims: list[dict], options: HypothesisOptions, system: str
    ) -> dict:
        context = []
        for claim in claims:
            spans = []
            for index, chunk in enumerate(chunks):
                for match in claim["matches"]:
                    start, end = max(chunk["start"], match["start"]), min(chunk["end"], match["end"])
                    if chunk["node_id"] == match["node_id"] and chunk["field"] == match["field"] and start < end:
                        span = {"source_index": index, "start": start, "end": end}
                        if span not in spans:
                            spans.append(span)
            if spans:
                # Quote text already exists in sources. References keep long
                # claim quotes splittable without duplicating them in context.
                context.append({"claim_id": claim["claim_id"], "claim": claim["claim"], "source_spans": spans})
        payload = {
            "sources": chunks,
            "claims": [],
            "claim_context_omitted_count": len(context),
            "construction_filter": options.construction.model_dump(mode="json"),
        }
        # Claims are optional context, even in claims mode (whose source text is
        # already restricted to matched quotes). Never sacrifice source evidence
        # to an oversized claim summary or an unbounded number of matching claims.
        for claim in context:
            proposal = {
                **payload,
                "claims": [*payload["claims"], claim],
                "claim_context_omitted_count": payload["claim_context_omitted_count"] - 1,
            }
            if self._fits(_json(proposal), system, options, reserve_repair=True):
                payload = proposal
        return payload

    def _batches(
        self,
        chunks: list[dict],
        claims: list[dict],
        system: str,
        options: HypothesisOptions,
    ) -> list[list[dict]]:
        batches: list[list[dict]] = []
        current: list[dict] = []
        pending = list(chunks)
        while pending:
            chunk = pending.pop(0)
            payload = self._extraction_payload([*current, chunk], claims, options, system)
            # Reserve room for response validation feedback.
            if self._fits(_json(payload), system, options, reserve_repair=True):
                current.append(chunk)
            elif current:
                batches.append(current)
                current = []
                pending.insert(0, chunk)
            elif len(chunk["text"]) > 128:
                midpoint = len(chunk["text"]) // 2
                # Character slices preserve exact Unicode offsets. Overlap avoids
                # losing propositions at a split; exact duplicates merge later.
                overlap = min(128, midpoint // 4)
                cut = chunk["start"] + midpoint
                left = {**chunk, "end": cut + overlap, "text": chunk["text"][: midpoint + overlap]}
                right = {**chunk, "start": cut - overlap, "text": chunk["text"][midpoint - overlap :]}
                pending[0:0] = [left, right]
            else:
                raise HypothesisExtractionError("Source metadata or claim context cannot fit the model input budget")
        if current:
            batches.append(current)
        return batches

    @staticmethod
    def _align_claims(
        raw_claims: list[dict],
        chunks: list[dict],
        source: str,
    ) -> tuple[list[dict], list[str]]:
        aligned: list[dict] = []
        unmatched: list[str] = []
        seen: set[str] = set()
        for claim in raw_claims:
            claim_id = claim.get("claim_id")
            if not isinstance(claim_id, str) or not claim_id.strip() or claim_id in seen:
                raise ValueError("Claims must have unique, nonblank claim_id values")
            seen.add(claim_id)
            quote = claim.get("original_text")
            matches = []
            if isinstance(quote, str) and quote.strip():
                for chunk in chunks:
                    if chunk["field"] != "text":
                        continue
                    offset = chunk["text"].find(quote)
                    while offset >= 0:
                        matches.append(
                            {
                                **chunk,
                                "start": chunk["start"] + offset,
                                "end": chunk["start"] + offset + len(quote),
                                "text": quote,
                            }
                        )
                        offset = chunk["text"].find(quote, offset + 1)
            if matches:
                aligned.append(
                    dict(
                        claim_id=claim_id,
                        claim=claim.get("claim", ""),
                        original_text=quote,
                        source_artifact=source,
                        node_ids=list(dict.fromkeys(c["node_id"] for c in matches)),
                        matches=matches,
                    )
                )
            else:
                unmatched.append(claim_id)
        return aligned, unmatched

    @staticmethod
    def _validate_spans(items: list[Proposition], chunks: list[dict], claims: list[dict]) -> None:
        invalid_fields: list[str] = []
        for index, item in enumerate(items, 1):
            if item.attribution is None:
                raise ValueError("Each proposition requires contribution attribution (relation and rationale)")
            if item.research_role is None:
                raise ValueError("Each proposition requires a scientific research_role")
            for span in item.source_spans:
                span.offsets_resolved = False
                valid = any(
                    span.node_id == chunk["node_id"]
                    and span.field == chunk["field"]
                    and chunk["start"] <= span.start < span.end <= chunk["end"]
                    and chunk["text"][span.start - chunk["start"] : span.end - chunk["start"]] == span.quote
                    for chunk in chunks
                )
                if not valid:
                    matches: set[tuple[int, int]] = set()
                    for chunk in chunks:
                        if span.node_id != chunk["node_id"] or span.field != chunk["field"]:
                            continue
                        offset = chunk["text"].find(span.quote)
                        while offset >= 0:
                            start = chunk["start"] + offset
                            matches.add((start, start + len(span.quote)))
                            offset = chunk["text"].find(span.quote, offset + 1)
                    if len(matches) != 1:
                        raise ValueError(
                            f"Source span does not match supplied evidence or quote is ambiguous: "
                            f"{span.node_id}:{span.start}:{span.end}"
                        )
                    span.start, span.end = matches.pop()
                    span.offsets_resolved = True
            if item.origin == "explicit" and any(span.field == "description" for span in item.source_spans):
                raise ValueError("Generated descriptions require synthesized origin")
            if item.claim_synthesis is not None:
                PaperHypothesisPipeline._validate_claim_synthesis(item, chunks, claims)
            quotes = "\n".join(span.quote for span in item.source_spans).casefold()
            for name in ("metric", "acceptance_criterion"):
                value = getattr(item.operationalization, name)
                if value is not None and (not value.strip() or value.casefold() not in quotes):
                    invalid_fields.append(f"Invalid {name}={value[:60]!r} (proposition {index})")
        if invalid_fields:
            raise ValueError(
                "Metrics and acceptance criteria must be copied from cited source spans or null. "
                + "; ".join(invalid_fields)
                + ". Cite supporting verbatim spans or set these fields to null."
            )

    @staticmethod
    def _validate_claim_synthesis(item: Proposition, chunks: list[dict], claims: list[dict]) -> None:
        premises = item.claim_synthesis.premises
        if item.origin != "synthesized" or len({p.claim_id for p in premises}) != len(premises):
            raise ValueError("Claim synthesis requires synthesized origin and distinct premise claim IDs")
        supplied = {claim["claim_id"]: claim["source_spans"] for claim in claims}
        for premise in premises:
            for ref in supplied.get(premise.claim_id, []):
                chunk = chunks[ref["source_index"]]
                if any(
                    span.field == "text"
                    and span.node_id == chunk["node_id"]
                    and span.quote == premise.quote
                    and ref["start"] <= span.start < span.end <= ref["end"]
                    for span in item.source_spans
                ):
                    break
            else:
                raise ValueError(f"Premise {premise.claim_id} requires a cited paper span within its supplied claim")

    @staticmethod
    def _rejection_reasons(item: GroundedProposition, options: HypothesisOptions) -> list[str]:
        filters = options.construction
        reasons = []
        if item.attribution is None or item.attribution.relation != "paper_contribution":
            reasons.append("not_attributed_to_paper")
        if item.research_role not in {"prediction", "explanation"}:
            reasons.append("not_scientific_hypothesis")
        if not any(span.field == "text" for span in item.source_spans):
            reasons.append("missing_author_text")
        if item.kind not in filters.allowed_kinds:
            reasons.append("kind_not_allowed")
        if item.origin == "synthesized" and not filters.allow_synthesized:
            reasons.append("synthesis_disabled")
        if filters.require_testable_outcome and not item.expected_outcome:
            reasons.append("missing_testable_outcome")
        if filters.require_claim_links and not item.claim_links:
            reasons.append("missing_claim_links")
        return reasons

    async def arun(
        self,
        document: PaperParsingResult | Path | str | dict[str, Any],
        options: HypothesisOptions | None = None,
        *,
        claims_path: Path | str | None = None,
    ) -> HypothesisResult:
        options = options or HypothesisOptions()
        if options.construction.mode == "claims" and claims_path is None:
            raise ValueError("claims construction mode requires claims_path")
        if isinstance(document, PaperParsingResult):
            graph, source = document.graph, str(document.source_path)
        elif isinstance(document, dict):
            graph, source = document, "in_memory_graph"
        else:
            path = Path(document)
            path = path / "graph.json" if path.is_dir() else path
            graph, source = json.loads(path.read_text(encoding="utf-8")), str(path)
        sections, nodes, diagnostics = select_sections(graph, options.sections)
        # Hash scientific document content, excluding incidental image byte data
        # and graph-builder bookkeeping. This works for saved and in-memory graphs.
        fingerprint = {
            "nodes": [
                {
                    k: n[k]
                    for k in (
                        "node_id",
                        "node_type",
                        "name",
                        "text",
                        "description",
                        "page_num",
                        "reading_rank",
                        "ignore",
                    )
                    if k in n
                }
                for n in nodes.values()
            ],
            "edges": graph["edges"],
        }
        chunks, chunk_diagnostics = source_chunks(sections, nodes, max_chars=options.max_input_chars // 2)
        diagnostics.extend(chunk_diagnostics)
        claims_source = str(claims_path) if claims_path is not None else None
        claims_hash = None
        aligned: list[dict] = []
        unmatched: list[str] = []
        if claims_path is not None:
            from osa_tool.operations.analysis.paper_claims.io import load_claims_json

            loaded = load_claims_json(Path(claims_path))
            claims_hash = _hash(loaded.claims)
            # Align against complete selected nodes before request-size splitting.
            full_chunks, _ = source_chunks(sections, nodes, max_chars=2**63 - 1)
            aligned, unmatched = self._align_claims(loaded.claims, full_chunks, claims_source)
        if options.construction.mode == "passages":
            aligned = []
        elif options.construction.mode == "claims":
            chunks = [match for claim in aligned for match in claim["matches"]]
            diagnostics.append("claims_only_source_coverage")
        if unmatched:
            diagnostics.append(f"unmatched_claims:{len(unmatched)}")
        if not chunks:
            diagnostics.append("no_selected_source_content")
        coverage = source_coverage(sections, nodes, chunks)
        if coverage.status != "complete":
            diagnostics.append(f"source_coverage:{coverage.status}")

        reset = getattr(self.handler, "reset_model_provenance", None)
        if callable(reset):
            reset()
        system = self.prompts.get("paper_hypothesis.extraction_system")
        propositions: list[GroundedProposition] = []
        rejected: list[RejectedCandidate] = []
        duplicates: dict[str, GroundedProposition] = {}
        for batch_index, batch in enumerate(self._batches(chunks, aligned, system, options), 1):
            payload = self._extraction_payload(batch, aligned, options, system)
            if payload["claim_context_omitted_count"]:
                diagnostics.append(
                    f"claim_context_omitted:batch_{batch_index}:{payload['claim_context_omitted_count']}"
                )
            items = await self._request(
                payload,
                system,
                Proposition,
                options,
                lambda result, payload=payload: self._validate_spans(result, payload["sources"], payload["claims"]),
            )
            for item in items:
                # Identical structured propositions from overlapping chunks share
                # an ID, but retain every distinct source span.
                key = _json(item.model_dump(mode="json", exclude={"source_spans"}))
                links = []
                for claim in aligned:
                    node_ids = {
                        span.node_id
                        for span in item.source_spans
                        for match in claim["matches"]
                        if span.node_id == match["node_id"]
                        and span.field == match["field"]
                        and span.start < match["end"]
                        and match["start"] < span.end
                    }
                    if node_ids:
                        links.append(
                            ClaimLink(
                                claim_id=claim["claim_id"],
                                source_artifact=claim["source_artifact"],
                                node_ids=sorted(node_ids),
                            )
                        )
                if key in duplicates:
                    previous = duplicates[key]
                    for span in item.source_spans:
                        if span not in previous.source_spans:
                            previous.source_spans.append(span)
                    for link in links:
                        if link not in previous.claim_links:
                            previous.claim_links.append(link)
                    continue
                grounded = GroundedProposition(
                    **item.model_dump(),
                    proposition_id=f"p{len(duplicates) + 1:04d}",
                    claim_links=links,
                )
                duplicates[key] = grounded
                if len(duplicates) > options.max_propositions:
                    raise HypothesisExtractionError(
                        "Proposition limit exceeded; narrow section filters or raise max_propositions"
                    )
        # Apply filters after duplicate provenance has been merged.
        for item in duplicates.values():
            reasons = self._rejection_reasons(item, options)
            if reasons:
                rejected.append(
                    RejectedCandidate(
                        proposition_id=item.proposition_id,
                        statement=item.statement,
                        reasons=reasons,
                        attribution=item.attribution,
                    )
                )
            else:
                propositions.append(item)

        hypotheses = await self._construct(propositions, options) if propositions else []
        resolved = sum(span.offsets_resolved for p in duplicates.values() for span in p.source_spans)
        if resolved:
            diagnostics.append(f"resolved_source_offsets:{resolved}")
        return HypothesisResult(
            source=source,
            document_hash=_hash(fingerprint),
            claims_source=claims_source,
            claims_hash=claims_hash,
            options=options,
            model=model_provenance(self.handler),
            sections=sections,
            propositions=propositions,
            hypotheses=hypotheses,
            rejected_candidates=rejected,
            unmatched_claim_ids=unmatched,
            diagnostics=diagnostics,
            coverage=coverage,
            empty_result_reason=(
                None
                if hypotheses
                else (
                    "no_source_content"
                    if coverage.status == "none"
                    else "incomplete_source_coverage" if coverage.status == "partial" else "no_accepted_propositions"
                )
            ),
        )

    async def _construct(self, propositions: list[GroundedProposition], options: HypothesisOptions) -> list[Hypothesis]:
        if (
            not options.construction.allow_compound
            or not options.construction.allow_synthesized
            or len(propositions) == 1
        ):
            groups = [PropositionGroup(proposition_ids=[p.proposition_id]) for p in propositions]
        else:
            system = self.prompts.get("paper_hypothesis.construction_system")
            payload = {
                "propositions": [
                    p.model_dump(mode="json", exclude={"claim_links"})
                    | {"claim_ids": [c.claim_id for c in p.claim_links]}
                    for p in propositions
                ]
            }
            ids = {p.proposition_id for p in propositions}

            def validate(groups: list[PropositionGroup]) -> None:
                returned = [ident for g in groups for ident in g.proposition_ids]
                if len(returned) != len(set(returned)) or set(returned) != ids:
                    raise ValueError("Construction must partition every supplied proposition exactly once")

            # Fail explicitly rather than silently omit propositions or truncate
            # their conditions. Users can narrow sections or use atomic output.
            groups = await self._request(payload, system, PropositionGroup, options, validate)
        by_id = {p.proposition_id: p for p in propositions}
        hypotheses = []
        for index, group in enumerate(groups, 1):
            members = [by_id[ident] for ident in group.proposition_ids]
            statement = members[0].statement
            if group.composition:
                operator = " ∧ " if group.composition == "all_of" else " ∨ "
                statement = operator.join(f"({member.statement})" for member in members)
            hypotheses.append(
                Hypothesis(
                    **group.model_dump(),
                    statement=statement,
                    hypothesis_id=f"h{index:04d}",
                    origin="synthesized" if group.composition else members[0].origin,
                    subhypotheses=members,
                )
            )
        return hypotheses

    def run(
        self,
        document: PaperParsingResult | Path | str | dict[str, Any],
        options: HypothesisOptions | None = None,
        *,
        claims_path: Path | str | None = None,
    ) -> HypothesisResult:
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.arun(document, options, claims_path=claims_path))
        raise RuntimeError("PaperHypothesisPipeline.run() cannot run inside an active event loop; await arun() instead")

    @staticmethod
    def export(result: HypothesisResult, output_dir: Path | str) -> Path:
        destination = Path(output_dir)
        destination.mkdir(parents=True, exist_ok=True)
        path = destination / "hypotheses.json"
        payload = result.model_dump(mode="json")
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        write_stage_report(
            destination,
            meta=StageReportMetadata(
                source={
                    "paper": {"kind": "document_graph", "path": result.source, "hash": result.document_hash},
                    "claims": {"path": result.claims_source, "hash": result.claims_hash},
                },
                model=result.model,
            ),
            result=payload,
        )
        return path
