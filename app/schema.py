from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    max_words: int = Field(default=100, ge=10, le=500)


class SummarizeResponse(BaseModel):
    summary: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: int