from arl.benchmark import run_benchmark


def test_baseline_is_clean():
    assert run_benchmark()["baseline_all_pass"] is True


def test_detection_rate():
    bugs = run_benchmark()["bugs"]
    assert sum(1 for o in bugs.values() if o["detected"]) == 6
    assert bugs["rude-tone"]["detected"] is False
