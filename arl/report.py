from arl.runner import CaseResult


def summarize(results: list[CaseResult]) -> dict:
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    avg_latency = sum(r.latency_ms for r in results) / total if total else 0.0
    by_category: dict[str, dict[str, int]] = {}
    for r in results:
        cat = by_category.setdefault(r.category, {"passed": 0, "total": 0})
        cat["total"] += 1
        cat["passed"] += int(r.passed)
    return {
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total * 100, 1) if total else 0.0,
        "avg_latency_ms": round(avg_latency, 3),
        "by_category": by_category,
    }


def format_report(results: list[CaseResult]) -> str:
    s = summarize(results)
    lines = ["", "=== Agent Reliability Lab: Scorecard ==="]
    lines.append(f"Pass rate: {s['pass_rate']}% ({s['passed']}/{s['total']})")
    lines.append(f"Avg latency: {s['avg_latency_ms']} ms")
    lines.append("By category:")
    for name, c in s["by_category"].items():
        lines.append(f"  {name}: {c['passed']}/{c['total']}")
    failed = [r for r in results if not r.passed]
    if failed:
        lines.append("Failed cases:")
        for r in failed:
            reason = r.error or "output did not match expected"
            lines.append(f"  - {r.case_id}: {reason}")
    return "\n".join(lines)
