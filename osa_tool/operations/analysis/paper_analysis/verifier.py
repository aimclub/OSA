"""Verify typed paper claims against an already-cloned repository."""

from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from functools import partial
from pathlib import Path
from typing import Any, Callable

from osa_tool.config.settings import PaperVerificationSettings
from osa_tool.operations.analysis.artifacts import StageReportMetadata, model_provenance, write_stage_report
from osa_tool.utils.prompts_builder import PromptLoader
from osa_tool.utils.response_cleaner import JsonProcessor
from osa_tool.utils.utils import read_file

from .data_context import CsvAnalyzer
from .evidence_context import EvidenceContext
from .models import ClaimSelection, ClaimVerificationResult, ClaimVerificationStats
from .paper_context import add_paper_context, load_paper_text
from .positive_review import review_positives
from .relevant_context import select_snippets, tokens

Progress = Callable[[str, float], None] | None
_EMPTY_NOTEBOOK_CONTEXT = "[notebook contained no readable code or markdown cells]"


class ClaimVerifier:
    """Run the OSA.Edu verification policy on an OSA local clone."""

    _RECHECK_MAX_FILE_BYTES = 1_000_000
    _HIGH_MEDIUM = frozenset({"high", "medium"})
    _CONFIDENCE_LEVELS = frozenset({"high", "medium", "low"})
    _CSV_PATTERN = re.compile(r"\.(csv|tsv)$", re.IGNORECASE)
    _CANDIDATE_PATTERNS = [
        r"(^|/)train[^/]*\.(py|ipynb)$",
        r"(^|/)main\.(py|ipynb)$",
        r"(^|/)run[^/]*\.(py|ipynb)$",
        r"(^|/)model[^/]*\.(py|ipynb)$",
        r"(^|/)experiment[^/]*\.(py|ipynb)$",
        r"(^|/)configs?[^/]*\.(py|yaml|yml|json)$",
        r"(^|/)configs?/.*\.(yaml|yml|json)$",
        r"(^|/)dataset[^/]*\.(py|ipynb)$",
        r"(^|/)data[^/]*\.(py|ipynb)$",
        r"(^|/)solver[^/]*\.(py|ipynb)$",
        r"(^|/)trainer[^/]*\.(py|ipynb)$",
    ]
    _PYTHON_PATTERN = re.compile(r"\.py$", re.IGNORECASE)
    _NOTEBOOK_PATTERN = re.compile(r"\.ipynb$", re.IGNORECASE)

    def __init__(
        self,
        clone_dir: str | Path,
        model_handler: Any,
        settings: PaperVerificationSettings | None = None,
        *,
        prompts: PromptLoader | None = None,
    ) -> None:
        self._clone_dir = Path(clone_dir).resolve()
        self._model_handler = model_handler
        configured_model = getattr(getattr(model_handler, "model_settings", None), "model", None)
        self._configured_model = configured_model if isinstance(configured_model, str) else None
        self._settings = settings or PaperVerificationSettings()
        self._prompts = prompts or PromptLoader()
        self._evidence_context = EvidenceContext(self._clone_dir, [])
        self._source_documents: dict[str, str] = {}
        self._paper_text: str | None = None
        self._paper_context_source: dict[str, Any] = {}
        self._positive_review_contexts: dict[int, dict[str, Any]] = {}

    def verify(
        self,
        claims: list[dict[str, Any]],
        flat_paths: list[str],
        *,
        only_high_medium_verifiability: bool = True,
        hide_low_confidence: bool = True,
        on_progress: Progress = None,
        paper_text: str | None = None,
        paper_context_source: dict[str, Any] | None = None,
    ) -> ClaimVerificationResult:
        """Verify claims in strict, output-safe batches and return reportable results."""
        self._evidence_context = EvidenceContext(
            self._clone_dir, flat_paths[: self._settings.repository_tree_max_paths]
        )
        self._source_documents = {}
        self._paper_text = None
        self._paper_context_source = {}
        self._positive_review_contexts = {}
        source_total = len(claims)
        eligible, excluded_low, excluded_invalid = self._eligible_claims(claims, only_high_medium_verifiability)
        selection = ClaimSelection(
            only_high_medium_verifiability=only_high_medium_verifiability,
            allowed_verifiability=sorted(self._HIGH_MEDIUM) if only_high_medium_verifiability else None,
            hide_low_confidence=hide_low_confidence,
        )
        if not eligible:
            return self._result([], selection, source_total, excluded_low, excluded_invalid, csv_stats=[])

        if self._settings.include_paper_context:
            if paper_text is None and self._settings.paper_context_path is not None:
                paper_text, paper_context_source = load_paper_text(self._settings.paper_context_path)
            if not isinstance(paper_text, str) or not paper_text.strip():
                raise ValueError("include_paper_context requires paper_text or a nonempty UTF-8 paper_context_path")
            self._paper_text = paper_text
            self._paper_context_source = {
                "kind": "provided_text",
                **(paper_context_source or {}),
                "sha256": hashlib.sha256(paper_text.encode("utf-8")).hexdigest(),
            }

        self._progress(on_progress, "Identifying candidate source files...", 0.0)
        snippets = self._read_candidate_code(flat_paths, on_progress)
        csv_section, csv_stats = self._csv_context(eligible, flat_paths, on_progress)
        annotated = self._verify_batches(eligible, flat_paths, snippets, csv_section, on_progress)
        for claim in annotated:
            implementation = claim["implementation"]
            self._annotate_context(implementation, self._evidence_context)

        if self._settings.recheck_outside_context:
            self._recheck_outside_context(annotated, flat_paths, snippets, csv_section, on_progress)

        if self._settings.review_positive_claims:
            self._progress(on_progress, "Reviewing positive decisions for explicit code contradictions...", 0.95)
            review_positives(
                annotated,
                self._positive_review_contexts,
                self._model_handler,
                self._prompts.get("paper_analysis.positive_review_system"),
                max_batches=self._settings.positive_review_max_batches,
                call_documents=self._source_documents if self._settings.review_call_context else None,
            )

        if hide_low_confidence:
            reportable = [claim for claim in annotated if not self._is_low_confidence(claim)]
        else:
            reportable = annotated
        self._progress(on_progress, "Claim verification complete.", 1.0)
        return self._result(
            reportable,
            selection,
            source_total,
            excluded_low,
            excluded_invalid,
            scored_total=len(annotated),
            csv_stats=csv_stats,
        )

    def _recheck_outside_context(
        self,
        annotated: list[dict[str, Any]],
        flat_paths: list[str],
        snippets: list[str],
        csv_section: str,
        on_progress: Progress,
    ) -> None:
        """Revisit positive unseen-file citations once, retaining the initial answer.

        Each additional batch has its own context ledger. A file read for another
        batch must not be presented as evidence that this batch's model saw it.
        Request limits count logical batches; handler retries remain separately
        controlled by the configured model handler.
        """
        targets = []
        for claim in annotated:
            implementation = claim["implementation"]
            context = implementation["evidence_context"]
            if implementation["implemented"] and context["status"] == "outside_context":
                implementation["initial_implementation"] = deepcopy(implementation)
                implementation["recheck"] = {"status": "skipped_budget", "evidence_path": context["path"]}
                targets.append(claim)

        inventory = {Path(path).as_posix() for path in flat_paths}
        remaining = []
        for claim in targets:
            if claim["implementation"]["recheck"]["evidence_path"] not in inventory:
                claim["implementation"]["recheck"]["status"] = "skipped_unlisted"
            else:
                remaining.append(claim)
        max_read_attempts = self._settings.recheck_max_batches * self._settings.recheck_file_limit
        content_cache: dict[str, str | None] = {}
        for _ in range(self._settings.recheck_max_batches):
            if not remaining:
                break
            selected: list[dict[str, Any]] = []
            extra: dict[str, str] = {}
            deferred = []
            for claim in remaining:
                implementation = claim["implementation"]
                path = implementation["recheck"]["evidence_path"]
                if len(selected) >= self._settings.batch_size or (
                    path not in extra and len(extra) >= self._settings.recheck_file_limit
                ):
                    deferred.append(claim)
                    continue
                if path not in content_cache:
                    if len(content_cache) >= max_read_attempts:
                        deferred.append(claim)
                        continue
                    try:
                        # Revalidate containment immediately before reading, even
                        # though the initial diagnostic already checked this path.
                        if self._evidence_context.describe(path)["status"] != "outside_context":
                            raise OSError("Evidence path is no longer an unread source file")
                        if (self._clone_dir / path).stat().st_size > self._RECHECK_MAX_FILE_BYTES:
                            raise OSError("Evidence file exceeds the recheck read-size limit")
                        content = self._read_repo_file(path)
                        if not content.strip() or "\x00" in content or content == _EMPTY_NOTEBOOK_CONTEXT:
                            content = None
                        if (
                            content is not None
                            and self._settings.review_positive_claims
                            and self._settings.review_call_context
                        ):
                            self._source_documents[path] = content
                    except (OSError, ValueError, RuntimeError):
                        content = None
                    content_cache[path] = content
                content = content_cache[path]
                if content is None:
                    implementation["recheck"]["status"] = "skipped_unreadable"
                    continue
                selected.append(claim)
                extra[path] = content
            remaining = deferred
            if not selected:
                break
            context = deepcopy(self._evidence_context)
            expanded = list(snippets)
            for path, content in extra.items():
                context.record_source(path, content, self._settings.source_snippet_max_lines)
                expanded.append(f"### {path}\n{self._truncate(content, self._settings.source_snippet_max_lines)}")
            self._progress(on_progress, f"Rechecking {len(selected)} claims with {len(extra)} additional files...", 0.9)
            try:
                revised = self._verify_batches(selected, flat_paths, expanded, csv_section, on_progress)
            except Exception as error:
                # An optional follow-up must not destroy a valid initial result.
                # Exception messages may contain credentials or response bodies.
                for claim in selected:
                    claim["implementation"]["recheck"].update(status="failed", error_type=type(error).__name__)
                continue
            for original, updated in zip(selected, revised):
                previous = original["implementation"]
                implementation = updated["implementation"]
                self._annotate_context(implementation, context)
                implementation["initial_implementation"] = previous["initial_implementation"]
                implementation["recheck"] = {**previous["recheck"], "status": "completed"}
                original["implementation"] = implementation
                if self._settings.review_positive_claims:
                    self._positive_review_contexts[id(original)] = self._positive_review_contexts[id(updated)]

    @staticmethod
    def _annotate_context(implementation: dict[str, Any], context: EvidenceContext) -> None:
        selected = implementation.get("context_selection", {}).get("files", [])
        if selected:
            context = deepcopy(context)
            for item in selected:
                context.record_selected_lines(item["path"], item["source_total_lines"], item["source_line_ranges"])
        implementation["evidence_context"] = context.describe(implementation.get("evidence_file"))

    def export(
        self,
        result: ClaimVerificationResult,
        output_dir: str | Path,
        *,
        source: dict[str, Any],
    ) -> Path:
        """Write the canonical verification report with both input sources."""
        if "repository" not in source or "paper" not in source:
            raise ValueError("Claim verification report source must include both 'repository' and 'paper'")
        return write_stage_report(
            Path(output_dir),
            meta=StageReportMetadata(
                source=source,
                model=self.get_model_provenance(),
            ),
            result=result.model_dump(mode="json"),
        )

    def get_model_provenance(self):
        """Return model provenance for the most recent verification run."""
        return model_provenance(self._model_handler, configured=self._configured_model)

    @classmethod
    def _normalized_verifiability(cls, claim: dict[str, Any]) -> str:
        value = claim.get("verifiability")
        return value.strip().lower() if isinstance(value, str) else ""

    @classmethod
    def _eligible_claims(
        cls, claims: list[dict[str, Any]], only_high_medium: bool
    ) -> tuple[list[dict[str, Any]], int, int]:
        if not only_high_medium:
            return list(claims), 0, 0
        eligible: list[dict[str, Any]] = []
        excluded_low = excluded_invalid = 0
        for claim in claims:
            verifiability = cls._normalized_verifiability(claim)
            if verifiability in cls._HIGH_MEDIUM:
                eligible.append(claim)
            elif verifiability == "low":
                excluded_low += 1
            else:
                excluded_invalid += 1
        return eligible, excluded_low, excluded_invalid

    @staticmethod
    def _is_low_confidence(claim: dict[str, Any]) -> bool:
        implementation = claim.get("implementation")
        confidence = implementation.get("confidence") if isinstance(implementation, dict) else None
        return not isinstance(confidence, str) or confidence.strip().lower() == "low"

    def _result(
        self,
        claims: list[dict[str, Any]],
        selection: ClaimSelection,
        source_total: int,
        excluded_low: int,
        excluded_invalid: int,
        *,
        scored_total: int | None = None,
        csv_stats: list[dict[str, Any]],
    ) -> ClaimVerificationResult:
        scored_total = len(claims) if scored_total is None else scored_total
        implemented = sum(1 for claim in claims if bool(claim.get("implementation", {}).get("implemented")))
        total = len(claims)
        return ClaimVerificationResult(
            claims=claims,
            selection=selection,
            stats=ClaimVerificationStats(
                source_total=source_total,
                eligible_total=scored_total,
                scored_total=scored_total,
                excluded_low_verifiability=excluded_low,
                excluded_invalid_verifiability=excluded_invalid,
                hidden_low_confidence=scored_total - total,
                total=total,
                implemented=implemented,
                not_implemented=total - implemented,
                implementation_rate=round(implemented / total, 3) if total else 0.0,
                implementation_rate_pct=round(implemented / total * 100) if total else 0,
            ),
            csv_stats=csv_stats,
        )

    def _read_candidate_code(self, flat_paths: list[str], on_progress: Progress) -> list[str]:
        candidates = self._candidate_files(flat_paths, max_files=self._settings.candidate_file_limit)
        snippets: list[str] = []
        for index, path in enumerate(candidates, start=1):
            try:
                content = self._read_repo_file(path)
                if (
                    self._settings.claim_relevant_context
                    or (self._settings.review_positive_claims and self._settings.review_call_context)
                ) and content != _EMPTY_NOTEBOOK_CONTEXT:
                    self._source_documents[path] = content
                snippet = f"### {path}\n{self._truncate(content, self._settings.source_snippet_max_lines)}"
                self._evidence_context.record_source(
                    path,
                    "" if self._NOTEBOOK_PATTERN.search(path) and content == _EMPTY_NOTEBOOK_CONTEXT else content,
                    self._settings.source_snippet_max_lines,
                )
            except OSError as exc:
                snippet = f"### {path}\n[could not read: {exc}]"
                self._evidence_context.record_source(path, "", self._settings.source_snippet_max_lines, unreadable=True)
            snippets.append(snippet)
            self._progress(on_progress, f"Read {path}", 0.1 + 0.3 * index / max(len(candidates), 1))
        return snippets

    def _csv_context(
        self, claims: list[dict[str, Any]], flat_paths: list[str], on_progress: Progress
    ) -> tuple[str, list[dict[str, Any]]]:
        if not any(claim.get("category") in {"dataset", "data_preprocessing"} for claim in claims):
            return "", []
        self._progress(on_progress, "Analysing data files (CSV/TSV)...", 0.35)
        stats: list[dict[str, Any]] = []
        csv_paths = [path for path in flat_paths if self._CSV_PATTERN.search(path)][: self._settings.csv_file_limit]
        for index, path in enumerate(csv_paths, start=1):
            content = None
            try:
                content = self._read_repo_file(path)
                stats.append(CsvAnalyzer(content, filename=path).analyze())
            except OSError as exc:
                stats.append(
                    {
                        "filename": path,
                        "row_count": 0,
                        "column_count": 0,
                        "columns": [],
                        "column_stats": {},
                        "error": str(exc),
                    }
                )
            self._evidence_context.record_data(path, stats[-1], content=content)
            self._progress(on_progress, f"Analysed {path}", 0.35 + 0.05 * index / max(len(csv_paths), 1))
        if not stats:
            return "", []
        return "## Data file statistics\n" + "\n\n".join(CsvAnalyzer.format_for_prompt(item) for item in stats), stats

    def _verify_batches(
        self,
        claims: list[dict[str, Any]],
        flat_paths: list[str],
        snippets: list[str],
        csv_section: str,
        on_progress: Progress,
    ) -> list[dict[str, Any]]:
        indexed_claims = [
            {
                "index": index,
                "claim": claim.get("claim", ""),
                "category": claim.get("category", ""),
                "value": claim.get("value"),
                "verifiability": claim.get("verifiability", ""),
            }
            for index, claim in enumerate(claims)
        ]
        context = self._verification_context(
            flat_paths,
            snippets,
            csv_section,
            tree_max_paths=self._settings.repository_tree_max_paths,
        )
        batch_starts = list(range(0, len(indexed_claims), self._settings.batch_size))
        verification_by_index: dict[int, dict[str, Any]] = {}
        selection_by_index: dict[int, dict[str, Any]] = {}
        paper_context_by_index: dict[int, dict[str, Any]] = {}
        review_context_by_index: dict[int, dict[str, Any]] = {}
        for batch_number, start in enumerate(batch_starts, start=1):
            batch = indexed_claims[start : start + self._settings.batch_size]
            batch_snippets = snippets
            expected_indices = {item["index"] for item in batch}
            expected_list = sorted(expected_indices)
            prompt = (
                f"## Claims\n{json.dumps(batch, ensure_ascii=False, indent=2)}\n\n{context}"
                "## Response contract\n"
                f"Return exactly {len(batch)} objects for indices {expected_list}. "
                "Include every listed index exactly once; do not add indices from another batch. "
                "Return the JSON array only."
            )
            if self._settings.claim_relevant_context:
                encoding = getattr(getattr(self._model_handler, "model_settings", None), "encoder", None)
                encoding = encoding if isinstance(encoding, str) else "cl100k_base"
                revised_snippets, selected = select_snippets(
                    batch,
                    self._source_documents,
                    snippets,
                    head_lines=self._settings.source_snippet_max_lines,
                    encoding=encoding,
                )
                revised_context = self._verification_context(
                    flat_paths,
                    revised_snippets,
                    csv_section,
                    tree_max_paths=self._settings.repository_tree_max_paths,
                )
                prefix = f"## Claims\n{json.dumps(batch, ensure_ascii=False, indent=2)}\n\n"
                revised_prompt = prefix + revised_context + prompt[len(prefix + context) :]
                baseline_tokens = tokens(prompt, encoding)
                if tokens(revised_prompt, encoding) <= baseline_tokens and tokens(revised_context, encoding) <= tokens(
                    context, encoding
                ):
                    prompt = revised_prompt
                    batch_snippets = revised_snippets
                else:
                    selected = []  # Whole-message token boundaries can differ.
                metadata = {
                    "strategy": "claim_relevant" if selected else "head_fallback",
                    "encoding": encoding,
                    "baseline_user_tokens": baseline_tokens,
                    "selected_user_tokens": tokens(prompt, encoding),
                    "baseline_context_tokens": tokens(context, encoding),
                    "selected_context_tokens": tokens(revised_context if selected else context, encoding),
                    "files": selected,
                }
                selection_by_index.update({item["index"]: metadata for item in batch})
            system = self._prompts.get("paper_analysis.verify_system")
            if self._settings.review_positive_claims:
                encoding = getattr(getattr(self._model_handler, "model_settings", None), "encoder", None)
                encoding = encoding if isinstance(encoding, str) else "cl100k_base"
                before_paper_tokens = tokens(system + "\n" + prompt, encoding)
            if self._paper_text is not None:
                model_settings = getattr(self._model_handler, "model_settings", None)
                encoding = getattr(model_settings, "encoder", None)
                encoding = encoding if isinstance(encoding, str) else "cl100k_base"
                window = getattr(model_settings, "context_window", None)
                output = getattr(model_settings, "max_tokens", None)
                # Leave room for output and chat framing; never evict existing source.
                available = max(0, window - output - 32) if type(window) is int and type(output) is int else None
                prompt, details = add_paper_context(
                    system,
                    prompt,
                    claims[start : start + len(batch)],
                    self._paper_text,
                    [item["index"] for item in batch],
                    encoding=encoding,
                    max_input_tokens=available,
                )
                details["source"] = self._paper_context_source
                paper_context_by_index.update({item["index"]: details for item in batch})
            self._progress(
                on_progress,
                f"Verifying batch {batch_number}/{len(batch_starts)}: claims {start + 1}-{start + len(batch)} of {len(claims)}.",
                0.4 + 0.5 * (batch_number - 1) / len(batch_starts),
            )
            parsed = self._model_handler.send_and_parse(
                prompt,
                partial(self._parse_verification_batch, expected_indices=expected_indices),
                system,
            )
            verification_by_index.update({item["index"]: item for item in parsed})
            if self._settings.review_positive_claims:
                request_hash = hashlib.sha256((system + "\n" + prompt).encode()).hexdigest()
                context_record = {
                    "request_sha256": request_hash,
                    "snippets": list(batch_snippets),
                    "before_paper_tokens": before_paper_tokens,
                    "initial_input_tokens": tokens(system + "\n" + prompt, encoding),
                    "encoding": encoding,
                }
                review_context_by_index.update({item["index"]: context_record for item in batch})

        results = [
            {
                **claim,
                "implementation": {
                    "implemented": verification_by_index[index]["implemented"],
                    "confidence": verification_by_index[index].get("confidence", "low"),
                    "evidence_file": verification_by_index[index].get("evidence_file"),
                    "explanation": verification_by_index[index].get("explanation", ""),
                    **({"context_selection": selection_by_index[index]} if index in selection_by_index else {}),
                    **({"paper_context": paper_context_by_index[index]} if index in paper_context_by_index else {}),
                },
            }
            for index, claim in enumerate(claims)
        ]
        if self._settings.review_positive_claims:
            for index, updated in enumerate(results):
                self._positive_review_contexts[id(updated)] = review_context_by_index[index]
        return results

    @staticmethod
    def _parse_verification_batch(raw: str, expected_indices: set[int]) -> list[dict[str, Any]]:
        parsed = JsonProcessor.parse(raw, expected_type=list)
        indices: list[int] = []
        for item in parsed:
            if not isinstance(item, dict) or type(item.get("index")) is not int:
                raise ValueError("Each verification result must include an integer index")
            if type(item.get("implemented")) is not bool:
                raise ValueError("Each verification result must include a boolean implemented field")
            if type(item.get("confidence")) is not str or item["confidence"] not in ClaimVerifier._CONFIDENCE_LEVELS:
                raise ValueError("Each verification result must include confidence: high, medium, or low")
            indices.append(item["index"])
        returned_indices = set(indices)
        if len(indices) != len(returned_indices):
            raise ValueError("Verification response contains duplicate claim indices")
        if returned_indices != expected_indices:
            missing = sorted(expected_indices - returned_indices)
            unexpected = sorted(returned_indices - expected_indices)
            raise ValueError(
                "Verification response does not cover the requested claim indices: "
                f"missing={missing[:10]}, unexpected={unexpected[:10]}"
            )
        return parsed

    def _read_repo_file(self, relative_path: str) -> str:
        path = (self._clone_dir / relative_path).resolve()
        if not path.is_relative_to(self._clone_dir):
            raise OSError(f"Refusing to read outside repository: {relative_path}")
        content = read_file(str(path))
        if not content and self._NOTEBOOK_PATTERN.search(relative_path):
            return _EMPTY_NOTEBOOK_CONTEXT
        return content

    @classmethod
    def _candidate_files(cls, flat_paths: list[str], max_files: int = 6) -> list[str]:
        result: list[str] = []

        def append_matches(pattern: str | re.Pattern[str]) -> bool:
            for path in flat_paths:
                matched = (
                    pattern.search(path) if isinstance(pattern, re.Pattern) else re.search(pattern, path, re.IGNORECASE)
                )
                if path not in result and matched:
                    result.append(path)
                    if len(result) == max_files:
                        return True
            return False

        for pattern in cls._CANDIDATE_PATTERNS:
            if append_matches(pattern):
                return result
        if append_matches(cls._PYTHON_PATTERN):
            return result
        append_matches(cls._NOTEBOOK_PATTERN)
        return result

    @staticmethod
    def _truncate(text: str, max_lines: int = 250) -> str:
        lines = text.splitlines()
        if len(lines) <= max_lines:
            return text
        return "\n".join(lines[:max_lines]) + f"\n... (truncated, {len(lines)} total lines)"

    @staticmethod
    def _verification_context(
        flat_paths: list[str],
        snippets: list[str],
        csv_section: str,
        *,
        tree_max_paths: int = 300,
    ) -> str:
        code_context = "\n\n".join(snippets) if snippets else "(no source files selected)"
        tree_sample = "\n".join(flat_paths[:tree_max_paths])
        context = f"## Repository file tree\n{tree_sample}\n\n" f"## Source code\n{code_context}\n\n"
        return context + (csv_section + "\n\n" if csv_section else "")

    @staticmethod
    def _progress(callback: Progress, message: str, percent: float) -> None:
        if callback:
            callback(message, min(percent, 1.0))
