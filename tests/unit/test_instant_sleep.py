"""Tests for the instant sleep time faker."""

import time

import pytest
from hypothesis import given, settings, strategies
from pytest_check.context_manager import (  # type: ignore[import-untyped]
    CheckContextManager,
)

from pytest_time import InstantSleep, real_time


@pytest.fixture
def faker(monkeypatch):
    fake = InstantSleep()
    fake.install(monkeypatch)
    return fake


@pytest.mark.flaky(reruns=5)
@settings(deadline=None)
@given(sleep_time=strategies.floats(min_value=10**-1, max_value=2**32))
def test_instant_sleep_doesnt_sleep_time(sleep_time: float):
    """Test that we sleep for far less time than given.

    We're keeping the min value to 100 ms so slow/coarse-clock CI runners
    (e.g. Windows/PyPy) reliably execute faster than ``sleep_time``.

    """
    faker = InstantSleep()
    with pytest.MonkeyPatch.context() as mp:
        faker.install(mp)

        # Warm up JIT to avoid execution overhead flakiness
        time.time()
        real_time.time()
        time.sleep(0)

        fake_before = time.time()
        real_before = real_time.time()
        time.sleep(sleep_time)
        fake_after = time.time()
        real_after = real_time.time()

    fake_delta = fake_after - fake_before
    real_delta = real_after - real_before

    check = CheckContextManager()

    with check:
        # Reduce sleep time for floating point stuffs
        assert fake_delta >= sleep_time * 0.9, (
            "Fake time module didn't sleep for long enough"
        )
    with check:
        assert real_delta < sleep_time, "Took too much real time."


@pytest.mark.flaky(reruns=5)
@settings(deadline=None)
@given(sleep_time=strategies.floats(min_value=10**-1, max_value=2**32))
def test_instant_sleep_doesnt_sleep_monotonic(sleep_time: float):
    """Test that we sleep for far less time than given.

    We're keeping the min value to 100 ms so slow/coarse-clock CI runners
    (e.g. Windows/PyPy) reliably execute faster than ``sleep_time``.

    """
    faker = InstantSleep()
    with pytest.MonkeyPatch.context() as mp:
        faker.install(mp)

        # Warm up JIT to avoid execution overhead flakiness
        time.monotonic()
        real_time.monotonic()
        time.sleep(0)

        fake_before = time.monotonic()
        real_before = real_time.monotonic()
        time.sleep(sleep_time)
        fake_after = time.monotonic()
        real_after = real_time.monotonic()

    fake_delta = fake_after - fake_before
    real_delta = real_after - real_before

    check = CheckContextManager()

    with check:
        # Reduce sleep time for floating point stuffs
        assert fake_delta >= sleep_time * 0.9, (
            "Fake time module didn't sleep for long enough"
        )
    with check:
        assert real_delta < sleep_time, "Took too much real time."
