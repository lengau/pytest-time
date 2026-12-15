"""Tests for the instant sleep time faker."""

import threading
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
@given(sleep_time=strategies.floats(min_value=1.0, max_value=2**32))
def test_instant_sleep_doesnt_sleep_time(sleep_time: float):
    """Test that we sleep for far less time than given.

    We're keeping the min value to 1 s so slow/coarse-clock CI runners (e.g.
    Windows/PyPy) have ample headroom over scheduler pauses.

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
@given(sleep_time=strategies.floats(min_value=1.0, max_value=2**32))
def test_instant_sleep_doesnt_sleep_monotonic(sleep_time: float):
    """Test that we sleep for far less time than given.

    We're keeping the min value to 1 s so slow/coarse-clock CI runners (e.g.
    Windows/PyPy) have ample headroom over scheduler pauses.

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


def test_instant_sleep_thread_safe():
    """Test that concurrent sleep calls do not lose offset updates."""
    faker = InstantSleep()
    num_threads = 8
    iterations = 1000
    sleep_secs = 0.001

    def worker() -> None:
        for _ in range(iterations):
            faker.sleep(sleep_secs)

    with pytest.MonkeyPatch.context() as mp:
        faker.install(mp)
        threads = [threading.Thread(target=worker) for _ in range(num_threads)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

    expected_offset_ns = num_threads * iterations * round(sleep_secs * 1_000_000_000)
    assert faker.offset_ns == expected_offset_ns
