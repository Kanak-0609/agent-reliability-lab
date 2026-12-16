from pydantic import BaseModel

from arl.agents import Agent
from arl.models import TestSuite
from arl.runner import CaseResult, run_case


class RepeatedResult(BaseModel):
    case_id: str
    category: str
    runs: int
    passes: int
    pass_rate: float
    flaky: bool
    results: list[CaseResult]


def run_suite_repeated(agent: Agent, suite: TestSuite, runs: int = 3, judge=None) -> list[RepeatedResult]:
    items = []
    for case in suite.cases:
        results = [run_case(agent, case, judge) for _ in range(runs)]
        passes = sum(1 for r in results if r.passed)
        items.append(
            RepeatedResult(
                case_id=case.id,
                category=case.category,
                runs=runs,
                passes=passes,
                pass_rate=round(passes / runs * 100, 1),
                flaky=0 < passes < runs,
                results=results,
            )
        )
    return items


def format_repeated_report(items: list[RepeatedResult]) -> str:
    lines = ["", "=== Agent Reliability Lab: Repeated Runs ==="]
    for r in items:
        tag = "FLAKY" if r.flaky else ("PASS" if r.passes == r.runs else "FAIL")
        lines.append(f"  {r.case_id}: {r.passes}/{r.runs} ({r.pass_rate}%) [{tag}]")
    flaky = [r.case_id for r in items if r.flaky]
    lines.append(f"Flaky cases: {', '.join(flaky) if flaky else 'none'}")
    return "\n".join(lines)

