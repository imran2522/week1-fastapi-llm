"""Tiny eval harness. Habit from Week 1: every behaviour you care about gets a test case.

Run against the real model:  uv run python -m evals.run_evals --min-pass 0.8
Add cases to evals/cases.jsonl. Each case: id, prompt, optional system,
must_contain / must_not_contain (case-insensitive substrings).
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

from app.config import get_settings

#from app.llm import LLM, AnthropicLLM
from app.llm import LLM, get_llm

CASES = Path(__file__).parent / "cases.jsonl"


def load_cases(path: Path = CASES) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def grade(case: dict, reply: str) -> bool:
    text = reply.lower()
    has_all = all(s.lower() in text for s in case.get("must_contain", []))
    has_none = not any(s.lower() in text for s in case.get("must_not_contain", []))
    return has_all and has_none


async def run(cases: list[dict], llm: LLM, delay: float = 0.0) -> list[dict]:
    results = []
    for i, case in enumerate(cases):
        if i and delay:
            await asyncio.sleep(delay)
        res = await llm.complete(case["prompt"], case.get("system"))
        results.append(
            {
                "id": case["id"],
                "passed": grade(case, res.text),
                "tokens": res.input_tokens + res.output_tokens,
                "reply": res.text,
            }
        )
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-pass", type=float, default=0.8)
    parser.add_argument(
        "--delay", type=float, default=0.0, help="seconds to wait between cases (free-tier limits)"
    )
    args = parser.parse_args()
    s = get_settings()
    missing = s.missing_credential()
    if missing:
        print(f"Set {missing} in .env first (LLM_PROVIDER={s.llm_provider}).")
        return 2
    cases = load_cases()
    print(f"Running {len(cases)} cases on {s.llm_provider}:{s.active_model()}")
    try:
        results = asyncio.run(run(cases, get_llm(), args.delay))
    except Exception as e:  # noqa: BLE001 - show provider problems readably
        print(f"LLM call failed: {type(e).__name__}: {e}")
        print(
            "Hints: 429 = rate limit (use --delay 15); 401/403 = key; "
            "404 = model name; 503 = provider unavailable (retry later or use another model)."
        )
        return 2
    for r in results:
        print(("PASS" if r["passed"] else "FAIL"), r["id"], f"({r['tokens']} tokens)")
    rate = sum(r["passed"] for r in results) / len(results)
    print(f"pass rate: {rate:.0%}  (model: {s.llm_provider}:{s.active_model()})")
    return 0 if rate >= args.min_pass else 1
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-pass", type=float, default=0.8)
    args = parser.parse_args()
    if not get_settings().anthropic_api_key:
        print("Set ANTHROPIC_API_KEY in .env first.")
        return 2
    results = asyncio.run(run(load_cases(), get_llm()))
    for r in results:
        print(("PASS" if r["passed"] else "FAIL"), r["id"], f"({r['tokens']} tokens)")
    rate = sum(r["passed"] for r in results) / len(results)
    print(f"pass rate: {rate:.0%}")
    return 0 if rate >= args.min_pass else 1


if __name__ == "__main__":
    sys.exit(main())
