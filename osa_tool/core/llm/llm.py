import asyncio
import base64
import inspect
import json
import logging
import os
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

import dotenv
from json_repair import repair_json
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, ValidationError

from osa_tool.config.settings import ModelSettings
from osa_tool.core.llm.connectors import create_llm_connector
from osa_tool.utils.logger import logger
from osa_tool.utils.response_cleaner import JsonParseError
from osa_tool.utils.token_counter import count_tokens, truncate_to_tokens


def _is_pydantic_model(parser: Any) -> bool:
    return isinstance(parser, type) and issubclass(parser, BaseModel)


def _parse_llm_response(raw: str, parser: Any) -> Any:
    """Repair LLM JSON and normalize to the type expected by ``parser``."""
    if parser is None:
        return repair_json(json_str=raw, ensure_ascii=False, return_objects=True)

    if _is_pydantic_model(parser):
        repaired = repair_json(
            json_str=raw,
            ensure_ascii=False,
            return_objects=True,
            schema=parser,
        )
        return parser.model_validate(repaired)

    if callable(parser):
        return parser(raw)

    raise TypeError(f"Unsupported parser type: {type(parser)!r}")


class ModelHandler(ABC):
    """
    Class: modelHandler
    This class handles the sending of requests to a specified URL and the initialization of payloads for instances.

    Methods:
     send_request: Sends a request to a specified URL and returns the response. The response is of type requests.Response.

     initialize_payload: Initializes the payload for the instance using the provided configuration and prompt.
      The payload is generated using the payloadFactory and is then converted to payload completions and stored in the instance's payload attribute.
      The method takes two arguments: config which are the configuration settings to be used for payload generation,
      and prompt which is the prompt to be used for payload generation. The method does not return anything.
    """

    url: str
    payload: dict

    @abstractmethod
    def send_request(self, prompt: str, system_message: str = None, retry_delay: float = 1) -> str: ...

    @abstractmethod
    def send_and_parse(self, prompt: str, parser: Any, system_message: str = None, retry_delay: float = 0.5): ...

    @abstractmethod
    async def async_request(self, prompt: str, system_message: str = None, retry_delay: float = 1) -> str: ...

    @abstractmethod
    async def async_send_and_parse(
        self,
        prompt: str,
        parser: Any,
        system_message: str = None,
        retry_delay: float = 0.5,
    ): ...

    @abstractmethod
    async def generate_concurrently(self, prompts: list[str], system_message: str = None) -> list: ...

    @abstractmethod
    def run_chain(
        self, prompt: str, parser: PydanticOutputParser, system_message: str = None, retry_delay: float = 0.5
    ) -> Any: ...

    @abstractmethod
    async def async_run_chain(
        self, prompt: str, parser: PydanticOutputParser, system_message: str = None, retry_delay: float = 0.5
    ) -> Any: ...

    def initialize_payload(self, model_settings: ModelSettings, prompt: str, system_message: str = None) -> None:
        """
        Initializes the payload for the instance.

        This method uses the provided configuration and prompt to generate a payload using the payloadFactory.
        The generated payload is then converted to payload completions and stored in the instance's payload attribute.

        Args:
            model_settings: The model settings to use for payload generation.
            system_message: The system message to be used for payload generation.
            prompt: The prompt to be used for payload generation.

        Returns:
            None
        """
        self.payload = PayloadFactory(
            model_settings=model_settings, prompt=prompt, system_message=system_message
        ).to_payload_completions()


class PayloadFactory:
    """
    Class: payloadFactory

    This class is responsible for creating payloads from instance variables. It is initialized with a unique job ID, temperature, tokens limit, prompt, and roles. The payloads can be used for serialization or for sending the instance data over a network.

    Methods:
     __init__:
        Initializes the instance with a unique job ID, temperature, tokens limit, prompt, and roles. The 'config' parameter should include 'llm' with 'temperature' and 'tokens' attributes. The 'prompt' parameter is the initial user prompt.

     to_payload_completions:
        Converts the instance variables to a dictionary payload for completions. This method returns a dictionary with keys 'job_id', 'meta', and 'messages'. The 'meta' key contains a nested dictionary with keys 'temperature' and 'tokens_limit'. The values for these keys are taken from the instance variables of the same names.
    """

    def __init__(self, model_settings: ModelSettings, prompt: str, system_message: str = None):
        """
        Initializes the instance with a unique job ID, temperature, tokens limit, prompt, and roles.

        Args:
            model_settings: The model settings for the instance.
            prompt: The initial user prompt.

        Returns:
            None
        """
        self.job_id = str(uuid4())
        self.temperature = model_settings.temperature
        self.tokens_limit = model_settings.max_tokens
        self.context_window = model_settings.context_window
        self.system_message = system_message or model_settings.system_prompt
        self.prompt = prompt
        self.roles = [
            SystemMessage(content=self.system_message),
            {"role": "user", "content": self.prompt},
        ]

    def to_payload_completions(self) -> dict:
        """
        Converts the instance variables to a dictionary payload for completions.

        This method takes no arguments other than the implicit 'self' and returns a dictionary
        with keys 'job_id', 'meta', and 'messages'. The 'meta' key contains a nested dictionary
        with keys 'temperature' and 'tokens_limit'. The values for these keys are taken from
        the instance variables of the same names.

        Returns:
            dict: A dictionary containing the 'job_id', 'meta', and 'messages' from the instance.
        """
        return {
            "job_id": self.job_id,
            "meta": {
                "temperature": self.temperature,
                "tokens_limit": self.tokens_limit,
                "context_window": self.context_window,
            },
            "messages": self.roles,
        }


class LangChainHandler(ModelHandler):
    """
    This class is designed to handle interactions with the different LLMs using the LangChain connector.
    It is initialized with configuration settings and can send requests to the API.

    Methods:
        __init__:
            Initializes the instance with the provided configuration settings.
            This method sets up the instance by assigning the provided configuration settings
            to the instance's config attribute.
            It also retrieves the API from the configuration settings and passes it to the _configure_api method.

        send_request:
            Sends a request and initializes the payload with the given prompt.
            This method sends a request, initializes the payload with the given prompt, and creates a chat completion
            with the specified model, messages, max tokens, and temperature from the configuration.
            It then returns the content of the first choice from the response.

        _configure_api:
            Configures the API for the instance based on the provided API name.
            This method loads environment variables, sets the URL and API key based on the provided API name,
            and initializes the LangChain connector with the set URL and API key.
    """

    def __init__(self, model_settings: ModelSettings):
        """
        Initializes the instance with the provided configuration settings.
        This method sets up the instance by assigning the provided configuration settings to the instance's config attribute.
        It also retrieves the API from the configuration settings and passes it to the _configure_api method.
        Args:
            model_settings: The model settings to use for this handler.
        Returns:
            None
        """
        self.model_settings = model_settings
        self._original_primary_model = model_settings.model
        self.max_retries = model_settings.max_retries
        self.last_successful_model: str | None = None
        self.successful_models: list[str] = []
        self._configure_api(model_name=model_settings.model)

    def _record_successful_model(self, model: str) -> None:
        """Keep ordered per-handler model provenance without duplicating repeated calls."""
        self.last_successful_model = model
        if model not in self.successful_models:
            self.successful_models.append(model)

    def reset_model_provenance(self) -> None:
        """Clear model-use history before starting an independent analysis document."""
        self.last_successful_model = None
        self.successful_models.clear()

    def reset_to_primary_model(self) -> None:
        """Explicitly restore primary model configuration."""
        primary = self._original_primary_model
        if self.model_settings.model != primary:
            logger.info(f"Resetting model from `{self.model_settings.model}` to `{primary}`")
            self._configure_api(model_name=primary)
            self.model_settings.model = primary

    def _iter_configured_models(self):
        """
        Generator that yields for each model attempt, handling fallback configuration
        and logging side effects automatically.
        """
        models_to_try = [self.model_settings.model, *self.model_settings.fallback_models]

        for model_idx, model in enumerate(models_to_try):
            if model_idx > 0:
                logger.warning(
                    f"Model '{self.model_settings.model}' failed. Falling back to model '{model}' ({model_idx + 1}/{len(models_to_try)})"
                )
                self._configure_api(model_name=model)
                self.model_settings.model = model

            yield model

    def _prepare_messages(self, prompt: str, system_message: str) -> list:
        """
        Shared logic to prepare the payload and extract messages.
        """
        effective_system_message = system_message or self.model_settings.system_prompt
        system_tokens = count_tokens(effective_system_message, self.model_settings.encoder)
        original_user_tokens = count_tokens(prompt, self.model_settings.encoder)
        safe_prompt = self._limit_tokens(prompt, reserved_tokens=system_tokens)
        sent_user_tokens = count_tokens(safe_prompt, self.model_settings.encoder)
        logger.debug(
            "LLM token budget: model=%s, context_window=%s, max_output_tokens=%s, "
            "system_tokens=%s, user_tokens=%s, sent_user_tokens=%s, truncated=%s",
            self.model_settings.model,
            self.model_settings.context_window,
            self.model_settings.max_tokens,
            system_tokens,
            original_user_tokens,
            sent_user_tokens,
            sent_user_tokens < original_user_tokens,
        )
        self.initialize_payload(self.model_settings, safe_prompt, system_message)
        return self.payload["messages"]

    def _log_response_debug(self, content: Any, request_kind: str) -> None:
        if not logger.isEnabledFor(logging.DEBUG):
            return
        content_text = content if isinstance(content, str) else str(content)
        try:
            response_tokens: int | str = count_tokens(content_text, self.model_settings.encoder)
        except Exception as exc:
            response_tokens = "unavailable"
            logger.debug("%s LLM response token counting failed: %r", request_kind, exc)
        logger.debug(
            "%s LLM response: tokens=%s, max_output_tokens=%s, characters=%s\n%s",
            request_kind,
            response_tokens,
            self.model_settings.max_tokens,
            len(content_text),
            content_text,
        )

    def send_request(self, prompt: str, system_message: str = None, retry_delay: float = 1) -> str:
        """
        Sends a request using primary model, falling back to alternatives on failure.

        SIDE EFFECT: On fallback success, updates `self.model_settings.model`
        to the working fallback model. Does NOT automatically restore primary model.

        Attempts the primary model first (without reconfiguration). If it fails,
        sequentially tries models from `model_settings.fallback_models` until
        successful or all options are exhausted.

        Args:
            prompt: User prompt text.
            system_message: Optional system message to include in the payload.

        Returns:
            Model response content as string.

        Raises:
            Exception: Last exception encountered after exhausting all models.
        """
        last_error = None

        for model in self._iter_configured_models():
            try:
                logger.debug("Sending synchronous LLM request with model %s", model)
                messages = self._prepare_messages(prompt, system_message)
                response = self.client.invoke(messages)
                content = response.content
                self._record_successful_model(model)
                logger.info("Synchronous LLM request completed with model %s", model)
                self._log_response_debug(content, "Synchronous")
                return content
            except Exception as e:
                last_error = e
                logger.debug(repr(e))
                time.sleep(retry_delay)

        logger.error(f"All models failed. Last error: {last_error}")
        raise last_error

    async def async_request_pdf(self, pdf_path: Path, parser: str, retry_delay: float = 1) -> dict[str, Any]:
        """Ask OpenRouter to parse one PDF and return its raw chat-completion response.

        The raw response is required because OpenRouter's file annotations are a
        provider extension to the standard OpenAI chat-completion schema.
        """
        if parser not in {"mistral-ocr", "cloudflare-ai"}:
            raise ValueError(f"Unsupported OpenRouter PDF parser: {parser}")

        hostname = urlparse(self.model_settings.base_url).hostname or ""
        api = getattr(self.model_settings, "api", None)
        if api not in {None, "openai"} or (hostname != "openrouter.ai" and not hostname.endswith(".openrouter.ai")):
            message = (
                f"The {parser} PDF parser requires an OpenRouter base URL and api='openai'; "
                f"configured api={api!r}, base_url={self.model_settings.base_url!r}."
            )
            if api == "host":
                message += " The host provider uses Codex and ignores base_url."
            message += " Configure the OpenRouter API or select the Marker parser."
            logger.warning("PDF parsing stopped: %s", message)
            raise ValueError(message)

        path = Path(pdf_path)
        file_data = base64.b64encode(path.read_bytes()).decode("ascii")
        message = {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Parse the attached PDF with the configured file parser. "
                        "Reply only with OK; the caller reads document text from the file annotation."
                    ),
                },
                {
                    "type": "file",
                    "file": {
                        "filename": path.name,
                        "file_data": f"data:application/pdf;base64,{file_data}",
                    },
                },
            ],
        }
        last_error: Exception | None = None
        for model in self._iter_configured_models():
            try:
                raw_response = await self.client.root_async_client.chat.completions.with_raw_response.create(
                    model=model,
                    messages=[message],
                    max_tokens=8,
                    extra_body={
                        "provider": {"only": self.model_settings.allowed_providers},
                        "plugins": [{"id": "file-parser", "pdf": {"engine": parser}}],
                    },
                )
            except Exception as exc:
                error_body = getattr(exc, "body", None)
                if not isinstance(error_body, dict):
                    response = getattr(exc, "response", None)
                    response_json = getattr(response, "json", None)
                    if callable(response_json):
                        try:
                            error_body = response_json()
                        except Exception:
                            error_body = None
                error = error_body.get("error") if isinstance(error_body, dict) else None
                metadata = error.get("metadata") if isinstance(error, dict) else None
                annotations = metadata.get("file_annotations") if isinstance(metadata, dict) else None
                if isinstance(annotations, list) and annotations:
                    logger.info(
                        "OpenRouter parsed the PDF for model %s but completion failed; reusing its file annotations",
                        model,
                    )
                    return error_body

                last_error = exc
                logger.debug("OpenRouter PDF parsing request failed with model %s: %r", model, exc)
                await asyncio.sleep(retry_delay)
                continue

            # OpenAI response wrappers expose ``text`` as an async method, while
            # other compatible wrappers expose the already-decoded string as a
            # property. Support both forms without retrying a successful request.
            response_text = getattr(raw_response, "text", None)
            if callable(response_text):
                response_text = response_text()
            if inspect.isawaitable(response_text):
                response_text = await response_text
            if not isinstance(response_text, str):
                raise ValueError("OpenRouter returned no text body for PDF parsing")
            try:
                response = json.loads(response_text)
            except json.JSONDecodeError as exc:
                raise ValueError("OpenRouter returned invalid JSON for PDF parsing") from exc
            if not isinstance(response, dict):
                raise ValueError("OpenRouter returned a non-object response for PDF parsing")
            self._record_successful_model(model)
            return response

        if last_error is not None:
            raise last_error
        raise RuntimeError("No paper-claims model was configured for OpenRouter PDF parsing")

    def send_and_parse(self, prompt: str, parser: Any, system_message: str = None, retry_delay: float = 0.5):
        """
        Sends a prompt to the LLM, applies a parser to the response, and retries on parsing or validation errors.

        This method attempts to send the request up to `self.max_retries` times.
        If the parser raises `JsonParseError` or `pydantic.ValidationError`,
        the request is retried with a delay. If all attempts fail, the last raw
        LLM response is logged at DEBUG level and the last exception is raised.

        Args:
            prompt (str): The prompt to send to the LLM.
            parser: Either a ``Callable[[str], Any]`` on the raw model text, or a Pydantic ``BaseModel`` subclass.
            system_message (str, optional): The system message to initialize the payload with.
            retry_delay (float, optional): Delay in seconds between retry attempts. Defaults to 0.5.

        Returns:
            Any: The successfully parsed result from the parser.

        Raises:
            JsonParseError: If JSON parsing fails after all retries.
            ValidationError: If pydantic validation fails after all retries.
        """
        last_error = None
        last_raw = None

        for attempt in range(1, self.max_retries + 1):
            last_raw = self.send_request(prompt, system_message)

            try:
                result = _parse_llm_response(last_raw, parser)

                logger.info(f"Send and parse request success on attempt {attempt}/{self.max_retries}.")
                return result
            except (ValueError, ValidationError, JsonParseError, TypeError) as e:
                last_error = e
                logger.warning(f"Parse failed (attempt {attempt}/{self.max_retries}): {e}")

                if attempt < self.max_retries:
                    time.sleep(retry_delay)

        logger.debug("Final failed LLM response after retries:\n%s", last_raw)
        logger.debug(repr(last_error))
        raise last_error

    async def async_request(self, prompt: str, system_message: str = None, retry_delay: float = 1) -> str:
        """
        Asynchronous alternative of send_request method.
        Sends an async request using primary model, falling back to alternatives on failure.

        SIDE EFFECT: On fallback success, updates `self.model_settings.model`
        to the working fallback model. Does NOT automatically restore primary model.

        Attempts the primary model first (without reconfiguration). If it fails,
        sequentially tries models from `model_settings.fallback_models` until
        successful or all options are exhausted.

        Args:
            prompt: User prompt text.
            system_message: Optional system message to include in the payload.

        Returns:
            Model response content as string.

        Raises:
            Exception: Last exception encountered after exhausting all models.
        """
        last_error = None

        for model in self._iter_configured_models():
            try:
                logger.debug("Sending asynchronous LLM request with model %s", model)
                messages = self._prepare_messages(prompt, system_message)
                logger.debug("Async LLM request messages:\n%s", messages)
                response = await self.client.ainvoke(messages)
                content = response.content
                self._record_successful_model(model)
                logger.info("Asynchronous LLM request completed with model %s", model)
                self._log_response_debug(content, "Asynchronous")
                return content
            except Exception as e:
                last_error = e
                logger.debug(repr(e))
                await asyncio.sleep(retry_delay)

        logger.error(f"All models failed. Last error: {last_error}")
        raise last_error

    async def async_request_with_images(self, prompt, system_message=None, *, images, retry_delay: float = 1):
        """Multimodal counterpart of ``async_request`` with the same primary/fallback model order.

        A configured model that rejects image input fails like any other request and the next
        fallback model is tried; the last error is raised when every model fails.
        """
        blocks = [{"type": "text", "text": prompt}]
        for image in images:
            encoded = base64.b64encode(Path(image).read_bytes()).decode("ascii")
            blocks.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{encoded}"}})
        messages = [
            SystemMessage(content=system_message or self.model_settings.system_prompt),
            HumanMessage(content=blocks),
        ]
        last_error = None
        for model in self._iter_configured_models():
            try:
                logger.debug("Sending asynchronous multimodal LLM request with model %s", model)
                response = await self.client.ainvoke(messages)
                self._record_successful_model(model)
                return response.content
            except Exception as e:
                last_error = e
                logger.debug(repr(e))
                await asyncio.sleep(retry_delay)
        logger.error(f"All models failed for the multimodal request. Last error: {last_error}")
        raise last_error

    async def async_send_and_parse(
        self,
        prompt: str,
        parser: Any,
        system_message: str = None,
        retry_delay: float = 0.5,
    ):
        """
        Asynchronously sends a prompt to the LLM, applies a parser to the response,
        and retries on parsing errors.

        This method attempts to send the request up to `self.max_retries` times.
        If the parser raises `JsonParseError` or `pydantic.ValidationError`,
        the request is retried with a delay. If all attempts fail, the last raw
        LLM response is logged at DEBUG level and the last exception is raised.

        Args:
            prompt (str): The prompt to send to the LLM.
            parser: Callable on raw text, or a Pydantic ``BaseModel`` subclass (same as ``send_and_parse``).
            system_message (str, optional): The system message to initialize the payload with.
            retry_delay (float, optional): Delay in seconds between retry attempts. Defaults to 0.5.

        Returns:
            Any: The successfully parsed result from the parser.

        Raises:
            JsonParseError: If JSON parsing fails after all retries.
            ValidationError: If pydantic validation fails after all retries.
        """
        last_error = None
        last_raw = None

        for attempt in range(1, self.max_retries + 1):
            last_raw = await self.async_request(prompt, system_message)

            try:
                result = _parse_llm_response(last_raw, parser)

                logger.info(f"Async send and parse request success on attempt {attempt}/{self.max_retries}.")
                return result

            except (ValueError, ValidationError, JsonParseError, TypeError) as e:
                last_error = e
                logger.warning(f"Async parse failed (attempt {attempt}/{self.max_retries}): {e}")
                self.reset_to_primary_model()

                if attempt < self.max_retries:
                    await asyncio.sleep(retry_delay)

        logger.debug("Final failed async LLM response after retries:\n%s", last_raw)
        logger.debug(repr(last_error))
        raise last_error

    async def generate_concurrently(self, prompts: list[str], system_message: str = None) -> list[str]:
        """
        Sends a batch of requests to the specified llm server endpoint.
        Requests would be sent in concurrent format and processed in the order of their input.

        Args:
            prompts: The batch of prompts to send on llm server endpoint.
            system_message (str, optional): The system message to initialize the payload with.

        Returns:
            list[str]: The list of responses from awaited coroutines.
        """
        coroutines = [self.async_request(p, system_message) for p in prompts]
        return await asyncio.gather(*coroutines)

    def run_chain(
        self, prompt: str, parser: PydanticOutputParser, system_message: str = None, retry_delay: float = 0.5
    ) -> Any:
        """
        Runs a structured LLM chain synchronously, parses the output, and retries on errors.

        The chain follows the sequence:
            prompt → system prompt → LLM → parser → validated object

        Args:
            prompt (str): The user input prompt to send to the LLM.
            parser (PydanticOutputParser): The parser used to validate and transform the LLM output.
            system_message (str, optional): Optional system message to provide context to the LLM.
            retry_delay (float, optional): Delay in seconds between retry attempts. Defaults to 0.5.

        Returns:
            Any: The successfully parsed object returned by the parser.

        Raises:
            Exception: The last exception encountered if all retry attempts fail.
        """
        chain = (
            ChatPromptTemplate.from_messages(
                [("system", system_message or self.model_settings.system_prompt), ("user", "{input}")]
            )
            | self.client
            | parser
        )

        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                result = chain.invoke({"input": prompt})

                logger.info(
                    f"Run chain success on attempt {attempt}/{self.max_retries}. " f"Parser={parser.__class__.__name__}"
                )
                return result

            except Exception as e:
                last_error = e
                logger.warning(f"Run chain failed (attempt {attempt}/{self.max_retries}): {e}")

                if attempt < self.max_retries:
                    time.sleep(retry_delay)

        logger.debug(repr(last_error))
        raise last_error

    async def async_run_chain(
        self, prompt: str, parser: PydanticOutputParser, system_message: str = None, retry_delay: float = 0.5
    ) -> Any:
        """
        Runs a structured LLM chain asynchronously, parses the output, and retries on errors.

        The chain follows the sequence:
            prompt → system prompt → LLM → parser → validated object

        Args:
            prompt (str): The user input prompt to send to the LLM.
            parser (PydanticOutputParser): The parser used to validate and transform the LLM output.
            system_message (str, optional): Optional system message to provide context to the LLM.
            retry_delay (float, optional): Delay in seconds between retry attempts. Defaults to 0.5.

        Returns:
            Any: The successfully parsed object returned by the parser.

        Raises:
            Exception: The last exception encountered if all retry attempts fail.
        """
        chain = (
            ChatPromptTemplate.from_messages(
                [("system", system_message or self.model_settings.system_prompt), ("user", "{input}")]
            )
            | self.client
            | parser
        )

        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                result = await chain.ainvoke({"input": prompt})

                logger.info(
                    f"Async chain success on attempt {attempt}/{self.max_retries}. "
                    f"Parser={parser.__class__.__name__}"
                )
                return result

            except Exception as e:
                last_error = e
                logger.warning(f"Async run_chain failed (attempt {attempt}/{self.max_retries}): {e}")

                if attempt < self.max_retries:
                    await asyncio.sleep(retry_delay)

        logger.debug(repr(last_error))
        raise

    def _resolve_base_url(self) -> str:
        """Returns the endpoint to call for the configured LLM API type."""
        if self.model_settings.api == "itmo":
            return os.getenv("ITMO_MODEL_URL", self.model_settings.base_url)
        if self.model_settings.api == "ollama":
            # localhost is an AnyHttpUrl; the chat model requires a plain string
            return str(self.model_settings.localhost)
        return self.model_settings.base_url

    def _get_llm_params(self, model_name: str | None = None):
        """Extract LLM parameters from config"""
        llm_params = ["temperature", "max_tokens", "top_p"]

        params = {
            name: getattr(self.model_settings, name)
            for name in llm_params
            if getattr(self.model_settings, name, None) is not None
        }
        if (
            self.model_settings.api == "openai"
            and urlparse(self.model_settings.base_url).hostname == "api.openai.com"
            and (model_name or self.model_settings.model).startswith(("gpt-6-", "gpt-6."))
        ):
            params.pop("temperature", None)
            params.pop("top_p", None)
        return params

    def _configure_api(self, model_name: str) -> None:
        """
        Configures the API for the instance based on the provided API name.

        This method loads environment variables, sets the URL and API key based on the provided API name,
        and initializes the OpenAI client with the set URL and API key.

        Returns:
            None
        """
        # override=True so an updated API key in .env is honoured even when a stale
        # key is still present in the OS environment (its absence caused confusing
        # 401 "User not found" errors)
        dotenv.load_dotenv(override=True)

        params = self._get_llm_params(model_name)
        if urlparse(self.model_settings.base_url).hostname != "api.openai.com":
            params["extra_body"] = {"providers": {"only": self.model_settings.allowed_providers}}
        self.client = create_llm_connector(
            api=self.model_settings.api,
            base_url=self._resolve_base_url(),
            model=model_name,
            **params,
        )

    def _limit_tokens(
        self,
        text: str,
        safety_buffer: int = 100,
        mode: str = "middle-out",
        reserved_tokens: int = 0,
    ) -> str:
        """
        Limits text to fit within the model's context window.

        Calculates: Available Input = Total Context - Max Output - Safety Buffer
        """
        max_input_tokens = (
            self.model_settings.context_window - self.model_settings.max_tokens - safety_buffer - reserved_tokens
        )
        if max_input_tokens <= 0:
            raise ValueError(
                "Invalid LLM token budget: context_window "
                f"({self.model_settings.context_window}) must exceed max_tokens "
                f"({self.model_settings.max_tokens}) + system tokens ({reserved_tokens}) "
                f"+ safety buffer ({safety_buffer}). Reduce max_tokens or increase context_window."
            )

        input_tokens = count_tokens(text, self.model_settings.encoder)
        if input_tokens <= max_input_tokens:
            return text

        logger.warning(
            "LLM user prompt exceeds the input budget and will be truncated: "
            "input_tokens=%s, available_input_tokens=%s, strategy=%s, model=%s",
            input_tokens,
            max_input_tokens,
            mode,
            self.model_settings.model,
        )
        return truncate_to_tokens(
            text,
            max_input_tokens,
            self.model_settings.encoder,
            mode=mode,
        )


class ModelHandlerFactory:
    """
    Class: modelHandlerFactory

    This class is responsible for creating handlers based on the configuration of the class. It supports the creation of handlers for different types of models.

    Methods:
     build:
        Builds and returns a model handler instance based on the given configuration.
    """

    @classmethod
    def build(cls, model_settings: ModelSettings) -> ModelHandler:
        """
        Builds and returns a handler based on the configuration of the class.

        This method retrieves the configuration from the class
        and then creates and returns a handler using the configuration.

        Args:
            model_settings: The model settings to use for the handler.
            cls: The class from which the configuration is retrieved.

        Returns:
            ModelHandler: An instance of the appropriate model handler.
        """
        if model_settings.api == "host":
            from osa_tool.core.llm.host import HostLlmHandler

            return HostLlmHandler(model_settings)
        return LangChainHandler(model_settings)
