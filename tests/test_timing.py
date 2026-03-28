"""Tests for the timing engine."""

from humantype.timing import TimingConfig, compute_delay, compute_hold_duration, perlin1d


def test_perlin_returns_float():
    val = perlin1d(0.5)
    assert isinstance(val, float)


def test_perlin_varies():
    values = [perlin1d(i * 0.1) for i in range(20)]
    assert len(set(round(v, 6) for v in values)) > 5


def test_compute_delay_positive():
    config = TimingConfig(wpm=65)
    delay = compute_delay(None, "a", 0, 100, config)
    assert delay > 0


def test_delay_varies_by_position():
    config = TimingConfig(wpm=65)
    delays = [compute_delay("a", "b", i, 100, config) for i in range(20)]
    # Not all the same
    assert len(set(round(d, 6) for d in delays)) > 5


def test_thinking_pause_after_period():
    config = TimingConfig(wpm=65)
    normal = compute_delay("a", "b", 50, 100, config)
    after_period = compute_delay(".", "T", 50, 100, config)
    # After a period should generally be slower (thinking pause)
    # Run multiple times to account for randomness
    normal_avg = sum(compute_delay("a", "b", 50, 100, config) for _ in range(50)) / 50
    pause_avg = sum(compute_delay(".", "T", 50, 100, config) for _ in range(50)) / 50
    assert pause_avg > normal_avg


def test_hold_duration_positive():
    hold = compute_hold_duration("a")
    assert 0.02 < hold < 0.2


def test_pinky_slower_than_index():
    # Pinky keys should generally have longer hold
    pinky_holds = [compute_hold_duration("q") for _ in range(100)]
    index_holds = [compute_hold_duration("f") for _ in range(100)]
    assert sum(pinky_holds) / 100 > sum(index_holds) / 100
