from arl.validate import cohens_kappa


def test_perfect_agreement():
    labels = ["PASS", "FAIL", "PASS", "FAIL"]
    assert cohens_kappa(labels, labels) == 1.0


def test_known_kappa():
    human = ["PASS", "PASS", "FAIL", "FAIL"]
    judge = ["PASS", "FAIL", "FAIL", "FAIL"]
    assert abs(cohens_kappa(human, judge) - 0.5) < 0.001
