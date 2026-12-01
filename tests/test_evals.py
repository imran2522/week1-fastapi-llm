import asyncio

from app.llm import LLMResult
from evals.run_evals import grade, load_cases, run


class FixedLLM:
    def __init__(self, text):
        self.text = text

    async def complete(self, message, system=None):
        return LLMResult(self.text, "fake", 1, 1)


def test_grade_contains_and_not_contains():
    case = {"must_contain": ["Paris"], "must_not_contain": ["london"]}
    assert grade(case, "It is paris.")
    assert not grade(case, "paris or London")
    assert not grade(case, "Rome")


def test_cases_file_is_valid():
    cases = load_cases()
    assert len(cases) >= 5
    assert all("id" in c and "prompt" in c for c in cases)


def test_run_reports_results():
    results = asyncio.run(run(load_cases()[:1], FixedLLM("paris")))
    assert results[0]["passed"] is True
