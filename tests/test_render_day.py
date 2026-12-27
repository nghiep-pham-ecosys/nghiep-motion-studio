"""render-day: the memory gate, the quiet window, the clone worker on Windows, the hidden GPU device, the day's steps.

Synthetic readings, synthetic process rows and a fake machine with a fake clock: no step, no PowerShell and no model
runs. Two small tests start a real `sleep` to see that a whole process group ends.
"""

import array
import datetime as dt
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cli, guard, linecheck, renderday, workdir  # noqa: E402
from motion_studio.linecheck import Line  # noqa: E402
from motion_studio.tts.chatterbox_tts import TAG_ENV  # noqa: E402
from motion_studio.renderday import DayRun, Limits, Marks, Reading, Step, Video  # noqa: E402

LIMITS = Limits()
DAY = "2026-12-31"
MB = 1024 * 1024
FINE = (6000, 4000, 0)  # WSL available, Windows free, clone workers
LOW_WIN, LOW_WSL = (6000, 600, 3000), (1900, 4000, 0)


def reading(wsl=6000, win=4000, **more):
    return Reading(wsl, win, **more)


class Gate(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual((LIMITS.start_wsl, LIMITS.start_win, LIMITS.stop_wsl, LIMITS.stop_win), (4608, 2048, 2048, 700))

    def test_start_needs_two_good_readings_in_a_row(self):
        ok, bad = reading(4608, 2048), reading(4608, 2047)
        self.assertFalse(renderday.may_start([], LIMITS))
        self.assertFalse(renderday.may_start([ok], LIMITS))
        self.assertFalse(renderday.may_start([ok, bad], LIMITS))
        self.assertFalse(renderday.may_start([ok, bad, ok], LIMITS))
        self.assertTrue(renderday.may_start([bad, ok, ok], LIMITS))

    def test_what_is_not_a_good_reading(self):
        for r in (reading(wsl=4607), reading(win=None), reading(wsl=None), reading(busy="7 ffmpeg"), reading(quiet=dt.time(0))):
            self.assertFalse(renderday.may_start([r, r], LIMITS), r)

    def test_stop_needs_two_low_readings_in_a_row(self):
        fine, low_win, low_wsl = reading(2048, 700), reading(win=699), reading(wsl=2047)
        self.assertFalse(renderday.must_stop([low_win], LIMITS))
        self.assertFalse(renderday.must_stop([low_win, fine, low_win], LIMITS))
        self.assertFalse(renderday.must_stop([low_win, low_win, fine], LIMITS))
        self.assertTrue(renderday.must_stop([fine, low_win, low_wsl], LIMITS))

    def test_unanswered_readings(self):
        fine, low, unknown = reading(), reading(win=699), reading(win=None)
        self.assertTrue(renderday.must_stop([low, unknown], LIMITS))
        self.assertTrue(renderday.must_stop([fine, unknown, unknown, unknown], LIMITS))
        self.assertFalse(renderday.must_stop([unknown, unknown], LIMITS))
        self.assertFalse(renderday.must_stop([unknown, low], LIMITS))
        self.assertFalse(renderday.must_stop([low, fine, unknown], LIMITS))
        self.assertFalse(renderday.must_stop([unknown, unknown, fine, unknown], LIMITS))
        self.assertTrue(renderday.must_stop([reading(1000, None)] * 2, LIMITS))

    def test_limits_are_settings(self):
        self.assertTrue(renderday.may_start([reading(3000, 900)] * 2, Limits(start_wsl=3000, start_win=900)))
        self.assertTrue(renderday.must_stop([reading(3000, 900)] * 2, Limits(stop_win=1000)))


class Quiet(unittest.TestCase):
    def at(self, clock, *windows):
        now = dt.datetime.combine(dt.date(2026, 12, 25), dt.time.fromisoformat(clock))
        return renderday.quiet_until(now, [renderday.parse_quiet(w) for w in windows])

    def test_window(self):
        self.assertIsNone(self.at("13:39", "13:40-16:45"))
        self.assertEqual(self.at("13:40", "13:40-16:45"), dt.time(16, 45))
        self.assertEqual(self.at("16:44", "13:40-16:45"), dt.time(16, 45))
        self.assertIsNone(self.at("16:45", "13:40-16:45"))
        self.assertIsNone(self.at("14:00"))

    def test_over_midnight_and_several(self):
        self.assertEqual(self.at("23:30", "22:00-06:00"), dt.time(6))
        self.assertEqual(self.at("05:59", "13:00-14:00", "22:00-06:00"), dt.time(6))
        self.assertIsNone(self.at("12:00", "22:00-06:00"))

    def test_bad_windows(self):
        for text in ("13:40", "13:40-", "25:00-26:00", "13:40-13:40", "a-b", "1:00-2:00-3:00"):
            with self.assertRaises(ValueError, msg=text):
                renderday.parse_quiet(text)


class OtherBuild(unittest.TestCase):
    def test_finds_a_build_but_not_itself(self):
        rows = {10: "/bin/zsh", 20: "python3 -m motion_studio render-day 2026-12-31", 30: "ffmpeg -i a.wav"}
        self.assertEqual(renderday.other_build(rows, own=[20, 10]), "30 ffmpeg -i a.wav")
        self.assertEqual(renderday.other_build({10: rows[10], 20: rows[20]}, own=[20, 10]), "")
        self.assertIn("motion_studio", renderday.other_build(rows))

    def test_an_agent_shell_that_quotes_a_build_is_not_one(self):
        self.assertEqual(renderday.other_build({5: "zsh -c source /x/shell-snapshots/a.sh; grep ffmpeg log"}), "")

    def test_own_processes(self):
        self.assertEqual(renderday.ancestors(os.getpid())[:2], [os.getpid(), os.getppid()])
        self.assertIn(os.getpid(), renderday.processes())


def row(pid, mb, command, name="python.exe", parent=1):
    return {"Name": name, "ProcessId": pid, "ParentProcessId": parent, "WorkingSetSize": mb * MB, "CommandLine": command}


TAG = "run-0123456789abcdef"
UNTAGGED = r'"C:\venv\Scripts\python.exe" -c "from motion_studio.tts.chatterbox_worker import main" --device cuda'
WORKER = f"{UNTAGGED} --backend some.module:Backend#{TAG} --ref-wav a.wav"
LAUNCHER_ROW = row(100, 4, WORKER)
WORKER_ROW = row(101, 3200, WORKER, parent=100)
OTHERS = [row(200, 900, "python.exe train.py"), row(201, 50, None),
          row(202, 80, "powershell chatterbox_worker", name="powershell.exe")]


class FakePowerShell:
    """``fails``: the queries (counted from 1) that get no answer; ``stubborn``: ids a stop does not end."""

    def __init__(self, rows, free_mb=3000, fails=(), stubborn=()):
        self.rows, self.free_mb, self.fails, self.stubborn = list(rows), free_mb, fails, stubborn
        self.stopped, self.queries = [], 0

    def __call__(self, script):
        if m := re.match(r"Stop-Process -Id ([\d,]+) -Force", script):
            ids = [int(x) for x in m[1].split(",")]
            self.stopped += ids
            self.rows = [r for r in self.rows if r["ProcessId"] not in ids or r["ProcessId"] in self.stubborn]
            return ""
        self.queries += 1
        if self.queries in self.fails:
            return None
        return json.dumps({"free_kb": self.free_mb * 1024, "rows": self.rows})


class CloneWorker(unittest.TestCase):
    def test_the_launcher_is_not_taken_for_the_worker(self):
        found = guard.clone_workers([LAUNCHER_ROW, *OTHERS, WORKER_ROW])
        self.assertEqual([r["ProcessId"] for r in found], [101, 100])  # the worker first
        self.assertEqual(guard.working_set_mb(found), 3204)  # the sum, not the 4 MB of the launcher

    def stop(self, shell, tag=TAG):
        return guard.stop_clone_workers(tag, shell, sleep=lambda _: None)

    def test_every_worker_with_the_tag_is_stopped_and_nothing_else(self):
        second = row(301, 1500, WORKER, name="python3.12.exe")
        shell = FakePowerShell([LAUNCHER_ROW, WORKER_ROW, second, *OTHERS])
        self.assertEqual(self.stop(shell), guard.StoppedWorkers(gone=(100, 101, 301)))
        self.assertEqual(shell.stopped, [100, 101, 301])

    def test_a_worker_of_another_run_is_left_alone(self):
        """Also one that starts after our step did: only the tag counts, not the time."""
        theirs = [row(400, 4, UNTAGGED), row(401, 3000, UNTAGGED, parent=400), row(402, 9, WORKER.replace(TAG, "run-ffff")),
                  row(403, 9, WORKER.replace(TAG, TAG + "0")), row(404, 9, WORKER.replace(TAG, TAG + "-b")),
                  row(405, 9, f"{UNTAGGED} {TAG}")]
        shell = FakePowerShell([*theirs, *OTHERS, LAUNCHER_ROW, WORKER_ROW])
        self.assertEqual(self.stop(shell).gone, (100, 101))
        self.assertEqual(shell.stopped, [100, 101])
        self.assertEqual(self.stop(shell), guard.StoppedWorkers())

    def test_no_worker_with_the_tag(self):
        for rows in (OTHERS, [row(101, 9, UNTAGGED)]):
            shell = FakePowerShell(rows)
            self.assertEqual(self.stop(shell), guard.StoppedWorkers())
            self.assertEqual(shell.stopped, [])

    def test_an_empty_tag_stops_nothing(self):
        shell = FakePowerShell([WORKER_ROW, row(9, 9, UNTAGGED + "#")])
        with self.assertRaises(ValueError):
            self.stop(shell, "")
        self.assertEqual(shell.stopped, [])

    def test_each_run_has_its_own_tag(self):
        self.assertNotEqual(guard.new_worker_tag(), guard.new_worker_tag())
        self.assertRegex(guard.new_worker_tag(), r"^run-[0-9a-f]{16}$")

    def test_a_worker_that_does_not_end_is_named(self):
        shell = FakePowerShell([LAUNCHER_ROW, WORKER_ROW], stubborn=(101,))
        self.assertEqual(self.stop(shell), guard.StoppedWorkers(gone=(100,), left=(101,)))
        silent = FakePowerShell([WORKER_ROW], fails=range(2, 9))  # no answer after the stop: nothing is known to be gone
        self.assertEqual(self.stop(silent), guard.StoppedWorkers(left=(101,)))

    def test_windows_does_not_answer(self):
        shell = FakePowerShell([WORKER_ROW], fails=(1, 2))
        self.assertIsNone(self.stop(shell))
        self.assertEqual(shell.stopped, [])
        self.assertEqual(self.stop(FakePowerShell([WORKER_ROW], fails=(1,))).gone, (101,))  # one more try
        for answer in (None, "", "no json", "[]", '{"free_kb": null, "rows": []}'):
            self.assertIsNone(guard.windows_state(lambda _: answer), answer)

    def test_the_query_selects_by_command_line(self):
        self.assertIn("CommandLine", guard._WINDOWS_QUERY)
        self.assertNotIn("ExecutablePath", guard._WINDOWS_QUERY)


class HiddenGpu(unittest.TestCase):
    def test_binds_dev_full_never_dev_null(self):
        argv = guard.hide_gpu_argv(["sh", "-c", "true"], present=True)
        self.assertEqual(argv[:4], ["unshare", "-U", "-r", "-m"])
        self.assertEqual(argv[-3:], ["sh", "-c", "true"])
        self.assertIn("mount --bind /dev/full /dev/dxg", " ".join(argv))
        self.assertNotIn("/dev/null", " ".join(argv))

    def test_unchanged_without_a_gpu_device(self):
        self.assertEqual(guard.hide_gpu_argv(["true"], present=False), ["true"])

    def test_why_not_dev_null(self):
        """A process whose stdin is /dev/null holds that device; with /dev/full in its place nobody does."""
        with subprocess.Popen(["sleep", "30"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL) as proc:
            try:
                self.assertTrue(guard.open_device(proc.pid, os.stat("/dev/null").st_rdev))
                self.assertEqual(guard.open_device(proc.pid, os.stat(guard.STAND_IN_DEVICE).st_rdev), [])
            finally:
                proc.kill()

    @unittest.skipIf(guard.dxg_rdev() is None, "no GPU device here")
    def test_the_probe_passes_under_the_wrapper(self):
        code = ("import json, os, stat; r = os.stat('/dev/dxg').st_rdev; held = [f for f in os.listdir('/proc/self/fd') "
                "if os.path.exists('/proc/self/fd/' + f) and os.stat('/proc/self/fd/' + f).st_rdev == r]; "
                "print(json.dumps([r, held]))")
        proc = subprocess.run(guard.hide_gpu_argv([sys.executable, "-c", code]), stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=60)
        if proc.returncode and "unshare" in proc.stderr:
            self.skipTest("no user namespaces here")
        self.assertEqual(json.loads(proc.stdout), [os.stat("/dev/full").st_rdev, []], proc.stderr)
        self.assertTrue(stat.S_ISCHR(os.stat("/dev/dxg").st_mode))
        self.assertNotEqual(guard.dxg_rdev(), os.stat("/dev/full").st_rdev)  # outside, the real device is untouched

    def test_gpu_holder(self):
        rdev = os.stat("/dev/null").st_rdev
        with mock.patch.object(guard, "open_device", lambda pid, dev, proc: ["3"] if (pid, dev) == (os.getpid(), rdev) else []):
            self.assertEqual(guard.gpu_holder(rdev), os.getpid())
        with mock.patch.object(guard, "dxg_rdev", return_value=None):
            self.assertIsNone(guard.gpu_holder())


# --- the run, on a fake machine ---------------------------------------------------------------------------------------


class FakeRunning:
    def __init__(self, machine, code, seconds):
        self.machine, self.code, self.left, self.stopped = machine, code, seconds, False

    def wait(self, seconds):
        self.machine.clock += dt.timedelta(seconds=min(seconds, self.left))
        self.left -= seconds
        return self.code if self.left <= 0 else None

    def stop(self):
        self.stopped = True


REFUSED = "refused"


class FakeMachine:
    """``memory`` is one reading per call, the last one repeats; ``runs`` maps a step to its (exit code, seconds) runs.
    The code REFUSED is a run that the guard's memory floor ends, as the pipeline shows it: exit 1 and the mark."""

    def __init__(self, memory=(FINE,), runs=None, start="2026-12-25 09:00", holder=None, builds=()):
        self.readings, self.runs = list(memory), {k: list(v) for k, v in (runs or {}).items()}
        self.clock, self.holder, self.builds = dt.datetime.fromisoformat(start), holder, list(builds)
        self.started, self.workers_stopped = [], []
        self.stop_result = guard.StoppedWorkers(gone=(100, 101))

    def now(self):
        return self.clock

    def sleep(self, seconds):
        self.clock += dt.timedelta(seconds=seconds)

    def memory(self):
        return self.readings.pop(0) if len(self.readings) > 1 else self.readings[0]

    def other_build(self):
        return self.builds.pop(0) if self.builds else ""

    def gpu_holder(self):
        return self.holder

    def stop_workers(self, tag):
        self.workers_stopped.append(tag)
        return self.stop_result

    def start(self, step, env, log):
        code, seconds = self.runs[step.name].pop(0) if self.runs.get(step.name) else (0, 10)
        if code == REFUSED:
            code = 1
            with mock.patch.dict(os.environ, {guard.MEMORY_MARK_ENV: env[guard.MEMORY_MARK_ENV]}):
                guard.refusal(guard.MemoryRefusal("only 3000 MB"), lambda _: None)
        running = FakeRunning(self, code, seconds)
        self.started.append((step.name, self.clock.strftime("%H:%M:%S"), running))
        return running


class Run(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.marks = Marks(self.folder / "done")

    def go(self, machine, names=("voice-lesson",), quiet=(), clone=True):
        steps = [Step(n, "voice", (("true",),), "k1", clone) for n in names]
        run = DayRun(self.folder, {TAG_ENV: TAG}, LIMITS, [renderday.parse_quiet(q) for q in quiet], machine, out=lambda _: None)
        return run.run(steps, self.marks)

    def status(self):
        lines = (self.folder / "status.txt").read_text().splitlines()
        return [re.sub(r"^\d\d/\d\d \d\d:\d\d:\d\d ", "", line) for line in lines]

    def test_starts_after_two_good_readings_a_minute_apart(self):
        m = FakeMachine([FINE, (6000, 2000, 0), FINE, FINE])
        self.assertEqual(self.go(m), renderday.OK)
        self.assertEqual([(n, t) for n, t, _ in m.started], [("voice-lesson", "09:03:00")])
        self.assertEqual([s.split()[0] for s in self.status()], ["START", "PEAK", "DONE", "ALL"])

    def test_waits_for_another_build(self):
        m = FakeMachine(builds=["7 ffmpeg", "7 ffmpeg"])
        self.go(m)
        self.assertEqual(m.started[0][1], "09:03:00")

    def test_two_low_readings_stop_the_step_and_the_worker_then_it_runs_again(self):
        m = FakeMachine([FINE, FINE, FINE, LOW_WIN, LOW_WSL, FINE], runs={"voice-lesson": [(0, 9999), (0, 10)]})
        self.assertEqual(self.go(m), renderday.OK)
        self.assertEqual([r.stopped for _, _, r in m.started], [True, False])
        self.assertEqual(m.workers_stopped, [TAG])
        words = [s.split()[0] for s in self.status()]
        self.assertEqual(words, ["START", "CHECK", "PAUSED", "WINKILL", "START", "PEAK", "DONE", "ALL"])

    def test_one_low_reading_does_not_stop_it(self):
        m = FakeMachine([FINE, FINE, LOW_WIN, FINE, LOW_WIN, FINE], runs={"voice-lesson": [(0, 300)]})
        self.go(m)
        self.assertEqual((len(m.started), m.workers_stopped), (1, []))
        self.assertIn("PEAK voice-lesson min_wsl_avail=6000MB min_win_free=600MB max_win_worker_ws=3000MB", self.status())

    def stopped_once(self, **more):
        m = FakeMachine([FINE, FINE, LOW_WIN, LOW_WIN, FINE], runs={"voice-lesson": [(0, 9999), (0, 10)]})
        for name, value in more.pop("machine", {}).items():
            setattr(m, name, value)
        self.assertEqual(self.go(m, **more), renderday.OK)
        self.assertTrue(m.started[0][2].stopped)
        return m, [s for s in self.status() if s.startswith(("WARN", "WINKILL"))]

    def test_a_step_without_the_clone_touches_no_worker(self):
        m, said = self.stopped_once(clone=False)
        self.assertEqual((m.workers_stopped, said), ([], []))

    def test_a_silent_windows_is_reported(self):
        _, said = self.stopped_once(machine={"stop_result": None})
        self.assertRegex(said[0], "^WARN Windows does not answer")

    def test_only_workers_that_are_gone_are_reported_as_killed(self):
        _, said = self.stopped_once(machine={"stop_result": guard.StoppedWorkers(gone=(100,), left=(101,))})
        self.assertEqual(said, ["WINKILL 100", "WARN clone worker 101 may still run on Windows"])

    def test_a_memory_refusal_waits_and_tries_again(self):
        for name in ("bridge-check", "voice-lesson"):  # and never says that the bridge is broken
            m = FakeMachine(runs={name: [(REFUSED, 5), (0, 10)]})
            self.assertEqual(self.go(m, (name,)), renderday.OK)
            self.assertEqual(len(m.started), 2)
            self.assertIn(f"PAUSED {name}: the heavy-job guard refused to start for lack of memory", self.status())

    def test_an_old_refusal_does_not_hide_a_failure(self):
        m = FakeMachine(runs={"voice-lesson": [(REFUSED, 5), (1, 10)]})
        self.assertEqual(self.go(m), renderday.FAILED)

    def test_three_memory_pauses_end_the_run(self):
        m = FakeMachine(runs={"voice-lesson": [(REFUSED, 5)] * 9})
        self.assertEqual(self.go(m, ("voice-lesson", "voice-project")), renderday.SHORT_OF_MEMORY)
        self.assertEqual(len(m.started), 3)
        self.assertRegex(self.status()[-1], "^GAVE UP voice-lesson: paused 3 times for memory")

    def test_pauses_count_per_step(self):
        names = ("voice-lesson", "voice-project")
        m = FakeMachine(runs={n: [(REFUSED, 5), (REFUSED, 5), (0, 5)] for n in names})
        self.assertEqual(self.go(m, names), renderday.OK)

    def test_quiet_window_blocks_a_start(self):
        m = FakeMachine(start="2026-12-25 13:50")
        m.memory = mock.Mock(side_effect=lambda: FINE)
        self.go(m, quiet=["13:40-16:45"])
        self.assertEqual(m.started[0][1], "16:46:00")  # two good readings after its end
        self.assertEqual(m.memory.call_count, 2)  # Windows is left alone inside the window
        self.assertEqual(self.status()[0], "WAIT voice-lesson: quiet window until 16:45")
        self.assertEqual(sum(s.startswith("WAIT") for s in self.status()), 1)

    def test_quiet_window_stops_a_running_step(self):
        m = FakeMachine(start="2026-12-25 13:30", runs={"voice-lesson": [(0, 99999), (0, 10)]})
        self.assertEqual(self.go(m, quiet=["13:40-16:45"]), renderday.OK)
        self.assertTrue(m.started[0][2].stopped)
        self.assertGreaterEqual(m.started[1][1], "16:45")
        self.assertIn("PAUSED voice-lesson: quiet window", self.status())

    def test_a_failed_step_ends_the_run(self):
        m = FakeMachine(runs={"voice-lesson": [(1, 10)]})
        self.assertEqual(self.go(m, ("voice-lesson", "voice-project")), renderday.FAILED)
        self.assertEqual(len(m.started), 1)
        self.assertTrue(self.status()[-1].startswith("FAILED voice-lesson: exit 1"))
        self.assertFalse((self.folder / "done").exists())

    def test_a_step_killed_by_a_signal_failed(self):
        self.assertEqual(self.go(FakeMachine(runs={"voice-lesson": [(-3, 10)]})), renderday.FAILED)

    def test_a_failed_bridge_check_blocks(self):
        m = FakeMachine(runs={"bridge-check": [(1, 10)]})
        self.assertEqual(self.go(m, ("bridge-check", "voice-lesson")), renderday.BLOCKED)
        self.assertEqual(len(m.started), 1)

    def test_an_open_gpu_device_ends_everything(self):
        m = FakeMachine(runs={"voice-lesson": [(0, 999)]}, holder=42)
        self.assertEqual(self.go(m), renderday.GPU_OPENED)
        self.assertTrue(m.started[0][2].stopped)
        self.assertIn("DXG voice-lesson: pid 42", "\n".join(self.status()))

    def test_a_stopped_command_leaves_no_step_behind(self):
        m = FakeMachine(runs={"voice-lesson": [(0, 999)]})
        m.gpu_holder = mock.Mock(side_effect=SystemExit(143))
        with self.assertRaises(SystemExit):
            self.go(m)
        self.assertTrue(m.started[0][2].stopped)

    def test_a_rerun_skips_finished_steps(self):
        names = ("voice-lesson", "voice-project", "voice-specialty")
        self.assertEqual(self.go(FakeMachine(runs={"voice-project": [(1, 10)]}), names), renderday.FAILED)
        again = FakeMachine()
        self.assertEqual(self.go(again, names), renderday.OK)
        self.assertEqual([n for n, _, _ in again.started], ["voice-project", "voice-specialty"])

    def test_a_mark_of_an_older_script_does_not_count(self):
        self.marks.add(Step("voice-lesson", "voice", (), "old"))
        m = FakeMachine()
        self.go(m)
        self.assertEqual(len(m.started), 1)

    def test_stop_ends_the_whole_process_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            pidfile = Path(tmp) / "pid"
            running = renderday.Running(["sh", "-c", f"sleep 60 & echo $! > {pidfile}; wait"], os.environ, Path(tmp) / "log")
            for _ in range(100):
                if pidfile.is_file() and pidfile.read_text().strip():
                    break
                time.sleep(0.05)
            child = Path("/proc") / pidfile.read_text().strip()
            self.assertIsNone(running.wait(0.01))
            running.stop()
            for _ in range(100):
                if not child.exists() or ") Z " in (child / "stat").read_text():
                    break
                time.sleep(0.05)
            else:
                self.fail("the child of the step still runs")


# --- the day's steps --------------------------------------------------------------------------------------------------


def videos(folder: Path) -> list[Video]:
    src = folder / "script.md"
    src.write_text("one")
    return [Video("lesson", "en-day-a-chibi", ("lesson", "a.lesson.md"), sources=(src,)),
            Video("project", "en-day-b-explainer", ("explainer", "b.md", "--talk", "b.talk.md"), clone=True, sources=(src,)),
            Video("specialty", "en-day-c-explainer", ("explainer", "c.md", "--talk", "c.talk.md"), sources=(src,))]


ORDER = ["bridge-check", "voice-lesson", "voice-project", "voice-specialty", "line-check-lesson", "line-check-project",
         "line-check-specialty", "render-lesson", "render-project", "render-specialty"]


class Steps(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.videos = videos(self.tmp)
        self.steps = renderday.plan_steps(self.videos, Path("/out"), "py", "tts-py")
        self.by = {s.name: s for s in self.steps}

    def test_order_and_phases(self):
        self.assertEqual([s.name for s in self.steps], ORDER)
        self.assertEqual([s.name for s in renderday.in_phase(self.steps, "voice")], ORDER[:7])
        self.assertEqual([s.name for s in renderday.in_phase(self.steps, "render")], ORDER[7:])
        self.assertEqual(renderday.in_phase(self.steps, "all"), self.steps)

    def test_only_a_cloned_narrator_gets_the_bridge_and_the_trim(self):
        self.assertTrue(self.by["voice-project"].shell.endswith("&& py -m motion_studio trim-tails en-day-b-explainer"))
        self.assertNotIn("trim-tails", self.by["voice-lesson"].shell + self.by["voice-specialty"].shell)
        preset = [v for v in self.videos if not v.clone]
        self.assertNotIn("bridge-check", [s.name for s in renderday.plan_steps(preset, Path("/out"), "py", "tts-py")])

    def test_steps_that_can_start_the_clone_worker(self):
        self.assertEqual([s.name for s in self.steps if s.clone], ["bridge-check", "voice-project", "render-project"])

    def test_commands_fit_the_cli(self):
        parser = cli.build_parser()
        for step in self.steps:
            for command in step.commands:
                self.assertEqual(command[1:3], ("-m", "motion_studio"))
                args = parser.parse_args(list(command[3:]))
                self.assertIn(getattr(args, "device", "cpu"), ("cpu",))
        self.assertIn("--until voice", self.by["voice-lesson"].shell)
        self.assertRegex(self.by["render-project"].shell, r"--until subtitles .* && .* --from gate")
        self.assertTrue(self.by["line-check-lesson"].shell.startswith("tts-py "))

    def test_redo_takes_the_later_steps_of_the_same_video(self):
        self.assertEqual(renderday.redo_names("line-check-project", self.steps), ["line-check-project", "render-project"])
        with self.assertRaises(renderday.RenderDayError):
            renderday.redo_names("render-x", self.steps)

    def test_a_changed_script_changes_the_key(self):
        before = renderday.script_key(self.videos[0])
        self.videos[0].sources[0].write_text("two")
        self.assertNotEqual(before, renderday.script_key(self.videos[0]))

    def test_the_environment_of_a_step(self):
        env = renderday.step_env({guard.ALLOW_GPU_ENV: "1", "PATH": "/bin"}, "/ref.wav", "/bridge", TAG)
        self.assertEqual(env[TAG_ENV], TAG)
        self.assertNotIn(guard.ALLOW_GPU_ENV, env)
        self.assertEqual((env["CUDA_VISIBLE_DEVICES"], env["OMP_NUM_THREADS"], env["MOTION_STUDIO_ENCODER"]), ("", "6", "libx264"))
        self.assertEqual((env["MOTION_STUDIO_REF_WAV_EN"], env[guard.CLONE_VENV_ENV]), ("/ref.wav", "/bridge"))


class Samples(unittest.TestCase):
    """A synthetic day. The lesson and talk formats have their own tests, so their loaders are stubbed here; the job
    names come from the real code."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.samples, self.work = self.root / "samples", self.root / "work"
        for rel in (f"lesson-{DAY}/Bug Hunt.lesson.md", f"explainer-{DAY}/peak.talk.md", f"explainer-{DAY}/peak.md",
                    f"specialty-{DAY}/stones.talk.md", f"specialty-{DAY}/stones.md", "lesson-2026-12-30/old.lesson.md"):
            path = self.samples / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rel)

        def source(path):
            return mock.Mock(kind="lesson", date=DAY, slug=Path(path).stem)

        def talk(path):
            return mock.Mock(job="", lang="en", narrated="peak" in Path(path).name)

        for target, fake in ((renderday.lesson, {"load_lesson": lambda p: mock.Mock(date=DAY)}),
                             (renderday.explainer, {"load_source": source, "load_talk": talk})):
            patch = mock.patch.multiple(target, **fake)
            patch.start()
            self.addCleanup(patch.stop)

    def test_job_names(self):
        found = renderday.find_videos(DAY, self.samples)
        self.assertEqual([(v.kind, v.job, v.clone) for v in found], [
            ("lesson", f"en-{DAY}-bug-hunt-chibi", False), ("project", f"en-{DAY}-peak-explainer", True),
            ("specialty", f"en-{DAY}-stones-explainer", False)])

    def test_a_day_with_one_video_and_a_day_with_none(self):
        self.assertEqual([v.kind for v in renderday.find_videos("2026-12-30", self.samples)], ["lesson"])
        for day in ("2026-12-29", "31/12", "2026-02-30"):
            with self.assertRaises(renderday.RenderDayError):
                renderday.find_videos(day, self.samples)

    def test_two_talks_on_one_day_are_refused(self):
        (self.samples / f"explainer-{DAY}" / "more.talk.md").write_text("x")
        with self.assertRaisesRegex(renderday.RenderDayError, "it holds 2"):
            renderday.find_videos(DAY, self.samples)

    def day(self, *, machine=None, environ=None, **kwargs):
        out, err = [], []
        code = renderday.run_day(DAY, self.work, samples=self.samples, machine=machine or FakeMachine(),
                                 environ=self.environ() if environ is None else environ, out=out.append, err=err.append,
                                 **kwargs)
        return code, "\n".join(out), "\n".join(err)

    def environ(self):
        ref, python = self.root / "ref.wav", self.root / "bridge" / "bin" / "python"
        python.parent.mkdir(parents=True, exist_ok=True)
        ref.touch()
        python.touch()
        return {"MOTION_STUDIO_REF_WAV_EN": str(ref), guard.CLONE_VENV_ENV: str(self.root / "bridge")}

    def test_dry_run_starts_and_writes_nothing(self):
        machine = mock.Mock(spec=renderday.Machine)
        code, out, _ = self.day(machine=machine, dry_run=True)
        self.assertEqual(code, renderday.OK)
        self.assertEqual(machine.mock_calls, [])
        self.assertFalse(self.work.exists())
        self.assertEqual(re.findall(r"^RUN +([\w-]+):", out, re.M), ORDER)

    def test_voice_then_render(self):
        first, second = FakeMachine(), FakeMachine()
        self.assertEqual(self.day(phase="render")[0], renderday.BAD_INPUT)
        self.assertEqual(self.day(phase="voice", machine=first)[0], renderday.OK)
        self.assertEqual([n for n, _, _ in first.started], ORDER[:7])
        self.assertEqual(self.day(phase="render", machine=second)[0], renderday.OK)
        self.assertEqual([n for n, _, _ in second.started], ORDER[7:])
        self.assertTrue((self.work / "render-day" / DAY / "status.txt").is_file())
        self.assertEqual(workdir.jobs(self.work), [])  # the status folder is not taken for a job

    def voiced(self, job, seconds):
        """A cached line of ``seconds`` in the synthetic ``job``."""
        folder, rel = self.work / job, "audio/tts/lines/s1-000-k.en.wav"
        linecheck.write_wav(folder / rel, sound(seconds), RATE)
        scenes = [{"id": "s1", "lines": [{"index": 0, "text": "It's mostly B.", "file": rel}]}]
        linecheck.timing_path(folder, "en").write_text(json.dumps({"scenes": scenes}))

    def test_a_line_the_gate_refuses_stops_the_render(self):
        self.day(phase="voice")
        job = f"en-{DAY}-peak-explainer"
        self.voiced(job, 5)
        machine = FakeMachine()
        code, _, err = self.day(phase="render", machine=machine)
        self.assertEqual((code, machine.started), (renderday.BAD_INPUT, []))
        self.assertIn("project:s1/0 (5.0 s) \"It's mostly B.\"", err)
        self.assertIn("NOTE a real run would stop here: 1 line(s) far too long", self.day(phase="render", dry_run=True)[1])
        self.voiced(job, 1)
        self.assertEqual(self.day(phase="render", machine=machine)[0], renderday.OK)
        self.voiced(job, 5)  # rendered already: nothing left to refuse
        self.assertEqual(self.day(phase="render")[0], renderday.OK)

    def test_redo(self):
        self.day()
        again = FakeMachine()
        self.assertEqual(self.day(machine=again, redo=["line-check-lesson"])[0], renderday.OK)
        self.assertEqual([n for n, _, _ in again.started], ["line-check-lesson", "render-lesson"])

    def test_a_missing_voice_setting_stops_the_run(self):
        code, _, err = self.day(environ={})
        self.assertEqual(code, renderday.BAD_INPUT)
        self.assertIn("MOTION_STUDIO_REF_WAV_EN", err)

    def test_a_start_limit_under_the_floor_is_refused(self):
        machine = FakeMachine()
        code, _, err = self.day(limits=Limits(start_wsl=guard.MIN_AVAILABLE_MB - 1), machine=machine)
        self.assertEqual((code, machine.started), (renderday.BAD_INPUT, []))
        self.assertIn("--start-wsl-mb 3999", err)

    def test_one_render_day_at_a_time(self):
        with renderday.one_at_a_time(self.work / "render-day" / "lock") as free:
            self.assertTrue(free)
            self.assertEqual(self.day()[0], renderday.BUSY)


class Cli(unittest.TestCase):
    def run_cli(self, *argv):
        with mock.patch("motion_studio.renderday.run_day", return_value=0) as run, tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {workdir.WORK_DIR_ENV: tmp}):
            self.assertEqual(cli.main(["render-day", DAY, *argv]), 0)
        return run.call_args.kwargs

    def test_options(self):
        self.assertEqual(self.run_cli()["limits"], LIMITS)
        got = self.run_cli("--phase", "voice", "--quiet", "13:40-16:45", "--stop-win-mb", "900", "--redo", "voice-lesson")
        self.assertEqual((got["phase"], got["quiet"], got["redo"]),
                         ("voice", [(dt.time(13, 40), dt.time(16, 45))], ["voice-lesson"]))
        self.assertEqual(got["limits"], Limits(stop_win=900))
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.run_cli("--quiet", "noon")

    def test_the_guard_marks_only_a_memory_refusal(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()):
            mark = Path(tmp) / "mark"
            with mock.patch.dict(os.environ, {guard.LOCK_DIR_ENV: tmp, guard.MEMORY_MARK_ENV: str(mark)}):
                guard.refusal(guard.GuardError("no GPU"))
                self.assertFalse(mark.exists())
                with mock.patch.object(guard, "memory_problem", return_value="only 1 MB"):
                    self.assertEqual(cli.main(["bridge-check", str(Path(tmp) / "a.wav")]), guard.GUARD_EXIT)
                self.assertTrue(mark.exists())

    def test_a_failed_bridge_check_is_one_line(self):
        with redirect_stderr(io.StringIO()) as err, mock.patch.dict(os.environ, {"MOTION_STUDIO_REF_WAV_EN": ""}), \
                tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {guard.LOCK_DIR_ENV: tmp}), \
                mock.patch.object(guard, "memory_problem", return_value=None):
            self.assertEqual(cli.main(["bridge-check", str(Path(tmp) / "a.wav")]), 1)
        self.assertTrue(err.getvalue().startswith("FAIL clone voice bridge"))


# --- the line check and the dead tails ----------------------------------------------------------------------------------


RATE = 1000


def sound(*parts):
    """Seconds of speech (positive) and silence (negative), one after the other."""
    return array.array("h", [v for p in parts for v in [1000 if p > 0 else 0] * int(abs(p) * RATE)])


class Tails(unittest.TestCase):
    def cut(self, *parts):
        samples, note = linecheck.cut_tail(sound(*parts), RATE)
        return None if samples is None else len(samples) / RATE, note

    def test_dead_tail(self):
        self.assertEqual(self.cut(2, -3), (2.35, "tail"))
        self.assertEqual(self.cut(2, -2.4), (None, ""))
        self.assertEqual(self.cut(2, -1, 1, -0.5), (None, ""))

    def test_a_sound_after_dead_air_is_never_cut(self):
        seconds, note = self.cut(2, -2.6, 0.5)  # a real last word, or noise: a person decides
        self.assertIsNone(seconds)
        self.assertRegex(note, r"dead air at 2\.00-4\.60 s, then sound until 5\.10 s; not cut")
        self.assertIsNone(self.cut(2, -3, 1, -3)[0])
        self.assertEqual(self.cut(-4), (None, "all silent"))

    def test_a_reported_line_keeps_its_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audio" / "tts" / "lines" / "a-000-k.en.wav"
            linecheck.write_wav(path, sound(2, -2.6, 0.5), RATE)
            before, said = path.read_bytes(), []
            self.assertEqual(linecheck.trim_job(Path(tmp), said.append), 0)
            self.assertEqual(path.read_bytes(), before)
            self.assertTrue(said[0].startswith("WARN a-000-k.en.wav: dead air at"))

    def test_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = Path(tmp) / "audio" / "tts" / "lines"
            linecheck.write_wav(lines / "a-000-k.en.wav", sound(1, -5), RATE)
            linecheck.write_wav(lines / "b-000-k.en.wav", sound(1), RATE)
            said = []
            self.assertEqual(linecheck.trim_job(Path(tmp), said.append), 1)
            self.assertEqual(len(linecheck.read_wav(lines / "a-000-k.en.wav")[0]), 1350)
            self.assertEqual(linecheck.trim_job(Path(tmp), said.append), 0)  # a second run finds nothing
            self.assertEqual(len(said), 1)


class LineCheck(unittest.TestCase):
    def line(self, text, seconds=2.0, name="a"):
        return Line(f"{name}/0", text, Path(name), seconds)

    def test_reasons(self):
        self.assertEqual(linecheck.reasons(self.line("We ran 3 tests."), "we ran three tests"), ())
        self.assertEqual(linecheck.reasons(self.line("The lock file."), "The lockfile"), ())
        self.assertEqual(linecheck.reasons(self.line("We ran 3 tests."), "we ran free tests"), ("words differ",))
        self.assertEqual(linecheck.reasons(self.line("Measure the file."), "Measure the file. Measure the file."), ("read twice",))
        self.assertEqual(linecheck.reasons(self.line("Measure the file.", 9), "measure the file"), ("too long",))

    def test_only_suspects_get_the_second_listen(self):
        lines = [self.line("One line.", name="a"), self.line("Two lines.", name="b"), self.line("Third line.", name="c")]
        fast = {"a": "one line", "b": "two limes", "c": "bird line"}
        sure = {"b": "Two lines.", "c": "bird line"}
        found = linecheck.check_lines(lines, lambda p: fast[p.name], lambda: lambda p: sure[p.name])
        self.assertEqual([(f.line.id, f.reasons) for f in found], [("b/0", ()), ("c/0", ("words differ",))])
        text = linecheck.report("job", 3, found)
        self.assertTrue(text.startswith("job: 1 of 3 line(s) to listen to\nLISTEN c/0"))

    def test_no_suspect_loads_no_second_model(self):
        self.assertEqual(linecheck.check_lines([self.line("One line.")], lambda p: "one line", self.fail), [])

    def test_lines_of_a_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            rel = "audio/tts/lines/s1-000-k.en.wav"
            linecheck.write_wav(Path(tmp) / rel, sound(1, -1), RATE)
            (Path(tmp) / "audio/tts/timing.en.json").write_text(json.dumps({"scenes": [
                {"id": "s1", "engine": "clone-en", "lines": [{"index": 0, "text": "Hi.", "file": rel}]}]}))
            self.assertEqual(linecheck.job_lines(Path(tmp), "en"), [Line("s1/0", "Hi.", Path(tmp) / rel, 2.0, "clone-en")])
            linecheck.write_wav(Path(tmp) / rel, sound(1, -3, 0.5), RATE)
            line = linecheck.job_lines(Path(tmp), "en")[0]
            found = linecheck.check_lines([line], lambda p: "Hi", lambda: lambda p: "Hi")  # the words are right
            self.assertRegex(linecheck.report("job", 1, found), r"LISTEN s1/0 .*dead air at 1\.00-4\.00 s, then sound")


if __name__ == "__main__":
    unittest.main()
