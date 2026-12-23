"""Issue 123: checks before the render (lesson and card lints, stale claims, an earlier video of the same source),
the fact check (wrapped claims, the re-check stamp, where the reviewed file lives, draft mode), the peak line of the
loudness check, job status and pending cleanup, narrated description links and quoted just recipes.
Synthetic data only (Example Co, Acme); no ffmpeg and no GPU."""

import io
import json
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cli, gate as G, lesson as L, status as S, workdir  # noqa: E402
from motion_studio import explainer as E  # noqa: E402
from motion_studio.visuals import card as C  # noqa: E402

DOC = {"version": 1, "title": {"en": "Acme demo"}, "languages": ["en"],
       "scenes": [{"id": "s1", "narration": {"en": "Acme ships 3 widgets."}, "duration_s": 1,
                   "visual": {"kind": "title", "text": {"en": "A"}}}]}


def factcheck(doc=DOC, claims=None, rechecked="Re-checked: 2026-12-18 independent agent", extra="",
              date="2030-01-02"):
    claims = claims if claims is not None else [f"- [x] claim {i} - source: https://example.com/{i}" for i in range(3)]
    head = ["Reviewed-by: Example Reviewer", f"Date: {date}", f"Narration: {G.narration_hash(doc)[:12]}"]
    if rechecked:
        head.append(rechecked)
    return "\n".join(head + ["", *claims, extra]) + "\n"


class FactCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.scenes = self.dir / "scenes.json"
        self.scenes.write_text(json.dumps(DOC))

    def check(self, text):
        (self.dir / "factcheck.md").write_text(text)
        return G.check_factcheck(self.scenes, G.Limits())

    def test_a_reviewed_and_re_checked_file_passes(self):
        result = self.check(factcheck())
        self.assertTrue(result.ok, result.summary)
        self.assertEqual(result.details["rechecked"], "2026-12-18 independent agent")

    def test_the_re_check_stamp_is_required(self):
        for line in ("", "Re-checked:", "Re-checked: 2026-12-18", "Re-checked: someday agent"):
            with self.subTest(line=line):
                result = self.check(factcheck(rechecked=line))
                self.assertFalse(result.ok)
                self.assertIn("Re-checked", result.summary)

    def test_before_the_cutover_a_missing_stamp_only_warns(self):
        result = self.check(factcheck(rechecked="", date="2026-12-23"))
        self.assertTrue(result.ok, result.summary)
        self.assertTrue(result.warn)
        self.assertIn("Re-checked: YYYY-MM-DD <who>' line", result.summary)
        self.assertIn(f"required from {G.STRICT_FROM}", result.summary)
        result = self.check(factcheck(rechecked="", date=G.STRICT_FROM))
        self.assertFalse(result.ok)
        bad = self.check(factcheck(rechecked="", date="2026-12-23", claims=["- [ ] a - source: x"]))
        self.assertFalse(bad.ok)
        self.assertIn("warning: no 'Re-checked", bad.summary)

    def test_the_cutover_date(self):
        self.assertTrue(G.strict("2026-12-26"))
        self.assertTrue(G.strict("Date: 2027-01-04"))
        self.assertFalse(G.strict("2026-12-25"))
        self.assertFalse(G.strict("", "en-2026-12-21-standup-chibi"))  # the first date found decides
        self.assertTrue(G.strict("", None, "no date here"))  # nothing dated: strict
        self.assertFalse(G.strict("2026-13-45 bad", "lesson-2026-12-23"))

    def test_a_wrapped_source_line_still_counts(self):
        claims = ["- [x] Acme ships 3 widgets a day, said the", "  quarterly report - source:",
                  "  https://example.com/report", "- [x] claim two - source: https://example.com/2",
                  "* [x] claim three", "    source: https://example.com/3"]
        self.assertTrue(self.check(factcheck(claims=claims)).ok)

    def test_a_new_item_or_blank_line_ends_a_claim(self):
        claims = ["- [x] claim one", "- source: https://example.com/1", "- [x] claim two - source: https://e.com/2",
                  "- [x] claim three", "", "  source: https://example.com/3"]
        result = self.check(factcheck(claims=claims))
        self.assertIn("2 claim(s) without a source", result.summary)
        self.assertEqual([body for _, body in G.claims("- [ ] a\n   b\n  - [x] c\n")], ["a b", "c"])

    def test_the_failure_names_the_reviewed_file(self):
        reviewed = self.dir / "sample" / "demo.factcheck.md"
        (self.dir / G.ORIGIN_NAME).write_text(json.dumps({"reviewed": str(reviewed)}))
        draft = factcheck(claims=["- [ ] claim - source: https://example.com"])
        result = self.check(draft)
        self.assertIn(f"belongs at {reviewed}", result.summary)
        reviewed.parent.mkdir()
        reviewed.write_text(factcheck())
        result = self.check(draft)
        self.assertIn(f"differs from the reviewed {reviewed}", result.summary)
        (self.dir / "factcheck.md").unlink()
        result = G.check_factcheck(self.scenes, G.Limits())
        self.assertIn("no copy of the reviewed", result.summary)
        self.assertTrue(self.check(reviewed.read_text()).ok)  # the same text: no hint, no failure

    def test_draft_report(self):
        checks = [G.Check("duration", True, "ok"), G.Check("fact-check", False, "2 unchecked claim(s)")]
        report = G.GateReport("x.en.mp4", "en", G.Limits(), checks, draft_factcheck=True)
        self.assertFalse(report.ok)
        self.assertTrue(report.draft_ok)
        self.assertIn("GATE DRAFT", report.summary())
        self.assertTrue(json.loads(report.json())["draft_factcheck"])
        worse = G.GateReport("x.en.mp4", "en", G.Limits(), checks + [G.Check("loudness", False, "hot")], True)
        self.assertFalse(worse.draft_ok)
        self.assertIn("GATE FAIL", worse.summary())


class GateDraftCli(unittest.TestCase):
    def run_gate(self, checks, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "demo.en.mp4"
            video.write_bytes(b"x")
            report = G.GateReport(str(video), "en", G.Limits(), checks, draft_factcheck="--draft-factcheck" in extra)
            with mock.patch("motion_studio.gate.run_gate", return_value=report), redirect_stdout(io.StringIO()):
                return cli.main(["gate", str(video), "--scenes", "s.json", *extra])

    def test_exit_codes(self):
        only_fact = [G.Check("duration", True, "ok"), G.Check("fact-check", False, "unchecked")]
        self.assertEqual(self.run_gate(only_fact), 1)
        self.assertEqual(self.run_gate(only_fact, "--draft-factcheck"), 0)
        self.assertEqual(self.run_gate(only_fact + [G.Check("loudness", False, "hot")], "--draft-factcheck"), 1)


class PeakLine(unittest.TestCase):
    def test_locate_peak_reads_the_window_levels(self):
        out = ("frame:0 pts:0 pts_time:0\nlavfi.astats.Overall.Peak_level=-6.0\n"
               "frame:1 pts:19200 pts_time:0.1\nlavfi.astats.Overall.Peak_level=-0.4\n"
               "frame:2 pts:38400 pts_time:0.2\nlavfi.astats.Overall.Peak_level=-inf\n")
        with mock.patch("motion_studio.gate._run", return_value=SimpleNamespace(returncode=0, stdout=out, stderr="")):
            self.assertEqual(G.locate_peak(Path("x.en.mp4")), (0.1, -0.4))

    def test_peak_line_maps_through_the_lines_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "demo.en.mp4"
            lines = [{"scene": "s1", "text": "Hello from Acme.", "start_s": 0.0, "end_s": 2.0},
                     {"scene": "s2", "text": "A loud line.", "start_s": 2.5, "end_s": 5.0}]
            video.with_suffix(".lines.json").write_text(json.dumps(lines))
            self.assertEqual(G.peak_line(video, 3.1)["text"], "A loud line.")
            self.assertEqual(G.peak_line(video, 2.2)["scene"], "s1")  # in a pause: the nearest line
            video.with_suffix(".lines.json").unlink()
            video.with_suffix(".timeline.json").write_text(json.dumps(
                {"scenes": [{"id": "s1", "start_s": 0, "duration_s": 2}, {"id": "s2", "start_s": 2, "duration_s": 3}]}))
            self.assertEqual(G.peak_line(video, 3.0), {"scene": "s2", "start_s": 2})

    def test_a_hot_peak_names_its_line(self):
        loud = {"integrated_lufs": -14.0, "true_peak_dbtp": -0.3, "lra_lu": 5.0}
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "demo.en.mp4"
            video.with_suffix(".lines.json").write_text(json.dumps(
                [{"scene": "s7", "text": "Peak here.", "start_s": 10.0, "end_s": 12.0}]))
            with mock.patch("motion_studio.gate.measure_loudness", return_value=loud), \
                    mock.patch("motion_studio.gate.locate_peak", return_value=(11.0, -0.5)):
                check = G.check_loudness(video, G.Limits())
        self.assertFalse(check.ok)
        self.assertIn("loudest at 11.0 s (scene s7, line 'Peak here.')", check.summary)
        self.assertEqual(check.details["peak"]["scene"], "s7")

    def test_a_failed_search_keeps_the_plain_message(self):
        loud = {"integrated_lufs": -14.0, "true_peak_dbtp": -0.3, "lra_lu": 5.0}
        with mock.patch("motion_studio.gate.measure_loudness", return_value=loud), \
                mock.patch("motion_studio.gate.locate_peak", side_effect=G.GateError("no audio")):
            check = G.check_loudness(Path("x.en.mp4"), G.Limits())
        self.assertEqual(check.summary, "true peak -0.3 dBTP above -1 dBTP")


class LessonLint(unittest.TestCase):
    def test_build_checks_refuse_only_from_the_cutover(self):
        doc = {"scenes": [{"id": "s0", "speaker": "her", "narration": {"en": "word " * 30 + "end."},
                           "visual": {"kind": "illustrated"}}]}
        with self.assertRaisesRegex(L.LessonError, "over 120 characters"):
            L.build_checks(doc, (0, 10**6), "2026-12-26")
        notes = L.build_checks(doc, (0, 10**6), "2026-12-23")
        self.assertIn("over 120 characters", notes[0])
        self.assertIn(f"a refusal from {G.STRICT_FROM}", notes[0])
        long_doc = {"scenes": [dict(doc["scenes"][0], narration={"en": "one two three."})] * 2000}
        with self.assertRaisesRegex(L.LessonError, "shorten it"):
            L.build_checks(long_doc, (10, 20), "2027-01-04")
        self.assertIn("shorten it", L.build_checks(long_doc, (10, 20), "2026-12-25")[0])

    def doc(self, lines, pause=None):
        scenes = [{"id": f"s{i}", "speaker": "her", "narration": {"en": text}, "duration_s": 1,
                   "visual": {"kind": "illustrated", **({"pause": pause} if pause else {})}}
                  for i, text in enumerate(lines)]
        return {"scenes": scenes}

    def test_long_lines(self):
        errors, warnings = L.lint(self.doc(["Short line.", "word " * 25 + "end."]), (0, 10**6))
        self.assertIn("over 120 characters", errors[0])
        errors, warnings = L.lint(self.doc(["x" * 95 + "."]), (0, 10**6))
        self.assertEqual(errors, [])
        self.assertIn("over 90 characters", warnings[0])

    def test_estimate(self):
        doc = self.doc(["one two three four five"] * 10, pause={"scale": 1.0, "add_s": 1.0})
        expected = 10 * (L.SECONDS_PER_WORD * 5 * 2 + L.SECONDS_PER_SCENE + 1.0)
        self.assertAlmostEqual(L.estimate_seconds(doc), expected)
        slow = {"scenes": [{"id": "a", "speaker": "her-slow", "narration": {"en": "one two"}, "visual": {}}]}
        self.assertAlmostEqual(L.estimate_seconds(slow), L.SECONDS_PER_WORD * 2 * L.SLOW_FACTOR + L.SECONDS_PER_SCENE)

    def test_planned_length_against_the_window(self):
        doc = self.doc(["one two three four five six seven eight nine ten."] * 100)
        seconds = L.estimate_seconds(doc)
        self.assertIn("shorten it", L.lint(doc, (seconds / 3, seconds / 1.2))[0][0])
        self.assertIn("lengthen it", L.lint(doc, (seconds * 1.2, seconds * 3))[1][-1])  # a warning: too short
        errors, warnings = L.lint(doc, (seconds * 0.5, seconds * 0.98))
        self.assertEqual(errors, [])
        self.assertIn("may run outside", warnings[-1])
        self.assertTrue(L.lint(doc, (seconds / 2, seconds * 2))[1][-1].startswith("NOTE planned length"))


class Cards(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        folder = Path(self.tmp.name)
        (folder / "demo.py").write_text("\n".join(f"x{i} = {i}" for i in range(1, 30)) + "\n")
        (folder / "long.py").write_text("\n".join(f"url{i} = 'https://example.com/" + "a" * 120 + "'"
                                                  for i in range(12)) + "\n")
        self.source = E.Source(kind="lesson", path=folder / "demo.md", folder=folder, title="Demo", date="2030-01-02",
                               slug="demo", texts={"demo.md": "Acme counts 3 and 1200000 rows.\n"})

    def panel(self, kind, args):
        return E.panel_for(kind, args, self.source, "talk line 1")

    def test_the_source_note_is_the_last_part_only(self):
        self.assertEqual(self.panel("points", "T | a | b | source demo.md").spec["source"], "demo.md")
        for args in ("T | Source data is cleaned | b | source demo.md", "T | source one | b"):
            with self.assertRaisesRegex(E.ExplainerError, "last part"):
                self.panel("points", args)

    def test_a_comma_inside_a_number_splits_a_flow_box(self):
        self.panel("flow", "T | rows, cols -> join")
        with self.assertRaisesRegex(E.ExplainerError, "10,000"):
            self.panel("flow", "T | 10,000 rows -> load")

    def test_chart_values_fit_and_never_use_e_notation(self):
        self.assertEqual(C.value_text(1_200_000), "1,200,000")
        self.assertEqual(C.value_text(0.86), "0.86")
        self.assertEqual(C.value_text(3), "3")
        self.assertEqual(C.chart_overflow([{"label": "a", "value": 3}, {"label": "b", "value": 1}]), [])
        self.assertEqual(C.chart_overflow([{"label": "a", "value": 1_200_000}]), ["a (1,200,000)"])
        self.assertEqual(C.chart_overflow([{"label": "a", "value": 1_200_000, "text": "1.2 M"}]), [])
        with self.assertRaisesRegex(E.ExplainerError, "runs past the panel"):
            self.panel("chart", "Rows | a = 1200000")

    def test_before_the_cutover_card_refusals_only_warn(self):
        self.source.date = "2026-12-10"
        for kind, args in (("points", "T | Source data is cleaned | b"), ("flow", "T | 10,000 rows -> load"),
                           ("chart", "Rows | a = 1200000"), ("code", "long.py 1-12")):
            with self.subTest(kind=kind):
                self.assertIsNotNone(self.panel(kind, args))
        self.assertEqual(len(self.source.warnings), 4)
        self.assertTrue(all(f"a refusal from {G.STRICT_FROM}" in w for w in self.source.warnings))
        self.panel("flow", "T | 10,000 rows -> load")
        self.assertEqual(len(self.source.warnings), 4, "a repeated warning is kept once")

    def test_code_cards_that_wrap_past_the_panel(self):
        self.assertIsNotNone(self.panel("code", "demo.py 1-10"))
        with self.assertRaisesRegex(E.ExplainerError, "wrap into .* rows"):
            self.panel("code", "long.py 1-12")
        self.assertIsNone(C.code_overflow(["x = 1"] * 10))
        self.assertIsNotNone(C.code_overflow(["y" * 300] * 12))


class StaleClaims(unittest.TestCase):
    def test_claims_that_point_at_moved_lines(self):
        source = SimpleNamespace(texts={"post.md": "intro\nThe score was 0.86 on 40 cases.\n"})
        text = ("- [x] \"The score was 0.86.\" (s1) - source: 0.86 at post.md:2\n"
                "- [x] \"40 cases.\" (s2) - source: 40 at post.md:1\n"
                "- [x] Code card: demo.py lines 1-3, shown unchanged - source: demo.py:1\n"
                "- [x] By hand - source: https://example.com\n")
        self.assertEqual(E.stale_claims(text, source), ["40 at post.md:1"])
        self.assertEqual(E.stale_claims("- [x] \"x\" (s) - source: 7 at post.md:99\n", source), ["7 at post.md:99"])

    def test_refusal_by_date(self):
        def source(date):
            return E.Source(kind="post", path=Path(f"/x/{date}-acme"), folder=Path("/x"), title="Acme", date=date,
                            slug="acme", texts={})

        with self.assertRaisesRegex(E.ExplainerError, "cites source lines"):
            source("2026-12-26").refuse("demo.factcheck.md cites source lines that no longer hold their number")
        old = source("2026-12-08")
        old.refuse("demo.factcheck.md cites source lines that no longer hold their number")
        self.assertEqual(len(old.warnings), 1)


class EarlierSource(unittest.TestCase):
    def test_a_source_with_the_same_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            samples = Path(tmp) / "samples"
            links = "https://example.com/a https://example.com/b https://example.com/c"
            for day, text in (("2026-12-01", links), ("2026-12-02", "https://example.com/z https://example.com/y"),
                              ("2026-12-10", links + " https://example.com/d")):
                (samples / f"specialty-{day}").mkdir(parents=True)
                (samples / f"specialty-{day}" / "topic.md").write_text(f"# Lesson {day}: x\n{text}\n")
                (samples / f"specialty-{day}" / "topic.talk.md").write_text(links)
            path = samples / "specialty-2026-12-10" / "topic.md"
            source = E.Source(kind="lesson", path=path, folder=path.parent, title="x", date="2026-12-10", slug="x",
                              texts={"topic.md": path.read_text()})
            self.assertEqual(E.earlier_sources(source, "Title"), ["samples/specialty-2026-12-01/topic.md"])
            self.assertEqual(E.earlier_sources(source, "Queues, part 2"), [])


class NarratedDescription(unittest.TestCase):
    def test_links_stay_in_a_narrated_description(self):
        source = E.Source(kind="post", path=Path("/x/2026-12-18-acme"), folder=Path("/x"), title="Acme",
                          date="2026-12-18", slug="acme", texts={},
                          work=[{"id": "w1", "ref": "https://example.com/pr/1", "merged": "2026-12-17"}])
        text = E.description_intro(source, "en", narrated=True)
        self.assertIn(f"Post: {source.url}", text)
        self.assertIn("https://example.com/pr/1", text)
        self.assertNotIn("two characters", text)


class Status(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "work"

    def job(self, name):
        job = self.root / name
        job.mkdir(parents=True)
        (job / workdir.JOB_MARKER).write_text("")
        return job

    def test_status_reads_the_job_files(self):
        job = self.job("acme-demo")
        (job / "acme-demo.video.json").write_text(json.dumps(
            {"ok": False, "failed_step": "gate", "steps": [{"step": "gate", "lang": "en"}], "finished": "t"}))
        (job / "factcheck.md").write_text(factcheck(claims=["- [x] a - source: x", "- [ ] b", "- [ ] c"]))
        (job / "acme-demo.en.mp4").write_bytes(b"0" * 10)
        (job / "acme-demo.en.gate.json").write_text(json.dumps(
            {"video": "acme-demo.en.mp4", "lang": "en", "ok": False, "draft_factcheck": True,
             "checks": [{"name": "duration", "ok": True}, {"name": "fact-check", "ok": False}]}))
        st = S.job_status(job)
        self.assertEqual(st.stage(), "stopped at gate")
        self.assertEqual((st.factcheck["checked"], st.factcheck["unchecked"]), (1, 2))
        text = "\n".join(st.lines())
        self.assertIn("gate en: DRAFT (failed: fact-check)", text)
        self.assertIn("re-checked 2026-12-18 independent agent", text)
        self.assertIn("on disk: 1 video(s)", text)

    def rendered(self, name, gate=None, older=False, window=None):
        """A job after `--from shorts`: the run is ok, and the gate record is ``gate`` (True, False or None)."""
        job = self.job(name)
        run = {"ok": True, "steps": [{"step": "shorts", "lang": "en"}]}
        if window:
            run["gate_window"] = dict(zip(("min_s", "max_s"), window))
        (job / f"{name}.video.json").write_text(json.dumps(run))
        video = job / f"{name}.en.mp4"
        video.write_bytes(b"0")
        (job / f"{name}.en.burned.mp4").write_bytes(b"0")
        if gate is not None:
            record = job / f"{name}.en.gate.json"
            record.write_text(json.dumps({"video": video.name, "lang": "en", "ok": gate,
                                          "checks": [{"name": "duration", "ok": gate}]}))
            when = video.stat().st_mtime + (-100 if older else 1)
            os.utime(record, (when, when))
        return job

    def test_status_flags_a_rendered_video_without_a_fresh_gate_record(self):
        window = (600.0, 1200.0)
        cases = {  # job: (its files, stage, flag in the one-line view, a gate command in the job view)
            "acme-missing": ({}, "rendered", "NO GATE RECORD (en)", True),
            "acme-failed": ({"gate": False}, "rendered", None, True),
            "acme-stale": ({"gate": True, "older": True}, "rendered", "GATE OLDER THAN THE VIDEO (en)", True),
            "acme-passing": ({"gate": True}, "gated", None, False),
        }
        for name, (files, stage, flag, command) in cases.items():
            with self.subTest(name):
                job = self.rendered(name, window=window, **files)
                st = S.job_status(job)
                first, *rest = st.lines()
                self.assertEqual(first, f"{name}: {stage}{f', {flag}' if flag else ''} ({job})")
                expected = f"run: motion-studio gate {job / (name + '.en.mp4')} --scenes {job / 'scenes.json'}"
                self.assertEqual([line for line in rest if line.endswith(expected)] != [], command)
        self.assertEqual(S.pending_cleanup(self.root), [])

    def test_status_gate_flag_per_language_and_without_a_run_report(self):
        job = self.rendered("acme-two", gate=True)
        (job / "acme-two.vi.mp4").write_bytes(b"0")
        self.assertIn("acme-two: rendered, NO GATE RECORD (vi) (", S.job_status(job).lines()[0])
        (job / "acme-two.video.json").unlink()
        text = "\n".join(S.job_status(job).lines())
        self.assertIn("acme-two: rendered, NO GATE RECORD (vi)", text)
        self.assertIn("if the topic file sets a gate window", text)

    def test_status_gate_command_has_the_topics_window(self):
        job = self.rendered("acme-lesson", window=(1200.0, 1800.0))
        self.assertIn("gate en: MISSING; run: motion-studio gate", "\n".join(S.job_status(job).lines()))
        self.assertIn("--min-s 1200 --max-s 1800", "\n".join(S.job_status(job).lines()))

    def test_status_leaves_uploaded_and_cleaned_jobs_alone(self):
        for name in ("acme-up", "acme-cleaned"):
            job = self.rendered(name)
            (job / workdir.UPLOAD_RECORD).write_text(json.dumps({"version": 1, "status": "uploaded", "job": name,
                "files": [{"path": f"{name}.en.mp4", "remote_id": "abcdef1", "release": "tag-1"}]}))
        for path in job.glob("*.mp4"):
            path.unlink()
        for name, stage in (("acme-up", "uploaded"), ("acme-cleaned", "uploaded+cleaned")):
            st = S.job_status(self.root / name)
            self.assertEqual((st.stage(), st.flags(), st.gate_todo), (stage, "", {}))

    def test_pending_cleanup(self):
        done = self.job("acme-done")
        (done / "acme-done.en.mp4").write_bytes(b"0")
        (done / workdir.UPLOAD_RECORD).write_text(json.dumps({"version": 1, "status": "uploaded", "job": "acme-done",
            "files": [{"path": "acme-done.en.mp4", "remote_id": "abcdef1", "release": "tag-1"}]}))
        clean = self.job("acme-clean")
        (clean / workdir.UPLOAD_RECORD).write_text(json.dumps({"version": 1, "status": "uploaded", "job": "acme-clean",
            "files": [{"path": "acme-clean.en.mp4", "remote_id": "abcdef2", "release": "tag-2"}], "cleaned": [{}]}))
        staged = self.job("acme-staged")
        (staged / "acme-staged.en.staged.json").write_text(json.dumps({"version": 1, "tag": "tag-3"}))
        part = self.job("acme-part")
        (part / "acme-part.en.mp4").write_bytes(b"0")
        (part / "shorts").mkdir()
        (part / "shorts" / "acme-part-1.en.mp4").write_bytes(b"0")
        (part / workdir.UPLOAD_RECORD).write_text(json.dumps({"version": 1, "status": "uploaded", "job": "acme-part",
            "files": [{"path": "acme-part.en.mp4", "remote_id": "abcdef3", "release": "tag-4"}]}))
        items = {p.job: p for p in S.pending_cleanup(self.root)}
        self.assertEqual(set(items), {"acme-done", "acme-staged", "acme-part"})
        self.assertEqual(items["acme-done"].action, "clean")
        self.assertIn("clean --after-upload", items["acme-done"].line)
        self.assertEqual(items["acme-staged"].action, "finish")
        self.assertIn("acme-staged.en.staged.json", items["acme-staged"].line)
        self.assertEqual(items["acme-part"].action, "wait")
        with mock.patch.dict(os.environ, {workdir.WORK_DIR_ENV: str(self.root)}), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["pending-cleanup"]), 0)
            self.assertEqual(cli.main(["pending-cleanup", "--check"]), 1)
            self.assertEqual(cli.main(["status", "acme-done"]), 0)
            with redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["status", "no-such-job"]), 1)
        self.assertIn("acme-done: uploaded", out.getvalue())


class BuildWritesOrigin(unittest.TestCase):
    def test_origin_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = L.write_origin(Path(tmp), Path(tmp) / "sample" / "x.factcheck.md")
            self.assertEqual(json.loads(path.read_text())["reviewed"], str((Path(tmp) / "sample" /
                                                                             "x.factcheck.md").resolve()))


class Justfile(unittest.TestCase):
    def test_recipes_with_arguments_quote_them(self):
        text = (ROOT / "justfile").read_text()
        recipes = re.findall(r"((?:^\[[^\]]*\]\n)*)^([a-z][\w-]*)([^:\n]*):\n((?:^[ \t]+.*\n?)*)", text, re.M)
        checked = 0
        for attrs, name, params, body in recipes:
            if "*" in params or "+" in params:
                checked += 1
                self.assertIn("[positional-arguments]", attrs, name)
                self.assertIn('"$@"', body, name)
            self.assertIsNone(re.search(r"\{\{\s*(args|jobs)\s*\}\}", body), name)
        self.assertGreaterEqual(checked, 8)


if __name__ == "__main__":
    unittest.main()
