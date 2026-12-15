from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.report import summarize
from arl.runner import run_suite


def test_lab_detects_planted_failure():
    results = run_suite(EchoAgent(), load_suite("suites/failing.yaml"))
    s = summarize(results)
    assert s["passed"] == 1
    assert s["pass_rate"] == 50.0
    failed = [r.case_id for r in results if not r.passed]
    assert failed == ["capital-japan"]
