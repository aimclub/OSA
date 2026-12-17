from __future__ import annotations

import asyncio
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from osa_tool.operations.analysis.artifacts import (
    ModelProvenance,
    StageReportMetadata,
    model_provenance,
    write_stage_report,
)
from osa_tool.operations.analysis.paper_claims.claim_extractor import AsyncModelHandler
from osa_tool.operations.analysis.paper_claims.io import (
    export_loaded_claims,
    export_section_extraction,
    load_claims_json,
    load_sections_json,
    model_provenance_for_loaded,
)
from osa_tool.operations.analysis.paper_claims.models import (
    ClaimExtractionResult,
    LoadedClaimsArtifact,
    LoadedSectionsArtifact,
    PaperSection,
    PipelineOptions,
    PipelineResult,
)
from osa_tool.operations.analysis.paper_claims.pdf_splitter import PdfChunker
from osa_tool.operations.analysis.paper_claims.section_extractor import extract_claims_from_sections
from osa_tool.operations.analysis.paper_claims.section_parser import MarkdownSectionParser
from osa_tool.utils.logger import logger
from osa_tool.utils.prompts_builder import PromptLoader


class PaperClaimPipeline:
    def __init__(
        self,
        handler: AsyncModelHandler,
        *,
        converter: Any | None = None,
        section_parser: MarkdownSectionParser | None = None,
        prompts: PromptLoader | None = None,
    ) -> None:
        self.handler = handler
        self.converter = converter
        self.section_parser = section_parser or MarkdownSectionParser()
        self.prompts = prompts

    async def arun(
        self,
        pdf_path: Path,
        options: PipelineOptions | None = None,
        *,
        show_progress: bool = True,
    ) -> PipelineResult:
        options = options or PipelineOptions()
        pdf_path = Path(pdf_path)
        logger.info("Paper claims pipeline started for %s", pdf_path)
        if options.extraction_profile == "paper_assertions":
            return await self._extract_paper_assertions(pdf_path, options, show_progress)
        openrouter_converter = None
        if self.converter is None and options.pdf_parser != "marker":
            from osa_tool.operations.analysis.paper_claims.openrouter_converter import OpenRouterDocumentConverter

            # Validate provider configuration before reading/splitting the PDF.
            openrouter_converter = OpenRouterDocumentConverter(self.handler, options.pdf_parser)
        logger.info("Stage 1/4: starting PDF splitting")
        with PdfChunker() as chunker:
            chunks = chunker.split(
                pdf_path,
                pages_per_chunk=options.pages_per_chunk,
                show_progress=show_progress,
            )
            logger.info("Stage 1/4 completed: PDF split into %s chunks", len(chunks))
            logger.info("Stage 2/4: starting PDF conversion")
            if self.converter is not None:
                converted = self.converter.convert(chunks, options.marker, show_progress=show_progress)
            elif options.pdf_parser == "marker":
                from osa_tool.operations.analysis.paper_claims.marker_converter import MarkerDocumentConverter

                marker_options = options.marker.model_copy(
                    update={"force_refresh": options.marker.force_refresh or options.force_parser_refresh}
                )
                converted = MarkerDocumentConverter().convert(chunks, marker_options, show_progress=show_progress)
            else:
                assert openrouter_converter is not None
                converted = await openrouter_converter.convert(
                    chunks,
                    force_refresh=options.force_parser_refresh,
                    show_progress=show_progress,
                )
            if converted.parser is None:
                converted = converted.model_copy(update={"parser": options.pdf_parser})
            converter_name = converted.parser or (
                "injected converter" if self.converter is not None else options.pdf_parser
            )
            logger.info(
                "Stage 2/4 completed: %s conversion finished (cache_hit=%s)",
                converter_name,
                converted.cache_hit,
            )
        logger.info("Stage 3/4: parsing converted Markdown into sections")
        sections = self.section_parser.parse(converted.markdown)
        logger.info("Stage 3/4 completed: parsed %s sections", len(sections))
        model_settings = getattr(self.handler, "model_settings", None)
        configured_model = getattr(model_settings, "model", None)
        logger.info("Stage 4/4: starting claim extraction with model %s", configured_model or "unknown")
        extraction = await self.extract_from_sections(
            sections,
            options,
            source=str(converted.source_path),
            show_progress=show_progress,
        )
        logger.info(
            "Stage 4/4 completed: model=%s; selected_sections=%s; extracted_before_dedup=%s; final_claims=%s",
            extraction.meta.model or "unknown",
            len(extraction.selected_section_ids),
            extraction.meta.step3_input_count,
            len(extraction.claims),
        )
        logger.info("Paper claims pipeline completed for %s", pdf_path)
        return PipelineResult(converted_document=converted, sections=sections, extraction=extraction)

    async def _extract_paper_assertions(self, path, options, show_progress):
        from .claim_coverage_recovery import extract_window, render_pages
        from .claim_extractor import ClaimExtractor
        from .models import ConvertedDocument, HeadingMeta
        from .repository_context import repository_lookup

        # As in section_extractor: remember the configured model before the first request (fallbacks
        # change model_settings.model) and record every model actually used, through deduplication.
        reset_provenance = getattr(self.handler, "reset_model_provenance", None)
        if callable(reset_provenance):
            reset_provenance()
        configured_model = getattr(getattr(self.handler, "model_settings", None), "model", None)
        lookup = repository_lookup(options.contradiction_repository) if options.contradiction_repository else None
        extractor = ClaimExtractor(
            self.handler,
            prompts=self.prompts,
            max_retries=options.max_retries,
            dedup_batch_size=options.dedup_batch_size,
            show_progress=show_progress,
            check_contradictions=options.check_contradictions,
            repository_lookup=lookup,
            review_cross_section_pairs=options.review_cross_section_pairs,
            review_pair_counterevidence=options.review_pair_counterevidence,
            similarity_deduplication=True,
        )
        claims = []
        with TemporaryDirectory(prefix="osa-paper-pages-") as directory:
            pages = render_pages(path, Path(directory))
            if not pages:
                raise ValueError("The paper has no pages")
            for start in range(0, len(pages), 2):
                window = pages[start : start + 2]
                for attempt in range(options.max_retries):
                    try:
                        claims.extend(await extract_window(self.handler, window))
                        break
                    except Exception:
                        if attempt + 1 == options.max_retries:
                            raise
        sections = [
            PaperSection(
                section_id=f"source:p{p['page']}",
                name=f"Page {p['page']}",
                text=p["text"],
                heading_meta=HeadingMeta(raw=f"Page {p['page']}", level=1),
            )
            for p in pages
        ]
        converted = ConvertedDocument(
            source_path=path,
            source_hash=hashlib.sha256(path.read_bytes()).hexdigest(),
            chunks=[],
            markdown="\n\n".join(p["text"] for p in pages),
        )
        extraction = await extractor.process_extracted_claims(
            claims, [s.section_id for s in sections], source=str(path), model=configured_model
        )
        provenance = model_provenance(self.handler, configured=configured_model)
        extraction.meta.configured_model = provenance.configured
        extraction.meta.models_used = provenance.used or ([extraction.meta.model] if extraction.meta.model else [])
        if extraction.meta.models_used:
            extraction.meta.model = extraction.meta.models_used[-1]
        return PipelineResult(converted_document=converted, sections=sections, extraction=extraction)

    async def extract_from_sections(
        self,
        sections: list[PaperSection],
        options: PipelineOptions | None = None,
        *,
        source: str | None = None,
        show_progress: bool = True,
    ) -> ClaimExtractionResult:
        """Run claim extraction from parsed sections with this pipeline's handler and prompts."""
        return await extract_claims_from_sections(
            self.handler,
            sections,
            options,
            source=source,
            prompts=self.prompts,
            show_progress=show_progress,
        )

    def run(
        self,
        pdf_path: Path,
        options: PipelineOptions | None = None,
        *,
        show_progress: bool = True,
    ) -> PipelineResult:
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.arun(pdf_path, options, show_progress=show_progress))
        raise RuntimeError("PaperClaimPipeline.run() cannot be used inside an active event loop; await arun() instead")

    @staticmethod
    def export(
        result: PipelineResult,
        output_dir: Path,
        *,
        legacy: bool = False,
        include_debug: bool = False,
    ) -> Path:
        destination = Path(output_dir)
        logger.info("Exporting paper claims artifacts to %s", destination)
        destination.mkdir(parents=True, exist_ok=True)
        (destination / "document.md").write_text(result.converted_document.markdown, encoding="utf-8")
        (destination / "sections.json").write_text(
            json.dumps([item.model_dump(mode="json") for item in result.sections], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        payload = (
            result.to_legacy_dict(include_debug=include_debug) if legacy else result.extraction.model_dump(mode="json")
        )
        output_path = destination / ("claims_legacy.json" if legacy else "claims.json")
        output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        extraction = result.extraction
        write_stage_report(
            destination,
            meta=StageReportMetadata(
                source={
                    "paper": {
                        "kind": "pdf",
                        "path": str(result.converted_document.source_path),
                        "parser": result.converted_document.parser,
                    }
                },
                model=PaperClaimPipeline.model_provenance_for_extraction(result),
            ),
            result=extraction.model_dump(mode="json"),
        )
        logger.info("Paper claims export completed: %s", output_path)
        return output_path

    @staticmethod
    def load_claims_json(path: Path) -> LoadedClaimsArtifact:
        """Accept typed ``claims.json``, legacy ``claims_legacy.json``, or a bare list."""
        return load_claims_json(path)

    @staticmethod
    def export_loaded_claims(loaded: LoadedClaimsArtifact, output_dir: Path) -> Path:
        """Materialize imported claims as a resumable artifact and canonical stage report."""
        return export_loaded_claims(loaded, output_dir)

    @staticmethod
    def load_sections_json(path: Path) -> LoadedSectionsArtifact:
        """Accept parsed PaperSection JSON as a bare list or a ``sections`` envelope."""
        return load_sections_json(path)

    @staticmethod
    def export_section_extraction(
        extraction: ClaimExtractionResult,
        sections: list[PaperSection],
        output_dir: Path,
        *,
        source_kind: str,
        source_path: Path,
        model: ModelProvenance,
        upstream_meta: dict[str, Any] | None = None,
    ) -> Path:
        """Export claims extracted from parsed sections."""
        return export_section_extraction(
            extraction,
            sections,
            output_dir,
            source_kind=source_kind,
            source_path=source_path,
            model=model,
            upstream_meta=upstream_meta,
        )

    @staticmethod
    def model_provenance_for_extraction(result: PipelineResult) -> ModelProvenance:
        """Return claim-extraction model provenance stored in a pipeline result."""
        metadata = result.extraction.meta
        configured = getattr(metadata, "configured_model", None)
        if not isinstance(configured, str):
            configured = getattr(metadata, "model", None)
        if not isinstance(configured, str):
            configured = None
        recorded = getattr(metadata, "models_used", [])
        used = [model for model in recorded if isinstance(model, str) and model] if isinstance(recorded, list) else []
        model = getattr(metadata, "model", None)
        if not used and isinstance(model, str) and model:
            used = [model]
        return ModelProvenance(configured=configured, used=list(dict.fromkeys(used)))

    @staticmethod
    def model_provenance_for_loaded(loaded: LoadedClaimsArtifact) -> ModelProvenance:
        """Keep model provenance from an imported typed claim artifact when present."""
        return model_provenance_for_loaded(loaded)
