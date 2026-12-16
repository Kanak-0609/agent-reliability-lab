from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.runner import run_suite
from arl.storage import list_runs, save_run


def test_save_and_list(tmp_path):
    db = tmp_path / "test.db"
    results = run_suite(EchoAgent(), load_suite("suites/sample.yaml"))
    run_id = save_run("sample-suite", "echo", results, db)
    assert run_id == 1
    rows = list_runs(path=db)
    assert len(rows) == 1
    assert rows[0]["pass_rate"] == 100.0
    assert rows[0]["suite"] == "sample-suite"
