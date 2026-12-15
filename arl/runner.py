import time

from pydantic import BaseModel

from arl.agents import Agent
from arl.models import TestCase, TestSuite


class CaseResult(BaseModel):
    case_id: str
    category: str
    input: str
    output: str
    passed: bool
    latency_ms: float
    error: str | None = None


def check_contains(case: TestCase, output: str) -> bool:
    if case.expected is None:
        return True
    return case.expected.lower() in output.lower()


def run_case(agent: Agent, case: TestCase) -> CaseResult:
    start = time.perf_counter()
    try:
        output = agent.run(case.input)
        error = None
    except Exception as e:
        output = ""
        error = str(e)
    latency_ms = (time.perf_counter() - start) * 1000
    passed = error is None and check_contains(case, output)
    return CaseResult(
        case_id=case.id,
        category=case.category,
        input=case.input,
        output=output,
        passed=passed,
        latency_ms=round(latency_ms, 3),
        error=error,
    )


def run_suite(agent: Agent, suite: TestSuite) -> list[CaseResult]:
    return [run_case(agent, case) for case in suite.cases]
