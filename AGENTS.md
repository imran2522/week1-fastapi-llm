# Project conventions (for coding agents and humans)

- Python 3.11+, managed with uv. Run `uv sync` once.
- Commands: `uv run pytest`, `uv run ruff check .`, `uv run uvicorn app.main:app --reload`,
  `uv run python -m evals.run_evals`.
- All LLM access goes through `app/llm.py`. Never import the SDK elsewhere; tests use a fake.
- Every new behaviour needs a pytest test and, if it involves model output, an eval case in
  `evals/cases.jsonl`.
- Provider is chosen by `LLM_PROVIDER` (gemini | anthropic | openai_compat). Add a new provider as a class in `app/llm.py` plus a branch in `get_llm()`, with a test in `tests/test_providers.py`.
- Never commit `.env` or API keys. Read config only through `app/config.py`.
- Keep functions small, typed, and async where they do I/O.
- Before finishing a task: tests pass, ruff is clean, README updated if behaviour changed.
