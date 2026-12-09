from lograte.metrics import Metrics


def test_state_and_rates():
    m = Metrics(0, 10, 3)
    m.add(120, 0.5)
    s = m.sample(1)
    assert (s.state, s.rate, s.total, s.peak) == ("ACTIVE", 120, 120, 120)
    assert m.sample(2).state == "IDLE"
    assert m.sample(11).state == "INACTIVE"
    m.add(30, 11.5)
    s = m.sample(12)
    assert (s.state, s.rate, s.average) == ("ACTIVE", 30, 12.5)
    assert s.history == (0, 0, 30)
    assert m.sample(12.1, "eof").state == "STOPPED"


def test_partial_final_window_does_not_inflate_peak():
    m = Metrics(0, 10, 3)
    m.add(10, 0.5)
    m.sample(1)
    m.add(100, 1.01)
    assert m.sample(1.02, "eof").peak == 10
