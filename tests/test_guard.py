"""The heavy-job guard (issue 123): one GPU and one CPU lock, a memory floor, the GPU only on opt-in, and a CPU run
checked at the GPU device. No GPU is used: devices, /proc and memory are fakes."""

import fcntl
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cli, guard  # noqa: E402
from motion_studio.guard import GuardError  # noqa: E402

OPT_IN = {guard.ALLOW_GPU_ENV: "1"}
NULL_RDEV = os.stat("/dev/null").st_rdev  # a character device that exists everywhere, standing in for /dev/dxg


class OptIn(unittest.TestCase):
    def test_cpu_stays_and_auto_falls_back_without_the_opt_in(self):
        notes = []
        self.assertEqual(guard.resolve_device("cpu", {}), "cpu")
        self.assertEqual(guard.resolve_device("auto", {}, notes.append), "cpu")
        self.assertIn(guard.ALLOW_GPU_ENV, notes[0])

    def test_cuda_needs_the_opt_in(self):
        with self.assertRaisesRegex(GuardError, guard.ALLOW_GPU_ENV):
            guard.resolve_device("cuda", {})
        self.assertEqual(guard.resolve_device("cuda", OPT_IN), "cuda")
        self.assertEqual(guard.resolve_device("auto", OPT_IN), "auto")
        with self.assertRaises(GuardError):
            guard.resolve_device("cuda", {guard.ALLOW_GPU_ENV: "yes"})  # only "1" opts in

    def test_nvenc_needs_the_opt_in_and_auto_is_libx264(self):
        with self.assertRaisesRegex(GuardError, "h264_nvenc"):
            guard.resolve_encoder("h264_nvenc", {})
        self.assertEqual(guard.resolve_encoder("auto", {}), "libx264")
        self.assertEqual(guard.resolve_encoder("auto", OPT_IN), "auto")
        self.assertEqual(guard.resolve_encoder("libx264", {}), "libx264")

    def test_lock_kinds(self):
        self.assertEqual(guard.kind_for("cpu", "libx264"), guard.CPU)
        self.assertEqual(guard.kind_for("cuda"), guard.GPU)
        self.assertEqual(guard.kind_for(encoder="h264_nvenc"), guard.GPU)
        self.assertEqual(guard.step_kind("cpu", environ={}), guard.CPU)
        # a named clone venv can be a bridge to a GPU worker outside WSL: the voice step holds the GPU lock
        self.assertEqual(guard.step_kind("cpu", environ={guard.CLONE_VENV_ENV: "/x"}), guard.GPU)


class Memory(unittest.TestCase):
    def test_floor_and_swap(self):
        self.assertIsNone(guard.memory_problem(lambda: 6000, lambda: 0))
        self.assertIsNone(guard.memory_problem(lambda: None, lambda: None))  # cannot measure: no refusal
        self.assertIn("3999 MB", guard.memory_problem(lambda: 3999, lambda: 0))
        many = guard.MAX_SWAP_PAGES + 1
        self.assertIsNone(guard.memory_problem(lambda: 9000, lambda: many), "plenty of memory: swap is not sampled")
        self.assertIn("swapping", guard.memory_problem(lambda: 5000, lambda: many))
        self.assertIn("unknown MB", guard.memory_problem(lambda: None, lambda: many))

    def test_swap_needs_two_samples_and_memory_under_6000(self):
        samples = iter([guard.MAX_SWAP_PAGES + 10, 0])
        self.assertIsNone(guard.memory_problem(lambda: 5000, lambda: next(samples)), "one burst is not a storm")
        samples = iter([guard.MAX_SWAP_PAGES + 10, guard.MAX_SWAP_PAGES + 5])
        self.assertIn("then", guard.memory_problem(lambda: 5999, lambda: next(samples)))
        calls = []
        guard.memory_problem(lambda: guard.SWAP_CHECK_BELOW_MB, lambda: calls.append(1) or 99)
        self.assertEqual(calls, [])

    def test_swap_activity_reads_twice(self):
        reads = iter([100, 130])
        self.assertEqual(guard.swap_activity(read=lambda: next(reads), sleep=lambda s: None), 30)
        self.assertIsNone(guard.swap_activity(read=lambda: None, sleep=lambda s: None))

    def test_meminfo(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meminfo"
            path.write_text("MemTotal: 10000000 kB\nMemAvailable: 4096000 kB\n")
            self.assertEqual(guard.available_mb(path), 4000)
            self.assertIsNone(guard.available_mb(Path(tmp) / "none"))


class Locks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = {guard.LOCK_DIR_ENV: self.tmp.name}
        self.ok = dict(environ=self.env, memory=lambda: 8000, swap=lambda: 0, err=lambda t: None)

    def test_holder_is_written_while_held_and_cleared_after(self):
        with guard.hold(guard.GPU, "render demo", **self.ok):
            info = guard.holder(guard.GPU, self.env)
            self.assertEqual(info["pid"], os.getpid())
            self.assertEqual(info["what"], "render demo")
        self.assertIsNone(guard.holder(guard.GPU, self.env))

    def test_a_held_lock_refuses_without_waiting_and_names_the_holder(self):
        path = guard.lock_path(guard.CPU, self.env)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"pid": 4242, "what": "visuals other", "since": "now"}))
        fd = os.open(path, os.O_RDWR)  # another open file description: what another process would hold
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        with self.assertRaisesRegex(GuardError, "pid 4242 .visuals other"):
            with guard.hold(guard.CPU, "render", wait=False, **self.ok):
                pass
        with guard.hold(guard.GPU, "narrate", wait=False, **self.ok):  # the other kind is free
            pass

    def test_memory_floor_after_the_lock(self):
        with self.assertRaisesRegex(GuardError, "render: only 1000 MB"):
            with guard.hold(guard.CPU, "render", environ=self.env, memory=lambda: 1000, swap=lambda: 0):
                self.fail("must not run")
        with guard.hold(guard.CPU, "again", **self.ok):  # the refused attempt released the lock
            pass

    def test_wait_blocks_until_the_holder_lets_go(self):
        import threading

        path = guard.lock_path(guard.GPU, self.env)
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_RDWR | os.O_CREAT)
        fcntl.flock(fd, fcntl.LOCK_EX)
        lines, order = [], []
        released = threading.Timer(0.3, lambda: (order.append("released"), os.close(fd)))
        released.start()
        self.addCleanup(released.cancel)
        with guard.hold(guard.GPU, "render", environ=self.env, memory=lambda: 8000, swap=lambda: 0,
                        err=lines.append):
            order.append("held")
        self.assertEqual(order, ["released", "held"])
        self.assertIn("waiting for the GPU lock", lines[0])

    def test_reentry_in_one_process(self):
        with guard.hold(guard.CPU, "outer", **self.ok):
            with guard.hold(guard.CPU, "inner", environ=self.env, wait=False, memory=lambda: 1, swap=lambda: 0):
                self.assertEqual(guard.holder(guard.CPU, self.env)["what"], "outer")
            self.assertEqual(guard.holder(guard.CPU, self.env)["what"], "outer")

    def test_unknown_kind(self):
        with self.assertRaises(GuardError):
            guard.lock_path("tpu", self.env)

    def test_default_lock_dir(self):
        self.assertEqual(guard.lock_dir({}), Path.home() / ".cache" / "nghiep-motion-studio" / "locks")


class FakeProc:
    """A /proc tree: pid 100 (the run) with child 101 and grandchild 102, plus an unrelated pid 200."""

    def __init__(self, base: Path):
        self.base = base
        for pid, ppid in ((100, 1), (101, 100), (102, 101), (200, 1)):
            (base / str(pid) / "fd").mkdir(parents=True)
            (base / str(pid) / "stat").write_text(f"{pid} (py thon) S {ppid} 1 1 0\n")
        (base / "self").mkdir()

    def open_device(self, pid: int, fd: int):
        os.symlink("/dev/null", self.base / str(pid) / "fd" / str(fd))


class Device(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.proc = FakeProc(Path(self.tmp.name))

    def test_descendants_and_users(self):
        base = self.proc.base
        self.assertEqual(sorted(guard.descendants(100, base)), [101, 102])
        self.assertEqual(guard.gpu_users(100, NULL_RDEV, base), [])
        self.proc.open_device(102, 7)
        self.proc.open_device(200, 3)  # not ours
        self.assertEqual(guard.gpu_users(100, NULL_RDEV, base), [(102, ["7"])])

    def test_watch_calls_back_when_the_device_opens(self):
        found = []
        watch = guard.DeviceWatch("narrate", NULL_RDEV, proc=self.proc.base, on_found=lambda f, w: found.append((f, w)))
        watch.pid = 100
        self.assertFalse(watch.check())
        self.proc.open_device(100, 9)
        self.assertTrue(watch.check())
        self.assertEqual(found, [([(100, ["9"])], "narrate")])

    def test_watch_runs_only_for_a_cpu_run_where_the_device_exists(self):
        with guard.watch_cpu_run("cuda", "narrate", rdev=NULL_RDEV) as w:
            self.assertIsNone(w)
        with mock.patch("motion_studio.guard.dxg_rdev", return_value=None):
            with guard.watch_cpu_run("cpu", "narrate") as w:
                self.assertIsNone(w)

    def test_watch_starts_and_stops(self):
        rdev = os.stat(os.devnull).st_rdev + 12345  # no fd of this process points at it
        with guard.watch_cpu_run("cpu", "narrate", rdev=rdev) as w:
            self.assertTrue(w.is_alive())
        w.join(timeout=5)
        self.assertFalse(w.is_alive())

    def test_dxg_rdev(self):
        self.assertEqual(guard.dxg_rdev(Path("/dev/null")), NULL_RDEV)
        self.assertIsNone(guard.dxg_rdev(Path(self.tmp.name) / "none"))
        self.assertIsNone(guard.dxg_rdev(Path(self.tmp.name)))  # not a character device


class SelfCheck(unittest.TestCase):
    def run_with(self, stdout: str):
        calls = []

        def run(argv, **kw):
            calls.append((argv, kw["env"]))
            return SimpleNamespace(stdout=stdout, returncode=0)

        return guard.cpu_selfcheck("/venv/bin/python", environ={}, rdev=NULL_RDEV, run=run), calls

    def test_probe_runs_with_the_cpu_settings(self):
        problem, calls = self.run_with('{"torch": true, "dxg": []}\n')
        self.assertIsNone(problem)
        argv, env = calls[0]
        self.assertEqual(argv[:2], ["/venv/bin/python", "-c"])
        self.assertEqual(env["CUDA_VISIBLE_DEVICES"], "")
        self.assertEqual(env["PYTORCH_NVML_BASED_CUDA_CHECK"], "1")

    def test_an_open_device_is_a_refusal(self):
        problem, _ = self.run_with('noise\n{"torch": true, "dxg": ["12"]}\n')
        self.assertIn("/dev/dxg", problem)

    def test_unreadable_probe_and_no_device(self):
        self.assertIsNone(self.run_with("Traceback ...")[0])
        with mock.patch("motion_studio.guard.dxg_rdev", return_value=None):
            self.assertIsNone(guard.cpu_selfcheck("/x", run=lambda *a, **k: self.fail("must not run")))

    def test_probe_code_compiles(self):
        compile(guard.CPU_PROBE, "probe", "exec")


class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = {guard.LOCK_DIR_ENV: self.tmp.name, "MOTION_STUDIO_WORK_DIR": str(Path(self.tmp.name) / "work")}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop(guard.ALLOW_GPU_ENV, None)
        os.environ.pop("MOTION_STUDIO_ENCODER", None)

    def main(self, *argv) -> tuple[int, str]:
        err = io.StringIO()
        with redirect_stderr(err), mock.patch("sys.stdout", io.StringIO()):
            code = cli.main(list(argv))
        return code, err.getvalue()

    def test_gpu_commands_refuse_without_the_opt_in(self):
        for argv in (["narrate", "x.json", "--lang", "en", "--device", "cuda"],
                     ["render", "x.json", "--encoder", "h264_nvenc"],
                     ["images-library", "--only", "x"],
                     ["video", "topic.json", "--device", "cuda"]):
            with self.subTest(argv=argv[0]):
                code, err = self.main(*argv)
                self.assertEqual(code, guard.GUARD_EXIT)
                self.assertIn(guard.ALLOW_GPU_ENV, err)

    def test_nvenc_from_the_environment_needs_the_opt_in_too(self):
        with mock.patch.dict(os.environ, {"MOTION_STUDIO_ENCODER": "h264_nvenc"}):
            code, err = self.main("shorts", "x.en.mp4")
        self.assertEqual(code, guard.GUARD_EXIT)

    def test_a_heavy_command_stops_below_the_memory_floor(self):
        with mock.patch("motion_studio.guard.memory_problem", return_value="only 1 MB of memory available"):
            code, err = self.main("render", "missing.json")
        self.assertEqual(code, guard.GUARD_EXIT)
        self.assertIn("render missing.json: only 1 MB", err)

    def test_light_commands_take_no_lock(self):
        with mock.patch("motion_studio.guard.hold", side_effect=AssertionError("no lock")):
            self.assertEqual(self.main("validate", str(ROOT / "samples" / "three-scenes" / "scenes.json"))[0], 0)

    def test_lock_choice(self):
        ns = cli.build_parser().parse_args
        self.assertEqual(cli._lock_for(ns(["visuals", "s.json"]))[0], guard.CPU)
        self.assertEqual(cli._lock_for(ns(["subtitles", "v.en.mp4", "--check-drift"]))[0], guard.CPU)
        self.assertIsNone(cli._lock_for(ns(["subtitles", "v.en.mp4"])))
        self.assertIsNone(cli._lock_for(ns(["gate", "v.en.mp4", "--scenes", "s.json"])))
        self.assertIsNone(cli._lock_for(ns(["shorts", "v.en.mp4", "--dry-run"])))
        self.assertIsNone(cli._lock_for(ns(["video", "t.json"])), "each step command takes its own lock")
        args = ns(["render", "s.json", "--encoder", "h264_nvenc"])
        self.assertEqual(cli._lock_for(args)[0], guard.GPU)

    def test_device_defaults_are_cpu(self):
        ns = cli.build_parser().parse_args
        for argv in (["narrate", "s.json", "--lang", "en"], ["voices"], ["video", "t.json"], ["lesson", "l.md"],
                     ["explainer", "src"], ["subtitles", "v.mp4"]):
            self.assertEqual(ns(argv).device, "cpu", argv[0])

    def test_watched_commands(self):
        ns = cli.build_parser().parse_args
        table = [(["narrate", "s.json", "--lang", "en"], "narrate"), (["voices"], "voices"), (["voices", "--mock"], None),
                 (["subtitles", "v.en.mp4", "--check-drift"], "subtitles"), (["subtitles", "v.en.mp4", "--align",
                 "--scenes", "s.json"], "subtitles"), (["subtitles", "v.en.mp4"], None), (["subtitles", "v.en.mp4",
                 "--burn"], None), (["gate", "v.en.mp4", "--scenes", "s.json", "--check-drift"], "gate"),
                 (["gate", "v.en.mp4", "--scenes", "s.json"], None), (["render", "s.json"], None), (["visuals", "s.json"],
                 None), (["video", "t.json"], None)]
        for argv, want in table:
            with self.subTest(argv=argv):
                self.assertEqual(cli._watched(ns(argv)), want)

    def test_voices_picks_its_lock_like_narrate(self):
        ns = cli.build_parser().parse_args
        with mock.patch.dict(os.environ, {guard.CLONE_VENV_ENV: "/bridge"}):
            self.assertEqual(cli._lock_for(ns(["voices"]))[0], guard.GPU)
        self.assertEqual(cli._lock_for(ns(["voices"]))[0], guard.CPU)

    def test_narrate_with_a_clone_bridge_takes_the_gpu_lock_without_the_opt_in(self):
        seen = {}
        parser = cli.build_parser()
        parser._subparsers._group_actions[0].choices["narrate"].set_defaults(
            func=lambda args: seen.update(holder=guard.holder(guard.GPU), device=args.device) or 0)
        with mock.patch.dict(os.environ, {guard.CLONE_VENV_ENV: "/bridge"}), \
                mock.patch.object(cli, "build_parser", return_value=parser), \
                mock.patch("motion_studio.guard.memory_problem", return_value=None):
            code, err = self.main("narrate", "s.json", "--lang", "en")
        self.assertEqual(code, 0, err)
        self.assertEqual(seen["holder"]["what"], "narrate s.json [en]")
        self.assertEqual(seen["device"], "cpu")  # the WSL side stays on the CPU
        self.assertNotIn(guard.ALLOW_GPU_ENV, err)

    def test_sigterm_ends_the_command_cleanly(self):
        with mock.patch("motion_studio.guard.descendants", return_value=[11, 12]), \
                mock.patch("motion_studio.guard.os.kill") as kill:
            with self.assertRaises(SystemExit) as stop:
                guard.on_sigterm(15, None)
        self.assertEqual(stop.exception.code, 143)
        self.assertEqual([c.args for c in kill.call_args_list], [(11, 15), (12, 15)])

    def test_main_installs_the_handler_and_restores_it(self):
        import signal

        before = signal.getsignal(signal.SIGTERM)
        seen = {}
        parser = cli.build_parser()
        parser._subparsers._group_actions[0].choices["schema"].set_defaults(
            func=lambda args: seen.setdefault("handler", signal.getsignal(signal.SIGTERM)) and 0)
        with mock.patch.object(cli, "build_parser", return_value=parser):
            self.assertEqual(self.main("schema")[0], 0)
        self.assertIs(seen["handler"], guard.on_sigterm)
        self.assertIs(signal.getsignal(signal.SIGTERM), before)

    def test_a_term_signal_releases_the_lock(self):
        import signal

        parser = cli.build_parser()
        parser._subparsers._group_actions[0].choices["visuals"].set_defaults(
            func=lambda args: os.kill(os.getpid(), signal.SIGTERM))
        with mock.patch.object(cli, "build_parser", return_value=parser), \
                mock.patch("motion_studio.guard.memory_problem", return_value=None), \
                mock.patch("motion_studio.guard.descendants", return_value=[]):
            with self.assertRaises(SystemExit) as stop:
                self.main("visuals", "s.json")
        self.assertEqual(stop.exception.code, 143)
        self.assertIsNone(guard.holder(guard.CPU))  # released by the finally blocks
        with guard.hold(guard.CPU, "next", wait=False, memory=lambda: 9000, swap=lambda: 0):
            pass

    def test_cuda_errors_are_told_apart(self):
        self.assertTrue(cli.is_cuda_error("clone-en worker failed: CUDA error: unknown error"))
        self.assertTrue(cli.is_cuda_error("RuntimeError: CUDA driver hit an unknown error"))
        self.assertFalse(cli.is_cuda_error("MOTION_STUDIO_REF_WAV_EN is not set"))


class NotUnderTmp(unittest.TestCase):
    """Long jobs refuse inputs, venvs and output folders under /tmp (issue 125): a WSL restart empties it."""

    ROOTS = [Path("/tmp")]

    def test_under_tmp(self):
        self.assertTrue(guard.under_tmp("/tmp/job/scenes.json", self.ROOTS))
        self.assertTrue(guard.under_tmp("/tmp", self.ROOTS))
        self.assertFalse(guard.under_tmp("/tmpfoo/scenes.json", self.ROOTS))
        self.assertFalse(guard.under_tmp(Path.home() / ".cache" / "x" / "scenes.json", self.ROOTS))
        self.assertIn(Path("/tmp").resolve(), guard.tmp_roots())
        self.assertNotIn(Path("/"), guard.tmp_roots())

    def test_links_are_checked_as_written_and_resolved(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            inside, outside = Path(a).resolve(), Path(b).resolve()
            roots = [inside]  # inside stands in for /tmp, outside for ~/.cache
            (outside / "python3.12").write_text("")
            (inside / "venv" / "bin").mkdir(parents=True)
            out_link = inside / "venv" / "bin" / "python"  # a venv in /tmp: bin/python links to the system python
            out_link.symlink_to(outside / "python3.12")
            (inside / "scenes.json").write_text("{}")
            in_link = outside / "scenes.json"  # a link elsewhere that points into /tmp
            in_link.symlink_to(inside / "scenes.json")
            self.assertTrue(guard.under_tmp(out_link, roots))
            self.assertTrue(guard.under_tmp(in_link, roots))
            self.assertFalse(guard.under_tmp(outside / "python3.12", roots))
            with self.assertRaisesRegex(GuardError, "--tts-python .*venv/bin/python under /tmp"):
                guard.check_not_tmp({"--tts-python": str(out_link)}, "video", {}, roots)
            with self.assertRaisesRegex(GuardError, "scenes "):
                guard.check_not_tmp({"scenes": str(in_link)}, "render", {}, roots)

    def test_roots_are_tmp_and_var_tmp_and_tmpdir_only_under_tmp(self):
        with tempfile.TemporaryDirectory(dir=Path.home()) as elsewhere:
            with mock.patch("tempfile.gettempdir", return_value=elsewhere):
                roots = guard.tmp_roots()
            self.assertIn(Path("/tmp"), roots)
            self.assertIn(Path("/var/tmp"), roots)
            self.assertNotIn(Path(elsewhere), roots)
            self.assertNotIn(Path(elsewhere).resolve(), roots)
            with mock.patch("tempfile.gettempdir", return_value="/tmp/claude-test"):
                self.assertIn(Path("/tmp/claude-test"), guard.tmp_roots())
            with mock.patch("tempfile.gettempdir", return_value=elsewhere):
                self.assertFalse(guard.under_tmp(Path(elsewhere) / "scenes.json"))
                self.assertTrue(guard.under_tmp("/var/tmp/job/scenes.json"))

    def test_refused_unless_the_test_opt_out_is_set(self):
        paths = {"scenes": "/tmp/job/scenes.json", "--tts-python": "/tmp/venv/bin/python", "--out": None,
                 "work dir": str(Path.home() / ".cache" / "work")}
        with self.assertRaises(GuardError) as cm:
            guard.check_not_tmp(paths, "render", {}, self.ROOTS)
        msg = str(cm.exception)
        self.assertIn("render: scenes /tmp/job/scenes.json, --tts-python /tmp/venv/bin/python under /tmp", msg)
        self.assertNotIn("work dir", msg)
        self.assertIn(guard.ALLOW_TMP_ENV, msg)
        guard.check_not_tmp(paths, "render", {guard.ALLOW_TMP_ENV: "1"}, self.ROOTS)
        with self.assertRaises(GuardError):
            guard.check_not_tmp(paths, "render", {guard.ALLOW_TMP_ENV: "yes"}, self.ROOTS)  # only "1" opts out
        guard.check_not_tmp({"scenes": str(Path.home() / "x.json"), "--out": ""}, "render", {}, self.ROOTS)

    def test_which_commands_are_long_jobs(self):
        ns = cli.build_parser().parse_args
        for argv in (["validate", "s.json"], ["video", "t.json", "--dry-run"], ["lesson", "l.md", "--build-only"],
                     ["explainer", "src", "--draft-talk", "t.md"], ["shorts", "v.en.mp4", "--dry-run"],
                     ["subtitles", "v.en.mp4"], ["gate", "v.en.mp4", "--scenes", "s.json"], ["voices", "--mock"],
                     ["images-library", "--dry-run"],
                     ["stage-upload", "v.en.mp4", "--scenes", "s", "--publish-at", "x"]):
            with self.subTest(argv=" ".join(argv)):
                self.assertIsNone(cli._long_job_paths(ns(argv)))
        what, paths = cli._long_job_paths(ns(["video", "/tmp/t.json", "--tts-python", "/tmp/v/bin/python"]))
        self.assertEqual((what, paths["topic"], paths["--tts-python"]), ("video", "/tmp/t.json", "/tmp/v/bin/python"))
        self.assertIn("work dir", paths)
        self.assertEqual(cli._long_job_paths(ns(["explainer", "src", "--talk", "/tmp/a.talk.md"]))[1]["--talk"],
                         "/tmp/a.talk.md")
        self.assertEqual(cli._long_job_paths(ns(["render", "s.json", "-o", "/tmp/out"]))[1]["--out-dir"], "/tmp/out")
        with mock.patch.dict(os.environ, {cli.REF_ENV: "/tmp/ref.wav"}):
            self.assertEqual(cli._long_job_paths(ns(["narrate", "s.json", "--lang", "en"]))[1]["--ref-wav"],
                             "/tmp/ref.wav")
        for argv in (["subtitles", "v.en.mp4", "--check-drift"], ["gate", "v.en.mp4", "--scenes", "s", "--check-drift"],
                     ["shorts", "v.en.mp4"], ["visuals", "s.json"], ["images-library", "--only", "x"]):
            with self.subTest(argv=" ".join(argv)):
                self.assertIsNotNone(cli._long_job_paths(ns(argv)))

    def test_cli_refuses_tmp_inputs_and_the_opt_out_lets_them_through(self):
        with tempfile.TemporaryDirectory() as tmp:
            scenes = Path(tmp) / "scenes.json"
            env = {guard.LOCK_DIR_ENV: tmp, "MOTION_STUDIO_WORK_DIR": str(Path.home() / ".cache" / "ms-test-none")}
            with mock.patch.dict(os.environ, env), \
                    mock.patch("motion_studio.guard.memory_problem", return_value="only 1 MB of memory available"):
                os.environ.pop(guard.ALLOW_TMP_ENV, None)
                err = io.StringIO()
                with redirect_stderr(err), mock.patch("sys.stdout", io.StringIO()):
                    code = cli.main(["render", str(scenes)])
                self.assertEqual(code, guard.GUARD_EXIT)
                self.assertIn(f"render: scenes {scenes} under /tmp", err.getvalue())
                self.assertIn("A WSL restart", err.getvalue())
                os.environ[guard.ALLOW_TMP_ENV] = "1"
                err = io.StringIO()
                with redirect_stderr(err), mock.patch("sys.stdout", io.StringIO()):
                    code = cli.main(["render", str(scenes)])
                self.assertEqual(code, guard.GUARD_EXIT)
                self.assertIn("only 1 MB", err.getvalue(), "past the /tmp check, the next guard speaks")
                self.assertNotIn("under /tmp", err.getvalue())

    def test_a_work_dir_under_tmp_is_refused_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {guard.LOCK_DIR_ENV: tmp, "MOTION_STUDIO_WORK_DIR": str(Path(tmp) / "work")}
            with mock.patch.dict(os.environ, env):
                os.environ.pop(guard.ALLOW_TMP_ENV, None)
                err = io.StringIO()
                with redirect_stderr(err), mock.patch("sys.stdout", io.StringIO()):
                    code = cli.main(["render", str(ROOT / "samples" / "three-scenes" / "scenes.json")])
        self.assertEqual(code, guard.GUARD_EXIT)
        self.assertIn("work dir", err.getvalue())


class PoseWorker(unittest.TestCase):
    def test_drawing_needs_the_opt_in(self):
        from motion_studio import poses_worker

        with mock.patch.dict(os.environ, {}, clear=False), redirect_stderr(io.StringIO()) as err, \
                mock.patch.object(poses_worker, "_run", side_effect=AssertionError("must not draw")):
            os.environ.pop(guard.ALLOW_GPU_ENV, None)
            self.assertEqual(poses_worker.main(["--only", "host"]), guard.GUARD_EXIT)
        self.assertIn(guard.ALLOW_GPU_ENV, err.getvalue())

    def test_export_draws_nothing_and_needs_no_gpu(self):
        from motion_studio import poses_worker

        with mock.patch.object(poses_worker, "_run", return_value=0) as run:
            self.assertEqual(poses_worker.main(["--export", "--only", "host"]), 0)
        run.assert_called_once()

    def test_with_the_opt_in_it_draws_under_the_gpu_lock(self):
        from motion_studio import poses_worker

        seen = {}
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {guard.ALLOW_GPU_ENV: "1", guard.LOCK_DIR_ENV: tmp}), \
                mock.patch("motion_studio.guard.memory_problem", return_value=None), \
                mock.patch.object(poses_worker, "_run", side_effect=lambda a: seen.update(
                    holder=guard.holder(guard.GPU)) or 0):
            self.assertEqual(poses_worker.main(["--only", "host"]), 0)
        self.assertTrue(seen["holder"]["what"].startswith("poses_worker"))


if __name__ == "__main__":
    unittest.main()
