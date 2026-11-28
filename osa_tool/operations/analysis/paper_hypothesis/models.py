"""Contracts for extraction; none of these models represents scientific verification."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from osa_tool.operations.analysis.artifacts import ModelProvenance

SectionRole = Literal[
    "abstract",
    "introduction",
    "method",
    "conclusion",
    "discussion",
    "results",
    "related_work",
    "references",
    "acknowledgments",
    "metadata",
    "unknown",
]
HypothesisKind = Literal["comparative", "capability", "mechanistic", "generalization"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SectionFilter(StrictModel):
    include_roles: list[SectionRole] = Field(
        default_factory=lambda: ["abstract", "introduction", "method", "results", "conclusion", "discussion"]
    )
    exclude_roles: list[SectionRole] = Field(default_factory=lambda: ["references", "acknowledgments", "metadata"])
    include_ids: list[str] = Field(default_factory=list)
    exclude_ids: list[str] = Field(default_factory=list)
    include_heading_patterns: list[str] = Field(default_factory=list)
    exclude_heading_patterns: list[str] = Field(default_factory=list)
    include_descendants: bool = True
    unknown_section_policy: Literal["retain", "report", "exclude"] = "report"

    @field_validator("include_heading_patterns", "exclude_heading_patterns")
    @classmethod
    def valid_patterns(cls, values: list[str]) -> list[str]:
        for value in values:
            re.compile(value)
        return values


class ConstructionFilter(StrictModel):
    mode: Literal["passages", "claims", "hybrid"] = "hybrid"
    allowed_kinds: list[HypothesisKind] = Field(
        default_factory=lambda: ["comparative", "capability", "mechanistic", "generalization"]
    )
    allow_synthesized: bool = True
    require_testable_outcome: bool = True
    require_claim_links: bool = False
    allow_compound: bool = True


class HypothesisOptions(StrictModel):
    sections: SectionFilter = Field(default_factory=SectionFilter)
    construction: ConstructionFilter = Field(default_factory=ConstructionFilter)
    max_retries: int = Field(default=3, ge=1)
    # A second bound is enforced from handler.model_settings, when available.
    max_input_chars: int = Field(default=24000, ge=2000)
    max_propositions: int = Field(default=200, ge=1)


class SectionDecision(StrictModel):
    section_id: str
    heading: str
    role: SectionRole
    node_ids: list[str]
    selected: bool
    reason: str


class SourceSpan(StrictModel):
    node_id: str
    field: Literal["text", "description"] = "text"
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    quote: str = Field(min_length=1)
    offsets_resolved: bool = False

    @model_validator(mode="after")
    def nonempty_span(self) -> SourceSpan:
        if self.end <= self.start or not self.quote.strip():
            raise ValueError("source span must be nonempty")
        return self


class Operationalization(StrictModel):
    metric: str | None = None
    acceptance_criterion: str | None = None
    missing_details: list[str] = Field(default_factory=list)


class ContributionAttribution(StrictModel):
    relation: Literal["paper_contribution", "background", "uncertain"]
    rationale: str = Field(min_length=1)

    @field_validator("rationale")
    @classmethod
    def nonblank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("attribution rationale must be nonblank")
        return value


class ClaimPremise(StrictModel):
    claim_id: str
    quote: str = Field(pattern=r"\S")


class ClaimSynthesis(StrictModel):
    premises: list[ClaimPremise] = Field(min_length=2)
    idea: str = Field(pattern=r"\S")


class Proposition(StrictModel):
    claim_synthesis: ClaimSynthesis | None = None
    statement: str = Field(min_length=1)
    kind: HypothesisKind
    origin: Literal["explicit", "synthesized"]
    # Optional only for loading historical artifacts; new extraction requires it.
    attribution: ContributionAttribution | None = None
    research_role: Literal["prediction", "explanation", "other"] | None = None
    subject: str = Field(min_length=1)
    mechanism: str | None = None
    expected_outcome: str | None = None
    comparator: str | None = None
    conditions: list[str] = Field(default_factory=list)
    operationalization: Operationalization = Field(default_factory=Operationalization)
    source_spans: list[SourceSpan] = Field(min_length=1)

    @field_validator("statement", "subject", "expected_outcome", "mechanism", "comparator")
    @classmethod
    def nonblank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("text must be nonblank or null")
        return value


class ClaimLink(StrictModel):
    claim_id: str
    source_artifact: str
    node_ids: list[str]
    # Co-location is context, not evidence that a hypothesis has been established.
    relation: Literal["context"] = "context"


class GroundedProposition(Proposition):
    proposition_id: str
    claim_links: list[ClaimLink] = Field(default_factory=list)


class PropositionGroup(StrictModel):
    proposition_ids: list[str] = Field(min_length=1)
    composition: Literal["all_of", "any_of"] | None = None

    @model_validator(mode="after")
    def valid_composition(self) -> PropositionGroup:
        if len(set(self.proposition_ids)) != len(self.proposition_ids):
            raise ValueError("proposition IDs must be unique")
        if (len(self.proposition_ids) > 1) != (self.composition is not None):
            raise ValueError("compound hypotheses require a composition; atomic hypotheses must omit it")
        return self


class HypothesisGroup(PropositionGroup):
    statement: str = Field(min_length=1, pattern=r"\S")


class Hypothesis(HypothesisGroup):
    hypothesis_id: str
    origin: Literal["explicit", "synthesized"]
    subhypotheses: list[GroundedProposition]


class RejectedCandidate(StrictModel):
    proposition_id: str
    statement: str
    reasons: list[str]
    attribution: ContributionAttribution | None = None


class SourceCoverage(StrictModel):
    # Historical artifacts did not measure coverage.
    status: Literal["complete", "partial", "none", "not_assessed"] = "not_assessed"
    available_characters: int = Field(default=0, ge=0)
    selected_characters: int = Field(default=0, ge=0)
    omitted_section_ids: list[str] = Field(default_factory=list)


class HypothesisResult(StrictModel):
    source: str
    document_hash: str
    claims_source: str | None = None
    claims_hash: str | None = None
    options: HypothesisOptions
    model: ModelProvenance
    sections: list[SectionDecision]
    propositions: list[GroundedProposition]
    hypotheses: list[Hypothesis]
    rejected_candidates: list[RejectedCandidate]
    unmatched_claim_ids: list[str] = Field(default_factory=list)
    diagnostics: list[str] = Field(default_factory=list)
    coverage: SourceCoverage = Field(default_factory=SourceCoverage)
    empty_result_reason: (
        Literal["no_source_content", "incomplete_source_coverage", "no_accepted_propositions"] | None
    ) = None
