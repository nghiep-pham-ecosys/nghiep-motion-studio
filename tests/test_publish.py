"""stage-upload and finish-upload: gate check, metadata, the draft release (through a fake gh), the upload record.

No network: every gh call goes to FakeGh, and the work dir is a temp folder.
"""

import datetime as dt
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import asdict
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cli, publish, workdir, ytcopy  # noqa: E402
from motion_studio.gate import Limits  # noqa: E402
from motion_studio.publish import GATE_CHECKS, Gh, PublishError  # noqa: E402

NOW = dt.datetime(2026, 11, 26, 9, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))
WHEN = "2026-12-01T19:00:00+07:00"
EN_PLAYLIST = "Process Simulation Lab — Python from scratch"
VI_PLAYLIST = "Mô phỏng quá trình hoá học bằng Python"
LESSON_PLAYLIST = "English for engineers — learn with me"
CHAPTERS = [("intro", "Intro", 0.0, 40.0), ("why", "Why it matters", 40.0, 300.0), ("how", "How it works", 340.0, 400.0)]


class FakeGh:
    """Answers like gh does for releases and runs; keeps draft releases in memory."""

    def __init__(self, releases=None, runs=None, result=None, artifacts=None, state=None):
        self.releases = releases if releases is not None else {}
        self.runs, self.result, self.cmds = runs or [], result, []
        self.artifacts = artifacts  # {run id: {artifact name: {path in the artifact: JSON}}}; None: any run, result.json
        self.state = {} if state is None else state  # published.json on publish-state; False: cannot be read

    def __call__(self, cmd, **kw):
        self.cmds.append(cmd)
        args = cmd[1:]
        ok = lambda out="": subprocess.CompletedProcess(cmd, 0, out, "")  # noqa: E731
        if args[:2] == ["release", "view"]:
            rel = self.releases.get(args[2])
            if rel is None:
                return subprocess.CompletedProcess(cmd, 1, "", "release not found\n")
            return ok(json.dumps({"isDraft": rel["isDraft"], "assets": [{"name": n} for n in rel["assets"]]}))
        if args[:2] == ["release", "create"]:
            assert "--draft" in args, "a release is only ever created as a draft"
            self.releases[args[2]] = {"isDraft": True, "assets": []}
            return ok()
        if args[:2] == ["release", "upload"]:
            files = args[3:args.index("--repo")]
            for f in files:
                assert Path(f).is_file(), f
                self.releases[args[2]]["assets"].append(Path(f).name)
                if Path(f).name == "manifest.json":
                    self.releases[args[2]]["manifest"] = json.loads(Path(f).read_text())
            return ok()
        if args[:2] == ["run", "list"]:
            if self.runs == "ERROR":
                return subprocess.CompletedProcess(cmd, 1, "", "HTTP 502: Bad Gateway\n")
            return ok(json.dumps(self.runs))
        if args[:1] == ["api"]:
            assert args[-1].endswith("published.json?ref=publish-state"), args
            if self.state is False:
                return subprocess.CompletedProcess(cmd, 1, "", "HTTP 404: Not Found\n")
            return ok(json.dumps(self.state))
        if args[:2] == ["run", "download"]:
            out = Path(args[args.index("--dir") + 1])
            out.mkdir(parents=True, exist_ok=True)
            if "--name" not in args:  # every artifact of the run, each in a folder of its name (the daily count)
                arts = (self.artifacts or {}).get(args[2])
                if arts == "ERROR":
                    return subprocess.CompletedProcess(cmd, 1, "", "error downloading: HTTP 502: Bad Gateway\n")
                if not arts:
                    return subprocess.CompletedProcess(cmd, 1, "", "no valid artifacts found to download\n")
                for name, files in arts.items():
                    for rel, doc in files.items():
                        (out / name / rel).parent.mkdir(parents=True, exist_ok=True)
                        (out / name / rel).write_text(json.dumps(doc))
                return ok()
            if self.artifacts is None:
                files = {"result.json": self.result}
            else:
                if self.artifacts.get(args[2]) == "ERROR":
                    return subprocess.CompletedProcess(cmd, 1, "", "error downloading: HTTP 502: Bad Gateway\n")
                files = self.artifacts.get(args[2], {}).get(args[args.index("--name") + 1])
                if files is None:
                    return subprocess.CompletedProcess(cmd, 1, "", "no artifact matches any of the names or patterns provided\n")
            for rel, doc in files.items():
                (out / rel).parent.mkdir(parents=True, exist_ok=True)
                (out / rel).write_text(json.dumps(doc))
            return ok()
        raise AssertionError(f"unexpected gh call {cmd}")


COPY = {"hook": "BM25 ranked the right chunk 14th of 28 at Example Co. A title fixed it.",
        "bullets": ["Why BM25 missed the chunk", "The two-line fix", "The limits"],
        "summary_vi": "Ghi chú về RAG: BM25 xếp đoạn đúng ở hạng 14 trên 28.",
        "links": ["Blog note: https://example.com/notes/rag/"],
        "sources": ["BM25 (Acme docs): https://acme.example/bm25"]}
SHORTS = {"why": ("Why BM25 missed the right chunk", "BM25 put the right chunk 14th.", "Vì sao BM25 bỏ sót đoạn đúng."),
          "how": ("The two-line fix: put the title first", None, "Sửa hai dòng: đặt tiêu đề lên đầu.")}


def scenes_doc(copy=True):
    doc = {"version": 1, "title": {"en": "RAG explained"}, "languages": ["en"],
           "speakers": {"her": {"en": {"engine": "kokoro", "voice": "af_heart"}},
                        "him": {"en": {"engine": "kokoro", "voice": "am_michael"}}},
           "scenes": [{"id": sid, "chapter": {"en": name}, "speaker": "her" if n % 2 == 0 else "him",
                       "narration": {"en": f"About {name}."},
                       "duration_s": dur, "visual": {"kind": "title", "text": {"en": name}}}
                      for n, (sid, name, _, dur) in enumerate(CHAPTERS)]}
    if copy:
        doc["youtube"] = dict(COPY)
        for scene in doc["scenes"]:
            if scene["id"] in SHORTS:
                title, line, vi = SHORTS[scene["id"]]
                scene["short_title"] = {"en": title}
                if line:
                    scene["short_line"] = {"en": line}
                scene["short_vi"] = vi
    return doc


def timeline_doc():
    return {"output": "demo.en.mp4", "lang": "en", "width": 1920, "height": 1080, "fps": 30, "duration_s": 740.0,
            "scenes": [{"id": sid, "index": i, "start_frame": int(start * 30), "frames": int(dur * 30),
                        "start_s": start, "duration_s": dur, "samples": int(dur * 48000)}
                       for i, (sid, _, start, dur) in enumerate(CHAPTERS)]}


def gate_doc(video: Path, ok=True, limits=None, checks=GATE_CHECKS):
    return {"video": str(video), "lang": "en", "ok": ok, "limits": limits or asdict(Limits()),
            "checks": [{"name": n, "ok": ok, "summary": "", "details": {}} for n in checks]}


def upload_runs(times, tag="yt-older-en", rid=500, created="2026-11-25T08:00:00Z"):
    """One youtube-upload run whose result.json holds one uploaded video per time (ISO, UTC)."""
    items = {f"older-{n}.en": {"path": f"older-{n}.en.mp4", "video_id": f"OLD{n:08d}", "uploaded_at": t}
             for n, t in enumerate(times)}
    runs = [{"databaseId": rid, "status": "completed", "createdAt": created}]
    arts = {str(rid): {f"youtube-upload-{tag}": {"result.json": {"tag": tag, "job": "older", "items": items}}}}
    return runs, arts


TODAY = "2026-11-25T10:00:00Z"  # NOW is 2026-11-26 09:00 +07:00 = 2026-11-25 18:00 Pacific (PST)


class PublishTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "work"
        self.job = self.root / "demo"
        self.job.mkdir(parents=True)
        env = mock.patch.dict(os.environ, {workdir.WORK_DIR_ENV: str(self.root)})
        env.start()
        self.addCleanup(env.stop)
        for name in (workdir.CLOUD_COPY_ENV, publish.REPO_ENV, publish.GH_ENV):
            os.environ.pop(name, None)
        (self.job / workdir.JOB_MARKER).touch()
        self.scenes = self.job / "scenes.json"
        self.scenes.write_text(json.dumps(scenes_doc()))
        self.video = self.job / "demo.en.mp4"
        self.video.write_bytes(b"\x00" * 4096)
        (self.job / "demo.en.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nHi\n")
        (self.job / "demo.en.timeline.json").write_text(json.dumps(timeline_doc()))
        self.write_gate(gate_doc(self.video))

    def write_gate(self, doc, older=False):
        gate = self.job / "demo.en.gate.json"
        gate.write_text(json.dumps(doc))
        t = self.video.stat().st_mtime + (-100 if older else 1)
        os.utime(gate, (t, t))

    def make_shorts(self, loudness_ok=True):
        folder = self.job / "shorts"
        folder.mkdir()
        clips = []
        for n, (chapter, start) in enumerate([("Why it matters", 40.0), ("How it works", 340.0)], 1):
            (folder / f"demo-{n}.en.mp4").write_bytes(b"\x00" * 1024)
            (folder / f"demo-{n}.en.srt").write_text(f"1\n00:00:00,000 --> 00:00:02,000\nFirst cue of clip {n}.\n")
            t = self.video.stat().st_mtime + 5
            os.utime(folder / f"demo-{n}.en.mp4", (t, t))
            clips.append({"path": f"shorts/demo-{n}.en.mp4", "chapter": chapter, "start_s": start,
                          "loudness_ok": loudness_ok})
        (folder / "demo.en.shorts.json").write_text(json.dumps({"wanted": 2, "found": 2, "clips": clips}))

    def stage(self, fake=None, **kw):
        fake = fake or FakeGh()
        kw.setdefault("no_thumbnail", "thumbnail" not in kw)
        staged = publish.stage(self.video, self.scenes, kw.pop("publish_at", WHEN), gh=Gh(binary="gh", run=fake),
                               now=NOW, **kw)
        return staged, fake

    # --- stage --------------------------------------------------------------------------------------------------

    def test_stage_puts_the_batch_on_a_draft_release_with_chapters_and_no_ai_label(self):
        staged, fake = self.stage(tags=["rag", "llm"])
        verbs = [c[1:3] for c in fake.cmds]
        self.assertEqual(verbs, [["run", "list"], ["api", "-H"], ["release", "view"], ["release", "create"],
                                 ["release", "view"], ["release", "upload"], ["release", "upload"]])
        self.assertTrue(all(("--repo" in c or c[1] == "api") and publish.DEFAULT_REPO in " ".join(c)
                            for c in fake.cmds))
        self.assertEqual((staged.count.done, staged.count.batch, staged.count.total), (0, 1, 1))
        rel = fake.releases["yt-demo-en"]
        self.assertTrue(rel["isDraft"])
        self.assertEqual(rel["assets"], ["demo.en.mp4", "demo.en.srt", "manifest.json"])
        item = rel["manifest"]["items"][0]
        self.assertEqual(rel["manifest"]["job"], "demo")
        self.assertEqual((item["title"], item["language"], item["publish_at"], item["kind"]),
                         ("RAG explained", "en", WHEN, "video"))
        self.assertIn("Chapters\n0:00 Intro\n0:40 Why it matters\n5:40 How it works", item["description"])
        # no AI label: no AI paragraph (decided 2026-12-11), YouTube's AI-use setting off (decided 2026-12-23)
        self.assertNotIn("made with ai", item["description"].lower())
        self.assertIs(item["synthetic_media"], False)
        self.assertEqual(item["tags"], ["rag", "llm"])
        record = json.loads(staged.record.read_text())
        self.assertEqual((record["tag"], record["status"], staged.record.name), ("yt-demo-en", "staged", "demo.en.staged.json"))
        self.assertFalse(list(self.job.glob(".stage-*")), "the temporary manifest folder is removed")

    def picture(self, name="demo.en.thumb.png", size=(1280, 720), head=b"\x89PNG\r\n\x1a\n", pad=0):
        path = self.job / name
        path.write_bytes(head + b"\x00\x00\x00\rIHDR" + struct.pack(">II", *size) + b"\x00" * (9 + pad))
        return path

    def test_stage_puts_the_thumbnail_on_the_release_and_names_it_for_the_long_video_only(self):
        self.make_shorts()
        _, fake = self.stage(thumbnail=self.picture(), shorts=True)
        rel = fake.releases["yt-demo-en"]
        self.assertIn("demo.en.thumb.png", rel["assets"])
        self.assertEqual(rel["assets"][-1], "manifest.json")
        items = rel["manifest"]["items"]
        self.assertEqual(items[0]["thumbnail"], "demo.en.thumb.png")
        self.assertGreater(len(items), 1)
        self.assertFalse([i for i in items[1:] if "thumbnail" in i])

    def test_stage_without_a_thumbnail_has_no_field(self):
        _, fake = self.stage()
        self.assertNotIn("thumbnail", fake.releases["yt-demo-en"]["manifest"]["items"][0])

    def test_stage_refuses_a_bad_thumbnail_and_calls_nothing(self):
        (self.job / "not.txt").write_text("x")
        for path, message in ((self.job / "gone.png", "missing"), (self.picture(size=(1920, 1080)), "1920x1080"),
                              (self.picture("big.png", pad=2_000_000), "under 2,000,000"),
                              (self.picture("gif.png", head=b"GIF89a\x00\x00"), "not a PNG or JPEG"),
                              (self.picture("wrong.jpg"), "right ending"), (self.job / "not.txt", "thumbnail is a"),
                              (self.picture("a b.png"), "asset names")):
            fake = FakeGh()
            with self.subTest(path.name), self.assertRaisesRegex(PublishError, message):
                self.stage(fake, thumbnail=path)
            self.assertEqual(fake.cmds, [])

    def test_a_long_video_without_a_thumbnail_is_refused_before_the_count_and_the_draft(self):
        self.make_shorts()
        for shorts in (False, True):
            fake = FakeGh()
            with self.subTest(shorts=shorts), self.assertRaisesRegex(PublishError, "nothing staged: .*no thumbnail"):
                self.stage(fake, no_thumbnail=False, shorts=shorts)
            self.assertEqual(fake.cmds, [], "nothing is counted or staged")
            self.assertFalse((self.job / "demo.en.staged.json").exists())

    def test_the_refusal_gives_the_command_with_the_script_of_the_job(self):
        picture = self.job / "demo.en.thumb.png"
        draw = "motion-studio thumbnail --from {} --out " + str(picture)
        self.assertIn(draw.format("SCRIPT.talk.md"), publish.no_thumbnail_message(self.video))
        folder = self.root.parent / "lesson-2099-01-01"
        folder.mkdir()
        origin = self.job / "factcheck.origin.json"
        origin.write_text(json.dumps({"reviewed": str(folder / "standup.factcheck.md")}))
        self.assertIn(draw.format("SCRIPT.talk.md"), publish.no_thumbnail_message(self.video))
        script = folder / "standup.lesson.md"
        script.write_text("x")
        self.assertIn(draw.format(script), publish.no_thumbnail_message(self.video))
        # the worktree of the build is gone: the same file in this checkout
        origin.write_text(json.dumps({"reviewed": "/gone/samples/lesson-2027-01-04/back-to-work.factcheck.md"}))
        here = ROOT / "samples" / "lesson-2027-01-04" / "back-to-work.lesson.md"
        self.assertIn(draw.format(here), publish.no_thumbnail_message(self.video))
        self.picture()
        message = publish.no_thumbnail_message(self.video)
        self.assertIn(f"pass --thumbnail {picture}", message)
        self.assertNotIn("motion-studio thumbnail", message)

    def test_cli_needs_a_thumbnail_or_the_opt_out(self):
        live = ["stage-upload", str(self.video), "--scenes", str(self.scenes), "--publish-at",
                "2099-12-01T19:00:00+07:00"]
        argv = [*live, "--dry-run"]
        with mock.patch.object(publish.Gh, "__call__", side_effect=AssertionError("no gh call")):
            for args in (live, argv):
                code, _, err = self.run_cli(*args)
                self.assertEqual(code, 1)
                self.assertIn("FAIL refused, nothing staged: demo.en.mp4 has no thumbnail", err)
                self.assertIn("motion-studio thumbnail --from", err)
            with self.assertRaises(SystemExit) as caught, redirect_stderr(io.StringIO()) as err:
                cli.main([*argv, "--thumbnail", str(self.picture()), "--no-thumbnail"])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("not allowed with argument", err.getvalue())
        code, out, _ = self.run_cli(*argv, "--no-thumbnail")
        self.assertEqual(code, 0)
        self.assertIn("NOTE no thumbnail (--no-thumbnail)", out)
        fake = FakeGh()
        with mock.patch.object(publish, "Gh", lambda: Gh(binary="gh", run=fake)):
            code, out, err = self.run_cli(*live, "--no-thumbnail")
        self.assertEqual(code, 0, out + err)
        self.assertIn("NOTE no thumbnail (--no-thumbnail)", out)
        self.assertIn("yt-demo-en", fake.releases)
        code, out, _ = self.run_cli(*argv, "--thumbnail", str(self.picture()))
        self.assertEqual(code, 0)
        self.assertIn("OK   thumbnail demo.en.thumb.png", out)
        self.assertIn('"thumbnail": "demo.en.thumb.png"', out)

    def test_stage_refuses_without_a_passing_fresh_gate_and_calls_nothing(self):
        cases = {
            "failed": (gate_doc(self.video, ok=False), False, "the gate failed"),
            "stale": (gate_doc(self.video), True, "older than the video"),
            "limits": (gate_doc(self.video, limits={**asdict(Limits()), "min_duration_s": 1.0}), False, "changed limits"),
            "missing check": (gate_doc(self.video, checks=GATE_CHECKS[:-1]), False, "fact-check"),
            "other video": (gate_doc(self.job / "other.en.mp4"), False, "not demo.en.mp4"),
        }
        for name, (doc, older, message) in cases.items():
            with self.subTest(name):
                self.write_gate(doc, older)
                fake = FakeGh()
                with self.assertRaisesRegex(PublishError, message) as caught:
                    self.stage(fake)
                self.assertIn(f"run the gate again: motion-studio gate {self.video} --scenes {self.scenes}",
                              str(caught.exception))
                self.assertEqual(fake.cmds, [])
        (self.job / "demo.en.gate.json").unlink()
        with self.assertRaisesRegex(PublishError, "no readable gate report") as caught:
            self.stage()
        self.assertIn(f"run the gate first: motion-studio gate {self.video} --scenes {self.scenes}",
                      str(caught.exception))

    def test_the_refusal_names_the_duration_window_of_the_topic(self):
        (self.job / "demo.en.gate.json").unlink(missing_ok=True)
        with self.assertRaisesRegex(PublishError, "--min-s 1200 --max-s 1800$"):
            publish.check_gate(self.video, window=(1200.0, 1800.0))
        with self.assertRaisesRegex(PublishError, "if the topic file sets a gate window"):
            publish.check_gate(self.video)
        report = self.job / "demo.video.json"
        report.write_text(json.dumps({"gate_window": {"min_s": 600.0, "max_s": 1200.0}}), encoding="utf-8")
        with self.assertRaisesRegex(PublishError, r"scenes\.json$"):
            publish.check_gate(self.video)
        report.write_text(json.dumps({"gate_window": {"min_s": 1200.0, "max_s": 1800.0}}), encoding="utf-8")
        self.write_gate(gate_doc(self.video, limits={**asdict(Limits()), "min_duration_s": 1200.0,
                                                     "max_duration_s": 1800.0}))
        with self.assertRaisesRegex(PublishError, "pass it with --topic.*--min-s 1200 --max-s 1800$"):
            publish.check_gate(self.video)

    def test_stage_accepts_changed_gate_limits_only_when_asked(self):
        self.write_gate(gate_doc(self.video, limits={**asdict(Limits()), "min_duration_s": 1.0}))
        staged, _ = self.stage(allow_gate_limits=True)
        self.assertEqual(staged.tag, "yt-demo-en")

    def test_gate_accepts_the_topic_files_duration_window_only(self):
        lesson = {**asdict(Limits()), "min_duration_s": 1200.0, "max_duration_s": 1800.0}
        self.write_gate(gate_doc(self.video, limits=lesson))
        with self.assertRaisesRegex(PublishError, "changed limits"):
            publish.check_gate(self.video)
        topic = self.job / "topic.json"
        topic.write_text(json.dumps({"gate": {"min_s": 1200, "max_s": 1800}}), encoding="utf-8")
        self.assertEqual(publish.topic_window(topic), (1200.0, 1800.0))
        publish.check_gate(self.video, window=publish.topic_window(topic))
        self.write_gate(gate_doc(self.video, limits={**lesson, "target_lufs": -10.0}))
        with self.assertRaisesRegex(PublishError, "changed limits"):
            publish.check_gate(self.video, window=(1200.0, 1800.0))
        topic.write_text(json.dumps({"job": "x"}), encoding="utf-8")
        self.assertIsNone(publish.topic_window(topic))
        self.assertIsNone(publish.topic_window(None))

    def test_stage_refuses_a_past_time_a_published_release_and_a_started_upload(self):
        with self.assertRaisesRegex(PublishError, "in the past"):
            self.stage(publish_at="2026-11-25T19:00:00+07:00")
        with self.assertRaisesRegex(PublishError, "needs a UTC offset"):
            self.stage(publish_at="2026-12-01T19:00:00")
        public = FakeGh(releases={"yt-demo-en": {"isDraft": False, "assets": []}})
        with self.assertRaisesRegex(PublishError, "not a draft"):
            self.stage(public)
        self.assertFalse(any(c[1:3] == ["release", "upload"] for c in public.cmds))
        started = FakeGh(releases={"yt-demo-en": {"isDraft": True, "assets": ["result.json"]}})
        with self.assertRaisesRegex(PublishError, "an upload of it has started"):
            self.stage(started)
        self.assertFalse(any(c[1:3] == ["release", "upload"] for c in started.cmds))

    def test_stage_reuses_an_existing_draft(self):
        fake = FakeGh(releases={"yt-demo-en": {"isDraft": True, "assets": ["demo.en.mp4"]}})
        self.stage(fake)
        self.assertNotIn(["release", "create"], [c[1:3] for c in fake.cmds])
        self.assertTrue(all("--clobber" in c for c in fake.cmds if c[1:3] == ["release", "upload"]))

    def test_stage_with_shorts_spaces_them_a_day_apart(self):
        self.make_shorts()
        staged, fake = self.stage(shorts=True)
        items = fake.releases["yt-demo-en"]["manifest"]["items"]
        self.assertEqual([i["key"] for i in items], ["demo.en", "demo-1.en", "demo-2.en"])
        self.assertEqual([i["title"] for i in items[1:]], ["Why BM25 missed the right chunk #Shorts",
                                                           "The two-line fix: put the title first #Shorts"])
        self.assertEqual([i["publish_at"] for i in items[1:]], ["2026-12-02T19:00:00+07:00", "2026-12-03T19:00:00+07:00"])
        self.assertEqual(items[1]["path"], "shorts/demo-1.en.mp4")
        self.assertFalse(any("made with ai" in i["description"].lower() for i in items))
        self.assertTrue(all(i["synthetic_media"] is False for i in items))
        self.assertIn("demo-2.en.srt", fake.releases["yt-demo-en"]["assets"])
        self.assertEqual(len(staged.files), 6)

    def test_stage_refuses_shorts_that_failed_their_loudness_check(self):
        self.make_shorts(loudness_ok=False)
        with self.assertRaisesRegex(PublishError, "did not pass"):
            self.stage(shorts=True)

    def test_burned_or_loose_videos_are_refused(self):
        burned = self.job / "demo.en.burned.mp4"
        burned.write_bytes(b"\x00")
        with self.assertRaisesRegex(PublishError, "clean"):
            publish.video_parts(burned)
        loose = Path(self.tmp.name) / "demo.en.mp4"
        loose.write_bytes(b"\x00")
        with self.assertRaisesRegex(PublishError, "job folder"):
            publish.video_parts(loose)

    # --- chapters and text ------------------------------------------------------------------------------------------

    def test_chapters_follow_youtube_rules(self):
        doc, tl = scenes_doc(), timeline_doc()
        self.assertEqual(publish.chapters(doc, tl, "en", "T"), [(0, "Intro"), (40, "Why it matters"), (340, "How it works")])
        del doc["scenes"][0]["chapter"]
        self.assertEqual(publish.chapters(doc, tl, "en", "T")[0], (0, "T"))  # the first chapter starts at 0:00
        doc = scenes_doc()
        doc["scenes"][2]["chapter"] = doc["scenes"][1]["chapter"]
        with self.assertRaisesRegex(PublishError, "only from 3"):
            publish.chapters(doc, tl, "en", "T")
        tl["scenes"][1]["start_s"] = 35.0
        tl["scenes"][2]["start_s"] = 41.0
        with self.assertRaisesRegex(PublishError, "shorter than 10 s"):
            publish.chapters(scenes_doc(), tl, "en", "T")
        self.assertEqual([publish.timestamp(s) for s in (0, 75.9, 3725)], ["0:00", "1:15", "1:02:05"])

    def test_text_limits(self):
        with self.assertRaisesRegex(PublishError, "title"):
            publish.check_text("x" * 101, "d", [], "v")
        with self.assertRaisesRegex(PublishError, "description"):
            publish.check_text("t", "<b>", [], "v")
        with self.assertRaisesRegex(PublishError, "tags"):
            publish.check_text("t", "d", ["x" * 501], "v")

    # --- the channel template (docs/youtube-description-template.md) ------------------------------------------------

    def items(self, **kw):
        _, manifest, _ = publish.build(self.video, self.scenes, WHEN, now=NOW, no_thumbnail=True, **kw)
        return manifest["items"]

    def test_the_long_description_follows_the_template(self):
        desc = self.items()[0]["description"]
        heads = ["In this video", "Tiếng Việt", "Chapters", "Links", "Sources", "Credits", f"Playlist: {EN_PLAYLIST}"]
        where = [desc.index(h) for h in heads]
        self.assertEqual(where, sorted(where), desc)
        self.assertTrue(desc.startswith(COPY["hook"] + "\n\nIn this video\n- Why BM25 missed the chunk\n"))
        self.assertIn("Tiếng Việt\nGhi chú về RAG", desc)
        self.assertIn("Links\n- Blog note: https://example.com/notes/rag/", desc)
        self.assertIn("Sources\n- BM25 (Acme docs): https://acme.example/bm25", desc)
        # the voice credit comes from the voices that read the scenes: one engine, two voices
        self.assertIn("Credits\n- Voice model: Kokoro-82M (Apache-2.0) for both characters.", desc)
        for word in ("made with ai", "có dùng ai"):
            self.assertNotIn(word, desc.lower())

    def test_a_thin_description_is_refused_unless_allowed(self):
        doc = scenes_doc()
        del doc["youtube"]["hook"], doc["youtube"]["summary_vi"], doc["youtube"]["links"], doc["youtube"]["sources"]
        self.scenes.write_text(json.dumps(doc))
        fake = FakeGh()
        with self.assertRaises(PublishError) as caught:
            self.stage(fake)
        for part in ("the hook (Hook:)", "the Vietnamese block (SummaryVI:)", "the Links or Sources block",
                     "--allow-thin-description"):
            self.assertIn(part, str(caught.exception))
        self.assertEqual(fake.cmds, [], "a thin description stops before any gh call")
        notes = []
        desc = self.items(allow_thin_description=True, notes=notes)[0]["description"]
        self.assertTrue(desc.startswith("RAG explained\n\nIn this video"))  # the title stands in for the hook
        self.assertTrue(any("thin description accepted" in n and "the hook" in n for n in notes), notes)
        # Sources alone are enough for the links part
        doc["youtube"].update(hook="A hook.", summary_vi="Một câu.", sources=["Docs: https://acme.example/d"])
        self.scenes.write_text(json.dumps(doc))
        self.assertIn("Sources\n- Docs: https://acme.example/d", self.items()[0]["description"])

    def test_missing_bullets_fall_back_to_the_chapters_with_a_note(self):
        doc = scenes_doc()
        del doc["youtube"]["bullets"]
        self.scenes.write_text(json.dumps(doc))
        notes = []
        desc = self.items(notes=notes)[0]["description"]
        self.assertIn("In this video\n- Intro\n- Why it matters\n- How it works\n", desc)
        self.assertTrue(any("no Bullets" in n for n in notes), notes)

    def test_the_description_file_wins_without_the_thin_check(self):
        self.scenes.write_text(json.dumps(scenes_doc(copy=False)))
        desc = self.items(text="My own words.\n")[0]["description"]
        self.assertEqual(desc, "My own words.\n\nChapters\n0:00 Intro\n0:40 Why it matters\n5:40 How it works")

    def test_the_topic_files_block_wins_field_by_field(self):
        topic = self.write_topic(youtube={"hook": "The topic file's hook.", "credits": ["Based on Acme notes, CC BY 4.0."]})
        desc = self.items(topic=topic)[0]["description"]
        self.assertTrue(desc.startswith("The topic file's hook.\n\n"))
        self.assertIn("Tiếng Việt\nGhi chú về RAG", desc)  # the scenes file's field stays
        self.assertIn("Credits\n- Based on Acme notes, CC BY 4.0.\n- Voice model: Kokoro-82M", desc)
        bad = self.write_topic(name="bad.topic.json", youtube={"links": ["no url here"]})
        with self.assertRaisesRegex(PublishError, "links/0"):  # the topic schema: every link line has a URL
            self.items(topic=bad)

    def test_limits_still_hold_for_the_built_description(self):
        doc = scenes_doc()
        doc["youtube"]["bullets"] = ["x" * 1000] * 6  # each field fits the schema, the whole text does not
        self.scenes.write_text(json.dumps(doc))
        with self.assertRaisesRegex(PublishError, "at most 5000 bytes"):
            self.items()
        doc["youtube"]["hook"] = "A <b> hook."
        self.scenes.write_text(json.dumps(doc))
        with self.assertRaisesRegex(PublishError, "without < or >"):
            self.items()

    def test_shorts_get_the_short_layout_and_their_own_titles(self):
        self.make_shorts()
        items = self.items(shorts=True)
        one, two = items[1]["description"].split("\n"), items[2]["description"].split("\n")
        self.assertEqual(one, ["BM25 put the right chunk 14th.", "Full video: RAG explained",
                               f"Playlist: {EN_PLAYLIST}", "Tiếng Việt: Vì sao BM25 bỏ sót đoạn đúng."])
        self.assertEqual(two[0], "About How it works.")  # no short_line: the narration of the clip's first scene
        self.assertFalse(any(i["title"] in ("Intro #Shorts", "Recap #Shorts") for i in items))
        with_id = self.items(shorts=True, video_id="abcDEF12345")
        self.assertEqual(with_id[1]["description"].split("\n")[1], "Full video: RAG explained https://youtu.be/abcDEF12345")
        with self.assertRaisesRegex(PublishError, "not a YouTube video id"):
            self.items(shorts=True, video_id="bad id")

    def test_without_a_scene_the_line_is_the_first_subtitle_sentence_not_one_chunk(self):
        self.make_shorts()
        report = self.job / "shorts" / "demo.en.shorts.json"
        data = json.loads(report.read_text())
        data["clips"][1] = {**data["clips"][1], "chapter": None}
        del data["clips"][1]["start_s"]  # an older report: no start time, no chapter
        report.write_text(json.dumps(data))
        (self.job / "shorts" / "demo-2.en.srt").write_text(
            "1\n00:00:00,000 --> 00:00:01,000\nHello, and welcome to\n\n"
            "2\n00:00:01,000 --> 00:00:02,000\nthe second part.\n\n"
            "3\n00:00:02,000 --> 00:00:03,000\nNot this one.\n")
        notes = []
        items = self.items(shorts=True, allow_thin_description=True, notes=notes)
        self.assertEqual(items[2]["description"].split("\n")[0], "Hello, and welcome to the second part.")
        self.assertTrue(any("first subtitle sentence" in n for n in notes), notes)

    def test_a_short_is_never_titled_intro_or_recap(self):
        doc = scenes_doc()
        doc["scenes"][0]["chapter"] = {"en": "Intro"}
        doc["scenes"][0]["narration"] = {"en": "Hello, and welcome to a short look at how BM25 ranks chunks of text."}
        self.scenes.write_text(json.dumps(doc))
        self.make_shorts()
        report = self.job / "shorts" / "demo.en.shorts.json"
        data = json.loads(report.read_text())
        data["clips"][0].update(chapter="Intro", start_s=0.0)
        report.write_text(json.dumps(data))
        notes = []
        items = self.items(shorts=True, allow_thin_description=True, notes=notes)
        self.assertEqual(items[1]["title"], "Hello, and welcome to a short look at how BM25 ranks chunks #Shorts")
        self.assertTrue(all(not i["title"].startswith(("Intro", "Recap")) for i in items))
        doc["scenes"][2]["short_title"] = {"en": "A very long Short title that goes well past the seventy characters"}
        self.scenes.write_text(json.dumps(doc))
        notes = []
        self.items(shorts=True, allow_thin_description=True, notes=notes)
        self.assertTrue(any("characters; the template keeps it to 70" in n for n in notes), notes)

    def test_a_thin_short_with_a_description_file_names_the_short_fix(self):
        doc = scenes_doc(copy=False)
        self.scenes.write_text(json.dumps(doc))
        self.make_shorts()
        with self.assertRaises(PublishError) as caught:
            self.items(text="My own words.", shorts=True)
        message = str(caught.exception)
        self.assertIn("Name each Short under the '## ' heading", message)
        self.assertNotIn("give --description-file", message)
        self.assertNotIn("the hook", message)  # the file replaces the long description
        items = self.items(text="My own words.", shorts=True, allow_thin_description=True)
        self.assertTrue(items[0]["description"].startswith("My own words.\n\nChapters"))
        self.assertEqual(items[1]["description"].split("\n")[1], "Full video: RAG explained")

    def test_vietnamese_text_counts_in_bytes(self):
        doc = scenes_doc()
        line = "Ghi chú ôn tập: bảo vệ biên, tường lửa ứng dụng, chặn tấn công từ chối dịch vụ. " * 7
        doc["youtube"]["bullets"] = [line[:520]] * 8
        self.scenes.write_text(json.dumps(doc))
        with self.assertRaises(PublishError) as caught:
            self.items()
        self.assertIn("at most 5000 bytes", str(caught.exception))
        built = publish.video_description(doc, "en", None)
        self.assertLess(len(built), 5000)  # under the limit in characters, over it in bytes
        self.assertGreater(len(built.encode("utf-8")), 5000)

    def test_the_full_video_id_comes_from_the_upload_record(self):
        self.make_shorts()
        record = {"version": workdir.UPLOAD_RECORD_VERSION, "status": "uploaded", "job": "demo",
                  "files": [{"path": "demo.en.mp4", "remote_id": "LONGvid0001", "platform": "youtube"}]}
        (self.job / workdir.UPLOAD_RECORD).write_text(json.dumps(record))
        self.assertIn("https://youtu.be/LONGvid0001", self.items(shorts=True)[1]["description"])

    def test_a_short_without_its_title_or_vietnamese_line_is_refused_unless_allowed(self):
        doc = scenes_doc()
        del doc["scenes"][2]["short_title"], doc["scenes"][1]["short_vi"]
        self.scenes.write_text(json.dumps(doc))
        self.make_shorts()
        with self.assertRaises(PublishError) as caught:
            self.items(shorts=True)
        message = str(caught.exception)
        self.assertIn("Short shorts/demo-1.en.mp4: a Vietnamese line", message)
        self.assertIn("Short shorts/demo-2.en.mp4: a title", message)
        items = self.items(shorts=True, allow_thin_description=True)
        self.assertEqual(items[2]["title"], "How it works #Shorts")  # the chapter name stands in
        self.assertNotIn("Tiếng Việt", items[1]["description"])

    def test_a_clip_inside_a_chapter_takes_the_chapters_short(self):
        doc = scenes_doc()
        clip = {"start_s": 120.0, "chapter": "Why it matters"}
        self.assertEqual(ytcopy.short_fields(doc, timeline_doc(), "en", clip)["title"], "Why BM25 missed the right chunk")
        self.assertEqual(ytcopy.short_fields(doc, None, "en", clip)["title"], "Why BM25 missed the right chunk")
        self.assertEqual(ytcopy.short_fields(doc, timeline_doc(), "en", {"start_s": 0.0}), {})

    def test_cli_thin_description_flag(self):
        self.scenes.write_text(json.dumps(scenes_doc(copy=False)))
        args = ["stage-upload", str(self.video), "--scenes", str(self.scenes), "--publish-at",
                "2099-12-01T19:00:00+07:00", "--no-thumbnail", "--dry-run"]
        with mock.patch.object(publish.Gh, "__call__", side_effect=AssertionError("no gh call in a dry run")):
            code, _, err = self.run_cli(*args)
            self.assertEqual(code, 1)
            self.assertIn("the description lacks", err)
            code, out, _ = self.run_cli(*args, "--allow-thin-description")
        self.assertEqual(code, 0, out)
        self.assertIn("NOTE thin description accepted", out)

    # --- finish -----------------------------------------------------------------------------------------------------

    def result_for(self, staged, **change):
        items = {i["key"]: {"path": i["path"], "video_id": f"VID{n:08d}", "url": "https://www.youtube.com/watch?v=x",
                            "publish_at": "2026-12-01T12:00:00.000Z", "captions": True}
                 for n, i in enumerate(staged.manifest["items"], 1)}
        return {"version": 1, "tag": staged.tag, "job": "demo", "complete": True, "items": items, **change}

    def test_finish_writes_the_upload_record_and_cleans_the_job(self):
        staged, _ = self.stage()
        result = Path(self.tmp.name) / "result.json"
        result.write_text(json.dumps(self.result_for(staged)))
        done = publish.finish(staged.record, gh=Gh(run=FakeGh()), result_file=result)
        record = json.loads((self.job / "upload.json").read_text())
        self.assertEqual((record["version"], record["status"], record["job"]), (1, "uploaded", "demo"))
        self.assertEqual(record["files"][0]["path"], "demo.en.mp4")
        self.assertEqual(record["files"][0]["remote_id"], "VID00000001")
        self.assertIsNotNone(done.cleaned)
        self.assertFalse(self.video.exists())
        self.assertTrue((self.job / "demo.en.srt").exists() and (self.job / "scenes.json").exists())
        self.assertIn("cleaned", json.loads((self.job / "upload.json").read_text()))

    def test_finish_keeps_videos_that_are_not_uploaded_yet(self):
        staged, _ = self.stage()
        (self.job / "demo.vi.mp4").write_bytes(b"\x00" * 10)
        result = Path(self.tmp.name) / "result.json"
        result.write_text(json.dumps(self.result_for(staged)))
        done = publish.finish(staged.record, gh=Gh(run=FakeGh()), result_file=result)
        self.assertEqual(done.waiting, ["demo.vi.mp4"])
        self.assertIsNone(done.cleaned)
        self.assertTrue(self.video.exists())
        workdir.read_record(self.job / "upload.json", self.job)  # the record is valid for clean --after-upload

    def test_finish_merges_an_earlier_record(self):
        (self.job / "upload.json").write_text(json.dumps({"version": 1, "status": "uploaded", "job": "demo",
                                                          "files": [{"path": "demo.vi.mp4", "remote_id": "OLDVID01"}]}))
        staged, _ = self.stage()
        result = Path(self.tmp.name) / "result.json"
        result.write_text(json.dumps(self.result_for(staged)))
        done = publish.finish(staged.record, gh=Gh(run=FakeGh()), result_file=result, clean=False)
        paths = [f["path"] for f in json.loads(done.record.read_text())["files"]]
        self.assertEqual(paths, ["demo.en.mp4", "demo.vi.mp4"])
        self.assertTrue(self.video.exists())

    def test_finish_reads_the_artifact_of_the_newest_successful_live_run(self):
        staged, _ = self.stage()
        runs = [{"databaseId": 9, "displayTitle": "youtube upload dry run yt-demo-en", "status": "completed", "conclusion": "success"},
                {"databaseId": 8, "displayTitle": "youtube upload live yt-demo-en", "status": "completed", "conclusion": "success"},
                {"databaseId": 7, "displayTitle": "youtube upload live yt-demo-en", "status": "completed", "conclusion": "failure"}]
        fake = FakeGh(runs=runs, result=self.result_for(staged))
        publish.finish(staged.record, gh=Gh(run=fake), clean=False)
        download = [c for c in fake.cmds if c[1:3] == ["run", "download"]][0]
        self.assertEqual(download[3], "8")
        self.assertIn("youtube-upload-yt-demo-en", download)
        none = FakeGh(runs=runs[2:], artifacts={})
        with self.assertRaisesRegex(PublishError, "ended failure"):
            publish.finish(staged.record, gh=Gh(run=none), clean=False)

    # --- finish: tag runs and queue runs (issue 91) ----------------------------------------------------------------

    @staticmethod
    def live_run(rid, kind, conclusion="success"):
        return {"databaseId": rid, "displayTitle": f"youtube upload live {kind}", "status": "completed",
                "conclusion": conclusion}

    def downloads(self, fake):
        return [(c[3], c[c.index("--name") + 1]) for c in fake.cmds if c[1:3] == ["run", "download"]]

    def finish_with(self, runs, artifacts, run_id=None):
        staged, _ = self.stage()
        fake = self.last_fake = FakeGh(runs=runs, artifacts=artifacts)
        done = publish.finish(staged.record, gh=Gh(run=fake), run_id=run_id, clean=False)
        return done, fake

    def test_finish_tag_run_only(self):
        staged, _ = self.stage()
        result = self.result_for(staged)
        done, fake = self.finish_with([self.live_run(12, "yt-demo-en")],
                                      {"12": {"youtube-upload-yt-demo-en": {"result.json": result}}})
        self.assertEqual(done.files[0]["remote_id"], "VID00000001")
        self.assertEqual(self.downloads(fake), [("12", "youtube-upload-yt-demo-en")])

    def test_finish_queue_run_only(self):
        staged, _ = self.stage()
        other = {**self.result_for(staged), "tag": "yt-other-en", "job": "other"}
        queue = {"yt-demo-en/result.json": self.result_for(staged), "yt-other-en/result.json": other}
        done, fake = self.finish_with([self.live_run(20, "queue")], {"20": {"youtube-upload-queue": queue}})
        self.assertEqual(done.files[0]["remote_id"], "VID00000001")
        self.assertEqual(self.downloads(fake), [("20", "youtube-upload-queue")])

    def test_finish_queue_run_red_but_the_batch_complete(self):
        staged, _ = self.stage()
        broken = {**self.result_for(staged), "tag": "yt-other-en", "job": "other", "complete": False}
        queue = {"yt-demo-en/result.json": self.result_for(staged), "yt-other-en/result.json": broken}
        runs = [self.live_run(31, "queue", "failure"), self.live_run(30, "yt-demo-en", "failure"),
                {**self.live_run(32, "queue"), "status": "in_progress", "conclusion": ""}]
        done, fake = self.finish_with(runs, {"31": {"youtube-upload-queue": queue}})
        self.assertEqual(done.files[0]["remote_id"], "VID00000001")
        self.assertEqual(self.downloads(fake), [("31", "youtube-upload-queue")])  # not the run still going, not 30

    # --- finish: the live check (issue 135) -------------------------------------------------------------------------

    @staticmethod
    def check_block(status="passed", at="2026-12-24T08:20:00+00:00", **item):
        entry = {"video_id": "VID00000001", "status": status, "checks": {}, "problems": [], "warnings": [], **item}
        return {"version": 1, "status": status, "checked_at": at, "attempts": 1, "items": {"demo.en": entry}}

    def finish_cli(self, staged, doc, *extra):
        result = Path(self.tmp.name) / "result.json"
        result.write_text(json.dumps(doc))
        return self.run_cli("finish-upload", str(staged.record), "--result", str(result), *extra)

    def test_finish_red_tag_run_counts_when_the_batch_is_complete(self):
        staged, _ = self.stage()
        name = "youtube-upload-yt-demo-en"
        good = self.result_for(staged, live_check=self.check_block("failed", problems=["playlist: not in it"]))
        partial = self.result_for(staged, complete=False)
        runs = [self.live_run(63, "yt-demo-en", "cancelled"), self.live_run(62, "yt-demo-en", "failure"),
                self.live_run(61, "yt-demo-en", "failure"), self.live_run(60, "yt-demo-en", "failure")]
        artifacts = {"62": {name: {"result.json": partial}}, "61": {name: {"result.json": good}}}
        done, fake = self.finish_with(runs, artifacts)
        self.assertEqual([rid for rid, _ in self.downloads(fake)], ["63", "62", "61"])
        self.assertTrue(done.check_failed)
        with self.assertRaisesRegex(publish.NoUploadYet, "tag run 63 ended cancelled without a result; "
                                                         "tag run 62 ended failure and left yt-demo-en incomplete"):
            self.finish_with(runs[:2], artifacts)

    def test_a_gh_failure_is_never_taken_for_not_uploaded(self):
        for kind in ("yt-demo-en", "queue"):
            with self.subTest(kind), self.assertRaisesRegex(PublishError, "cannot be downloaded.*502") as caught:
                self.finish_with([self.live_run(70, kind, "failure")], {"70": "ERROR"})
            self.assertNotIsInstance(caught.exception, publish.NoUploadYet)

    def test_finish_records_a_failed_check_cleans_and_can_run_again(self):
        staged, _ = self.stage()
        failed = self.check_block("failed", problems=["title: no #Shorts", "playlist: not in it"],
                                  warnings=["description: changed"])
        code, out, err = self.finish_cli(staged, self.result_for(staged, live_check=failed))
        self.assertEqual((code, err), (publish.CHECK_FAILED_EXIT, ""), out)
        self.assertIn("FAIL live check of yt-demo-en: failed", out)
        self.assertIn("demo.en (VID00000001) failed: title: no #Shorts; playlist: not in it; "
                      "warning: description: changed", out)
        self.assertIn("gh release download yt-demo-en", out)
        self.assertFalse(self.video.exists())  # cleaned as usual
        self.assertTrue(staged.record.is_file())  # kept, so finish-upload can run again
        record = json.loads((self.job / "upload.json").read_text())
        self.assertEqual(record["live_check"], {"yt-demo-en": failed})  # copied as it is
        workdir.read_record(self.job / "upload.json", self.job)

        better = self.check_block("passed", at="2026-12-25T08:20:00+00:00")
        code, out, err = self.finish_cli(staged, self.result_for(staged, live_check=better))
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("OK   live check of yt-demo-en: passed", out)
        again = json.loads((self.job / "upload.json").read_text())
        self.assertEqual(again["live_check"], {"yt-demo-en": better})
        self.assertEqual(again["files"], record["files"])

    def at(self, *times):
        """Result items of the demo batch with these uploaded_at times (None: no time)."""
        out = {}
        for n, when in enumerate(times, 1):
            path = "demo.en.mp4" if n == 1 else f"shorts/demo-{n - 1}.en.mp4"
            key = "demo.en" if n == 1 else f"demo-{n - 1}.en"
            out[key] = {"path": path, "video_id": f"VID{n:08d}", **({"uploaded_at": when} if when else {})}
        return out

    def test_a_result_from_before_the_staging_is_ignored(self):
        staged_at = NOW.astimezone(dt.timezone.utc).isoformat(timespec="seconds")  # as stage-upload writes it
        old, skewed, new = "2026-11-25T10:00:00+00:00", "2026-11-26T01:50:00+00:00", "2026-11-26T02:30:00+00:00"
        cases = {"older": ([old, old], False), "newer": ([new, new], True), "missing": ([None, None], True),
                 "one missing": ([old, None], True), "mixed": ([old, new], True), "clock skew": ([skewed], True),
                 "no items": ([], True)}
        for kind, name in (("yt-demo-en", "youtube-upload-yt-demo-en"), ("queue", "youtube-upload-queue")):
            path = "result.json" if kind != "queue" else "yt-demo-en/result.json"
            for case, (times, counts) in cases.items():
                with self.subTest(kind=kind, case=case):
                    doc = {"tag": "yt-demo-en", "complete": True, "items": self.at(*times)}
                    gh = Gh(run=FakeGh(runs=[self.live_run(80, kind)], artifacts={"80": {name: {path: doc}}}))
                    fetch = lambda **kw: publish.fetch_result(gh, "o/r", "yt-demo-en", staged_at=staged_at, **kw)  # noqa: E731,B023
                    if counts:
                        self.assertEqual(fetch(), doc)
                        self.assertEqual(fetch(run_id="80"), doc)
                        continue
                    with self.assertRaisesRegex(publish.NoUploadYet, "run 80 is from before the staging"):
                        fetch()
                    with self.assertRaisesRegex(PublishError, "earlier staging") as caught:
                        fetch(run_id="80")
                    self.assertNotIsInstance(caught.exception, publish.NoUploadYet)
                    self.assertEqual(publish.fetch_result(gh, "o/r", "yt-demo-en"), doc)  # no staging time: as before

    def test_finish_does_not_take_the_old_upload_of_a_batch_staged_again(self):
        staged, _ = self.stage()
        old = self.result_for(staged, items=self.at("2026-11-25T10:00:00+00:00"))
        fake = FakeGh(runs=[self.live_run(81, "yt-demo-en")],
                      artifacts={"81": {"youtube-upload-yt-demo-en": {"result.json": old}}})
        with self.assertRaises(publish.NoUploadYet):
            publish.finish(staged.record, gh=Gh(run=fake))
        self.assertTrue(self.video.exists())
        self.assertFalse((self.job / "upload.json").exists())

    def test_finish_a_staged_job_that_the_size_cap_stripped(self):
        staged, _ = self.stage()
        pruned = workdir.enforce_cap(self.root, 1)
        self.assertEqual([name for name, _ in pruned.pruned], ["demo"])
        self.assertFalse(self.video.exists())
        code, out, err = self.finish_cli(staged, self.result_for(staged))
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("NOTE no finished video is left", out)
        self.assertEqual(json.loads((self.job / "upload.json").read_text())["files"][0]["remote_id"], "VID00000001")

    def test_not_checked_does_not_replace_a_failed_check_of_the_same_videos(self):
        staged, _ = self.stage()
        failed = self.check_block("failed", problems=["title: no #Shorts"])
        skipped = {"version": 1, "status": "not_checked", "error": "quotaExceeded"}
        self.finish_cli(staged, self.result_for(staged, live_check=failed), "--no-clean")
        code, out, _ = self.finish_cli(staged, self.result_for(staged, live_check=skipped), "--no-clean")
        self.assertEqual(code, publish.CHECK_FAILED_EXIT)
        self.assertEqual(publish.recorded_check(self.job, staged.tag), failed)
        self.assertIn("NOTE the newest run did not check yt-demo-en (quotaExceeded)", out)
        again = self.result_for(staged, items={"demo.en": {"path": "demo.en.mp4", "video_id": "NEWVID01"}})
        code, _, _ = self.finish_cli(staged, {**again, "live_check": skipped}, "--no-clean")  # other videos
        self.assertEqual((code, publish.recorded_check(self.job, staged.tag)), (0, skipped))
        self.finish_cli(staged, self.result_for(staged, live_check=failed), "--no-clean")
        self.finish_cli(staged, again, "--no-clean")
        self.assertIsNone(publish.recorded_check(self.job, staged.tag))

    def test_finish_keeps_the_checks_of_the_other_batches(self):
        vi = self.check_block("passed")
        (self.job / "upload.json").write_text(json.dumps({
            "version": 1, "status": "uploaded", "job": "demo", "live_check": {"yt-demo-vi": vi},
            "files": [{"path": "demo.vi.mp4", "remote_id": "OLDVID01", "release": "yt-demo-vi"}]}))
        staged, _ = self.stage()
        en = self.check_block("failed")
        self.finish_cli(staged, self.result_for(staged, live_check=en), "--no-clean")
        self.assertEqual(json.loads((self.job / "upload.json").read_text())["live_check"],
                         {"yt-demo-vi": vi, "yt-demo-en": en})

    def test_finish_shows_what_is_not_checked_and_warnings(self):
        staged, _ = self.stage()
        warned = self.check_block("passed", warnings=["title: changed on YouTube"])
        cases = [(None, "NOTE live check of yt-demo-en: none in the result"),
                 ({"version": 1, "status": "not_checked", "error": "quotaExceeded"},
                  "NOTE live check of yt-demo-en: not_checked: quotaExceeded"),
                 (self.check_block("waiting"), "demo.en (VID00000001) waiting: no details"),
                 (warned, "demo.en (VID00000001) passed: warning: title: changed on YouTube")]
        for block, line in cases:
            with self.subTest(line):
                doc = self.result_for(staged) if block is None else self.result_for(staged, live_check=block)
                code, out, err = self.finish_cli(staged, doc, "--no-clean")
                self.assertEqual(code, 0, out + err)
                self.assertIn(line, out)
        self.finish_cli(staged, self.result_for(staged), "--no-clean")  # a result without a block keeps the last one
        self.assertEqual(publish.recorded_check(self.job, staged.tag), warned)

    def test_a_refused_cleanup_still_shows_the_failed_check(self):
        staged, _ = self.stage()
        with workdir.active_job(self.job):
            code, _, err = self.finish_cli(staged, self.result_for(staged, live_check=self.check_block("failed")))
        self.assertEqual(code, 1)
        self.assertIn("being rendered", err)
        self.assertIn("FAIL live check of yt-demo-en: failed", err)
        self.assertEqual(publish.recorded_check(self.job, staged.tag)["status"], "failed")

    def test_finish_skips_queue_runs_without_the_batch_or_with_it_incomplete(self):
        staged, _ = self.stage()
        other = {**self.result_for(staged), "tag": "yt-other-en", "job": "other"}
        runs = [self.live_run(43, "queue"), self.live_run(42, "queue", "failure"), self.live_run(41, "queue"),
                self.live_run(40, "queue")]
        artifacts = {"43": {"youtube-upload-queue": {"yt-other-en/result.json": other}},
                     "42": {"youtube-upload-queue": {"yt-demo-en/result.json": self.result_for(staged, complete=False)}},
                     "40": {"youtube-upload-queue": {"yt-demo-en/result.json": self.result_for(staged)}}}  # 41: none
        done, fake = self.finish_with(runs, artifacts)
        self.assertEqual(done.files[0]["remote_id"], "VID00000001")
        self.assertEqual([rid for rid, _ in self.downloads(fake)], ["43", "42", "41", "40"])
        with self.assertRaisesRegex(PublishError, r"no successful upload of yt-demo-en yet \(queue run 43 has no result "
                                                  r"for yt-demo-en; queue run 42 left yt-demo-en incomplete; "
                                                  r"queue run 41 has no youtube-upload-queue\)"):
            self.finish_with(runs[:3], artifacts)

    def test_finish_newer_tag_run_wins(self):
        staged, _ = self.stage()
        old = self.result_for(staged)
        new = self.result_for(staged, items={k: {**v, "video_id": "NEWVID01"} for k, v in old["items"].items()})
        runs = [self.live_run(50, "queue", "failure"), self.live_run(52, "yt-demo-en")]  # out of order on purpose
        artifacts = {"50": {"youtube-upload-queue": {"yt-demo-en/result.json": old}},
                     "52": {"youtube-upload-yt-demo-en": {"result.json": new}}}
        done, fake = self.finish_with(runs, artifacts)
        self.assertEqual(done.files[0]["remote_id"], "NEWVID01")
        self.assertEqual(self.downloads(fake), [("52", "youtube-upload-yt-demo-en")])
        runs = [self.live_run(53, "queue"), self.live_run(52, "yt-demo-en")]  # a newer queue run wins the same way
        artifacts["53"] = {"youtube-upload-queue": {"yt-demo-en/result.json": old}}
        done, fake = self.finish_with(runs, artifacts)
        self.assertEqual(done.files[0]["remote_id"], "VID00000001")
        self.assertEqual(self.downloads(fake), [("53", "youtube-upload-queue")])

    def test_finish_opens_at_most_the_newest_queue_runs(self):
        staged, _ = self.stage()
        runs = [self.live_run(100 + n, "queue") for n in range(publish.MAX_QUEUE_RUNS + 5)]
        with self.assertRaisesRegex(PublishError, "no successful upload"):
            self.finish_with(runs, {})
        self.assertEqual([rid for rid, _ in self.downloads(self.last_fake)],
                         [str(100 + n) for n in range(publish.MAX_QUEUE_RUNS + 4, 4, -1)])  # the newest ones

    def test_finish_run_option_reads_a_tag_run_or_a_queue_run(self):
        staged, _ = self.stage()
        result = self.result_for(staged)
        artifacts = {"7": {"youtube-upload-yt-demo-en": {"result.json": result}},
                     "8": {"youtube-upload-queue": {"yt-demo-en/result.json": result}},
                     "9": {"youtube-upload-queue": {"yt-other-en/result.json": result}}}
        done, fake = self.finish_with([], artifacts, run_id="7")
        self.assertEqual(self.downloads(fake), [("7", "youtube-upload-yt-demo-en")])
        self.assertFalse([c for c in fake.cmds if c[1:3] == ["run", "list"]])
        done, fake = self.finish_with([], artifacts, run_id="8")
        self.assertEqual(done.files[0]["remote_id"], "VID00000001")
        self.assertEqual(self.downloads(fake), [("8", "youtube-upload-yt-demo-en"), ("8", "youtube-upload-queue")])
        with self.assertRaisesRegex(PublishError, "queue run without a result for yt-demo-en"):
            self.finish_with([], artifacts, run_id="9")
        with self.assertRaisesRegex(PublishError, "neither youtube-upload-yt-demo-en"):
            self.finish_with([], artifacts, run_id="10")

    def test_cli_finish_with_run_reads_a_queue_run(self):
        staged, _ = self.stage()
        fake = FakeGh(artifacts={"8": {"youtube-upload-queue": {"yt-demo-en/result.json": self.result_for(staged)}}})
        with mock.patch.object(publish, "Gh", lambda: Gh(binary="gh", run=fake)):
            code, out, err = self.run_cli("finish-upload", str(staged.record), "--run", "8", "--no-clean")
        self.assertEqual(code, 0, out + err)
        self.assertIn("demo.en.mp4 -> VID00000001", out)

    def test_finish_refuses_a_result_that_does_not_match(self):
        staged, _ = self.stage()
        result = Path(self.tmp.name) / "result.json"
        bad = {
            "incomplete": (self.result_for(staged, complete=False), "not complete"),
            "other tag": (self.result_for(staged, tag="yt-other-en"), "not 'yt-demo-en'"),
            "no id": (self.result_for(staged, items={"demo.en": {"path": "demo.en.mp4"}}), "no video id"),
        }
        for name, (doc, message) in bad.items():
            with self.subTest(name):
                result.write_text(json.dumps(doc))
                with self.assertRaisesRegex(PublishError, message):
                    publish.finish(staged.record, gh=Gh(run=FakeGh()), result_file=result)
                self.assertFalse((self.job / "upload.json").exists())
                self.assertTrue(self.video.exists())

    # --- CLI --------------------------------------------------------------------------------------------------------

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_cli_dry_run_prints_the_manifest_and_calls_nothing(self):
        with mock.patch.object(publish.Gh, "__call__", side_effect=AssertionError("no gh call in a dry run")):
            code, out, _ = self.run_cli("stage-upload", str(self.video), "--scenes", str(self.scenes),
                                        "--publish-at", "2099-12-01T19:00:00+07:00", "--no-thumbnail",
                                        "--tags", "rag, llm", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn('"tag": "yt-demo-en"', out)
        self.assertIn("nothing staged", out)
        self.assertFalse((self.job / "demo.en.staged.json").exists())

    def test_cli_refusal_and_finish(self):
        self.write_gate(gate_doc(self.video, ok=False))
        code, _, err = self.run_cli("stage-upload", str(self.video), "--scenes", str(self.scenes),
                                    "--publish-at", "2099-12-01T19:00:00+07:00", "--no-thumbnail", "--dry-run")
        self.assertEqual(code, 1)
        self.assertIn("FAIL", err)
        self.write_gate(gate_doc(self.video))
        staged, _ = self.stage()
        result = Path(self.tmp.name) / "result.json"
        result.write_text(json.dumps(self.result_for(staged)))
        code, out, _ = self.run_cli("finish-upload", str(staged.record), "--result", str(result))
        self.assertEqual(code, 0, out)
        self.assertIn("demo.en.mp4 -> VID00000001", out)
        self.assertIn("removed", out)

    # --- the day's upload count (issue 125): the rule of lab-to-prod's publish/youtube_dispatch.py ---------------

    def stage_with(self, uploaded, **kw):
        runs, arts = upload_runs([TODAY] * uploaded)
        return self.stage(FakeGh(runs=runs, artifacts=arts, state=kw.pop("state", None)), **kw)

    def test_nine_and_ten_stage_eleven_is_refused_with_the_reset_time(self):
        for done, total in ((8, 9), (9, 10)):
            with self.subTest(total=total):
                staged, _ = self.stage_with(done)
                self.assertEqual((staged.count.done, staged.count.batch, staged.count.total), (done, 1, total))
                self.assertFalse(staged.count.over)
                staged.record.unlink()
        runs, arts = upload_runs([TODAY] * 10)
        fake = FakeGh(runs=runs, artifacts=arts)
        with self.assertRaises(PublishError) as cm:
            self.stage(fake)
        msg = str(cm.exception)
        self.assertIn("10 done + 0 staged and waiting + 1 in this batch = 11 of 10", msg)
        self.assertIn("uploads on 2026-11-25 (Pacific)", msg)
        # the reset in the offset of the publish time: midnight PST = 08:00 UTC = 15:00 +07:00, 6 h after NOW
        self.assertIn("resets at midnight Pacific time (2026-11-26T15:00+07:00, in 6 h 00 min)", msg)
        self.assertIn("--no-daily-count", msg)
        self.assertFalse([c for c in fake.cmds if c[1] == "release"], "nothing is staged past the limit")
        self.assertFalse((self.job / "demo.en.staged.json").exists())

    def test_shorts_count_as_uploads_and_the_limit_can_be_set(self):
        self.make_shorts()
        with self.assertRaisesRegex(PublishError, "8 done .* 3 in this batch = 11 of 10"):
            self.stage_with(8, shorts=True)
        staged, _ = self.stage_with(8, shorts=True, daily_limit=11)
        self.assertEqual(staged.count.total, 11)

    def test_the_day_starts_at_midnight_pacific(self):
        # 07:59 UTC on 11-25 is 23:59 PST on 11-24 (yesterday); 08:00 UTC is 00:00 PST on 11-25 (today)
        runs, arts = upload_runs(["2026-11-25T07:59:00Z"] * 5 + ["2026-11-25T08:00:00Z"] * 2 + ["not a time"])
        staged, _ = self.stage(FakeGh(runs=runs, artifacts=arts))
        self.assertEqual(staged.count.done, 2)
        self.assertEqual(staged.count.day, dt.date(2026, 11, 25))
        self.assertEqual(publish.next_reset(NOW), dt.datetime(2026, 11, 26, 8, 0, tzinfo=dt.timezone.utc))

    @unittest.skipIf(publish.pacific_tz().utcoffset(None) is not None, "no tz database: summer time is not known")
    def test_summer_time_moves_the_reset_to_07_utc(self):
        before, after = (dt.datetime(2026, 7, 1, h, 59 if h == 6 else 0, tzinfo=dt.timezone.utc) for h in (6, 7))
        self.assertEqual((publish.pacific_day(before), publish.pacific_day(after)),
                         (dt.date(2026, 6, 30), dt.date(2026, 7, 1)))
        self.assertEqual(publish.next_reset(after), dt.datetime(2026, 7, 2, 7, 0, tzinfo=dt.timezone.utc))

    def test_published_json_shorts_count_once(self):
        state = {"2026-11-25-rag": {"youtube": {"id": "OLD00000000", "at": TODAY}},  # also in the run's result
                 "2026-11-25-dsa": {"youtube": {"id": "POST0001", "at": "2026-11-25T09:00:00Z"}},
                 "2026-11-24-old": {"youtube": {"id": "POST0002", "at": "2026-11-24T12:00:00Z"}},
                 "2026-11-25-x": {"linkedin": {"id": "L1", "at": TODAY}}}
        staged, _ = self.stage_with(3, state=state)
        self.assertEqual(staged.count.done, 4)

    def test_an_unreadable_state_is_a_note_not_a_refusal(self):
        notes = []
        staged, _ = self.stage_with(2, state=False, notes=notes)
        self.assertEqual(staged.count.done, 2)
        self.assertTrue(any("published.json" in n and "not counted" in n for n in notes), notes)

    def write_staged(self, job, tag, items, release=None, staged_at=TODAY, **extra):
        folder = self.root / job
        folder.mkdir()
        (folder / workdir.JOB_MARKER).touch()
        manifest = {"tag": tag, "job": job, "items": [{"key": f"{job}-{n}"} for n in range(items)]}
        (folder / f"{job}.en.staged.json").write_text(json.dumps({"version": 1, "tag": tag, "staged_at": staged_at,
                                                                  "manifest": manifest, **extra}))
        if release:
            (folder / "upload.json").write_text(json.dumps({"version": 1, "job": job,
                                                            "files": [{"path": "x.mp4", "release": release}]}))

    def test_batches_staged_and_waiting_count_too(self):
        self.write_staged("waiting", "yt-waiting-en", 3)
        self.write_staged("finished", "yt-finished-en", 4, release="yt-finished-en")
        self.write_staged("older", "yt-older-en", 5)  # its result is among today's: counted once, as done
        staged, _ = self.stage_with(2)
        self.assertEqual(staged.count.waiting, {"yt-waiting-en": 3})
        self.assertEqual(staged.count.total, 2 + 3 + 1)
        staged.record.unlink()
        self.write_staged("more", "yt-more-en", 5)
        with self.assertRaisesRegex(PublishError, r"Staged and waiting: yt-more-en \(5\), yt-waiting-en \(3\)"):
            self.stage_with(2)

    def test_an_old_unfinished_batch_does_not_count(self):
        # 07:59 UTC on 11-25 is 23:59 PST on 11-24: staged yesterday, never finished; not today's upload
        self.write_staged("old", "yt-old-en", 6, staged_at="2026-11-25T07:59:00Z")
        self.write_staged("today", "yt-today-en", 2, staged_at="2026-11-25T08:00:00Z")
        self.write_staged("undated", "yt-undated-en", 4, staged_at=None)
        staged, _ = self.stage_with(0)
        self.assertEqual(staged.count.waiting, {"yt-today-en": 2})

    def test_a_batch_staged_without_the_count_does_not_count_later(self):
        self.write_staged("later", "yt-later-en", 7, daily_count=False)
        staged, _ = self.stage_with(0)
        self.assertEqual(staged.count.waiting, {})
        staged.record.unlink()
        # stage-upload --no-daily-count records the flag, so the next count leaves the batch out
        staged, _ = self.stage(count=False)
        record = json.loads(staged.record.read_text())
        self.assertIs(record["daily_count"], False)
        self.assertEqual(record["staged_at"], "2026-11-26T02:00:00+00:00", "staged_at follows the same clock")
        self.assertEqual(publish.waiting_batches(self.root, set(), dt.date(2026, 11, 25)), {})
        record["daily_count"] = True
        staged.record.write_text(json.dumps(record))
        self.assertEqual(publish.waiting_batches(self.root, set(), dt.date(2026, 11, 25)), {"yt-demo-en": 1})

    def test_a_failed_run_list_refuses_and_names_the_way_out(self):
        fake = FakeGh(runs="ERROR")
        with self.assertRaises(PublishError) as cm:
            self.stage(fake)
        msg = str(cm.exception)
        self.assertIn("cannot count today's uploads", msg)
        self.assertIn("HTTP 502", msg)
        self.assertIn("--no-daily-count", msg)
        self.assertIn("counts again before the upload", msg)
        self.assertFalse([c for c in fake.cmds if c[1] == "release"], "fail closed: nothing staged")

    def test_a_failed_download_is_a_note_and_the_count_says_it_may_be_low(self):
        runs, arts = upload_runs([TODAY] * 3)
        runs += [{"databaseId": 501, "status": "completed", "createdAt": TODAY},
                 {"databaseId": 502, "status": "completed", "createdAt": TODAY}]
        arts["501"] = "ERROR"  # 502 has none: gh says "no valid artifacts", a dry run
        staged, _ = self.stage(FakeGh(runs=runs, artifacts=arts))
        self.assertEqual(staged.count.done, 3)
        self.assertEqual(len(staged.count.notes), 1, staged.count.notes)
        self.assertIn("run 501", staged.count.notes[0])
        self.assertIn("HTTP 502", staged.count.notes[0])
        self.assertIn("= 4 of 10 (it may be low: see the NOTE lines)", staged.count.line())
        staged.record.unlink()
        staged, _ = self.stage_with(3)
        self.assertEqual(staged.count.notes, [])
        self.assertNotIn("may be low", staged.count.line())

    def test_restaging_the_same_batch_does_not_count_it_twice(self):
        self.stage_with(0)
        staged, _ = self.stage_with(9)
        self.assertEqual((staged.count.waiting, staged.count.total), ({}, 10))

    def test_no_count_skips_the_gh_reads(self):
        runs, arts = upload_runs([TODAY] * 12)
        fake = FakeGh(runs=runs, artifacts=arts)
        staged, _ = self.stage(fake, count=False)
        self.assertIsNone(staged.count)
        self.assertFalse([c for c in fake.cmds if c[1] in ("run", "api")])

    def test_cli_prints_the_count_refuses_past_the_limit_and_skips_with_the_flag(self):
        now = dt.datetime.now(dt.timezone.utc).isoformat()
        argv = ["stage-upload", str(self.video), "--scenes", str(self.scenes), "--publish-at",
                "2099-12-01T19:00:00+07:00", "--no-thumbnail"]
        for uploaded, extra, code_want, wants in (
                (3, [], 0, ["OK   uploads on ", "3 done + 0 staged and waiting + 1 in this batch = 4 of 10",
                            "+07:00, in "]),
                (10, [], 1, ["FAIL refused, nothing staged", "= 11 of 10; the count resets at midnight Pacific"]),
                (10, ["--no-daily-count"], 0, ["NOTE the day's uploads were not counted", "OK   staged"])):
            with self.subTest(uploaded=uploaded, extra=extra):
                (self.job / "demo.en.staged.json").unlink(missing_ok=True)
                runs, arts = upload_runs([now] * uploaded, created=now)
                fake = FakeGh(runs=runs, artifacts=arts)
                with mock.patch.object(publish, "Gh", lambda: Gh(binary="gh", run=fake)):
                    code, out, err = self.run_cli(*argv, *extra)
                self.assertEqual(code, code_want, out + err)
                for want in wants:
                    self.assertIn(want, out + err)

    # --- playlist: --playlist, the topic file's preset, the language's preset ------------------------------------

    def write_topic(self, name="demo.topic.json", **extra):
        doc = {"version": 1, "job": "demo", "scenes": "scenes.json", "factcheck": "factcheck.md",
               "cast": {"en": {"preset": "male-male"}}, **extra}
        path = Path(self.tmp.name) / "topics" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(doc), encoding="utf-8")
        return path

    def write_voices(self, folder: Path, playlists):
        doc = json.loads((ROOT / "voices.json").read_text(encoding="utf-8"))
        if playlists is None:
            doc.pop("playlists")
        else:
            doc["playlists"] = playlists
        folder.mkdir(exist_ok=True)
        (folder / "voices.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        return folder / "voices.json"

    def test_the_language_preset_of_the_checkout_is_the_default_for_the_video_and_its_shorts(self):
        self.make_shorts()
        staged, fake = self.stage(shorts=True)
        items = fake.releases["yt-demo-en"]["manifest"]["items"]
        self.assertEqual(len(items), 3)
        for item in items:
            self.assertEqual(set(item["playlist"]), {"title", "description", "privacy"})
            self.assertEqual((item["playlist"]["title"], item["playlist"]["privacy"]), (EN_PLAYLIST, "public"))
        self.assertEqual(staged.manifest["items"][0]["playlist"]["title"], EN_PLAYLIST)

    def test_vietnamese_default_and_the_named_lesson_preset(self):
        block, where = publish.choose_playlist("vi", "demo", self.scenes)
        self.assertEqual(block["title"], VI_PLAYLIST)
        self.assertIn("default for vi", where)
        voices = json.loads((ROOT / "voices.json").read_text(encoding="utf-8"))
        self.assertEqual(voices["playlists"]["presets"]["english-for-engineers"]["title"], LESSON_PLAYLIST)

    def test_the_flag_wins_and_keeps_a_matching_preset_description(self):
        topic = self.write_topic(playlist="english-for-engineers")
        tag, manifest, _ = publish.build(self.video, self.scenes, WHEN, now=NOW, no_thumbnail=True,
                                         playlist="My own list", topic=topic)
        self.assertEqual(manifest["items"][0]["playlist"], {"title": "My own list", "description": "", "privacy": "public"})
        _, manifest, _ = publish.build(self.video, self.scenes, WHEN, now=NOW, no_thumbnail=True,
                                       playlist=f" {VI_PLAYLIST} ")
        block = manifest["items"][0]["playlist"]
        self.assertEqual(block["title"], VI_PLAYLIST)
        self.assertTrue(block["description"])
        with self.assertRaisesRegex(PublishError, "title must be"):
            publish.build(self.video, self.scenes, WHEN, now=NOW, no_thumbnail=True,
                          playlist="a <b>")

    def test_the_topic_file_picks_a_preset(self):
        topic = self.write_topic(playlist="english-for-engineers")
        self.make_shorts()
        staged, fake = self.stage(shorts=True, topic=topic)
        titles = {i["playlist"]["title"] for i in fake.releases["yt-demo-en"]["manifest"]["items"]}
        self.assertEqual(titles, {LESSON_PLAYLIST})

    def test_a_topic_without_playlist_uses_the_language_preset_of_its_own_voices_config(self):
        voices = self.write_voices(Path(self.tmp.name) / "topics", {
            "by_language": {"en": "mine"}, "presets": {"mine": {"title": "Topic voices list", "privacy": "unlisted"}}})
        topic = self.write_topic()
        self.assertEqual(voices.parent, topic.parent)
        block, where = publish.choose_playlist("en", "demo", self.scenes, topic=topic)
        self.assertEqual(block, {"title": "Topic voices list", "description": "", "privacy": "unlisted"})
        self.assertIn("default for en (mine)", where)

    def test_topic_file_refusals(self):
        with self.assertRaisesRegex(PublishError, "not 'demo'"):
            publish.choose_playlist("en", "demo", self.scenes, topic=self.write_topic(job="other"))
        with self.assertRaisesRegex(PublishError, "preset 'nope'"):
            publish.choose_playlist("en", "demo", self.scenes, topic=self.write_topic(playlist="nope"))
        with self.assertRaisesRegex(PublishError, "is invalid"):
            publish.choose_playlist("en", "demo", self.scenes, topic=self.write_topic(playlist="Not A Preset Name"))
        fake = FakeGh()
        with self.assertRaisesRegex(PublishError, "preset 'nope'"):
            self.stage(fake, topic=self.write_topic(playlist="nope"))
        self.assertEqual(fake.cmds, [], "a bad playlist choice stops before any gh call")

    def test_no_playlist_when_no_voices_config_sets_one(self):
        with mock.patch.object(publish, "REPO_VOICES", Path(self.tmp.name) / "missing.json"):
            _, manifest, _ = publish.build(self.video, self.scenes, WHEN, now=NOW, no_thumbnail=True)
            self.assertNotIn("playlist", manifest["items"][0])
            self.write_voices(self.job, None)  # the nearest voices.json above the scenes file, without playlists
            block, where = publish.choose_playlist("en", "demo", self.scenes)
        self.assertIsNone(block)
        self.assertIn("no playlist for en", where)

    def test_bad_playlist_presets_are_refused_by_the_schema(self):
        for preset in ({"title": " padded"}, {"title": "x" * 151}, {"title": "ok", "privacy": "secret"},
                       {"title": "ok", "id": "x"}):
            with self.subTest(preset):
                self.write_voices(self.job, {"presets": {"bad": preset}, "by_language": {"en": "bad"}})
                with self.assertRaisesRegex(PublishError, "is invalid"):
                    publish.choose_playlist("en", "demo", self.scenes)

    def test_cli_playlist_flag_and_default_line(self):
        with mock.patch.object(publish.Gh, "__call__", side_effect=AssertionError("no gh call in a dry run")):
            code, out, _ = self.run_cli("stage-upload", str(self.video), "--scenes", str(self.scenes),
                                        "--publish-at", "2099-12-01T19:00:00+07:00", "--no-thumbnail",
                                        "--playlist", "My own list",
                                        "--dry-run")
            self.assertEqual(code, 0, out)
            self.assertIn('"playlist": {', out)
            self.assertIn("OK   playlist 'My own list' (public) for every item", out)
            topic = self.write_topic(playlist="english-for-engineers")
            code, out, _ = self.run_cli("stage-upload", str(self.video), "--scenes", str(self.scenes),
                                        "--publish-at", "2099-12-01T19:00:00+07:00", "--no-thumbnail",
                                        "--topic", str(topic), "--dry-run")
            self.assertEqual(code, 0, out)
            self.assertIn(f"OK   playlist {LESSON_PLAYLIST!r}", out)


if __name__ == "__main__":
    unittest.main()
