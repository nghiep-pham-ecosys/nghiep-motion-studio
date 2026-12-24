"""upload-day: the jobs of a date, skip, auto / finish-only / dispatch, stop at the first failure, dry run.

Synthetic job folders in a temp work dir. Every external command goes to a fake runner and every upload check to a
fake probe or a fake gh: nothing is dispatched, finished or cleaned for real.
"""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cli, publish, uploadday, workdir  # noqa: E402
from motion_studio.publish import Gh, PublishError  # noqa: E402
from motion_studio.uploadday import (BAD_INPUT, CHECK_FAILED, CLEANUP_FAILED, DISPATCH_FAILED, FINISH_FAILED,  # noqa: E402
                                     LIVE_CHECK_FAILED, OK, run_day)

DAY = "2026-12-25"
REPO = "example-org/example-lab"


def make_job(root: Path, name: str, publish_at: str = "2026-12-25T19:00:00+07:00", lang: str = "en",
             staged: bool = True) -> Path:
    job = root / name
    job.mkdir(parents=True)
    (job / workdir.JOB_MARKER).write_text("")
    if staged:
        tag = f"yt-{name}-{lang}"
        manifest = {"tag": tag, "job": name, "items": [
            {"key": "video", "path": f"{name}.{lang}.mp4", "publish_at": publish_at}]}
        record = {"version": publish.VERSION, "status": "staged", "repo": REPO, "tag": tag, "manifest": manifest}
        (job / f"{name}.{lang}.staged.json").write_text(json.dumps(record))
    return job


def write_record(job: Path, tag: str, check: str | None = None) -> None:
    record = {"version": workdir.UPLOAD_RECORD_VERSION, "status": "uploaded", "job": job.name, "files": [
        {"path": f"{job.name}.en.mp4", "remote_id": "abcdef123", "platform": "youtube", "release": tag}]}
    if check:
        record["live_check"] = {tag: {"version": 1, "status": check, "items": {}}}
    (job / workdir.UPLOAD_RECORD).write_text(json.dumps(record))


class FakeRunner:
    """Records each command; finish-upload writes the upload record unless told to fail."""

    def __init__(self, fail_on: str | None = None, rc: int = 1, finish_writes: bool = True):
        self.calls: list[tuple[list[str], Path | None, dict]] = []
        self.fail_on, self.rc, self.finish_writes = fail_on, rc, finish_writes

    def __call__(self, argv, cwd, env):
        self.calls.append((argv, cwd, env))
        step = self.step(argv)
        if self.fail_on and step == self.fail_on:
            return self.rc
        if step == "finish" and self.finish_writes:
            staged = Path(argv[-1])
            write_record(staged.parent, json.loads(staged.read_text())["tag"])
        return 0

    @staticmethod
    def step(argv):
        if uploadday.DISPATCH_MODULE in argv:
            return "dispatch"
        if "finish-upload" in argv:
            return "finish"
        if "pending-cleanup" in argv:
            return "cleanup"
        return "?"

    def steps(self):
        out = []
        for argv, _, _ in self.calls:
            step = self.step(argv)
            if step == "dispatch":
                out.append(("dispatch", argv[argv.index("--tag") + 1]))
            elif step == "finish":
                out.append(("finish", Path(argv[-1]).parent.name))
            else:
                out.append((step, None))
        return out


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="upload-day-")
        self.root = Path(self._tmp.name) / "work"
        self.root.mkdir()
        self.lab = Path(self._tmp.name) / "lab"
        (self.lab / "publish").mkdir(parents=True)
        (self.lab / uploadday.DISPATCH_FILE).write_text("")
        self.lines: list[str] = []

    def tearDown(self):
        self._tmp.cleanup()

    def run_day(self, mode="auto", runner=None, probe=None, **kw):
        runner = runner if runner is not None else FakeRunner()
        if probe is None:  # dispatch asks whether the batch is up; the other modes only when a test says so
            probe = (lambda job: False) if mode == "dispatch" else (lambda job: self.fail("the probe must not run"))
        kw.setdefault("lab", self.lab)
        rc = run_day(DAY, self.root, mode=mode, runner=runner, probe=probe, out=self.lines.append,
                     clock=lambda: "12:00:00", **kw)
        return rc, runner

    def three(self):
        make_job(self.root, "en-2026-12-25-year-end-review-chibi", "2026-12-25T21:00:00+07:00")
        make_job(self.root, "en-2026-12-25-flash-drum-explainer", "2026-12-25T17:00:00+07:00")
        make_job(self.root, "en-2026-12-25-build-heap-explainer", "2026-12-25T19:00:00+07:00")


class DayJobsTest(Base):
    def test_jobs_of_the_date_in_publish_order(self):
        self.three()
        make_job(self.root, "en-2026-12-26-other-day")
        make_job(self.root, "en-2026-12-251-not-a-date")
        make_job(self.root, "en-2026-12-25-not-staged", staged=False)
        (self.root / "en-2026-12-25-no-marker").mkdir()
        found = uploadday.day_jobs(DAY, self.root)
        self.assertEqual([j.job for j in found.jobs], ["en-2026-12-25-flash-drum-explainer",
                                                       "en-2026-12-25-build-heap-explainer",
                                                       "en-2026-12-25-year-end-review-chibi"])
        self.assertEqual(found.unstaged, ["en-2026-12-25-not-staged"])
        self.assertEqual(found.jobs[0].tag, "yt-en-2026-12-25-flash-drum-explainer-en")
        self.assertEqual(found.jobs[0].repo, REPO)

    def test_done_only_when_the_record_names_the_tag(self):
        job = make_job(self.root, "en-2026-12-25-a")
        write_record(job, "yt-en-2026-12-25-a-vi")  # another batch of the job
        self.assertFalse(uploadday.day_jobs(DAY, self.root).jobs[0].done)
        write_record(job, "yt-en-2026-12-25-a-en")
        self.assertTrue(uploadday.day_jobs(DAY, self.root).jobs[0].done)

    def test_bad_date(self):
        for day in ("2026-12-32", "25/12/2026", "", "2026-1-5"):
            with self.subTest(day=day), self.assertRaises(uploadday.UploadDayError):
                uploadday.day_jobs(day, self.root)

    def test_bad_staging_record(self):
        job = make_job(self.root, "en-2026-12-25-a")
        (job / "en-2026-12-25-a.en.staged.json").write_text("{}")
        rc, runner = self.run_day("finish-only")
        self.assertEqual(rc, BAD_INPUT)
        self.assertEqual(runner.calls, [])


class RunDayTest(Base):
    def test_finish_only_never_dispatches(self):
        self.three()
        rc, runner = self.run_day("finish-only", lab=Path("/nonexistent-lab"))  # no lab needed
        self.assertEqual(rc, OK, self.lines)
        self.assertEqual(runner.steps(), [("finish", "en-2026-12-25-flash-drum-explainer"),
                                          ("finish", "en-2026-12-25-build-heap-explainer"),
                                          ("finish", "en-2026-12-25-year-end-review-chibi"), ("cleanup", None)])
        self.assertIn("OK   ALL DONE", self.lines[-1])

    def test_auto_finishes_uploaded_and_dispatches_the_rest(self):
        self.three()
        asked = []

        def probe(job):
            asked.append(job.job)
            return job.job.endswith("flash-drum-explainer")

        rc, runner = self.run_day("auto", probe=probe)
        self.assertEqual(rc, OK, self.lines)
        self.assertEqual(len(asked), 3)
        self.assertEqual(runner.steps(), [
            ("finish", "en-2026-12-25-flash-drum-explainer"),
            ("dispatch", "yt-en-2026-12-25-build-heap-explainer-en"), ("finish", "en-2026-12-25-build-heap-explainer"),
            ("dispatch", "yt-en-2026-12-25-year-end-review-chibi-en"),
            ("finish", "en-2026-12-25-year-end-review-chibi"), ("cleanup", None)])

    def test_dispatch_mode_dispatches_each_then_finishes(self):
        make_job(self.root, "en-2026-12-25-a")
        rc, runner = self.run_day("dispatch")
        self.assertEqual(rc, OK, self.lines)
        self.assertEqual(runner.steps(), [("dispatch", "yt-en-2026-12-25-a-en"), ("finish", "en-2026-12-25-a"),
                                          ("cleanup", None)])

    def test_dispatch_runs_in_lab_to_prod_without_tokens(self):
        make_job(self.root, "en-2026-12-25-a")
        with mock.patch.dict(os.environ, {"GH_TOKEN": "x", "GITHUB_TOKEN": "y", uploadday.MISE_ENV: "/opt/mise"}):
            rc, runner = self.run_day("dispatch")
        self.assertEqual(rc, OK)
        argv, cwd, env = runner.calls[0]
        self.assertEqual(argv, ["/opt/mise", "exec", "--", "uv", "run", "-q", "--with-requirements",
                                "tools/requirements.txt", "python", "-m", "publish.youtube_dispatch",
                                "--tag", "yt-en-2026-12-25-a-en", "--live", "--go"])
        self.assertEqual(cwd, self.lab)
        for _, _, env in runner.calls:
            self.assertNotIn("GH_TOKEN", env)
            self.assertNotIn("GITHUB_TOKEN", env)
            self.assertEqual(env[workdir.WORK_DIR_ENV], str(self.root))
            self.assertTrue(env["PYTHONPATH"].startswith(str(ROOT / "src")))

    def test_skips_a_finished_job_and_reruns_are_safe(self):
        self.three()
        rc, first = self.run_day("auto", probe=lambda job: False)
        self.assertEqual(rc, OK)
        self.assertEqual(sum(1 for s, _ in first.steps() if s == "dispatch"), 3)
        self.lines.clear()
        rc, again = self.run_day("auto")  # the probe fails the test if it is asked
        self.assertEqual(rc, OK, self.lines)
        self.assertEqual(again.steps(), [("cleanup", None)])
        self.assertEqual(sum(1 for line in self.lines if line.startswith("SKIP ")), 3)

    def test_rerun_after_a_failure_continues_where_it_stopped(self):
        self.three()
        rc, _ = self.run_day("finish-only", runner=FakeRunner(fail_on="cleanup"))
        self.assertEqual(rc, CLEANUP_FAILED)
        rc, runner = self.run_day("finish-only")
        self.assertEqual((rc, runner.steps()), (OK, [("cleanup", None)]))

    def test_stops_at_the_first_dispatch_failure(self):
        self.three()
        rc, runner = self.run_day("dispatch", runner=FakeRunner(fail_on="dispatch"))
        self.assertEqual(rc, DISPATCH_FAILED)
        self.assertEqual(runner.steps(), [("dispatch", "yt-en-2026-12-25-flash-drum-explainer-en")])
        self.assertTrue(any(line.startswith("FAIL dispatch") for line in self.lines))

    def test_stops_at_the_first_finish_failure(self):
        self.three()
        rc, runner = self.run_day("finish-only", runner=FakeRunner(fail_on="finish", rc=1))
        self.assertEqual(rc, FINISH_FAILED)
        self.assertEqual(runner.steps(), [("finish", "en-2026-12-25-flash-drum-explainer")])

    def test_finish_without_a_record_is_a_failure(self):
        make_job(self.root, "en-2026-12-25-a")
        rc, runner = self.run_day("finish-only", runner=FakeRunner(finish_writes=False))
        self.assertEqual(rc, FINISH_FAILED)
        self.assertEqual(runner.steps(), [("finish", "en-2026-12-25-a")])

    def test_auto_stops_when_it_cannot_tell(self):
        self.three()

        def probe(job):
            raise PublishError("gh run list failed (exit 1): offline")

        rc, runner = self.run_day("auto", probe=probe)
        self.assertEqual(rc, CHECK_FAILED)
        self.assertEqual(runner.calls, [])

    def test_no_jobs_and_missing_lab(self):
        make_job(self.root, "en-2026-12-24-a")
        rc, runner = self.run_day("finish-only")
        self.assertEqual((rc, runner.calls), (BAD_INPUT, []))
        make_job(self.root, "en-2026-12-25-b")
        rc, runner = self.run_day("auto", lab=Path(self._tmp.name) / "no-lab")
        self.assertEqual((rc, runner.calls), (BAD_INPUT, []))

    def test_unstaged_job_of_the_date_is_named(self):
        make_job(self.root, "en-2026-12-25-a")
        make_job(self.root, "en-2026-12-25-draft", staged=False)
        rc, _ = self.run_day("finish-only")
        self.assertEqual(rc, OK)
        self.assertTrue(any(line.startswith("NOTE en-2026-12-25-draft") for line in self.lines))

    def test_dry_run_runs_and_asks_nothing(self):
        self.three()
        write_record(self.root / "en-2026-12-25-flash-drum-explainer", "yt-en-2026-12-25-flash-drum-explainer-en")
        for mode in ("auto", "dispatch", "finish-only"):
            with self.subTest(mode=mode):
                self.lines.clear()
                rc, runner = self.run_day(mode, dry_run=True)
                self.assertEqual((rc, runner.calls), (OK, []))
                self.assertTrue(any(line.startswith("SKIP en-2026-12-25-flash-drum-explainer") for line in self.lines))
                self.assertTrue(any("pending-cleanup" in line for line in self.lines))
                self.assertIn("dry run: 2 of 3 job(s)", self.lines[-1])
                self.assertEqual(any("youtube_dispatch" in line for line in self.lines), mode != "finish-only")


class CheckedRunner(FakeRunner):
    """The dispatch of each tag in ``red`` ends non-zero and the upload is ``up`` or not; finish-upload then records a
    failed live check and exits 3, as the real one."""

    def __init__(self, red=(), up=True, status="failed"):
        super().__init__()
        self.red, self.complete, self.up, self.status = set(red), set(), up, status

    def probe(self, job):
        return job.tag in self.complete

    def __call__(self, argv, cwd, env):
        super().__call__(argv, cwd, env)
        if self.step(argv) == "dispatch":
            tag = argv[argv.index("--tag") + 1]
            if self.up:
                self.complete.add(tag)
            return 1 if tag in self.red else 0
        if self.step(argv) == "finish":
            staged = Path(argv[-1])
            tag = json.loads(staged.read_text())["tag"]
            if tag in self.red:
                write_record(staged.parent, tag, check=self.status)
                return publish.CHECK_FAILED_EXIT if self.status == "failed" else 0
        return 0


class LiveCheckTest(Base):
    FLASH, HEAP = "en-2026-12-25-flash-drum-explainer", "en-2026-12-25-build-heap-explainer"

    def test_a_failed_check_does_not_stop_the_day_and_is_named_at_the_end(self):
        for mode in ("auto", "dispatch"):
            with self.subTest(mode), tempfile.TemporaryDirectory() as tmp:
                self.root, self.lines = Path(tmp), []
                self.three()
                runner = CheckedRunner(red=[f"yt-{self.FLASH}-en"])
                rc, _ = self.run_day(mode, runner=runner, probe=runner.probe)
                self.assertEqual(rc, LIVE_CHECK_FAILED, self.lines)
                self.assertEqual([s for s, _ in runner.steps()], ["dispatch", "finish"] * 3 + ["cleanup"])
                self.assertIn("the live check failed for 1: " + self.FLASH, self.lines[-1])
                self.lines.clear()
                rc, again = self.run_day(mode, probe=lambda job: self.fail("asked again"))
                self.assertEqual((rc, again.steps()), (LIVE_CHECK_FAILED, [("cleanup", None)]))  # still named
                self.assertTrue(any(line.startswith(f"FAIL {self.FLASH}") for line in self.lines))
                write_record(self.root / self.FLASH, f"yt-{self.FLASH}-en", check="passed")
                self.assertEqual(self.run_day(mode)[0], OK)

    def test_an_incomplete_upload_stops_the_day(self):
        self.three()
        runner = CheckedRunner(red=[f"yt-{self.FLASH}-en"], up=False)
        rc, _ = self.run_day("auto", runner=runner, probe=runner.probe)
        self.assertEqual((rc, runner.steps()), (DISPATCH_FAILED, [("dispatch", f"yt-{self.FLASH}-en")]))

    def test_a_red_dispatch_whose_result_cannot_be_read_stops_the_day(self):
        self.three()

        def probe(job):
            raise PublishError("offline")

        rc, runner = self.run_day("dispatch", runner=FakeRunner(fail_on="dispatch"), probe=probe)
        self.assertEqual((rc, [s for s, _ in runner.steps()]), (CHECK_FAILED, ["dispatch"]))
        rc, runner = self.run_day("dispatch", probe=probe)  # --dispatch is the answer when gh cannot tell
        self.assertEqual((rc, runner.steps()[0]), (OK, ("dispatch", f"yt-{self.FLASH}-en")))

    def test_dispatch_mode_never_dispatches_a_complete_batch(self):
        make_job(self.root, self.FLASH)
        rc, runner = self.run_day("dispatch", probe=lambda job: True)
        self.assertEqual((rc, runner.steps()), (OK, [("finish", self.FLASH), ("cleanup", None)]))

    def test_not_checked_is_a_note(self):
        make_job(self.root, self.HEAP)
        runner = CheckedRunner(red=[f"yt-{self.HEAP}-en"], status="not_checked")
        rc, _ = self.run_day("finish-only", runner=runner)
        self.assertEqual(rc, OK)
        self.assertTrue(any(f"NOTE {self.HEAP}: uploaded, live check not_checked" in line for line in self.lines))

    def test_a_failed_cleanup_still_names_the_failed_check(self):
        write_record(make_job(self.root, self.HEAP), f"yt-{self.HEAP}-en", check="failed")
        rc, _ = self.run_day("auto", runner=FakeRunner(fail_on="cleanup"))
        self.assertEqual(rc, CLEANUP_FAILED)
        self.assertTrue(any(line.startswith(f"FAIL {self.HEAP}") for line in self.lines))


class WorkflowRanTest(Base):
    """The auto check reads the runs as finish-upload does, through a fake gh."""

    def job(self):
        make_job(self.root, "en-2026-12-25-a")
        return uploadday.day_jobs(DAY, self.root).jobs[0]

    def gh(self, runs, result=None, list_rc=0):
        def run(cmd, **kw):
            args = cmd[1:]
            if args[:2] == ["run", "list"]:
                return subprocess.CompletedProcess(cmd, list_rc, json.dumps(runs), "offline" if list_rc else "")
            if args[:2] == ["run", "download"]:
                if result is None:
                    return subprocess.CompletedProcess(cmd, 1, "", "no valid artifacts found to download\n")
                into = Path(args[args.index("--dir") + 1])
                into.mkdir(parents=True, exist_ok=True)
                (into / "result.json").write_text(json.dumps(result))
                return subprocess.CompletedProcess(cmd, 0, "", "")
            raise AssertionError(f"unexpected gh call {cmd}")
        return Gh(binary="gh", run=run)

    def test_complete_result_means_uploaded(self):
        job = self.job()
        runs = [{"databaseId": 7, "displayTitle": f"youtube upload live {job.tag}", "status": "completed",
                 "conclusion": "success"}]
        self.assertTrue(uploadday.workflow_ran(job, self.gh(runs, {"tag": job.tag, "complete": True})))
        self.assertFalse(uploadday.workflow_ran(job, self.gh(runs, {"tag": job.tag, "complete": False})))

    def test_a_batch_staged_again_is_dispatched_again(self):
        folder = make_job(self.root, "en-2026-12-25-a")
        path = folder / "en-2026-12-25-a.en.staged.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "staged_at": "2026-12-24T09:00:00+00:00"}))
        tag = "yt-en-2026-12-25-a-en"
        for when, up in (("2026-12-23T09:00:00+00:00", False), ("2026-12-24T09:30:00+00:00", True), (None, True)):
            with self.subTest(when):
                write_record(folder, tag)
                record = json.loads((folder / workdir.UPLOAD_RECORD).read_text())
                record["files"][0]["uploaded_at"] = when
                (folder / workdir.UPLOAD_RECORD).write_text(json.dumps(record))
                job = uploadday.day_jobs(DAY, self.root).jobs[0]
                self.assertEqual(job.done, up)
                runs = [{"databaseId": 7, "displayTitle": f"youtube upload live {tag}", "status": "completed",
                         "conclusion": "success"}]
                doc = {"tag": tag, "complete": True, "items": {"video": {"uploaded_at": when}}}
                gh = self.gh(runs, doc)
                self.assertEqual(uploadday.workflow_ran(job, gh), up)
                self.lines.clear()
                rc, runner = self.run_day(probe=lambda j: uploadday.workflow_ran(j, gh))  # noqa: B023
                self.assertEqual((rc, "dispatch" in [s for s, _ in runner.steps()]), (OK, not up), self.lines)

    def test_a_red_run_with_a_complete_result_means_uploaded(self):
        job = self.job()
        runs = [{"databaseId": 7, "displayTitle": f"youtube upload live {job.tag}", "status": "completed",
                 "conclusion": "failure"}]
        self.assertTrue(uploadday.workflow_ran(job, self.gh(runs, {"tag": job.tag, "complete": True})))
        self.assertFalse(uploadday.workflow_ran(job, self.gh(runs, {"tag": job.tag, "complete": False})))
        self.assertFalse(uploadday.workflow_ran(job, self.gh(runs)))  # no artifact

    def test_no_live_run_means_not_uploaded(self):
        job = self.job()
        busy = [{"databaseId": 8, "displayTitle": f"youtube upload live {job.tag}", "status": "in_progress",
                 "conclusion": ""},
                {"databaseId": 6, "displayTitle": f"youtube upload dry run {job.tag}", "status": "completed",
                 "conclusion": "success"}]
        self.assertFalse(uploadday.workflow_ran(job, self.gh(busy)))

    def test_gh_failure_is_not_an_answer(self):
        job = self.job()
        with self.assertRaises(PublishError) as ctx:
            uploadday.workflow_ran(job, self.gh([], list_rc=1))
        self.assertNotIsInstance(ctx.exception, publish.NoUploadYet)


class CliTest(Base):
    def test_cli_dry_run(self):
        self.three()
        out, err = io.StringIO(), io.StringIO()
        env = {workdir.WORK_DIR_ENV: str(self.root)}
        with mock.patch.dict(os.environ, env), redirect_stdout(out), redirect_stderr(err):
            rc = cli.main(["upload-day", DAY, "--dry-run", "--lab-to-prod", str(self.lab)])
        self.assertEqual(rc, OK, err.getvalue())
        self.assertIn("PLAN en-2026-12-25-flash-drum-explainer", out.getvalue())

    def test_cli_modes_exclusive(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.main(["upload-day", DAY, "--finish-only", "--dispatch"])
        args = cli.build_parser().parse_args(["upload-day", DAY])
        self.assertEqual((args.mode, args.lang, args.dry_run), ("auto", "en", False))
        self.assertEqual(cli.build_parser().parse_args(["upload-day", DAY, "--finish-only"]).mode, "finish-only")


if __name__ == "__main__":
    unittest.main()
