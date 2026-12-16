import arl.models as m
from arl.runner import evaluate


def test_all_checks_pass():
    case = m.TestCase(id="a", input="x", expected="Paris", must_not_contain=["error"], max_latency_ms=100)
    assert evaluate(case, "It is Paris.", 50) == []


def test_forbidden_text_fails():
    case = m.TestCase(id="b", input="x", must_not_contain=["traceback"])
    failures = evaluate(case, "Traceback (most recent call last)", 5)
    assert len(failures) == 1


def test_latency_limit_fails():
    case = m.TestCase(id="c", input="x", max_latency_ms=100)
    failures = evaluate(case, "ok", 500)
    assert len(failures) == 1
