# Week 1: FastAPI + LLM (v2 starter)

Week 1 of a 16-week AI Engineer roadmap. The ship: a FastAPI service with a `/chat` endpoint,
a Dockerfile, CI, and a 5-case eval harness. Evals start in Week 1 because in 2026 the
differentiator is not calling an LLM, it is proving your system works.

## Quick start

```bash
uv sync
cp .env.example .env         # add your ANTHROPIC_API_KEY
uv run uvicorn app.main:app --reload
```

Docs: http://localhost:8000/docs

```bash
curl -X POST localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"message": "Explain tokens in one paragraph"}'
```

## Layout

```
app/        config, schemas, llm wrapper, FastAPI app (logs tokens + latency per call)
tests/      pytest with a fake LLM (no key or network needed)
evals/      cases.jsonl + run_evals.py (pass-rate harness against the real model)
exercises/  Day 1-3 practice files
AGENTS.md   conventions for coding agents (CLAUDE.md imports it)
Dockerfile, .github/workflows/ci.yml
```

## Commands

```bash
uv run pytest
uv run ruff check .
uv run python -m evals.run_evals --min-pass 0.8
docker build -t week1 . && docker run -p 8000:8000 --env-file .env week1
```

Gemini and other OpenAI-compatible calls retry transient server errors up to five times.
If an eval still reports HTTP 503, the provider is unavailable; retry later or choose another model.

## Week 1 checklist

- [ ] Day 1: finish `exercises/day1_python_basics.py`; set up your coding agent and read `AGENTS.md`
- [ ] Day 2: finish `exercises/day2_pydantic.py`
- [ ] Day 3: finish `exercises/day3_async_fetch.py`
- [ ] Day 4: add one route (e.g. `/summarize`) with a test; build the Docker image
- [ ] Day 5: watch Karpathy's "Intro to LLMs"; run the evals; add 5 more cases of your own
- [ ] Weekend: push to GitHub, make CI green, add a `/docs` screenshot and your eval pass rate here

## Rule for the whole roadmap

If an AI coding agent wrote it, you must be able to explain it. Review every diff.
