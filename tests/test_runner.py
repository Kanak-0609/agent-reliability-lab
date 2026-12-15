from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.runner import run_suite


def test_run_sample_suite():
    suite = load_suite("suites/sample.yaml")
    results = run_suite(EchoAgent(), suite)
    assert len(results) == 2
    assert all(r.passed for r in results)
    assert results[0].output == "The capital of France is Paris."
