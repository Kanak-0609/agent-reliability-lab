from arl.compare import compare
from arl.runner import CaseResult
from arl.storage import save_run


def make(case_id, passed):
    return CaseResult(case_id=case_id, category="x", input="i", output="o", passed=passed, latency_ms=10.0)


def test_regression_and_fix_detected(tmp_path):
    db = tmp_path / "t.db"
    save_run("s", "a", [make("c1", True), make("c2", False)], db)
    save_run("s", "a", [make("c1", False), make("c2", True)], db)
    d = compare(1, 2, db)
    assert d["regressions"] == ["c1"]
    assert d["fixes"] == ["c2"]
    assert d["pass_rate_delta"] == 0.0
