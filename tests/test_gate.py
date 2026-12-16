from arl.cli import main


def test_gate_passes_at_threshold():
    assert main(["suites/failing.yaml", "--min-pass-rate", "50"]) == 0


def test_gate_fails_below_threshold():
    assert main(["suites/failing.yaml", "--min-pass-rate", "80"]) == 1


def test_default_still_fails_on_any_failure():
    assert main(["suites/failing.yaml"]) == 1
