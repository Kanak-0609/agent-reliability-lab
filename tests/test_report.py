from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.report import summarize
from arl.runner import run_suite


def test_summarize_sample_suite():
    results = run_suite(EchoAgent(), load_suite("suites/sample.yaml"))
    s = summarize(results)
    assert s["total"] == 2
    assert s["pass_rate"] == 100.0
    assert s["by_category"]["happy-path"] == {"passed": 1, "total": 1}
