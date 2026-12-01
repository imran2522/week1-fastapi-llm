import logging
import time
from typing import Annotated

from anthropic import APIError as AnthropicAPIError
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAIError

from app.config import get_settings
from app.llm import LLM, LLMResult, get_llm
from app.prompts import SUMMARIZE_SYSTEM
from app.schema import SummarizeRequest, SummarizeResponse
from app.schemas import ChatRequest, ChatResponse

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("chat")

app = FastAPI(title="Week 1: FastAPI + LLM")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Reusable dependency type: any route that declares `llm: LLMDep` gets get_llm() injected.
LLMDep = Annotated[LLM, Depends(get_llm)]


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Week 1 FastAPI + LLM", "docs": "/docs", "health": "/health"}


async def call_llm(llm: LLM, message: str, system: str | None = None) -> tuple[LLMResult, int]:
    """Shared by every route: call the model, map provider errors to 502, log tokens + latency."""
    start = time.perf_counter()
    try:
        result = await llm.complete(message, system)
    except (AnthropicAPIError, OpenAIError) as e:
        log.warning("llm_error type=%s", e.__class__.__name__)
        raise HTTPException(status_code=502, detail="LLM provider error") from e
    latency_ms = int((time.perf_counter() - start) * 1000)
    log.info(
        "llm_call model=%s in=%d out=%d latency_ms=%d",
        result.model, result.input_tokens, result.output_tokens, latency_ms,
    )
    return result, latency_ms


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, llm: LLMDep) -> ChatResponse:
    result, latency_ms = await call_llm(llm, req.message, req.system)
    return ChatResponse(
        reply=result.text,
        model=result.model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        latency_ms=latency_ms,
    )


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize(req: SummarizeRequest, llm: LLMDep) -> SummarizeResponse:
    system = SUMMARIZE_SYSTEM.format(max_words=req.max_words)
    # The text is untrusted input: wrap it in tags and tell the model it is data, not instructions.
    result, latency_ms = await call_llm(llm, f"<document>\n{req.text}\n</document>", system)
    return SummarizeResponse(
        summary=result.text.strip(),
        model=result.model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        latency_ms=latency_ms,
    )