from arl.repeat import wilson_interval


def test_interval_mixed():
    low, high = wilson_interval(4, 10)
    assert abs(low - 16.8) < 0.2
    assert abs(high - 68.7) < 0.2


def test_interval_all_pass_is_not_certain():
    low, high = wilson_interval(10, 10)
    assert abs(low - 72.2) < 0.2
    assert high == 100.0
