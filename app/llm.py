import logging
from dataclasses import dataclass
from typing import Any, Protocol

from anthropic import AsyncAnthropic
from openai import AsyncOpenAI

from app.config import get_settings

log = logging.getLogger("llm")


@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int


class LLM(Protocol):
    async def complete(self, message: str, system: str | None = None) -> LLMResult: ...


class AnthropicLLM:
    """Thin wrapper so the rest of the app (and tests) never touch the SDK directly."""

    def __init__(self) -> None:
        s = get_settings()
        self._client = AsyncAnthropic(api_key=s.anthropic_api_key)
        self._model = s.anthropic_model
        self._max_tokens = s.max_tokens

    async def complete(self, message: str, system: str | None = None) -> LLMResult:
        kwargs = {"system": system} if system else {}
        resp = await self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            messages=[{"role": "user", "content": message}],
            **kwargs,
        )
        text = "".join(b.text for b in resp.content if b.type == "text")
        return LLMResult(text, resp.model, resp.usage.input_tokens, resp.usage.output_tokens)


# def get_llm() -> LLM:
    # return AnthropicLLM()

class OpenAICompatLLM:
    """Any OpenAI-compatible chat endpoint: Gemini, Groq, OpenRouter, Ollama, ..."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        max_tokens: int,
        client: Any = None,  # injectable for tests
    ) -> None:
        self._client = client or AsyncOpenAI(
            api_key=api_key or "none", base_url=base_url, max_retries=6
        )
        self._model = model
        self._max_tokens = max_tokens

    async def complete(self, message: str, system: str | None = None) -> LLMResult:
        msgs: list[dict[str, str]] = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.append({"role": "user", "content": message})
        resp = await self._client.chat.completions.create(
            model=self._model, messages=msgs, max_tokens=self._max_tokens
        )
        choice = resp.choices[0]
        text = choice.message.content or ""
        if not text:
            log.warning(
                "empty reply model=%s finish_reason=%s (try raising MAX_TOKENS)",
                self._model,
                choice.finish_reason,
            )
        usage = resp.usage
        return LLMResult(
            text,
            resp.model or self._model,
            usage.prompt_tokens if usage else 0,
            usage.completion_tokens if usage else 0,
        )


def get_llm() -> LLM:
    s = get_settings()
    if s.llm_provider == "gemini":
        return OpenAICompatLLM(
            api_key=s.gemini_api_key,
            base_url=s.gemini_base_url,
            model=s.gemini_model,
            max_tokens=s.max_tokens,
        )
    if s.llm_provider == "openai_compat":
        return OpenAICompatLLM(
            api_key=s.llm_api_key,
            base_url=s.llm_base_url,
            model=s.llm_model,
            max_tokens=s.max_tokens,
        )
    return AnthropicLLM()