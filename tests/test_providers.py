import asyncio
from types import SimpleNamespace

import pytest

from app import llm as llm_module
from app.config import Settings
from app.llm import AnthropicLLM, OpenAICompatLLM, get_llm


class FakeCompletions:
    def __init__(self, content="hello", usage=True, finish_reason="stop"):
        self.calls = []
        self._content, self._usage, self._finish = content, usage, finish_reason

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        usage = SimpleNamespace(prompt_tokens=11, completion_tokens=4) if self._usage else None
        choice = SimpleNamespace(
            message=SimpleNamespace(content=self._content), finish_reason=self._finish
        )
        return SimpleNamespace(choices=[choice], model="fake-gemini", usage=usage)


def make(completions):
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    return OpenAICompatLLM(api_key="k", base_url="http://x/", model="m1", max_tokens=99, client=client)


def test_compat_sends_system_and_user_messages():
    comp = FakeCompletions()
    res = asyncio.run(make(comp).complete("hi", system="be brief"))
    call = comp.calls[0]
    assert call["model"] == "m1" and call["max_tokens"] == 99
    assert call["messages"] == [
        {"role": "system", "content": "be brief"},
        {"role": "user", "content": "hi"},
    ]
    assert (res.text, res.model, res.input_tokens, res.output_tokens) == ("hello", "fake-gemini", 11, 4)


def test_compat_without_system_or_usage():
    comp = FakeCompletions(usage=False)
    res = asyncio.run(make(comp).complete("hi"))
    assert comp.calls[0]["messages"] == [{"role": "user", "content": "hi"}]
    assert res.input_tokens == 0 and res.output_tokens == 0


def test_compat_client_retries_transient_errors(monkeypatch):
    options = {}

    def fake_client(**kwargs):
        options.update(kwargs)
        return object()

    monkeypatch.setattr(llm_module, "AsyncOpenAI", fake_client)
    OpenAICompatLLM(api_key="k", base_url="http://x/", model="m1", max_tokens=99)

    assert options["max_retries"] == 6


def test_compat_empty_reply_is_empty_string_not_none():
    res = asyncio.run(make(FakeCompletions(content=None, finish_reason="length")).complete("hi"))
    assert res.text == ""


@pytest.fixture
def clean_env(monkeypatch):
    for name in ("ANTHROPIC_API_KEY", "GEMINI_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "LLM_PROVIDER"):
        monkeypatch.delenv(name, raising=False)


def test_missing_credential_per_provider(clean_env):
    def s(**kw):
        return Settings(_env_file=None, **kw)

    assert s(llm_provider="gemini").missing_credential() == "GEMINI_API_KEY"
    assert s(llm_provider="gemini", gemini_api_key="k").missing_credential() is None
    assert s(llm_provider="anthropic").missing_credential() == "ANTHROPIC_API_KEY"
    assert s(llm_provider="openai_compat").missing_credential() == "LLM_BASE_URL and LLM_MODEL"
    assert s(llm_provider="openai_compat", llm_base_url="http://x", llm_model="m").missing_credential() is None


def test_invalid_provider_rejected(clean_env):
    with pytest.raises(ValueError):
        Settings(_env_file=None, llm_provider="nope")


def test_get_llm_selects_provider(clean_env, monkeypatch):
    def use(**kw):
        monkeypatch.setattr(llm_module, "get_settings", lambda: Settings(_env_file=None, **kw))
        return get_llm()

    g = use(llm_provider="gemini", gemini_api_key="k")
    assert isinstance(g, OpenAICompatLLM) and g._model == "gemini-3.8-flash"
    assert str(g._client.base_url).startswith("https://generativelanguage.googleapis.com/v1beta/openai")
    o = use(llm_provider="openai_compat", llm_base_url="http://localhost:11434/v1/", llm_model="llama3.2")
    assert isinstance(o, OpenAICompatLLM) and o._model == "llama3.2"
    assert isinstance(use(llm_provider="anthropic", anthropic_api_key="k"), AnthropicLLM)