import pytest
from fastapi.testclient import TestClient
from openai import OpenAIError

from app.config import get_settings
from app.llm import LLMResult, get_llm
from app.main import app


class RecordingLLM:
    def __init__(self, text="A short summary.  "):
        self.text = text
        self.calls = []

    async def complete(self, message, system=None):
        self.calls.append((message, system))
        return LLMResult(self.text, "fake-model", 20, 5)


@pytest.fixture
def llm():
    fake = RecordingLLM()
    app.dependency_overrides[get_llm] = lambda: fake
    yield fake
    app.dependency_overrides.clear()  # don't leak the override into other tests


@pytest.fixture
def client(llm):
    return TestClient(app)


def test_summarize_returns_summary_and_usage(client, llm):
    r = client.post("/summarize", json={"text": "Long article text.", "max_words": 30})
    assert r.status_code == 200
    body = r.json()
    assert body["summary"] == "A short summary."  # whitespace stripped
    assert body["model"] == "fake-model" and body["input_tokens"] == 20
    message, system = llm.calls[0]
    assert "Long article text." in message
    assert "30 words" in system


def test_summarize_defaults_to_100_words(client, llm):
    client.post("/summarize", json={"text": "x"})
    assert "100 words" in llm.calls[0][1]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"text": ""},
        {"text": "x" * 20001},
        {"text": "ok", "max_words": 5},
        {"text": "ok", "max_words": 501},
    ],
)
def test_summarize_rejects_bad_input(client, llm, payload):
    assert client.post("/summarize", json=payload).status_code == 422
    assert llm.calls == []  # the model is never called on bad input


def test_summarize_maps_provider_errors_to_502(client):
    class Boom:
        async def complete(self, message, system=None):
            raise OpenAIError("boom")

    app.dependency_overrides[get_llm] = lambda: Boom()
    assert client.post("/summarize", json={"text": "hi"}).status_code == 502


def test_cors_preflight_allows_configured_origin_only(client):
    origin = get_settings().cors_origin_list[0]
    ask = {"Access-Control-Request-Method": "POST"}
    ok = client.options("/summarize", headers={"Origin": origin, **ask})
    assert ok.status_code == 200
    assert ok.headers["access-control-allow-origin"] == origin
    bad = client.options("/summarize", headers={"Origin": "https://evil.example", **ask})
    assert bad.status_code == 400
    assert "access-control-allow-origin" not in bad.headers