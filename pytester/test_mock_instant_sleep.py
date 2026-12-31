"""Pytester test for testing mock_instant_sleep."""

import time

import pytest_check


def test_mock_instant_sleep(mock_instant_sleep):
    start_time = time.time()
    start_monotonic = time.monotonic()
    start_counter = time.perf_counter()
    start_counter_ns = time.perf_counter_ns()

    time.sleep(86400)

    assert time.time() >= start_time + 86400
    assert time.monotonic() >= start_monotonic + 86400
    pytest_check.greater_equal(time.perf_counter(), start_counter + 86400)
    pytest_check.greater_equal(
        time.perf_counter_ns(), start_counter_ns + 86400 * 1_000_000_000
    )

    mock_instant_sleep.sleep.assert_called_once_with(86400)
    assert len(mock_instant_sleep.time.mock_calls) == 2
    assert len(mock_instant_sleep.monotonic.mock_calls) == 2
    pytest_check.equal(mock_instant_sleep.perf_counter.call_count, 2)
    pytest_check.equal(mock_instant_sleep.perf_counter_ns.call_count, 2)
