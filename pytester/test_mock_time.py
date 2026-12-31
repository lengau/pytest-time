"""PyTester test for just wrapping the time module."""

import time

import pytest_check


def test_mock_time(mock_time):
    start_time = time.time()
    start_monotonic = time.monotonic()
    start_counter = time.perf_counter()
    start_counter_ns = time.perf_counter_ns()

    time.sleep(1)  # Actually sleeps for a second

    assert time.time() >= start_time + 1
    assert time.monotonic() >= start_monotonic + 1
    pytest_check.greater_equal(time.perf_counter(), start_counter + 1)
    pytest_check.greater_equal(time.perf_counter_ns(), start_counter_ns + 1_000_000_000)

    mock_time.sleep.assert_called_once_with(1)
    assert len(mock_time.time.mock_calls) == 2
    assert len(mock_time.monotonic.mock_calls) == 2
    pytest_check.equal(mock_time.perf_counter.call_count, 2)
    pytest_check.equal(mock_time.perf_counter_ns.call_count, 2)
