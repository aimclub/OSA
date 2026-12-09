"""Bounded review of positive decisions using only their already supplied source."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from copy import deepcopy
from functools import partial

from osa_tool.operations.analysis.paper_analysis.relevant_context import tokens
from osa_tool.utils.response_cleaner import JsonProcessor
from .call_context import add_call_context


def parse_reviews(raw, expected_indices):
    parsed = JsonProcessor.parse(raw, expected_type=list)
    indices = []
    for item in parsed:
        if not isinstance(item, dict) or type(item.get("index")) is not int:
            raise ValueError("Review requires integer indices")
        indices.append(item["index"])
        if item.get("decision") not in {"keep", "contradicted", "insufficient_context"}:
            raise ValueError("Unknown review decision")
        if item.get("confidence") not in {"high", "medium", "low"}:
            raise ValueError("Unknown review confidence")
        if not isinstance(item.get("explanation"), str) or not item["explanation"].strip():
            raise ValueError("Review explanation must be nonempty")
        if not all(isinstance(item.get(k), str) for k in ("claim_quote", "code_quote")):
            raise ValueError("Review quotes must be strings")
        if item.get("evidence_file") is not None and not isinstance(item["evidence_file"], str):
            raise ValueError("Review evidence_file must be a string or null")
    if len(indices) != len(set(indices)) or set(indices) != set(expected_indices):
        raise ValueError("Review indices must exactly match the request")
    return parsed


def _prompt(items, sources):
    return (
        "## Positive decisions\n"
        + json.dumps(items, ensure_ascii=False, indent=2)
        + "\n\n## Already supplied source excerpts\n"
        + "\n\n".join(f"### {path}\n{content}" for path, content in sources.items())
        + "\n\nReturn one review for every supplied index."
    )


def review_positives(claims, contexts, handler, system, *, max_batches, call_documents=None):
    """Mutate decisions only for grounded, non-low-confidence contradictions.

    At most one extra call per original request group, with a global batch cap.
    Review input plus original input cannot exceed twice the original pre-paper
    system+user tokens. Outputs/retries and a separately enabled source recheck
    are not covered by this input-only budget.
    """
    groups = defaultdict(list)
    for index, claim in enumerate(claims):
        impl = claim["implementation"]
        if impl["implemented"] is not True:
            continue
        impl["positive_review"] = {"status": "skipped_no_supplied_source"}
        record = contexts.get(id(claim))
        path = impl.get("evidence_context", {}).get("path")
        if record is None or impl.get("evidence_context", {}).get("status") != "supplied_source":
            continue
        source = next((s.partition("\n")[2] for s in record["snippets"] if s.startswith(f"### {path}\n")), None)
        if not source or not source.strip():
            continue
        groups[record["request_sha256"]].append((index, claim, record, path, source))

    calls = 0
    for group in groups.values():
        record = group[0][2]
        budget = max(0, 2 * record["before_paper_tokens"] - record["initial_input_tokens"])
        settings = getattr(handler, "model_settings", None)
        window, output = getattr(settings, "context_window", None), getattr(settings, "max_tokens", None)
        if type(window) is int and type(output) is int:
            budget = min(budget, max(0, window - output - 32))
        items, sources, selected = [], {}, []
        for index, claim, _, path, source in group:
            meta = {
                "status": "skipped_request_budget" if calls >= max_batches else "skipped_token_budget",
                "original_request_sha256": record["request_sha256"],
                "review_input_budget": budget,
            }
            claim["implementation"]["positive_review"] = meta
            if calls >= max_batches:
                continue
            item = {
                "index": index,
                "claim": claim["claim"],
                "previous_decision": {
                    k: claim["implementation"].get(k) for k in ("implemented", "evidence_file", "explanation")
                },
                "supplied_evidence_file": path,
            }
            proposed_sources = {**sources, path: source}
            proposed = _prompt(items + [item], proposed_sources)
            if tokens(system + "\n" + proposed, record["encoding"]) > budget:
                continue
            items.append(item)
            sources = proposed_sources
            selected.append((index, claim, path, source))
        if not selected:
            continue
        user = _prompt(items, sources)
        extra_fragments, call_metadata = {}, None
        if call_documents is not None:
            previous_tokens = tokens(system + "\n" + user, record["encoding"])
            # Keep the original target selection; bounded extra data must not evict claims.
            extra_limit = min(800, record["before_paper_tokens"] // 5)
            expanded_budget = previous_tokens + extra_limit
            if type(window) is int and type(output) is int:
                expanded_budget = min(expanded_budget, max(0, window - output - 32))
            queries = {
                path: " ".join(
                    claim["claim"] + " " + claim["implementation"].get("explanation", "")
                    for _, claim, p, _ in selected
                    if p == path
                )
                for path in sources
            }
            user, extra_fragments, call_metadata = add_call_context(
                system,
                user,
                sources,
                queries,
                call_documents,
                encoding=record["encoding"],
                token_budget=expanded_budget,
            )
        count = tokens(system + "\n" + user, record["encoding"])
        request_hash = hashlib.sha256((system + "\n" + user).encode()).hexdigest()
        for _, claim, _, _ in selected:
            claim["implementation"]["positive_review"].update(
                status="pending",
                request_sha256=request_hash,
                review_input_tokens=count,
                original_input_tokens=record["initial_input_tokens"],
                before_paper_input_tokens=record["before_paper_tokens"],
                supplied_files=list(sources),
                **({"call_context": call_metadata} if call_metadata is not None else {}),
            )
        calls += 1
        try:
            reviews = handler.send_and_parse(
                user, partial(parse_reviews, expected_indices={i for i, *_ in selected}), system
            )
        except Exception as error:
            for _, claim, _, _ in selected:
                claim["implementation"]["positive_review"].update(status="failed", error_type=type(error).__name__)
            continue
        by_index = {item["index"]: item for item in reviews}
        for index, claim, path, source in selected:
            impl = claim["implementation"]
            review = by_index[index]
            meta = impl["positive_review"]
            meta.update(status="kept", response=review)
            if review["decision"] == "insufficient_context":
                meta["status"] = "retained_insufficient_context"
            elif review["decision"] == "contradicted":
                if (
                    review["evidence_file"] != path
                    or not review["code_quote"].strip()
                    or not any(
                        review["code_quote"] in fragment for fragment in [source] + extra_fragments.get(path, [])
                    )
                    or not review["claim_quote"].strip()
                    or review["claim_quote"] not in claim["claim"]
                    or "... (truncated," in review["code_quote"]
                    or "[Source lines " in review["code_quote"]
                ):
                    meta["status"] = "retained_invalid_evidence"
                elif review["confidence"] == "low":
                    meta["status"] = "retained_low_confidence"
                else:
                    previous = deepcopy({k: v for k, v in impl.items() if k != "positive_review"})
                    meta.update(status="rejected", before_review=previous)
                    impl.update(implemented=False, confidence=review["confidence"], explanation=review["explanation"])
