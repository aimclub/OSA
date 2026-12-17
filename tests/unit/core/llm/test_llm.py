import asyncio
import json
import logging
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pydantic import BaseModel

from osa_tool.core.llm.host import HostLlmError, HostLlmHandler, host_provider_status, run_host_llm_sync
from osa_tool.core.llm.llm import LangChainHandler, ModelHandlerFactory, PayloadFactory, _parse_llm_response
from tests.utils.fixtures.models import DummyLLMClient


class SampleOutput(BaseModel):
    items: list[str] = []


class RequiredSampleOutput(BaseModel):
    items: list[str]


def test_parse_llm_response_returns_pydantic_model() -> None:
    # Act
    result = _parse_llm_response('{"items": ["a.py"]}', SampleOutput)

    # Assert
    assert isinstance(result, SampleOutput)
    assert result.items == ["a.py"]


def test_parse_llm_response_returns_dict_when_parser_is_none() -> None:
    # Act
    result = _parse_llm_response('{"items": ["a.py"]}', None)

    # Assert
    assert result == {"items": ["a.py"]}


def test_parse_llm_response_calls_callable_parser() -> None:
    # Act
    result = _parse_llm_response('{"items": ["a.py"]}', lambda raw: {"len": len(raw)})

    # Assert
    assert result == {"len": len('{"items": ["a.py"]}')}


def test_send_and_parse_returns_pydantic_model(monkeypatch, mock_config_manager, patch_llm_connector):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)
    monkeypatch.setattr(handler, "send_request", lambda *args, **kwargs: '{"items": ["README.md"]}')

    # Act
    result = handler.send_and_parse("prompt", parser=SampleOutput)

    # Assert
    assert isinstance(result, SampleOutput)
    assert result.items == ["README.md"]


def test_payload_factory_generates_expected_structure(mock_config_manager):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    factory = PayloadFactory(model_settings, "my test prompt")

    # Act
    payload = factory.to_payload_completions()

    # Assert
    assert set(payload.keys()) == {"job_id", "meta", "messages"}
    assert payload["meta"]["temperature"] == model_settings.temperature
    assert payload["meta"]["tokens_limit"] == model_settings.max_tokens
    assert any("my test prompt" in str(msg) for msg in payload["messages"])


def test_initialize_payload_sets_payload(mock_config_manager):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)
    handler.client = DummyLLMClient()

    # Act
    handler.initialize_payload(model_settings, "init prompt")

    # Assert
    assert "messages" in handler.payload
    assert any("init prompt" in str(m) for m in handler.payload["messages"])


def test_send_request_calls_llm(monkeypatch, mock_config_manager, patch_llm_connector):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)

    # Act
    result = handler.send_request("hello world")

    # Assert
    assert result == "sync response"
    assert handler.successful_models == [model_settings.model]


def test_successful_models_tracks_primary_and_fallback_in_order(mock_config_manager, patch_llm_connector):
    model_settings = mock_config_manager.get_model_settings("general")
    primary_model = model_settings.model
    fallback_model = "fallback-model"
    model_settings.fallback_models = [fallback_model]
    handler = LangChainHandler(model_settings)

    assert handler.send_request("primary", retry_delay=0) == "sync response"

    class FailingClient:
        def invoke(self, _messages):
            raise RuntimeError("primary unavailable")

    handler.client = FailingClient()
    assert handler.send_request("fallback", retry_delay=0) == "sync response"

    assert handler.successful_models == [primary_model, fallback_model]
    assert handler.last_successful_model == fallback_model


def test_reset_model_provenance_preserves_active_model(mock_config_manager, patch_llm_connector):
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)
    handler.successful_models = ["primary", "fallback"]
    handler.last_successful_model = "fallback"
    active_model = handler.model_settings.model

    handler.reset_model_provenance()

    assert handler.successful_models == []
    assert handler.last_successful_model is None
    assert handler.model_settings.model == active_model


def test_response_debug_token_counting_is_best_effort_for_special_tokens(
    mock_config_manager, patch_llm_connector, caplog
):
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)

    with caplog.at_level(logging.DEBUG, logger="rich"):
        handler._log_response_debug("completed <|endoftext|> response", "Synchronous")

    assert "Synchronous LLM response token counting failed" in caplog.text
    assert "tokens=unavailable" in caplog.text
    assert "completed <|endoftext|> response" in caplog.text


def test_response_debug_logging_skips_token_counting_when_debug_disabled(
    monkeypatch, mock_config_manager, patch_llm_connector, caplog
):
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)
    was_called = False

    def fail_count_tokens(*args, **kwargs):
        nonlocal was_called
        was_called = True
        raise AssertionError("debug token counting should be skipped")

    monkeypatch.setattr("osa_tool.core.llm.llm.count_tokens", fail_count_tokens)

    with caplog.at_level(logging.INFO, logger="rich"):
        handler._log_response_debug("completed <|endoftext|> response", "Synchronous")

    assert was_called is False


@pytest.mark.asyncio
async def test_async_request_calls_llm(mock_config_manager, patch_llm_connector, caplog):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)

    # Act
    with caplog.at_level(logging.DEBUG, logger="rich"):
        result = await handler.async_request("async hello")

    # Assert
    assert result == "async response"
    assert "async hello" in caplog.text
    assert "async response" in caplog.text
    assert "user_tokens=" in caplog.text
    assert "max_output_tokens=" in caplog.text
    assert "Asynchronous LLM response: tokens=" in caplog.text
    assert handler.last_successful_model == model_settings.model
    assert f"completed with model {model_settings.model}" in caplog.text


@pytest.mark.asyncio
@pytest.mark.parametrize("parser", ["mistral-ocr", "cloudflare-ai"])
@pytest.mark.parametrize("text_shape", ["property", "async_method"])
async def test_async_request_pdf_sends_openrouter_file_parser_plugin(
    tmp_path, parser, text_shape, mock_config_manager, patch_llm_connector
):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.base_url = "https://openrouter.ai/api/v1"
    handler = LangChainHandler(model_settings)
    pdf_path = tmp_path / "paper.pdf"
    pdf_path.write_bytes(b"%PDF-test")
    response_text = json.dumps({"choices": [{"message": {}}]})
    raw_text = response_text if text_shape == "property" else AsyncMock(return_value=response_text)
    raw_response = SimpleNamespace(text=raw_text)
    create = AsyncMock(return_value=raw_response)
    handler.client = SimpleNamespace(
        root_async_client=SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(with_raw_response=SimpleNamespace(create=create)),
            ),
        ),
    )

    response = await handler.async_request_pdf(pdf_path, parser, retry_delay=0)

    assert response == {"choices": [{"message": {}}]}
    request = create.await_args.kwargs
    assert request["model"] == model_settings.model
    assert request["max_tokens"] == 8
    assert request["extra_body"]["plugins"] == [{"id": "file-parser", "pdf": {"engine": parser}}]
    file_part = request["messages"][0]["content"][1]
    assert file_part["type"] == "file"
    assert file_part["file"]["filename"] == "paper.pdf"
    assert file_part["file"]["file_data"].startswith("data:application/pdf;base64,")
    assert handler.successful_models == [model_settings.model]


@pytest.mark.asyncio
async def test_async_request_pdf_does_not_retry_models_when_response_body_is_invalid(
    tmp_path, mock_config_manager, patch_llm_connector
):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.base_url = "https://openrouter.ai/api/v1"
    model_settings.fallback_models = ["fallback-model"]
    handler = LangChainHandler(model_settings)
    pdf_path = tmp_path / "paper.pdf"
    pdf_path.write_bytes(b"%PDF-test")
    create = AsyncMock(return_value=SimpleNamespace(text="not-json"))
    handler.client = SimpleNamespace(
        root_async_client=SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(with_raw_response=SimpleNamespace(create=create)),
            ),
        ),
    )

    with pytest.raises(ValueError, match="returned invalid JSON"):
        await handler.async_request_pdf(pdf_path, "mistral-ocr", retry_delay=0)

    create.assert_awaited_once()


@pytest.mark.asyncio
async def test_async_request_pdf_rejects_non_openrouter_endpoint(tmp_path, mock_config_manager, patch_llm_connector):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.base_url = "https://api.openai.com/v1"
    handler = LangChainHandler(model_settings)
    pdf_path = tmp_path / "paper.pdf"
    pdf_path.write_bytes(b"%PDF-test")

    with pytest.raises(ValueError, match="requires an OpenRouter base URL"):
        await handler.async_request_pdf(pdf_path, "mistral-ocr", retry_delay=0)


def test_prepare_messages_rejects_invalid_token_budget(mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.context_window = 100
    model_settings.max_tokens = 100
    handler = LangChainHandler(model_settings)

    with pytest.raises(ValueError, match="Invalid LLM token budget"):
        handler._prepare_messages("must not disappear", "system")


def test_limit_tokens_returns_short_prompt_without_truncating(mock_config_manager, mocker):
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)
    truncator = mocker.patch("osa_tool.core.llm.llm.truncate_to_tokens")

    result = handler._limit_tokens("short prompt")

    assert result == "short prompt"
    truncator.assert_not_called()


def test_limit_tokens_warns_when_prompt_is_truncated(mock_config_manager, caplog):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.context_window = 110
    model_settings.max_tokens = 5
    handler = LangChainHandler(model_settings)

    with caplog.at_level(logging.WARNING, logger="rich"):
        result = handler._limit_tokens("This prompt contains considerably more than five tokens.")

    assert result != "This prompt contains considerably more than five tokens."
    assert "will be truncated" in caplog.text
    assert "strategy=middle-out" in caplog.text


@pytest.mark.asyncio
async def test_generate_concurrently_orders_results(mock_config_manager, patch_llm_connector):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)
    prompts = ["p1", "p2", "p3"]

    # Act
    results = await handler.generate_concurrently(prompts)

    # Assert
    assert results == ["async response"] * len(prompts)


@pytest.mark.parametrize("api", ["itmo", "ollama", "other"])
def test_resolve_base_url_varies_with_api(monkeypatch, mock_config_manager, patch_llm_connector, api):
    # Arrange
    monkeypatch.setenv("ITMO_MODEL_URL", "https://self-hosted.example/api/v1")
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = api
    handler = LangChainHandler(model_settings)

    expected = {
        "itmo": "https://self-hosted.example/api/v1",
        "ollama": str(model_settings.localhost),
        "other": model_settings.base_url,
    }[api]

    # Act
    base_url = handler._resolve_base_url()

    # Assert
    assert base_url == expected
    assert isinstance(base_url, str)


def test_get_llm_params_filters_none(mock_config_manager, patch_llm_connector):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    handler = LangChainHandler(model_settings)

    # Act
    params = handler._get_llm_params()

    # Assert
    assert "temperature" in params
    assert all(v is not None for v in params.values())


@pytest.mark.parametrize("model_name", ["gpt-6-luna", "gpt-6-sol", "gpt-6.1-sol"])
def test_direct_openai_gpt6_omits_unsupported_sampling_and_provider_fields(
    monkeypatch, mock_config_manager, model_name
):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "openai"
    model_settings.base_url = "https://api.openai.com/v1"
    model_settings.model = model_name
    captured = {}

    def fake_connector(**kwargs):
        captured.update(kwargs)
        return DummyLLMClient()

    monkeypatch.setattr("osa_tool.core.llm.llm.create_llm_connector", fake_connector)
    LangChainHandler(model_settings)

    assert captured["api"] == "openai"
    assert captured["base_url"] == "https://api.openai.com/v1"
    assert captured["model"] == model_name
    assert "temperature" not in captured
    assert "top_p" not in captured
    assert "extra_body" not in captured
    assert captured["max_tokens"] == model_settings.max_tokens


def test_model_handler_factory_builds_correct_type(mock_config_manager):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")

    # Act
    handler = ModelHandlerFactory.build(model_settings)

    # Assert
    assert isinstance(handler, LangChainHandler)


def test_model_handler_factory_builds_host_handler(mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"

    handler = ModelHandlerFactory.build(model_settings)

    assert isinstance(handler, HostLlmHandler)


def test_host_handler_command_transport_normalizes_model(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.model = "openai/gpt-5.6-luna"
    model_settings.max_tokens = 4096
    model_settings.temperature = 0.05
    model_settings.top_p = 0.95
    handler = HostLlmHandler(model_settings)
    captured = {}

    monkeypatch.delenv("HOST_LLM_BRIDGE_DIR", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "api-key-should-not-leak")
    monkeypatch.setenv("GIT_TOKEN", "git-token-should-not-leak")
    monkeypatch.setenv("VSE_GPT_KEY", "vsegpt-key-should-not-leak")
    monkeypatch.setenv("X-API-Key", "pepy-key-should-not-leak")
    monkeypatch.setenv("CODEX_HOME", "/tmp/codex-home")
    monkeypatch.setattr(
        "osa_tool.core.llm.host.host_provider_status",
        lambda: {
            "installed": True,
            "authenticated": True,
            "path": "/usr/bin/codex",
            "detail": "ready",
            "transport": "host_command",
        },
    )

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["input"] = kwargs["input"]
        captured["env"] = kwargs["env"]
        output_path = Path(command[command.index("--output-last-message") + 1])
        output_path.write_text("host response", encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("osa_tool.core.llm.host.subprocess.run", fake_run)

    result = handler.send_request("hello", system_message="system")

    assert result == "host response"
    assert captured["command"][captured["command"].index("--model") + 1] == "gpt-5.6-luna"
    developer_config = captured["command"][captured["command"].index("-c") + 1]
    assert developer_config.startswith("developer_instructions=")
    assert "system" in developer_config
    assert captured["input"] == "hello"
    assert "OPENAI_API_KEY" not in captured["env"]
    assert "GIT_TOKEN" not in captured["env"]
    assert "VSE_GPT_KEY" not in captured["env"]
    assert "X-API-Key" not in captured["env"]
    assert captured["env"]["CODEX_HOME"] == "/tmp/codex-home"
    assert handler.successful_models == ["gpt-5.6-luna"]
    assert handler.last_successful_model == "gpt-5.6-luna"


def test_run_host_llm_sync_bridge_transport_writes_request(monkeypatch, tmp_path):
    bridge_dir = tmp_path / "host-bridge"
    created_requests = []
    monkeypatch.setenv("HOST_LLM_BRIDGE_DIR", str(bridge_dir))

    def fake_sleep(_seconds):
        if created_requests:
            return
        request_paths = list((bridge_dir / "requests").glob("osa-*.json"))
        if not request_paths:
            return
        request = json.loads(request_paths[0].read_text(encoding="utf-8"))
        created_requests.append(request)
        response_path = Path(request["response_path"])
        response_path.write_text(
            json.dumps(
                {
                    "request_id": request["request_id"],
                    "model": request["model"],
                    "text": "bridge response",
                }
            ),
            encoding="utf-8",
        )

    monkeypatch.setattr("osa_tool.core.llm.host.time.sleep", fake_sleep)

    result = run_host_llm_sync(
        model="openai/gpt-5.6-luna",
        system_prompt="system",
        user_message="hello",
        timeout_seconds=1,
        max_tokens=123,
        temperature=0.2,
        top_p=0.8,
    )

    assert result == "bridge response"
    assert created_requests[0]["model"] == "gpt-5.6-luna"
    assert created_requests[0]["system_prompt"] == "system"
    assert created_requests[0]["user_message"] == "hello"
    assert created_requests[0]["prompt"] == "hello"
    assert created_requests[0]["max_tokens"] == 123
    assert created_requests[0]["temperature"] == 0.2
    assert created_requests[0]["top_p"] == 0.8
    assert created_requests[0]["generation"] == {"max_tokens": 123, "temperature": 0.2, "top_p": 0.8}
    assert not list((bridge_dir / "requests").glob("osa-*.json"))
    assert not list((bridge_dir / "responses").glob("osa-*.json"))
    assert created_requests[0]["messages"][0]["role"] == "developer"
    assert "system" in created_requests[0]["messages"][0]["content"]
    assert created_requests[0]["messages"][1] == {"role": "user", "content": "hello"}


def test_run_host_llm_sync_bridge_transport_waits_for_complete_json(monkeypatch, tmp_path):
    bridge_dir = tmp_path / "host-bridge"
    created_requests = []
    sleep_calls = 0
    monkeypatch.setenv("HOST_LLM_BRIDGE_DIR", str(bridge_dir))

    def fake_sleep(_seconds):
        nonlocal sleep_calls
        request_paths = list((bridge_dir / "requests").glob("osa-*.json"))
        if not request_paths:
            return
        request = json.loads(request_paths[0].read_text(encoding="utf-8"))
        if not created_requests:
            created_requests.append(request)
        response_path = Path(request["response_path"])
        sleep_calls += 1
        if sleep_calls == 1:
            response_path.write_text("{", encoding="utf-8")
            return
        response_path.write_text(
            json.dumps(
                {
                    "request_id": request["request_id"],
                    "model": request["model"],
                    "text": "complete bridge response",
                }
            ),
            encoding="utf-8",
        )

    monkeypatch.setattr("osa_tool.core.llm.host.time.sleep", fake_sleep)

    result = run_host_llm_sync(
        model="gpt-5.6-luna",
        system_prompt="system",
        user_message="hello",
        timeout_seconds=1,
    )

    assert result == "complete bridge response"
    assert sleep_calls >= 2
    assert not list((bridge_dir / "requests").glob("osa-*.json"))
    assert not list((bridge_dir / "responses").glob("osa-*.json"))


def test_run_host_llm_sync_command_rejects_custom_generation_controls(monkeypatch):
    monkeypatch.delenv("HOST_LLM_BRIDGE_DIR", raising=False)

    with pytest.raises(HostLlmError, match="does not expose max_tokens"):
        run_host_llm_sync(
            model="gpt-5.6-luna",
            system_prompt="system",
            user_message="hello",
            max_tokens=128,
        )


def test_host_provider_status_rejects_non_codex_command(monkeypatch):
    monkeypatch.delenv("HOST_LLM_BRIDGE_DIR", raising=False)
    monkeypatch.setenv("HOST_LLM_COMMAND", "other-llm")
    monkeypatch.setattr("osa_tool.core.llm.host.shutil.which", lambda _command: "/usr/bin/other-llm")

    status = host_provider_status()

    assert status["installed"] is False
    assert status["path"] == "/usr/bin/other-llm"
    assert "Codex CLI" in status["detail"]


@pytest.mark.parametrize(
    "executable",
    [
        "/usr/bin/codex",
        "/usr/bin/codex.exe",
        r"C:\Tools\codex.cmd",
        r"C:\Tools\codex.bat",
    ],
)
def test_host_provider_status_accepts_codex_launchers(monkeypatch, executable):
    monkeypatch.delenv("HOST_LLM_BRIDGE_DIR", raising=False)
    monkeypatch.setenv("HOST_LLM_COMMAND", "codex")
    monkeypatch.setattr("osa_tool.core.llm.host.shutil.which", lambda _command: executable)

    def fake_run(command, **_kwargs):
        assert command[:3] == [executable, "login", "status"]
        return SimpleNamespace(returncode=0, stdout="Logged in", stderr="")

    monkeypatch.setattr("osa_tool.core.llm.host.subprocess.run", fake_run)

    status = host_provider_status()

    assert status["installed"] is True
    assert status["authenticated"] is True
    assert status["path"] == executable


def test_host_provider_status_strips_secrets_from_status_probe(monkeypatch):
    captured = {}
    monkeypatch.delenv("HOST_LLM_BRIDGE_DIR", raising=False)
    monkeypatch.setenv("HOST_LLM_COMMAND", "codex")
    monkeypatch.setenv("OPENAI_API_KEY", "api-key-should-not-leak")
    monkeypatch.setenv("GIT_TOKEN", "git-token-should-not-leak")
    monkeypatch.setenv("CODEX_HOME", "/tmp/codex-home")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.example:8080")
    monkeypatch.setenv("NO_PROXY", "localhost,127.0.0.1")
    monkeypatch.setenv("http_proxy", "http://lower-proxy.example:8080")
    monkeypatch.setattr("osa_tool.core.llm.host.shutil.which", lambda _command: "/usr/bin/codex")

    def fake_run(*args, **kwargs):
        captured["env"] = kwargs["env"]
        return SimpleNamespace(returncode=0, stdout="Logged in", stderr="")

    monkeypatch.setattr("osa_tool.core.llm.host.subprocess.run", fake_run)

    status = host_provider_status()

    assert status["installed"] is True
    assert status["authenticated"] is True
    assert "OPENAI_API_KEY" not in captured["env"]
    assert "GIT_TOKEN" not in captured["env"]
    assert captured["env"]["CODEX_HOME"] == "/tmp/codex-home"
    assert captured["env"]["HTTPS_PROXY"] == "http://proxy.example:8080"
    assert captured["env"]["NO_PROXY"] == "localhost,127.0.0.1"
    # Windows normalizes environment variable names to upper case.
    assert captured["env"]["HTTP_PROXY" if os.name == "nt" else "http_proxy"] == "http://lower-proxy.example:8080"


def test_host_handler_limits_prompt_before_request(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.model = "gpt-5.6-luna"
    model_settings.context_window = 220
    model_settings.max_tokens = 10
    handler = HostLlmHandler(model_settings)
    captured = {}

    def fake_run_host_llm_sync(**kwargs):
        captured.update(kwargs)
        return "host response"

    monkeypatch.setattr("osa_tool.core.llm.host.run_host_llm_sync", fake_run_host_llm_sync)
    long_prompt = " ".join(f"token-{index}" for index in range(200))

    result = handler.send_request(long_prompt, system_message="system")

    assert result == "host response"
    assert captured["system_prompt"] == "system"
    assert captured["user_message"] != long_prompt
    assert len(captured["user_message"]) < len(long_prompt)


@pytest.mark.asyncio
async def test_host_handler_generate_concurrently_starts_all_requests(mock_config_manager, monkeypatch):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    handler = HostLlmHandler(model_settings)
    order = []

    async def fake_async_request(prompt, system_message=None):
        order.append(f"start:{prompt}")
        await asyncio.sleep(0)
        order.append(f"end:{prompt}")
        return f"response:{prompt}"

    monkeypatch.setattr(handler, "async_request", fake_async_request)

    result = await handler.generate_concurrently(["a", "b"], system_message="system")

    assert result == ["response:a", "response:b"]
    assert order[:2] == ["start:a", "start:b"]


def test_host_handler_run_chain_retries_parse_failures(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.max_retries = 2
    handler = HostLlmHandler(model_settings)
    responses = iter(["bad", "good"])
    monkeypatch.setattr(handler, "send_request", lambda *args, **kwargs: next(responses))

    class FlakyParser:
        def __init__(self):
            self.calls = 0

        def parse(self, raw):
            self.calls += 1
            if self.calls == 1:
                raise ValueError("not parseable")
            return {"raw": raw}

    parser = FlakyParser()

    result = handler.run_chain("prompt", parser=parser, retry_delay=0)

    assert result == {"raw": "good"}
    assert parser.calls == 2


def test_host_handler_send_and_parse_retries_invalid_response(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.max_retries = 2
    handler = HostLlmHandler(model_settings)
    responses = iter(['{"wrong": ["bad"]}', '{"items": ["ok"]}'])
    monkeypatch.setattr(handler, "send_request", lambda *args, **kwargs: next(responses))

    result = handler.send_and_parse("prompt", parser=RequiredSampleOutput, retry_delay=0)

    assert result.items == ["ok"]


@pytest.mark.asyncio
async def test_host_handler_async_request_records_success(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.model = "gpt-5.6-luna"
    handler = HostLlmHandler(model_settings)
    captured = {}

    async def fake_run_host_llm(**kwargs):
        captured.update(kwargs)
        return "async host response"

    monkeypatch.setattr("osa_tool.core.llm.host.run_host_llm", fake_run_host_llm)

    result = await handler.async_request("hello", system_message="system")

    assert result == "async host response"
    assert captured["model"] == "gpt-5.6-luna"
    assert captured["system_prompt"] == "system"
    assert captured["user_message"] == "hello"
    assert captured["max_tokens"] == model_settings.max_tokens
    assert captured["temperature"] == model_settings.temperature
    assert captured["top_p"] == model_settings.top_p
    assert handler.successful_models == ["gpt-5.6-luna"]


def test_host_handler_send_and_parse_retries_request_failures(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.max_retries = 2
    handler = HostLlmHandler(model_settings)
    responses = iter([HostLlmError("temporary"), '{"items": ["ok"]}'])

    def flaky_send_request(*args, **kwargs):
        response = next(responses)
        if isinstance(response, BaseException):
            raise response
        return response

    monkeypatch.setattr(handler, "send_request", flaky_send_request)

    result = handler.send_and_parse("prompt", parser=RequiredSampleOutput, retry_delay=0)

    assert result.items == ["ok"]


@pytest.mark.asyncio
async def test_host_handler_async_send_and_parse_retries_request_failures(monkeypatch, mock_config_manager):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.api = "host"
    model_settings.max_retries = 2
    handler = HostLlmHandler(model_settings)
    responses = iter([HostLlmError("temporary"), '{"items": ["ok"]}'])

    async def flaky_async_request(*args, **kwargs):
        response = next(responses)
        if isinstance(response, BaseException):
            raise response
        return response

    monkeypatch.setattr(handler, "async_request", flaky_async_request)

    result = await handler.async_send_and_parse("prompt", parser=RequiredSampleOutput, retry_delay=0)

    assert result.items == ["ok"]


def test_configure_api_loads_dotenv_with_override(mock_config_manager, patch_llm_connector, mocker):
    # Arrange: spy on load_dotenv so we can assert how it is invoked
    spy = mocker.patch("osa_tool.core.llm.llm.dotenv.load_dotenv")
    model_settings = mock_config_manager.get_model_settings("general")

    # Act
    LangChainHandler(model_settings)

    # Assert: .env must take precedence over a stale key already in the OS environment
    # (a stale OPENAI key otherwise shadows the updated .env value -> 401 "User not found")
    assert spy.called
    for call in spy.call_args_list:
        assert call.kwargs.get("override") is True


def test_langchain_handler_init(mock_config_manager):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")

    # Act
    handler = LangChainHandler(model_settings)

    # Assert
    assert handler.model_settings == model_settings
    assert handler.max_retries == model_settings.max_retries
    assert hasattr(handler, "client")


def test_payload_factory_with_system_message(mock_config_manager):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    custom_system_message = "Custom system message"
    user_prompt = "User prompt"

    # Act
    factory = PayloadFactory(model_settings, user_prompt, custom_system_message)
    payload = factory.to_payload_completions()

    # Assert
    assert factory.system_message == custom_system_message
    assert len(factory.roles) == 2
    assert "Custom system message" in str(factory.roles[0])
    assert "User prompt" in str(factory.roles[1])
    assert payload["meta"]["context_window"] == model_settings.context_window


def test_payload_factory_without_system_message(mock_config_manager):
    # Arrange
    model_settings = mock_config_manager.get_model_settings("general")
    user_prompt = "User prompt"

    # Act
    factory = PayloadFactory(model_settings, user_prompt)
    payload = factory.to_payload_completions()

    # Assert
    assert factory.system_message == model_settings.system_prompt
    assert len(factory.roles) == 2
    assert model_settings.system_prompt in str(factory.roles[0])
    assert "User prompt" in str(factory.roles[1])
    assert payload["job_id"]


@pytest.mark.asyncio
async def test_async_request_with_images_uses_the_same_fallback_models(
    tmp_path, mock_config_manager, patch_llm_connector
):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.fallback_models = ["vision-fallback"]
    handler = LangChainHandler(model_settings)
    image = tmp_path / "page1.png"
    image.write_bytes(b"not really a png")

    class TextOnlyClient:
        async def ainvoke(self, _messages):
            raise RuntimeError("image input is not supported")

    handler.client = TextOnlyClient()
    assert await handler.async_request_with_images("read the page", images=[image], retry_delay=0) == "async response"
    assert handler.last_successful_model == "vision-fallback"


@pytest.mark.asyncio
async def test_async_request_with_images_raises_the_last_error_when_every_model_fails(
    tmp_path, mock_config_manager, patch_llm_connector
):
    model_settings = mock_config_manager.get_model_settings("general")
    model_settings.fallback_models = []
    handler = LangChainHandler(model_settings)
    image = tmp_path / "page1.png"
    image.write_bytes(b"not really a png")

    class TextOnlyClient:
        async def ainvoke(self, _messages):
            raise RuntimeError("image input is not supported")

    handler.client = TextOnlyClient()
    with pytest.raises(RuntimeError, match="image input"):
        await handler.async_request_with_images("read the page", images=[image], retry_delay=0)
