"""Skip the tests that run a heavy command in process when the machine is below the heavy-job guard's memory floor.

Those commands hold a lock and check the floor like any heavy step (docs/spec.md, "Heavy-job guard"); below it they
stop with exit 3, which says nothing about the code under test. ``just test`` points the locks at a temporary folder,
so a real job in another session never makes the suite wait.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from motion_studio import guard  # noqa: E402

PROBLEM = guard.memory_problem(swap=lambda: None)
below_floor = unittest.skipIf(PROBLEM is not None, f"below the heavy-job guard's memory floor: {PROBLEM}")
