import os
import sys
import time

import pytest

# Plumbing: lets the checks find your code (week1/tasks/) and the helpers (week1/tools/). You never need to open this.
TASKS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "tasks"))
TOOLS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "tools"))
sys.path.insert(0, TOOLS)
sys.path.insert(0, TASKS)

LIMIT = 5  # seconds


@pytest.fixture(autouse=True)
def _stop_endless_loops():
    """Fail a check (instead of hanging forever) if your code runs for more than 5 seconds.
    That almost always means a loop that never ends, often the while loop in _match."""
    start = time.monotonic()

    def local(frame, event, arg):
        if event == "line" and time.monotonic() - start > LIMIT:
            raise TimeoutError(
                f"Your code ran for over {LIMIT} s: probably a loop that never ends "
                f"(in {frame.f_code.co_name}, line {frame.f_lineno}). Does every pass of the loop make progress?")
        return local

    def tracer(frame, event, arg):
        if os.path.abspath(frame.f_code.co_filename).startswith(TASKS):
            return local
        return None

    sys.settrace(tracer)
    yield
    sys.settrace(None)
