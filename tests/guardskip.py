"""Skip the tests that run a heavy command in process when the machine is below the heavy-job guard's memory floor.

Those commands hold a lock and check the floor like any heavy step (docs/spec.md, "Heavy-job guard"); below it they
stop with exit 3, which says nothing about the code under test. ``just test`` points the locks at a temporary folder,
so a real job in another session never makes the suite wait.

Memory changes while the suite runs, so the floor is read when each test starts, and a failure in a test during which
the guard refused a step for memory is a skip too.
"""

import functools
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from motion_studio import guard  # noqa: E402


def below_floor(test):
    """For a test method, or a class (every test of it)."""
    if isinstance(test, type):
        for name, method in list(vars(test).items()):
            if name.startswith("test"):
                setattr(test, name, below_floor(method))
        return test

    @functools.wraps(test)
    def run(*args, **kwargs):
        look, refused = guard.memory_problem, []

        def watched(*a, **k):
            problem = look(*a, **k)
            if problem:
                refused.append(problem)
            return problem

        if problem := look(swap=lambda: None):
            raise unittest.SkipTest(f"below the heavy-job guard's memory floor: {problem}")
        with mock.patch.object(guard, "memory_problem", watched):
            try:
                return test(*args, **kwargs)
            except AssertionError:
                if refused:
                    raise unittest.SkipTest(f"the heavy-job guard refused a step: {refused[0]}") from None
                raise

    return run
