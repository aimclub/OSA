# Paper Analysis

Development branch status, accepted defaults, optional experiments and rejected candidates:
[complete branch summary](branch-summary.md).

`paper_analysis` is OSA's canonical analysis-only workflow for extracting technical claims from a paper and verifying
their implementation against an OSA-supported repository. It never invokes scheduler workflows, README generation,
forks, pull requests, repository mutation, Streamlit, leaderboard logic, or PDF presentation.

## Pipeline

```text
repository clone ──> source context ──> filtered, batched claim verification ──> canonical JSON + text
paper PDF ───────> paper_claims ───────^
sections JSON ─> paper_claims ───────^
claims JSON ─────────────────────────^
                       └─ optional formal repository-quality score
```

- PDF input uses the typed `paper_claims` operation and defaults to OpenRouter Mistral OCR. Install
  `osa_tool[paper-claims]` for this path. Select Cloudflare AI or Marker with `--pdf-parser` or
  `[paper_analysis.paper_claims].pdf_parser`; cloud parsers require `api = "openai"` and an OpenRouter base URL in
  the paper-claims model profile. The `host` API uses Codex and ignores `base_url`, so cloud parser runs warn and stop.
- OpenRouter parser calls also invoke the configured paper-claims model for each PDF chunk. Cloudflare AI parsing is
  free; normal model usage charges may still apply.
- Marker is an optional local parser. Install `osa_tool[paper-claims,paper-claims-marker]` to use it.
- Parsed section input uses generic `PaperSection` JSON via `--sections-json`, skipping PDF splitting, Marker, and
  Markdown parsing. Install `osa_tool[paper-claims-lite]` for parsed-section claim extraction without the PDF stack.
- Existing `claims.json`, `claims_legacy.json`, and bare claim arrays can start directly at verification.
- Only high- and medium-verifiability claims are verified by default. Low-confidence results are hidden and excluded
  from the implementation rate unless the corresponding CLI policy override is used.
- Verification uses repository source snippets, Jupyter notebook content, CSV/TSV statistics, and strict batches of at
  most 50 claim indices.
- The default run does not construct or call the formal quality scorer. Add `--include-repository-quality` or set
  `include_repository_quality = true` in configuration to produce the existing formal 0--100 report.

Each completed stage writes its own `report.json`. The root `paper_analysis.json` and `paper_analysis.txt` are written
only after every requested stage succeeds. Earlier completed stage reports remain available after a later failure.

## Configuration

`config.toml` contains `[paper_analysis]`, `[paper_analysis.paper_claims]`, and `[paper_analysis.verification]`.
`include_repository_quality` defaults to `false`; command-line quality flags override it for one run.

Models inherit from `[llm]` unless their stage profile supplies an override:

- `[llm.for_paper_claims]` for PDF claim extraction;
- `[llm.for_paper_verification]` for implementation verification;
- `[llm.for_repository_quality]` only when optional quality scoring is enabled.

Use `--model-paper-claims`, `--model-paper-verification`, or `--model-repository-quality` for per-run overrides.
`--paper-claims-prompts-dir` can point at a directory of TOML prompt overrides using the same `[prompts]` keys as
the built-in prompt files; only keys present in that directory are replaced.

Configured defaults are namespaced by clone name outside the repository. A relative `paper_analysis` default becomes
`<clone-parent>/paper_analysis/<clone-name>/`. If this would collide with the clone, OSA uses the sibling
`<clone-parent>/<clone-name>.osa-artifacts/<clone-name>/`. Explicit output paths inside the analyzed repository are
rejected.

## CLI

```bash
osa-tool --paper-analysis \
  --repository https://github.com/example/project \
  --paper ./paper.pdf \
  --pdf-parser mistral-ocr \
  --paper-output-dir ./analysis
```

The option reference below is generated from the same metadata used by `osa-tool --help`.

<!-- BEGIN GENERATED: paper-analysis-options -->

### Paper-analysis options

| Parameter | CLI options | Type | Required | Description | Choices |
|:--|:--|:--|:--:|:--|:--|
| `claims_json` | `--claims-json` | path | — | Typed, legacy, or bare claim JSON to verify. | — |
| `force_parser_refresh` | `--force-parser-refresh`<br>`--force-marker-refresh` | flag | — | Ignore cached PDF parser output for this run; claim extraction still runs normally. | — |
| `hide_low_confidence` | `--hide-low-confidence` | flag | — | Hide low-confidence verification results from the reported rate. | — |
| `include_low_confidence` | `--include-low-confidence` | flag | — | Keep low-confidence verification results in the report and rate. | — |
| `include_low_verifiability` | `--include-low-verifiability` | flag | — | Also verify low or missing-verifiability claims. | — |
| `include_repository_quality` | `--include-repository-quality` | flag | — | Calculate and export the formal 0-100 repository-quality score. | — |
| `only_high_medium_verifiability` | `--only-high-medium-verifiability` | flag | — | Verify only high- and medium-verifiability claims. | — |
| `paper` | `--paper` | path | — | PDF paper to extract through typed paper_claims. | — |
| `paper_claims_prompts_dir` | `--paper-claims-prompts-dir` | path | — | Directory of TOML prompt overrides for paper-claim extraction. | — |
| `paper_output_dir` | `--paper-output-dir` | path | — | Directory for paper-analysis artifacts. Configured defaults use a collision-safe clone-name namespace outside the repository; paths inside the analyzed repository are rejected. | — |
| `pdf_parser` | `--pdf-parser` | str | — | PDF parser for --paper. Defaults to the [paper_analysis.paper_claims] configuration. | `mistral-ocr`, `cloudflare-ai`, `marker` |
| `sections_json` | `--sections-json` | path | — | Parsed PaperSection JSON to extract and verify. | — |
| `skip_repository_quality` | `--skip-repository-quality` | flag | — | Skip formal repository-quality scoring for this run. | — |

<!-- END GENERATED: paper-analysis-options -->

Parser behavior, configuration, and caching are described in the [paper claims pipeline guide](../paper-claims/index.md).

Use already parsed generic sections and optional paper-claim prompt overrides:

```bash
osa-tool --paper-analysis \
  --repository https://github.com/example/project \
  --sections-json ./sections.json \
  --paper-claims-prompts-dir ./prompt-overrides \
  --paper-output-dir ./analysis
```

`sections.json` may be either a bare list of `PaperSection` objects or an object shaped as `{"sections": [...]}`.

Include the formal repository score in the same artifact tree:

```bash
osa-tool --paper-analysis \
  --repository https://github.com/example/project \
  --claims-json ./paper_claims/claims.json \
  --include-repository-quality \
  --paper-output-dir ./analysis
```

Rich progress is sent to stderr and stdout contains only the final root JSON path. For remote repositories,
`--delete-dir` removes only a clone created by the current invocation; local repositories and pre-existing remote
clones are preserved.

## Artifacts

```text
analysis/
  paper_analysis.json
  paper_analysis.txt
  paper_claims/
    report.json
    claims.json
    document.md            # PDF input only
    sections.json          # PDF or sections JSON input
  claim_verification/
    report.json
  repository_quality/      # only with --include-repository-quality
    report.json
    report.txt
```

`paper_analysis.json` uses schema version `1.0`. It always contains `repository_quality`; the value and quality
artifact paths are `null` when scoring is disabled. Model provenance only lists stages that ran. Every stage report
contains source metadata and configured/successful model provenance. Claim source metadata uses `kind` values
`pdf`, `sections_json`, or `claims_json`.

## Evidence-context diagnostics

Each verified claim additionally contains `implementation.evidence_context`. This is diagnostic metadata;
it never changes `implemented`, confidence, filtering, the model prompt, or the number of model requests.
For example:

```json
{
  "status": "supplied_source",
  "path": "train.py",
  "tree_visible": true,
  "source_truncated": true,
  "source_total_lines": 400,
  "source_supplied_lines": 250
}
```

Status values are `supplied_source`, `supplied_data` (a successful CSV/TSV summary), `outside_context`
(an existing repository file whose content was not supplied), `missing`, `not_provided`, `invalid_path`,
`unreadable`, and `empty`. `tree_visible` refers only to the tree paths actually included in the prompt.
The original model-provided `evidence_file` is preserved; `path` is its normalized safe relative path,
or `null` for absent/invalid citations. Absolute paths, parent traversal and symlink escapes are not accepted
as evidence paths. No out-of-context file content is read by this diagnostic.

Line counts describe the source text before/after truncation, excluding the added truncation marker.
For notebooks these are lines of the existing reader's extracted cell text and markers, not notebook JSON
line numbers. Counts and truncation are `null` when not applicable, including CSV summaries.

`supplied_source` does **not** establish that the text supports the claim, or that its relevant lines were
included. The text report summarizes these statuses for the reported claims only. The new nested metadata
uses the existing extensible implementation dictionary; consumers that impose their own closed set of
implementation keys should allow it. The root schema remains `1.0`, and the four original model fields
retain their original values when optional evidence rechecking is disabled.

## Optional bounded evidence recheck

Enable the additional pass in the user configuration:

```toml
[paper_analysis.verification]
recheck_outside_context = true
recheck_max_batches = 1
recheck_file_limit = 6
```

Defaults keep the pass disabled. Only positive decisions citing an existing file outside the initial supplied context
are eligible. The file must belong to the full repository inventory; the first-300-path display limit does not restrict
that inventory. Unlisted, unsafe and missing files are not sent. Each additional batch includes at most `batch_size`
claims and `recheck_file_limit` newly supplied files, using the existing source line cap and unchanged verification
prompt. Distinct file-read attempts, including failed/empty reads, are capped at `recheck_max_batches * recheck_file_limit`
per run. Files larger than 1,000,000 bytes, empty reader results, and text containing NUL bytes are skipped.
The line cap is not a token budget, and a long single line can still be large. At most `recheck_max_batches` logical model requests are made (0 disables them); model-handler retries are
separately configured. These two limits accept 0..50 batches and 1..50 files, respectively.

The follow-up replaces the four decision fields only after successful parsing. It retains the full original decision
and diagnostics under `implementation.initial_implementation`. `implementation.recheck` records `evidence_path` and
`status`: `completed`, `skipped_budget`, `skipped_unlisted`, `skipped_unreadable`, or `failed`. Failed requests also
record `error_type`, without potentially sensitive exception messages. Skipped/failed rechecks keep the initial answer.
The final `evidence_context` describes only what was supplied to that claim's actual request. A new out-of-context
citation does not trigger recursion. Confidence filtering runs after the recheck.

This pass can revise a positive answer in either direction of confidence and does not guarantee supporting evidence:
only the first configured number of lines is supplied. JSON contains both answers for audit; the text report aggregates
the final published decisions. See [the step-2 experiment](changes-002-evidence-recheck.md) for measured limitations.

## Optional local claim-relevant source context

```toml
[paper_analysis.verification]
claim_relevant_context = true
```

Disabled by default: the first paired development evaluation did not improve quality
([results](results-005-relevant-context.md)). Within the same selected source files, this selects
functions/classes and line windows matching the current batch's claim terms. It makes no additional model
requests or file reads. Complete short files stay unchanged; no useful match falls back to the original head.
Per-file, whole-context and whole-user-message token caps prevent increasing the original input budget.
The verification prompt and response contract stay unchanged. `source_snippet_max_lines` sets the original
head's token budget; selected snippets can contain more shorter lines within that budget.

`implementation.context_selection` records strategy, token counts and selected source ranges for the batch.
For a cited changed file, `evidence_context.source_line_ranges` and supplied-line counts describe that claim's
actual context. Notebook ranges refer to the reader's extracted text. Optional evidence rechecking remains
a separate feature with its own possible requests. See [the step-5 protocol and offline audit](changes-005-relevant-context.md).

## Optional paper context for verification

```toml
[paper_analysis.verification]
include_paper_context = true
# Required with --claims-json; optional override for PDF/sections input:
# paper_context_path = "/absolute/path/to/paper.txt"
```

Both defaults are disabled/unset. With the flag disabled, the path is ignored and requests are unchanged.
With PDF input, verification reuses the already converted `document.md`; with `--sections-json`, it uses the
provided sections' headings and text. Neither adds a parsing or extraction call. With `--claims-json`, supply a
nonempty UTF-8 TXT/Markdown file through `paper_context_path`. The pipeline validates this source before model
calls. An explicit path overrides the derived PDF/section text. Configuration paths resolve from the working directory;
use an absolute path for repeatable runs. Do not pass a PDF as the text path.

The local selector finds each claim's `original_text` (falling back to `claim`) by exact whitespace-normalized
matching. `PAGE N` markers and claim `pages` can disambiguate repeated sentences; otherwise the occurrence must
be unique. It adds surrounding text (initially 400 characters before and 1200 after the whole sentence), merges
windows, and tries smaller neighborhoods when necessary. Unmatched, ambiguous, and over-budget claims keep their
original code context and are recorded as skipped for paper supplementation; they are still verified.
PDF/OCR changes or section text that does not contain the original sentence can therefore reduce coverage.

The full system+user input is capped locally at twice the original token count, and additions also respect the
configured `context_window` minus `max_tokens` and 32 tokens for chat framing when those settings are available.
The configured encoder is an estimate, not the provider's guaranteed tokenizer. An already oversized original is
preserved; this option does not repair the original input's size. Source snippets, tree, claims, system prompt,
and response contract are preserved. Paper excerpts clarify the claim; they are not evidence of implementation.
No extra verification requests are introduced. A separately enabled evidence recheck can still add its own requests;
its per-request paper budget does not cap total run tokens.

`implementation.paper_context` records the source's text hash, normalized-text hash, source kind/path, selected
claim indices, normalized character ranges (zero-based, end-exclusive), skipped reasons and input token counts
for that claim's actual batch. Indices refer to the current verification/recheck claim list. Rechecked decisions
retain initial metadata under `initial_implementation`. Original input claims are not rewritten.

Direct Python callers can use `ClaimVerifier.verify(..., paper_text=text, paper_context_source={"kind": "provided_text"})`
with `PaperVerificationSettings(include_paper_context=True)`; a configured text path is also supported.
Runtime text takes precedence over that path. The default call does not use either source.

This remains opt-in: the [six-paper development experiment](results-007-paper-context.md) improved recall and F1
but increased false positives. The [integration record](changes-008-paper-context-option.md) distinguishes offline
compatibility checks from quality evaluation. Default enablement needs further evaluation on other papers.

## Optional positive-decision contradiction review

```toml
[paper_analysis.verification]
review_positive_claims = true
positive_review_max_batches = 1
```

Disabled by default. This is separate from `recheck_outside_context`. It audits positive decisions after any source
recheck and before confidence filtering. Each additional batch groups positives from one original request, using
only the already supplied excerpt of each claim's cited file. It does not read new files or send paper excerpts.
Only a model-reported concrete contradiction with non-low confidence, an exact claim quote and an exact code quote
from that claim's supplied cited file can change a decision to false. Other answers, invalid citations/quotes,
insufficient context and model/parse failures retain the previous decision. Exact quotations establish traceability,
not the semantic correctness of the contradiction.

At most `positive_review_max_batches` extra logical requests run (0..50, default 1), with no recursion. Initial input
plus review input is capped locally at 2× the initial system+user before optional paper supplementation; whole cited
excerpts are kept or skipped, not silently truncated to fit. Output tokens, handler retries and the separate source
recheck are additional costs. This conservative cap may leave many positives unreviewed.

`implementation.positive_review` records `kept`, `rejected`, `retained_insufficient_context`,
`retained_invalid_evidence`, `retained_low_confidence`, `failed`, `skipped_no_supplied_source`,
`skipped_token_budget`, or `skipped_request_budget`. Completed requests retain the parsed response, request hash,
files and input counts. Rejected decisions retain the complete previous implementation under `before_review`;
this preserves any earlier evidence-recheck history. Failures store an exception type without its message.

The conditional six-paper pilot fixed 2 FP and introduced 1 FN; F1 rose only 0.15 percentage points at 1.68×
combined tokens. It failed the predefined quality gate and remains disabled. See the
[frozen protocol](changes-009-positive-review.md) and [results and error analysis](results-009-positive-review.md).

## Optional call-site and configuration context for the reviewer

```toml
[paper_analysis.verification]
review_positive_claims = true
review_call_context = true
```

`review_call_context` defaults to `false` and has no effect unless the positive reviewer is enabled. It reuses the
full text of Python files already read by verification or source recheck. For the reviewer's cited files, local AST
retrieval finds direct calls to locally named functions/classes mentioned in claims or initial explanations, related
same-scope/global assignments (up to two hops), and matching argparse options, including `dest`. Short enclosing
function/control headers and exact source line windows are supplied. Existing reviewer targets, original excerpts,
system prompt and request count stay unchanged. No source files are executed or newly opened by this feature.

These are static candidates, not a resolved runtime call graph or proof that a configuration was active. Imported
symbols, object method calls, dynamic overrides, external config files and notebook call graphs are outside this
first implementation. Unparseable, oversized and unsupported sources leave the original request intact.

After the existing 2× budget selects reviewer targets, the option may append up to `min(800, 20% of original
pre-paper input)` tokens per request, also respecting the configured model window/output reserve. Thus the local
combined input cap becomes at most 2.2× the initial pre-paper input; output/retries and a separate source recheck
are additional. Source windows are added as whole bundles, without evicting claims or original code.

`positive_review.call_context` records actual token counts/budget, source text hashes, exact inclusive line ranges,
selected call lines and budget skips. Exact contradiction quotes may come from one of that claim's added same-file
windows; quotes spanning gaps between windows are rejected. The original `implementation.evidence_context`
describes the initial/source-recheck request; additional reviewer windows are recorded separately.

See the [step-10 protocol](changes-010-call-context.md) and [results](results-010-call-context.md) before enabling it.
