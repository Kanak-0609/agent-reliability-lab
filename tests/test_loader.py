from arl.loader import load_suite


def test_load_sample_suite():
    suite = load_suite("suites/sample.yaml")
    assert suite.name == "sample-suite"
    assert len(suite.cases) == 2
    assert suite.cases[0].id == "capital-france"
    assert suite.cases[1].expected is None
