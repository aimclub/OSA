# Paper Hypotheses

`paper_hypothesis` constructs structured, testable propositions about a paper's contribution from the document graph
produced by `repository_validation.paper_parsing`. It accepts saved processed documents, so extraction can reuse OCR
and layout work. It is available as a Python API; the repository implementation-verification workflow continues to use
technical `paper_claims` independently.

## Use a processed document

Pass an OSA model handler implementing `async_request(prompt, system_message)`:

```python
from pathlib import Path

from osa_tool.core.llm.llm import ModelHandlerFactory
from osa_tool.operations.analysis.paper_hypothesis import (
    ConstructionFilter,
    HypothesisOptions,
    PaperHypothesisPipeline,
    SectionFilter,
)

# config_manager is your configured OSA ConfigManager. Reuse a configured
# extraction profile; this API does not require a new model profile.
handler = ModelHandlerFactory.build(config_manager.get_model_settings("paper_claims"))
pipeline = PaperHypothesisPipeline(handler)
result = pipeline.run(
    Path("processed/W2598816345"),  # directory containing graph.json, or graph.json itself
    HypothesisOptions(
        sections=SectionFilter(
            include_roles=["abstract", "introduction", "method", "results", "conclusion", "discussion"],
        ),
        construction=ConstructionFilter(mode="hybrid", allow_compound=True),
    ),
    claims_path=Path("paper_analysis/W2598816345/document_claims/claims.json"),
)
pipeline.export(result, Path("analysis/W2598816345/paper_hypothesis"))
```

The input may also be an in-memory graph dictionary or a `PaperParsingResult` returned by the structured parser.
Inside an async application, use `await pipeline.arun(...)`. Saved-graph extraction does not import the optional
OpenCV, Torch, or document-layout dependencies. `document.md` and page images are not required.

Use `PromptLoader(override_dirs=[...])` and pass it as `prompts=` to override `paper_hypothesis.toml` prompt keys.

## Extraction and construction

The pipeline selects sections, extracts grounded propositions in bounded batches, aligns optional technical claims,
merges exact structured duplicates while retaining their source spans, applies construction filters, and constructs
atomic or compound hypotheses. An empty list describes the supplied source coverage; it does not establish that
the whole paper lacks hypotheses. Inspect `coverage` and `empty_result_reason` before interpreting empty output.

A scientific hypothesis is a tentative explanation or prediction that observations could contradict. Each candidate
records its `research_role`. The extractor must cite author text supporting the relationship and showing why the
authors propose or investigate it. An implicit hypothesis can draw on a research question and experimental design.
A measurement, reported result, implementation detail, or proposed extension alone is insufficient. Candidates
classified as `other` receive `not_scientific_hypothesis`. Visual descriptions alone receive `missing_author_text`.

Hypothesis kinds are `comparative`, `capability`, `mechanistic`, and `generalization`. Each proposition records its
subject, mechanism, expected outcome, comparator, conditions, and operationalization. Missing metrics or criteria
remain null. Non-null metric and acceptance-criterion strings must occur in the cited source spans. Research objectives,
assumptions, cited background, and future-work proposals are excluded by the extraction prompt.

Every newly extracted proposition must include `attribution`, with a `relation` (`paper_contribution`, `background`,
or `uncertain`) and a nonblank `rationale` grounded in its cited spans. Only `paper_contribution` candidates are
accepted. Background and uncertain candidates appear in `rejected_candidates` with their attribution and the reason
`not_attributed_to_paper`. Missing attribution triggers response repair. The prompt requires author text connecting
the proposition to the paper's own system, method, dataset, experiment, or finding; general capabilities of technologies
used by the paper are background. Attribution is a model judgment, not a deterministic entailment check.

Every source span contains the original node ID, source field, exact Unicode character offsets, and a verbatim quote.
When a model miscounts offsets, the validator resolves an exact quote only if it has one unique occurrence in the
supplied node field, marking the span `offsets_resolved` and recording a diagnostic. Ambiguous or changed quotes are
rejected. The validator rejects spans outside the supplied batch or selected sections. `description` identifies generated visual
descriptions of figures, tables, and formulas; paragraph summaries are omitted. Propositions citing descriptions must
have `synthesized` origin. These checks establish source fidelity, not
semantic entailment or scientific correctness. Extraction and compound grouping still require model-quality evaluation.

Compound hypotheses use `all_of` or `any_of`, and retain complete subhypotheses, including their individual conditions
and sources. Construction must partition every accepted proposition exactly once. Atomic statements are preserved. Compound statements join the original anchored statements with ∧ or ∨.
Set `allow_compound=False` for deterministic one-proposition-per-hypothesis construction.

## Filters

Section and construction filters are independent typed settings supplied through `HypothesisOptions`.

| Setting | Behavior |
|:--|:--|
| `sections.include_roles` | Defaults to abstract, introduction, method, results, conclusion, discussion, including experiments/evaluation. |
| `sections.exclude_roles` | Defaults to references, acknowledgments, article metadata. Exclusions take precedence. |
| `sections.include_ids`, `exclude_ids` | Exact heading node IDs from the document graph, such as `elem_51`, or `__unassigned__` when unassigned paragraphs exist. Unknown IDs raise an error. |
| `sections.include_heading_patterns`, `exclude_heading_patterns` | Case-insensitive regular expressions. Inclusion adds to role selection; exclusion takes precedence. |
| `sections.include_descendants` | Propagates selection/exclusion through identifiable decimal-numbered descendants. |
| `sections.unknown_section_policy` | `report` (default): omit and diagnose unclassified sections; `retain`: include them and unassigned paragraphs; `exclude`: omit them. |
| `construction.mode` | `hybrid` (default), `passages`, or `claims`. |
| `construction.allowed_kinds` | Restrict accepted proposition kinds. |
| `construction.allow_synthesized` | Allows reconstructed propositions and compound synthesis by default. |
| `construction.require_testable_outcome` | Requires a nonempty expected outcome by default. Semantic testability is model-dependent. |
| `construction.require_claim_links` | Optionally require aligned technical-claim context; false by default. |
| `construction.allow_compound` | Allows model-based grouping of compatible propositions by default. |

Headings are classified with English/Russian aliases. Section membership comes from the existing graph; the pipeline
does not silently repair ambiguous layout or bilingual boundaries. Empty headings and unassigned paragraphs appear in
diagnostics. Standalone bibliography headings embedded in text cause the bibliography tail to be removed from the input
view, with a diagnostic; the source graph remains unchanged. Custom heading patterns support domain-specific sections.
Numbered bibliography-only blocks with publication years and repeated citation markers are also omitted and diagnosed.
Aliases include dataset creation/construction, ontologies, publishing, contributions, considerations, and testbeds.
Unassigned paragraphs obey the same ID, role, and heading-pattern filters (with an empty heading) as other sections;
exclusions take precedence over inclusions.
Context is restricted to selected section members; extraction does not automatically follow references into excluded
sections. The original graph remains available for later evidence retrieval.

## Optional claim context

`claims_path` accepts the typed `claims.json`, legacy `result` envelope, and bare arrays supported by `paper_claims`.
Each claim must have a unique `claim_id`. Claims align by verbatim `original_text` within selected text nodes, rather than
by section IDs from another parser. Unaligned claims remain visible under `unmatched_claim_ids`. This conservative
alignment may leave OCR variants unmatched; it does not guess that similar wording belongs to the same source.

- `hybrid` extracts from all selected passages and provides aligned claims as context.
- `passages` supplies no claims to the extraction model and creates no claim links.
- `claims` requires `claims_path` and restricts source passages to matched claim quotes. Its limited source coverage
  is recorded in diagnostics.

Claim links record the source artifact and matching node IDs. Each link requires overlap between the claim quote and a cited
text span at the same node and offsets. The relation `context` records that overlap. Claims from other sections or documents are not silently treated as evidence.
The pipeline ignores repository implementation statuses and performs no repository or article-based verification.

When two or more distinct claims in one extraction batch jointly motivate a testable prediction or explanation
investigated by the paper, a synthesized proposition can record `claim_synthesis`. Its `premises` list names the
claims actually used and quotes the paper for each one. The `idea` explains how those premises connect.
The validator checks each quote against the cited paper span and the supplied claim interval. The scientific
connection is a model judgment. These details are saved under the proposition and the hypothesis’s
`subhypotheses`, and appear in the HTML evidence view. Historical reports lack this provenance.

Model input references matched claim quotes by source index and original offsets instead of duplicating full quotes.
Only the overlap with each supplied source chunk is referenced. Optional claim summaries are added while they fit
the remaining input budget; an oversized summary or excess summaries are omitted and reported through
`claim_context_omitted_count` in the request and `claim_context_omitted:batch_<n>:<count>` diagnostics. Source text is
still processed in full within the selected scope, and claim alignment/links remain available in the result.

## Artifacts and limits

`export` writes `hypotheses.json` and the standard versioned `report.json` stage envelope. Results include all accepted
propositions, constructed hypotheses, rejected-candidate reasons, section decisions, diagnostics, input hashes, options,
and configured/used model provenance. Document hashes cover content-bearing node fields and graph edges; claim hashes
cover the loaded claim records. Original page numbers are preserved in model input with the graph's numbering convention.

`coverage` reports `complete`, `partial`, or `none`, available and selected character counts, and section IDs with
omitted content. Counts use unique node-field intervals, so overlapping chunks and claim quotes are counted once.
The denominator includes content in unclassified and unassigned sections, but omits references, acknowledgments, and
metadata unless selected. Bibliography trimming also applies. Coverage measures the available graph content, not whether
the original PDF was parsed completely. In claims mode, only matched quote intervals count as selected content.
`empty_result_reason` is `no_source_content`, `incomplete_source_coverage`, or `no_accepted_propositions`; it is null
when hypotheses exist. The last value means no propositions survived extraction and filtering over complete available
coverage, not that the paper scientifically lacks hypotheses. Historical artifacts load with coverage `not_assessed`
and may lack attribution or research role; rerun extraction to obtain the new assessments.

`max_input_chars` bounds requests, with an additional token bound when the handler exposes `context_window`, `max_tokens`,
and `encoder`. Long source chunks are split further with overlap while preserving original offsets. Requests reserve
600 characters and 256 tokens for validation feedback when retries are enabled; feedback is bounded to that allowance.
Only complete JSON arrays (optionally in a JSON code fence) are accepted. Truncated or malformed responses trigger
bounded validation feedback up to `max_retries`; nested arrays are never salvaged as results. Transport failures stop the
operation. `max_propositions` bounds
construction size. Construction that cannot fit the configured budget fails explicitly; narrow section selection,
increase the budget within the model's limits, or set `allow_compound=False`. No partial result is exported automatically.

Graph-frequency ranking and verification against experimental evidence are future extensions. The current document
graph describes layout, so raw node degree is not interpreted as scientific importance or hypothesis support.
