from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # anthropic | gemini | openai_compat (Groq, OpenRouter, Ollama, ...)
    llm_provider: Literal["anthropic", "gemini", "openai_compat"] = "anthropic"
    # Gemini "thinking" models spend output tokens on reasoning, so keep this generous.
    max_tokens: int = 2048

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5-5"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"

    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""

    cors_origins: str = "http://localhost:3000,http://localhost:4200"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    def active_model(self) -> str:
        if self.llm_provider == "gemini":
            return self.gemini_model
        if self.llm_provider == "openai_compat":
            return self.llm_model
        return self.anthropic_model

    def missing_credential(self) -> str | None:
        """Name of the env var(s) still needed for the chosen provider, or None if all set."""
        if self.llm_provider == "anthropic" and not self.anthropic_api_key:
            return "ANTHROPIC_API_KEY"
        if self.llm_provider == "gemini" and not self.gemini_api_key:
            return "GEMINI_API_KEY"
        if self.llm_provider == "openai_compat" and not (self.llm_base_url and self.llm_model):
            return "LLM_BASE_URL and LLM_MODEL"
        return None


@lru_cache
def get_settings() -> Settings:
    return Settings()