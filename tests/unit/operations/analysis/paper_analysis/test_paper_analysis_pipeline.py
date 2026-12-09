"""Tests for optional repository-quality scoring in paper analysis."""

from __future__ import annotations

import builtins
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from osa_tool.config.settings import PaperAnalysisSettings, PaperClaimsSettings
from osa_tool.operations.analysis.artifacts import ModelProvenance
from osa_tool.operations.analysis.paper_claims.models import ClaimExtractionResult, ExtractionMetadata
from osa_tool.operations.analysis.paper_analysis import (
    ClaimVerificationResult,
    PaperAnalysisOperation,
    PaperAnalysisRequest,
)


def _verification_result() -> ClaimVerificationResult:
    return ClaimVerificationResult.model_validate(
        {
            "claims": [],
            "selection": {
                "only_high_medium_verifiability": True,
                "allowed_verifiability": ["high", "medium"],
                "hide_low_confidence": True,
            },
            "stats": {
                "source_total": 1,
                "eligible_total": 1,
                "scored_total": 1,
                "excluded_low_verifiability": 0,
                "excluded_invalid_verifiability": 0,
                "hidden_low_confidence": 0,
                "total": 1,
                "implemented": 1,
                "not_implemented": 0,
                "implementation_rate": 1.0,
                "implementation_rate_pct": 100,
            },
            "csv_stats": [],
        }
    )


def _write_fake_verification_report(_result, destination, *, source):
    destination.mkdir(parents=True, exist_ok=True)
    report_path = destination / "report.json"
    report_path.write_text(json.dumps({"meta": {"source": source}}), encoding="utf-8")
    return report_path


def _write_fake_quality_report(_report, destination, *, source):
    destination.mkdir(parents=True, exist_ok=True)
    json_path = destination / "report.json"
    text_path = destination / "report.txt"
    json_path.write_text(json.dumps({"meta": {"source": source}}), encoding="utf-8")
    text_path.write_text("quality", encoding="utf-8")
    return json_path, text_path


def _operation(tmp_path, *, include_repository_quality: bool, verifier, config_manager):
    repository = tmp_path / "repository"
    repository.mkdir()
    (repository / "main.py").write_text("print('ok')", encoding="utf-8")
    claims_path = tmp_path / "claims.json"
    claims_path.write_text(json.dumps({"claims": [{"claim": "BERT", "verifiability": "high"}]}), encoding="utf-8")
    request = PaperAnalysisRequest(
        repository=str(repository),
        claims_path=claims_path,
        output_dir=tmp_path / "analysis",
        include_repository_quality=include_repository_quality,
    )
    return PaperAnalysisOperation(
        config_manager,
        MagicMock(clone_dir=str(repository)),
        request,
        verifier_factory=lambda _clone_dir, _handler, _settings: verifier,
    )


def test_default_run_skips_quality_model_and_artifacts(monkeypatch, tmp_path):
    verifier = MagicMock()
    verifier.verify.return_value = _verification_result()
    verifier.export.side_effect = _write_fake_verification_report
    verifier.get_model_provenance.return_value = ModelProvenance(configured="verify", used=["verify"])
    config_manager = MagicMock()
    config_manager.get_paper_analysis_settings.return_value = PaperAnalysisSettings()
    model_factory = MagicMock(return_value=MagicMock())
    monkeypatch.setattr(
        "osa_tool.operations.analysis.paper_analysis.pipeline.ModelHandlerFactory.build",
        model_factory,
    )

    result = _operation(
        tmp_path,
        include_repository_quality=False,
        verifier=verifier,
        config_manager=config_manager,
    ).run()

    assert result.repository_quality is None
    assert result.artifacts.repository_quality_json_path is None
    assert result.artifacts.repository_quality_text_path is None
    assert not (tmp_path / "analysis" / "repository_quality").exists()
    model_factory.assert_called_once()
    config_manager.get_model_settings.assert_called_once_with("paper_verification")
    payload = json.loads(result.artifacts.json_path.read_text(encoding="utf-8"))
    assert payload["repository_quality"] is None
    assert set(payload["meta"]["models"]) == {"paper_claims", "paper_verification"}


def test_text_report_summarizes_diagnostics_without_reinterpreting_verdicts(monkeypatch, tmp_path):
    verification = _verification_result()
    verification.claims = [
        {
            "claim": "first",
            "implementation": {
                "implemented": True,
                "evidence_context": {"status": "outside_context", "source_truncated": None},
            },
        },
        {
            "claim": "second",
            "implementation": {
                "implemented": False,
                "evidence_context": {"status": "supplied_source", "source_truncated": True},
            },
        },
    ]
    verification.stats.source_total = verification.stats.eligible_total = verification.stats.scored_total = 2
    verification.stats.total = 2
    verification.stats.not_implemented = 1
    verification.stats.implementation_rate = 0.5
    verification.stats.implementation_rate_pct = 50
    verifier = MagicMock()
    verifier.verify.return_value = verification
    verifier.export.side_effect = _write_fake_verification_report
    verifier.get_model_provenance.return_value = ModelProvenance()
    monkeypatch.setattr("osa_tool.operations.analysis.paper_analysis.pipeline.ModelHandlerFactory.build", MagicMock())

    result = _operation(tmp_path, include_repository_quality=False, verifier=verifier, config_manager=MagicMock()).run()

    text = result.artifacts.text_path.read_text(encoding="utf-8")
    assert "Implemented claims: 1/2 (50%)" in text
    assert "diagnostic only; not a correctness verdict" in text
    assert "outside_context: 1" in text
    assert "supplied_source: 1" in text
    assert "Cited source snippets truncated: 1" in text
    payload = json.loads(result.artifacts.json_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "1.0"
    assert payload["claim_verification"]["claims"] == verification.claims


def test_enabled_run_exports_the_existing_quality_report(monkeypatch, tmp_path):
    from osa_tool.operations.analysis.repository_quality import repository_quality_scorer

    verifier = MagicMock()
    verifier.verify.return_value = _verification_result()
    verifier.export.side_effect = _write_fake_verification_report
    verifier.get_model_provenance.return_value = ModelProvenance(configured="verify", used=["verify"])
    quality = {"repo_url": "local/repository", "summary": {"score": 80}}
    scorer = MagicMock()
    scorer.get_quality_report.return_value = quality
    scorer.export_report.side_effect = _write_fake_quality_report
    scorer.get_model_provenance.return_value = ModelProvenance(configured="quality", used=["quality"])
    scorer_factory = MagicMock(return_value=scorer)
    monkeypatch.setattr(repository_quality_scorer, "RepositoryQualityScorer", scorer_factory)
    monkeypatch.setattr(
        "osa_tool.operations.analysis.paper_analysis.pipeline.ModelHandlerFactory.build",
        MagicMock(return_value=MagicMock()),
    )
    config_manager = MagicMock()
    config_manager.get_paper_analysis_settings.return_value = PaperAnalysisSettings()

    result = _operation(
        tmp_path,
        include_repository_quality=True,
        verifier=verifier,
        config_manager=config_manager,
    ).run()

    scorer_factory.assert_called_once()
    assert result.repository_quality == quality
    assert result.artifacts.repository_quality_json_path.is_file()
    assert result.artifacts.repository_quality_text_path.is_file()
    assert "repository_quality" in result.meta.models
    assert "Repository quality score: 80/100" in result.artifacts.text_path.read_text(encoding="utf-8")


def test_invalid_claim_input_fails_before_optional_quality_scoring(monkeypatch, tmp_path):
    from osa_tool.operations.analysis.repository_quality import repository_quality_scorer

    repository = tmp_path / "repository"
    repository.mkdir()
    scorer_factory = MagicMock()
    model_factory = MagicMock()
    monkeypatch.setattr(repository_quality_scorer, "RepositoryQualityScorer", scorer_factory)
    monkeypatch.setattr(
        "osa_tool.operations.analysis.paper_analysis.pipeline.ModelHandlerFactory.build",
        model_factory,
    )
    config_manager = MagicMock()
    config_manager.get_paper_analysis_settings.return_value = PaperAnalysisSettings()
    operation = PaperAnalysisOperation(
        config_manager,
        MagicMock(clone_dir=str(repository)),
        PaperAnalysisRequest(
            repository=str(repository),
            claims_path=tmp_path / "missing.json",
            output_dir=tmp_path / "analysis",
            include_repository_quality=True,
        ),
    )

    with pytest.raises(FileNotFoundError):
        operation.run()

    scorer_factory.assert_not_called()
    model_factory.assert_not_called()


@pytest.mark.parametrize(
    ("payload", "claim"),
    [
        ({"claims": [{"claim": "typed"}]}, "typed"),
        ({"result": [{"claim": "legacy"}]}, "legacy"),
        ([{"claim": "bare"}], "bare"),
    ],
)
def test_load_claims_json_accepts_resumable_formats(tmp_path, payload, claim):
    path = tmp_path / "claims.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    assert PaperAnalysisOperation.load_claims_json(path) == [{"claim": claim}]


class FakePaperClaimsHandler:
    model_settings = type("Settings", (), {"model": "claim-model"})()

    def __init__(self):
        self.responses = iter(
            [
                '[{"section_id":"s001"}]',
                '[{"claim":"The model uses BERT-base.","original_text":"The model uses BERT-base.",'
                '"category":"model_architecture","value":"BERT-base","verifiability":"high"}]',
                '[{"claim_id":"c0001","claim":"The model uses BERT-base.","contradiction":false}]',
            ]
        )
        self.prompts: list[str] = []
        self.system_messages: list[str | None] = []
        self.successful_models: list[str] = []
        self.last_successful_model: str | None = None
        self.provenance_reset_count = 0

    def reset_model_provenance(self):
        self.provenance_reset_count += 1
        self.successful_models.clear()
        self.last_successful_model = None

    async def async_request(self, prompt, system_message=None, retry_delay=1):
        self.prompts.append(prompt)
        self.system_messages.append(system_message)
        self.last_successful_model = self.model_settings.model
        if self.last_successful_model not in self.successful_models:
            self.successful_models.append(self.last_successful_model)
        return next(self.responses)


def _write_sections_json(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "sections": [
                    {
                        "section_id": "s001",
                        "name": "Method",
                        "text": "The model uses BERT-base.",
                        "heading_meta": {"raw": "2. Method", "level": 1, "numbering": "2"},
                    }
                ],
                "meta": {"producer": "unit-test"},
            }
        ),
        encoding="utf-8",
    )


def test_request_requires_exactly_one_claim_source(tmp_path):
    base = {"repository": "repo", "output_dir": tmp_path / "analysis"}

    request = PaperAnalysisRequest(**base, sections_path=tmp_path / "sections.json")

    assert request.sections_path == tmp_path / "sections.json"
    with pytest.raises(ValidationError, match="Provide exactly one"):
        PaperAnalysisRequest(**base)
    with pytest.raises(ValidationError, match="Provide exactly one"):
        PaperAnalysisRequest(
            **base,
            paper_path=tmp_path / "paper.pdf",
            sections_path=tmp_path / "sections.json",
        )


@pytest.mark.parametrize("include_context", [False, True])
def test_sections_path_analysis_exports_claims_and_never_imports_pdf_stack(monkeypatch, tmp_path, include_context):
    repository = tmp_path / "repository"
    repository.mkdir()
    (repository / "main.py").write_text("print('ok')", encoding="utf-8")
    sections_path = tmp_path / "sections.json"
    _write_sections_json(sections_path)
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    (prompts_dir / "paper_claims.toml").write_text(
        '[prompts]\nsection_filter_system = "custom section filter system"\n',
        encoding="utf-8",
    )
    handler = FakePaperClaimsHandler()
    model_factory = MagicMock(side_effect=[handler, MagicMock()])
    monkeypatch.setattr(
        "osa_tool.operations.analysis.paper_analysis.pipeline.ModelHandlerFactory.build",
        model_factory,
    )

    original_import = builtins.__import__
    blocked_modules = {
        "osa_tool.operations.analysis.paper_claims.pdf_splitter",
        "osa_tool.operations.analysis.paper_claims.marker_converter",
        "osa_tool.operations.analysis.paper_claims.openrouter_converter",
        "osa_tool.operations.analysis.paper_claims.section_parser",
    }

    def reject_pdf_stack_imports(name, *args, **kwargs):
        if any(name == blocked or name.startswith(f"{blocked}.") for blocked in blocked_modules):
            raise AssertionError(f"sections_json path must not import {name}")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", reject_pdf_stack_imports)
    verifier = MagicMock()
    verifier.verify.return_value = _verification_result()
    verifier.export.side_effect = _write_fake_verification_report
    verifier.get_model_provenance.return_value = ModelProvenance(configured="verify", used=["verify"])
    config_manager = MagicMock()
    config_manager.get_paper_analysis_settings.return_value = PaperAnalysisSettings(
        verification={"include_paper_context": include_context}
    )
    request = PaperAnalysisRequest(
        repository=str(repository),
        sections_path=sections_path,
        paper_claims_prompts_dir=prompts_dir,
        output_dir=tmp_path / "analysis",
    )

    result = PaperAnalysisOperation(
        config_manager,
        MagicMock(clone_dir=str(repository)),
        request,
        verifier_factory=lambda _clone_dir, _handler, _settings: verifier,
    ).run()

    assert result.paper_claims.source_kind == "sections_json"
    assert result.paper_claims.claim_count == 1
    assert result.paper_claims.model == ModelProvenance(configured="claim-model", used=["claim-model"])
    assert result.meta.source["paper"] == {"kind": "sections_json", "path": str(sections_path)}
    assert result.artifacts.paper_claims_claims_path.is_file()
    assert result.artifacts.paper_claims_report_path.is_file()
    assert (tmp_path / "analysis" / "paper_claims" / "sections.json").is_file()
    assert not (tmp_path / "analysis" / "paper_claims" / "document.md").exists()
    report = json.loads(result.artifacts.paper_claims_report_path.read_text(encoding="utf-8"))
    assert report["meta"]["source"]["paper"] == {"kind": "sections_json", "path": str(sections_path)}
    assert report["meta"]["source"]["upstream"] == {"producer": "unit-test"}
    assert handler.system_messages[0] == "custom section filter system"
    assert handler.provenance_reset_count == 1
    assert model_factory.call_count == 2
    if include_context:
        assert verifier.verify.call_args.kwargs["paper_text"] == "2. Method\nThe model uses BERT-base."
        assert verifier.verify.call_args.kwargs["paper_context_source"]["kind"] == "sections_json"
    else:
        assert "paper_text" not in verifier.verify.call_args.kwargs


@pytest.mark.parametrize(
    ("configured_parser", "request_parser", "expected_parser"),
    [
        ("cloudflare-ai", None, "cloudflare-ai"),
        ("marker", "mistral-ocr", "mistral-ocr"),
    ],
)
@pytest.mark.parametrize("include_context", [False, True])
def test_pdf_parser_config_and_request_override_reach_paper_pipeline(
    tmp_path, configured_parser, request_parser, expected_parser, include_context
):
    pdf = tmp_path / "paper.pdf"
    pdf.write_bytes(b"%PDF-test")
    extraction = ClaimExtractionResult(
        claims=[],
        deduplication=[],
        selected_section_ids=[],
        meta=ExtractionMetadata(configured_model="claim-model"),
    )
    pipeline_result = SimpleNamespace(extraction=extraction)
    if include_context:
        pipeline_result.converted_document = SimpleNamespace(markdown="Converted paper text.")
    observed = {}

    class FakePipeline:
        def run(self, _paper_path, options, *, show_progress):
            observed["options"] = options
            assert show_progress is False
            return pipeline_result

        def export(self, _result, _output_dir, *, legacy):
            assert legacy is False
            return tmp_path / "claims.json"

        @staticmethod
        def model_provenance_for_extraction(_result):
            return ModelProvenance(configured="claim-model", used=[])

    request = PaperAnalysisRequest(
        repository="https://github.com/example/project",
        paper_path=pdf,
        pdf_parser=request_parser,
        force_parser_refresh=True,
        output_dir=tmp_path / "analysis",
    )
    operation = PaperAnalysisOperation(
        MagicMock(),
        MagicMock(clone_dir=str(tmp_path / "repository")),
        request,
        paper_pipeline_factory=lambda _handler: FakePipeline(),
    )
    operation._include_paper_context = include_context
    operation._load_claims(
        tmp_path / "analysis",
        MagicMock(),
        PaperClaimsSettings(pdf_parser=configured_parser),
        pdf,
    )

    assert observed["options"].pdf_parser == expected_parser
    assert observed["options"].force_parser_refresh is True
    assert operation._paper_context_text == ("Converted paper text." if include_context else None)


@pytest.mark.parametrize("mode", ["disabled", "external", "missing", "empty"])
def test_claims_paper_context_preflight_and_external_source(monkeypatch, tmp_path, mode):
    path = tmp_path / "paper.txt"
    if mode in {"external", "empty"}:
        path.write_text("BERT context." if mode == "external" else "", encoding="utf-8")
    config = MagicMock()
    config.get_paper_analysis_settings.return_value = PaperAnalysisSettings(
        verification={
            "include_paper_context": mode != "disabled",
            "paper_context_path": None if mode == "missing" else path,
        }
    )
    verifier = MagicMock()
    verifier.verify.return_value = _verification_result()
    verifier.export.side_effect = _write_fake_verification_report
    verifier.get_model_provenance.return_value = ModelProvenance()
    factory = MagicMock(return_value=MagicMock())
    monkeypatch.setattr("osa_tool.operations.analysis.paper_analysis.pipeline.ModelHandlerFactory.build", factory)
    operation = _operation(tmp_path, include_repository_quality=False, verifier=verifier, config_manager=config)
    if mode in {"missing", "empty"}:
        with pytest.raises(ValueError, match="paper_context_path|empty"):
            operation.run()
        factory.assert_not_called()
        verifier.verify.assert_not_called()
    else:
        result = operation.run()
        if mode == "external":
            assert verifier.verify.call_args.kwargs["paper_text"] == "BERT context."
            assert result.meta.source["paper_context"] == {"kind": "text_file", "path": str(path)}
        else:
            assert "paper_text" not in verifier.verify.call_args.kwargs
            assert "paper_context" not in result.meta.source
