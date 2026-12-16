from arl.models import TestCase, TestSuite
from arl.repeat import run_suite_repeated


class FlakyAgent:
    def __init__(self):
        self.n = 0

    def run(self, user_input: str) -> str:
        self.n += 1
        return "Paris" if self.n % 2 == 1 else "Rome"


def test_flaky_case_detected():
    suite = TestSuite(name="t", cases=[TestCase(id="a", input="x", expected="Paris")])
    items = run_suite_repeated(FlakyAgent(), suite, runs=4)
    assert items[0].passes == 2
    assert items[0].flaky is True
