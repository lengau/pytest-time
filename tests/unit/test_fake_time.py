"""Tests for the fake_time module."""

import math
import time

import pytest
import pytest_check

from pytest_time import InstantSleep, fake_time, real_time

NS_TO_SEC = [
    (0, 0),
    (1, 0.000_000_001),
    (3, 3e-09),
    (123_456_789, 0.123456789),
    (1_000_000, 0.001),
    (1_000_000_000, 1),
    (1_000_000_000_000_000_003, 1_000_000_000.0),
]


@pytest.mark.parametrize(("ns", "sec"), NS_TO_SEC)
def test_ns_to_sec(ns, sec):
    assert fake_time._ns_to_sec(ns) == sec


def check_monkeypatch(fn: str, fft: fake_time.FakeTime):
    patched = getattr(time, fn)
    original = getattr(real_time, fn)
    new = getattr(fft, fn)
    pytest_check.not_equal(original, new)
    pytest_check.equal(patched, new)
    pytest_check.not_equal(patched, original)


class FakeFakeTime(fake_time.FakeTime):
    """A fake class for testing FakeTime."""

    def __init__(self, now: int = 0) -> None:
        super().__init__()
        self.now = now

    def time_ns(self) -> int:
        return self.now

    def monotonic_ns(self) -> int:
        return self.now


@pytest.mark.parametrize("clock_type", [FakeFakeTime, InstantSleep])
@pytest.mark.parametrize(
    ("secs", "error"),
    [
        (-1, ValueError),
        (-1e-10, ValueError),
        (math.nan, ValueError),
        (math.inf, OverflowError),
        (-math.inf, OverflowError),
    ],
)
def test_invalid_sleep_preserves_time(monkeypatch, clock_type, secs, error):
    # Freeze the underlying clock so only the simulated delay affects time_ns.
    monkeypatch.setattr(time, "time_ns", lambda: 0)
    clock_type().install(monkeypatch)
    time.sleep(0.25)
    before = time.time_ns()

    with pytest.raises(error):
        time.sleep(secs)

    pytest_check.equal(time.time_ns(), before)


def test_fake_time_install(monkeypatch):
    fft = FakeFakeTime()

    fft.install(monkeypatch)

    check_monkeypatch("sleep", fft)
    check_monkeypatch("time_ns", fft)
    check_monkeypatch("time", fft)
    check_monkeypatch("monotonic_ns", fft)
    check_monkeypatch("monotonic", fft)


@pytest.mark.parametrize(("ns", "sec"), NS_TO_SEC)
def test_fake_time_time(ns, sec):
    fft = FakeFakeTime(ns)

    assert fft.time() == sec


@pytest.mark.parametrize(("ns", "sec"), NS_TO_SEC)
def test_fake_time_monotonic(ns, sec):
    fft = FakeFakeTime(ns)

    assert fft.monotonic() == sec
