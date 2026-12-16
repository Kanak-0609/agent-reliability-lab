from arl.bugs import BUGS, GoodAgent
from arl.loader import load_suite
from arl.runner import run_suite


def run_benchmark(suite_path: str = "suites/bench.yaml") -> dict:
    suite = load_suite(suite_path)
    baseline = run_suite(GoodAgent(), suite)
    outcome = {}
    for name, bug_class in BUGS.items():
        results = run_suite(bug_class(), suite)
        failed = [r.case_id for r in results if not r.passed]
        outcome[name] = {"detected": bool(failed), "failed_cases": failed}
    return {
        "baseline_all_pass": all(r.passed for r in baseline),
        "bugs": outcome,
    }


def main() -> None:
    result = run_benchmark()
    print()
    print("=== Planted-Bug Benchmark ===")
    print(f"Baseline (correct agent) passes everything: {result['baseline_all_pass']}")
    detected = 0
    for name, o in result["bugs"].items():
        if o["detected"]:
            detected += 1
            print(f"  {name}: DETECTED (failed: {', '.join(o['failed_cases'])})")
        else:
            print(f"  {name}: MISSED")
    total = len(result["bugs"])
    print(f"Detection rate: {detected}/{total} ({detected / total * 100:.1f}%)")


if __name__ == "__main__":
    main()
