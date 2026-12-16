import time

from pydantic import BaseModel, Field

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
    failures: list[str] = Field(default_factory=list)


def evaluate(case: TestCase, output: str, latency_ms: float) -> list[str]:
    failures = []
    if case.expected is not None and case.expected.lower() not in output.lower():
        failures.append(f"expected '{case.expected}' not found in output")
    for bad in case.must_not_contain:
        if bad.lower() in output.lower():
            failures.append(f"forbidden text '{bad}' found in output")
    if case.max_latency_ms is not None and latency_ms > case.max_latency_ms:
        failures.append(f"latency {latency_ms:.0f} ms exceeded limit {case.max_latency_ms:.0f} ms")
    return failures


def run_case(agent: Agent, case: TestCase, judge=None) -> CaseResult:
    start = time.perf_counter()
    try:
        output = agent.run(case.input)
        error = None
    except Exception as e:
        output = ""
        error = str(e)
    latency_ms = (time.perf_counter() - start) * 1000
    failures = evaluate(case, output, latency_ms) if error is None else []
    if error is None and case.judge:
        if judge is None:
            failures.append("judge criterion set but no judge configured (use --judge)")
        else:
            try:
                ok, reason = judge.judge(case.input, output, case.judge)
                if not ok:
                    failures.append(f"judge: {reason}")
            except Exception as e:
                failures.append(f"judge error: {e}")
    return CaseResult(
        case_id=case.id,
        category=case.category,
        input=case.input,
        output=output,
        passed=error is None and not failures,
        latency_ms=round(latency_ms, 3),
        error=error,
        failures=failures,
    )


def run_suite(agent: Agent, suite: TestSuite, judge=None) -> list[CaseResult]:
    return [run_case(agent, case, judge) for case in suite.cases]
