import math

from pydantic import BaseModel

from arl.agents import Agent
from arl.models import TestSuite
from arl.runner import CaseResult, run_case


def wilson_interval(passes: int, runs: int, z: float = 1.96) -> tuple[float, float]:
    if runs == 0:
        return 0.0, 0.0
    p = passes / runs
    denom = 1 + z**2 / runs
    center = (p + z**2 / (2 * runs)) / denom
    margin = z * math.sqrt(p * (1 - p) / runs + z**2 / (4 * runs**2)) / denom
    return round(max(0.0, center - margin) * 100, 1), round(min(1.0, center + margin) * 100, 1)


class RepeatedResult(BaseModel):
    case_id: str
    category: str
    runs: int
    passes: int
    pass_rate: float
    ci_low: float
    ci_high: float
    flaky: bool
    results: list[CaseResult]


def run_suite_repeated(agent: Agent, suite: TestSuite, runs: int = 3, judge=None) -> list[RepeatedResult]:
    items = []
    for case in suite.cases:
        results = [run_case(agent, case, judge) for _ in range(runs)]
        passes = sum(1 for r in results if r.passed)
        low, high = wilson_interval(passes, runs)
        items.append(
            RepeatedResult(
                case_id=case.id,
                category=case.category,
                runs=runs,
                passes=passes,
                pass_rate=round(passes / runs * 100, 1),
                ci_low=low,
                ci_high=high,
                flaky=0 < passes < runs,
                results=results,
            )
        )
    return items


def format_repeated_report(items: list[RepeatedResult]) -> str:
    lines = ["", "=== Agent Reliability Lab: Repeated Runs ==="]
    for r in items:
        tag = "FLAKY" if r.flaky else ("PASS" if r.passes == r.runs else "FAIL")
        lines.append(
            f"  {r.case_id}: {r.passes}/{r.runs} ({r.pass_rate}%) "
            f"95% CI [{r.ci_low}%, {r.ci_high}%] [{tag}]"
        )
    flaky = [r.case_id for r in items if r.flaky]
    lines.append(f"Flaky cases: {', '.join(flaky) if flaky else 'none'}")
    return "\n".join(lines)
