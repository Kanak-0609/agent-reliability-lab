from arl.agents import EchoAgent
from arl.judge import parse_verdict
from arl.models import TestCase
from arl.runner import run_case


class FakeJudge:
    def __init__(self, ok, reason="r"):
        self.ok = ok
        self.reason = reason

    def judge(self, question, answer, criterion):
        return self.ok, self.reason


CASE = TestCase(id="j", input="hello", judge="be nice")


def test_parse_pass():
    assert parse_verdict('{"verdict": "PASS", "reason": "ok"}') == (True, "ok")


def test_parse_fenced_fail():
    text = '`json\n{"verdict": "FAIL", "reason": "bad"}\n`'
    assert parse_verdict(text) == (False, "bad")


def test_parse_garbage_fails_safe():
    assert parse_verdict("not json")[0] is False


def test_judge_pass():
    assert run_case(EchoAgent(), CASE, FakeJudge(True)).passed is True


def test_judge_fail_recorded():
    r = run_case(EchoAgent(), CASE, FakeJudge(False, "bad"))
    assert r.passed is False
    assert "judge: bad" in r.failures


def test_missing_judge_fails():
    r = run_case(EchoAgent(), CASE)
    assert r.passed is False
    assert "no judge configured" in r.failures[0]
