#############
 pytest-time
#############

The pytest-time plugin extends pytest to control ``time`` — the built-in Python module,
not the concept within the universe.

.. image:: https://github.com/lengau/pytest-time/actions/workflows/tests.yaml/badge.svg
    :target: https://github.com/lengau/pytest-time/actions/workflows/tests.yaml

.. image:: https://readthedocs.org/projects/pytest-time/badge/?version=latest
    :target: https://app.readthedocs.org/projects/pytest-time/

**************
 Installation
**************

.. code-block:: console

    python -m pip install pytest-time

Pytest loads the plugin automatically. To use a fixture, add its name as an argument to
your test.

************
 Quickstart
************

Skip the wait
=============

Use ``instant_sleep`` to make ``time.sleep()`` return immediately and advance the clocks
exposed by ``time.time()`` and ``time.monotonic()``, including their nanosecond
variants.

.. code-block:: python

    import time


    def test_skip_the_wait(instant_sleep):
        start = time.monotonic_ns()
        time.sleep(60)
        assert time.monotonic_ns() >= start + 60_000_000_000

Record calls to the real clock
==============================

Use ``mock_time`` to record calls to the wrapped functions while keeping their real
behavior. Sleeping still waits for the requested duration.

.. code-block:: python

    import time


    def test_record_sleep(mock_time):
        time.sleep(0.01)
        mock_time.sleep.assert_called_once_with(0.01)

Skip the wait and record calls
==============================

Use ``mock_instant_sleep`` to skip real waits, advance the clocks, and inspect the
calls.

.. code-block:: python

    import time


    def test_skip_and_record_sleep(mock_instant_sleep):
        start = time.monotonic_ns()
        time.sleep(60)
        mock_instant_sleep.sleep.assert_called_once_with(60)
        assert time.monotonic_ns() >= start + 60_000_000_000

*************
 Limitations
*************

The fixtures patch attributes on the ``time`` module. A name already bound by ``from
time import sleep`` before the fixture runs still points to the original function. A
call through that name can still wait and will bypass call recording. Use ``import
time`` and call ``time.sleep()`` while the fixture is active.
