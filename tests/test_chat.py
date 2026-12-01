from fastapi.testclient import TestClient

from app.llm import LLMResult, get_llm
from app.main import app


class FakeLLM:
    async def complete(self, message, system=None):
        return LLMResult(f"echo: {message}", "fake-model", 5, 7)


def client():
    app.dependency_overrides[get_llm] = lambda: FakeLLM()
    return TestClient(app)


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_root():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"


def test_chat_returns_reply_and_usage():
    r = client().post("/chat", json={"message": "hi"})
    assert r.status_code == 200
    body = r.json()
    assert body["reply"] == "echo: hi"
    assert body["input_tokens"] == 5 and body["output_tokens"] == 7
    assert body["latency_ms"] >= 0


def test_chat_rejects_empty_message():
    assert client().post("/chat", json={"message": ""}).status_code == 422

def test_chat_maps_provider_errors_to_502():
    from openai import OpenAIError

    class Boom:
        async def complete(self, message, system=None):
            raise OpenAIError("boom")

    app.dependency_overrides[get_llm] = lambda: Boom()
    assert TestClient(app).post("/chat", json={"message": "hi"}).status_code == 502    
