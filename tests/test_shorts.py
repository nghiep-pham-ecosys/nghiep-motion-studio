"""Tests for Shorts: marks, window choice, layout, and cutting real clips from synthetic long videos.

Media is synthetic: an ffmpeg lavfi test pattern with a tone that is on during
"lines" and off between them, plus hand-written timeline, lines and scenes
files, all in a temp folder removed after each test.
"""

import io
import json
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from guardskip import below_floor  # noqa: E402

from motion_studio import cli, shorts, workdir  # noqa: E402
from motion_studio.gate import LUFS_TOLERANCE  # noqa: E402
from motion_studio.render import (  # noqa: E402
    ENCODED_PEAK_AIM_DBTP, MAX_TRUE_PEAK_DBTP, TARGET_LUFS, TARGET_TRUE_PEAK_DBTP, count_video_frames, ffmpeg_available,
)
from motion_studio.shorts import (  # noqa: E402
    RANK,
    Mark,
    Window,
    ShortOptions,
    ShortsError,
    ass_text,
    ass_time,
    candidates,
    chapter_starts,
    clip_lines,
    encode_cmd,
    layout,
    make_shorts,
    pick,
    place,
    short_name,
    silence_around,
    has_short_titles,
    short_finder,
    untitled_problem,
)
from motion_studio.subtitles import Activity, Cue, parse_srt  # noqa: E402
from motion_studio.theme import get_theme  # noqa: E402

SCENE_S = 20  # every synthetic scene: five 3.3 s lines, 0.7 s apart, then a pause before the next scene
FPS = 30


def has_libass() -> bool:
    if not ffmpeg_available():
        return False
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return " ass " in out


def line_spans(scenes: int) -> list[tuple[int, float, float]]:
    return [(k, SCENE_S * k + 4 * m + 0.2, SCENE_S * k + 4 * m + 3.5) for k in range(scenes) for m in range(5)]


def timeline_doc(scenes: int) -> dict:
    return {
        "lang": "en", "width": 160, "height": 90, "fps": FPS, "duration_s": float(SCENE_S * scenes),
        "scenes": [{"id": f"s{k}", "index": k, "start_frame": SCENE_S * FPS * k, "frames": SCENE_S * FPS,
                    "start_s": float(SCENE_S * k), "duration_s": float(SCENE_S)} for k in range(scenes)],
    }


def lines_doc(scenes: int) -> list[dict]:
    return [{"scene": f"s{k}", "text": f"Line {i % 5} of part {k} explains one more step.", "start_s": a, "end_s": b}
            for i, (k, a, b) in enumerate(line_spans(scenes))]


def scenes_doc(scenes: int) -> dict:
    """A chapter every two scenes."""
    out = []
    for k in range(scenes):
        scene = {"id": f"s{k}", "narration": {"en": "A line."}, "duration_s": SCENE_S,
                 "visual": {"kind": "title", "text": {"en": "x"}}}
        if k % 2 == 0:
            scene["chapter"] = {"en": f"Part {k // 2}"}
        out.append(scene)
    return {"version": 1, "title": {"en": "Demo"}, "languages": ["en"], "scenes": out}


def titled_scenes_doc(scenes: int, titled_parts: tuple[int, ...], vi: bool = True, every: int = 2) -> dict:
    """``scenes_doc`` (a chapter every ``every`` scenes) with a whole Short line (``short_title`` and, with ``vi``,
    ``short_vi``) on the first scene of each chapter in ``titled_parts``."""
    doc = scenes_doc(scenes)
    for k, scene in enumerate(doc["scenes"]):
        scene.pop("chapter", None)
        if k % every == 0:
            scene["chapter"] = {"en": f"Part {k // every}"}
    for part in titled_parts:
        doc["scenes"][every * part]["short_title"] = {"en": f"Short {part}"}
        if vi:
            doc["scenes"][every * part]["short_vi"] = f"Dòng {part}"
    return doc


def activity_for(scenes: int) -> Activity:
    frames = SCENE_S * scenes * 100
    voiced = [False] * frames
    for _, a, b in line_spans(scenes):
        for i in range(int(a * 100), int(b * 100)):
            voiced[i] = True
    return Activity(voiced)


def make_video(folder: Path, scenes: int, name: str = "demo.en.mp4") -> Path:
    """A 160x90 test pattern with a tone during every line, plus its timeline and lines sidecars."""
    seconds = SCENE_S * scenes
    gate = "+".join(f"between(t,{a},{b})" for _, a, b in line_spans(scenes))
    video = folder / name
    subprocess.run([
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", f"testsrc2=s=160x90:r={FPS}:d={seconds}",
        "-f", "lavfi", "-i", f"sine=f=440:r=48000:d={seconds},volume='2*({gate})':eval=frame,aformat=channel_layouts=stereo",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", str(video),
    ], check=True)
    video.with_suffix(".timeline.json").write_text(json.dumps(timeline_doc(scenes)), encoding="utf-8")
    video.with_suffix(".lines.json").write_text(json.dumps(lines_doc(scenes)), encoding="utf-8")
    return video


class MarksTest(unittest.TestCase):
    def test_chapter_starts_merge_repeated_chapters(self):
        doc = scenes_doc(4)
        doc["scenes"][1]["chapter"] = {"en": "Part 0"}  # the same chapter again is no new mark
        self.assertEqual(chapter_starts(doc, timeline_doc(4), "en"), [(0.0, "Part 0"), (40.0, "Part 1")])
        self.assertEqual(chapter_starts(None, timeline_doc(4), "en"), [])

    def test_chapter_starts_refuse_another_render(self):
        with self.assertRaises(ShortsError):
            chapter_starts(scenes_doc(3), timeline_doc(4), "en")

    def test_candidates_are_scene_starts_chapters_and_sentence_ends(self):
        lines = lines_doc(2)
        lines[1]["text"] = "a clause that goes on,"  # no sentence end after it
        cands = dict(candidates(timeline_doc(2), [(0.0, "Part 0")], lines))
        self.assertEqual(cands[0.0], "chapter")
        self.assertEqual(cands[20.0], "scene")
        self.assertEqual(cands[40.0], "end")
        self.assertIn(3.85, cands)  # between line 0 and line 1
        self.assertNotIn(7.85, cands)  # after the clause
        self.assertEqual(cands[3.85], "sentence")
        self.assertFalse([t for t in cands if 19.5 < t < 20.0 or 20.0 < t < 20.5])  # folded into the scene start

    def test_cuts_land_in_silence_on_whole_frames(self):
        act = activity_for(2)
        self.assertIsNone(silence_around(act, 2.0, 40.0))  # mid-line, with no pause within reach
        run = silence_around(act, 3.85, 40.0)
        self.assertAlmostEqual(run[0], 3.5, places=2)
        self.assertAlmostEqual(run[1], 4.2, places=2)
        marks = place([(0.0, "chapter"), (2.0, "sentence"), (3.85, "sentence"), (40.0, "end")], act, FPS, 40.0)
        self.assertEqual([m.t for m in marks], [0.0, 3.85, 40.0])
        m = marks[1]
        for frame in (m.start_frame, m.end_frame):
            self.assertTrue(3.5 <= frame / FPS <= 4.2, frame)
        self.assertEqual(marks[0].start_frame, 0)
        self.assertEqual(marks[-1].end_frame, 40 * FPS)

    def test_the_video_ends_are_marks_even_with_speech_on_them(self):
        act = Activity([True] * 1000)  # 10 s of speech, no pause at all
        marks = place([(0.0, "chapter"), (5.0, "scene"), (10.0, "end")], act, FPS, 10.0)
        self.assertEqual([(m.kind, m.start_frame, m.end_frame) for m in marks],
                         [("chapter", 0, 0), ("end", 300, 300)])

    def test_clip_lines_keep_whole_lines_on_the_clip_clock(self):
        marks = place(candidates(timeline_doc(4), [], lines_doc(4)), activity_for(4), FPS, 80.0)
        w = pick(marks, FPS, count=1)[0]
        got = clip_lines(lines_doc(4), w)
        self.assertTrue(got)
        self.assertTrue(all(0 <= ln["start_s"] < ln["end_s"] <= w.duration_s for ln in got))


class PickTest(unittest.TestCase):
    def marks(self, scenes: int, chapters=None):
        return place(candidates(timeline_doc(scenes), chapters or [], lines_doc(scenes)), activity_for(scenes), FPS,
                     float(SCENE_S * scenes))

    def test_three_windows_of_45_to_60_s_without_overlap(self):
        chapters = chapter_starts(scenes_doc(10), timeline_doc(10), "en")
        wins = pick(self.marks(10, chapters), FPS, chapters=chapters)
        self.assertEqual(len(wins), 3)
        for w in wins:
            self.assertTrue(45 <= w.duration_s <= 60, w)
            self.assertIsNotNone(w.chapter)
        for a, b in zip(wins, wins[1:]):
            self.assertLessEqual(a.end_frame, b.start_frame)
        self.assertEqual((wins[0].start_frame, wins[0].start_kind, wins[0].chapter), (0, "chapter", "Part 0"))
        self.assertGreaterEqual(sum(w.start_kind == "chapter" for w in wins), 2)

    def test_a_short_video_gives_fewer_windows_not_padding(self):
        wins = pick(self.marks(4), FPS)  # 80 s: one 45-60 s window fits
        self.assertEqual(len(wins), 1)
        self.assertEqual(pick(self.marks(2), FPS), [])  # 40 s: none

    def test_more_windows_beat_better_marks(self):
        # Chapter marks at 0 and 50 allow one great window; sentence marks allow two plain ones.
        marks = [Mark(0, "chapter", 0, 0), Mark(10, "sentence", 300, 300), Mark(55, "sentence", 1650, 1650),
                 Mark(58, "chapter", 1740, 1740), Mark(103, "sentence", 3090, 3090), Mark(110, "end", 3300, 3300)]
        wins = pick(marks, FPS, count=3)
        self.assertEqual(len(wins), 2)

    def test_windows_with_a_short_title_come_first(self):
        # Issue 133: time alone picks Parts 1 and 3; the Short lines are on Parts 0 and 2.
        timeline, doc = timeline_doc(10), titled_scenes_doc(10, (0, 2))
        chapters = chapter_starts(doc, timeline, "en")
        marks = self.marks(10, chapters)
        plain = pick(marks, FPS, count=2, chapters=chapters)
        self.assertEqual([w.chapter for w in plain], ["Part 1", "Part 3"])
        self.assertEqual([w.short_title for w in plain], [None, None])  # no short_at: nothing is looked up
        short_at = short_finder(doc, timeline, "en")
        wins = pick(marks, FPS, count=2, chapters=chapters, short_at=short_at)
        self.assertEqual([(w.chapter, w.short_title, w.short_vi) for w in wins],
                         [("Part 0", "Short 0", "Dòng 0"), ("Part 2", "Short 2", "Dòng 2")])
        for w in wins:
            self.assertTrue(45 <= w.duration_s <= 60, w)
        self.assertIsNone(untitled_problem(wins, chapters, short_at, "en"))

    def test_a_long_titled_chapter_counts_its_short_once(self):
        # Review of 2017cbe: 120 s chapters with Short lines on Parts 0 and 1; count 3 picked Part 0 twice.
        timeline, doc = timeline_doc(18), titled_scenes_doc(18, (0, 1), every=6)
        chapters = chapter_starts(doc, timeline, "en")
        short_at = short_finder(doc, timeline, "en")
        wins = pick(self.marks(18, chapters), FPS, count=3, chapters=chapters, short_at=short_at)
        self.assertEqual(len(wins), 3)
        titles = [w.short_title for w in wins if w.short_title]
        self.assertEqual(sorted(set(titles)), ["Short 0", "Short 1"])
        self.assertEqual(len(titles), len(set(titles)), "a Short title is used twice")
        problem = untitled_problem(wins, chapters, short_at, "en")
        self.assertIn("1 of 3 Shorts window(s)", problem)
        self.assertIn("'Part 2'", problem)
        # Two windows that find the same Short are refused even when they are picked by hand.
        twice = [Window(0, 1500, FPS, "chapter", "scene", "Part 0", "Short 0", "Dòng 0"),
                 Window(1600, 3200, FPS, "scene", "scene", "Part 0", "Short 0", "Dòng 0")]
        self.assertIn("#2 at 53.33 s in chapter 'Part 0': the same short_title 'Short 0' as #1",
                      untitled_problem(twice, chapters, short_at, "en"))

    def test_a_title_used_two_windows_back_counts_once(self):
        # Issue 137: A, None, A got two bonuses and beat A, None, C, which has two titles but plainer marks.
        marks = [Mark(0, "chapter", 0, 0), Mark(50, "scene", 1500, 1500), Mark(100, "chapter", 3000, 3000),
                 Mark(103, "sentence", 3090, 3090), Mark(150, "scene", 4500, 4500)]
        titles = {0.0: "A", 100.0: "A", 103.0: "C"}

        def short_at(start_s: float) -> dict[str, str]:
            return {"title": titles[start_s], "vi": "Dòng"} if start_s in titles else {}

        wins = pick(marks, FPS, count=3, short_at=short_at)
        self.assertEqual([w.short_title for w in wins], ["A", None, "C"])

    def test_pick_is_the_best_of_all_sets(self):
        # Every set of windows, scored by the rule in the spec, on small random timelines (1 frame per second).
        rng = random.Random(137)
        seen = {"repeat": 0, "none": 0, "tie": 0}
        for case in range(3000):
            t, marks = 0, []
            for _ in range(rng.randint(2, 9)):
                marks.append(Mark(float(t), rng.choice(("chapter", "scene", "sentence")), t, t))
                t += rng.randint(1, 4)
            marks.append(Mark(float(t), "end", t, t))
            count, lo, hi = rng.randint(1, 6), rng.randint(1, 4), rng.randint(4, 8)
            shorts_at = {float(m.start_frame): rng.choice(
                ({}, {"title": "A", "vi": "a"}, {"title": "B", "vi": "b"}, {"title": "C", "vi": "c"}, {"title": "A"}))
                for m in marks}
            expected, ties = self.best_of_all_sets(marks, count, lo, hi, shorts_at)
            wins = pick(marks, 1, count=count, min_s=lo, max_s=hi, short_at=shorts_at.__getitem__)
            got = [(w.start_frame, w.end_frame) for w in wins]
            self.assertEqual(got, expected, f"case {case}: count {count}, {lo}-{hi} s, {marks}, {shorts_at}")
            whole = [w.short_title for w in wins if w.short_title and w.short_vi]
            seen["repeat"] += len(whole) > len(set(whole))
            seen["none"] += len(whole) < len(wins)
            seen["tie"] += ties > 1
        self.assertTrue(all(v > 20 for v in seen.values()), seen)  # the cases do reach what they are for

    @staticmethod
    def best_of_all_sets(marks, count, lo, hi, shorts_at):
        """``([(start, end), ...], how many sets are equally good)`` by trying every set; whole-number scores."""
        spans = [(s, e) for s in marks for e in marks
                 if s.kind != "end" and s.t < e.t and lo <= e.end_frame - s.start_frame <= hi]
        found = []

        def extend(chosen):
            if chosen:
                titles = {f["title"] for s, _ in chosen if (f := shorts_at[float(s.start_frame)]).get("vi")}
                score = sum((10 * RANK[s.kind] + 3 * RANK[e.kind]) * hi + e.end_frame - s.start_frame for s, e in chosen)
                last_first = [(e.end_frame, s.start_frame) for s, e in reversed(chosen)]
                found.append(((-len(chosen), -len(titles), -score), last_first))
            if len(chosen) < count:
                for s, e in spans:
                    if not chosen or s.start_frame >= chosen[-1][1].end_frame:
                        extend([*chosen, (s, e)])

        extend([])
        if not found:
            return [], 0
        rank, last_first = min(found)
        return [(s, e) for e, s in reversed(last_first)], sum(r == rank for r, _ in found)

    def test_a_short_needs_its_vietnamese_line(self):
        timeline = timeline_doc(10)
        doc = titled_scenes_doc(10, (0, 2))
        del doc["scenes"][0]["short_vi"]  # Part 0 has a title but no Tiếng Việt line: stage-upload refuses it
        chapters = chapter_starts(doc, timeline, "en")
        short_at = short_finder(doc, timeline, "en")
        wins = pick(self.marks(10, chapters), FPS, count=2, chapters=chapters, short_at=short_at)
        self.assertEqual([(w.chapter, w.short_title) for w in wins], [("Part 0", "Short 0"), ("Part 2", "Short 2")])
        problem = untitled_problem(wins, chapters, short_at, "en")
        self.assertIn("#1 at 0.00 s in chapter 'Part 0': short_title 'Short 0' but no short_vi", problem)
        self.assertIn("1 of 2 Shorts window(s)", problem)
        self.assertIn("(title and Vietnamese line): 'Part 2'", problem)

    def test_an_untitled_window_is_named_with_its_chapter(self):
        timeline, doc = timeline_doc(10), titled_scenes_doc(10, (2,))
        chapters = chapter_starts(doc, timeline, "en")
        short_at = short_finder(doc, timeline, "en")
        wins = pick(self.marks(10, chapters), FPS, count=2, chapters=chapters, short_at=short_at)
        self.assertEqual(len(wins), 2)  # still as many windows as fit; the titled one is among them
        self.assertEqual(sum(w.short_title == "Short 2" for w in wins), 1)
        problem = untitled_problem(wins, chapters, short_at, "en")
        bad = next(w for w in wins if not w.short_title)
        self.assertIn(f"chapter {bad.chapter!r}: no short_title (en)", problem)
        self.assertIn("(title and Vietnamese line): 'Part 2'", problem)
        self.assertIn("--allow-untitled", problem)
        # Whether titles are required: a short_title in any language turns it on; a lesson has none.
        self.assertTrue(has_short_titles(doc))
        vi_only = scenes_doc(10)
        vi_only["scenes"][0]["short_title"] = {"vi": "Chỉ tiếng Việt"}
        self.assertTrue(has_short_titles(vi_only))
        self.assertFalse(has_short_titles(scenes_doc(10)))
        self.assertFalse(has_short_titles(None))
        self.assertIsNone(short_finder(None, timeline, "en"))

    def test_names_ass_and_layout(self):
        self.assertEqual(short_name(Path("rag.en.mp4"), "en", 2), "rag-2.en.mp4")
        self.assertEqual(ass_time(61.234), "0:01:01.23")
        self.assertEqual(ass_text("a {b}\\c\nd"), "a (b)⧵c\\Nd")
        lay = layout(1080, 1920, 1920, 1080)
        self.assertEqual((lay.frame_w + 2 * lay.border, lay.frame_h % 2), (1080, 0))
        self.assertGreater(lay.header_y - lay.header_size, 0.15 * 1920)  # clear of the top bar
        two_rows = lay.subtitle_y + 2 * 1.3 * lay.subtitle_size
        self.assertLess(two_rows, 0.75 * 1920)  # clear of the title and buttons at the bottom
        self.assertGreaterEqual(lay.subtitle_size, 60)  # large

    def test_encode_turns_off_aac_noise_substitution(self):
        w = Window(start_frame=30, end_frame=1530, fps=30, start_kind="scene", end_kind="scene")
        cmd = encode_cmd(Path("v.mp4"), w, layout(1080, 1920, 1920, 1080), get_theme("light"), False, Path("o.mp4"),
                         ShortOptions())
        self.assertEqual(cmd[cmd.index("-aac_pns") + 1], "0", "issue 103: PNS adds bursts between L and R")

    def test_options_are_checked(self):
        for bad in ({"count": 0}, {"min_s": 70}, {"width": 1920, "height": 1080}, {"theme": "neon"}):
            with self.assertRaises(ValueError):
                ShortOptions(**bad)


ENCODED_REPORT = """[Parsed_loudnorm_0 @ 0x1]
{
	"input_i" : "%.2f",
	"input_tp" : "%.2f",
	"input_lra" : "3.00",
	"input_thresh" : "-24.00",
	"output_i" : "-14.00",
	"output_tp" : "-2.00",
	"output_lra" : "3.00",
	"output_thresh" : "-24.00",
	"normalization_type" : "dynamic",
	"target_offset" : "0.00"
}
"""


class CutPeakTest(unittest.TestCase):
    """``cut`` with ffmpeg replaced by a model: the encoded true peak follows loudnorm's target plus an overshoot."""

    def run_cut(self, first_tp: float, overshoot_db: float):
        calls = {"normalize": [], "encode": 0}
        state = {"tp": first_tp}
        w = Window(0, 50 * FPS, FPS, "chapter", "scene", chapter="Part 1")

        def normalize_mix(workdir, concat, samples, out_name, opts, true_peak_dbtp=TARGET_TRUE_PEAK_DBTP):
            calls["normalize"].append(true_peak_dbtp)
            if calls["normalize"][1:]:  # a correction pass: the next encode overshoots the new target
                state["tp"] = true_peak_dbtp + overshoot_db
            return {"status": "normalised", "target_lufs": TARGET_LUFS, "target_true_peak_dbtp": true_peak_dbtp,
                    "output_tp": true_peak_dbtp, "mode": "dynamic"}

        def run(cmd, cwd=None):
            if cmd[-1].endswith(".mp4"):  # the encode: write the clip it would write
                calls["encode"] += 1
                Path(cmd[-1]).write_bytes(b"mp4")
            return subprocess.CompletedProcess(cmd, 0, "", "")

        def measure_run(cmd, cwd=None):  # render._run, as fit_encoded_peak measures the encoded clip
            return subprocess.CompletedProcess(cmd, 0, "", ENCODED_REPORT % (TARGET_LUFS, state["tp"]))

        def measure_loudness(path, ffmpeg="ffmpeg"):
            return {"integrated_lufs": TARGET_LUFS, "true_peak_dbtp": state["tp"], "lra_lu": 3.0}

        with tempfile.TemporaryDirectory(prefix="shorts-peak-") as folder, \
                mock.patch.object(shorts, "_run", side_effect=run), \
                mock.patch("motion_studio.render._run", side_effect=measure_run), \
                mock.patch.object(shorts, "normalize_mix", side_effect=normalize_mix), \
                mock.patch.object(shorts, "activity", return_value=None), \
                mock.patch.object(shorts, "cues_from_lines", return_value=[Cue(1.0, 2.5, "Hello")]), \
                mock.patch.object(shorts, "count_video_frames", return_value=w.end_frame - w.start_frame), \
                mock.patch.object(shorts, "measure_loudness", side_effect=measure_loudness):
            out = Path(folder) / "demo-1.en.mp4"
            clip = shorts.cut(Path(folder) / "demo.en.mp4", w, [], out, get_theme(), (1920, 1080),
                              ShortOptions(preset="ultrafast"))
            self.assertEqual(out.read_bytes(), b"mp4")
        return clip, calls

    def test_an_encoded_overshoot_is_normalised_and_encoded_again(self):
        clip, calls = self.run_cut(-0.79, 1.21)  # the 24/12 render: -2.0 dBTP out of loudnorm, -0.79 after the encode
        lower = TARGET_TRUE_PEAK_DBTP - (-0.79 - ENCODED_PEAK_AIM_DBTP)
        self.assertEqual(len(calls["normalize"]), 2)
        self.assertAlmostEqual(calls["normalize"][1], lower, places=6)
        self.assertEqual(calls["encode"], 2)
        self.assertEqual(clip.loudness["peak_passes"], 1)
        self.assertAlmostEqual(clip.loudness["target_true_peak_dbtp"], lower, places=6)
        self.assertTrue(clip.loudness["encoded_ok"])
        self.assertLessEqual(clip.loudness["encoded_tp"], MAX_TRUE_PEAK_DBTP)
        self.assertTrue(clip.loudness_ok)
        self.assertEqual(clip.cues, 1)

    def test_a_clip_under_the_limit_gets_no_extra_pass(self):
        clip, calls = self.run_cut(-1.7, 1.0)
        self.assertEqual(calls["normalize"], [TARGET_TRUE_PEAK_DBTP])
        self.assertEqual(calls["encode"], 1)
        self.assertEqual(clip.loudness["peak_passes"], 0)
        self.assertEqual(clip.loudness["target_true_peak_dbtp"], TARGET_TRUE_PEAK_DBTP)
        self.assertEqual(clip.loudness["encoded_tp"], -1.7)
        self.assertTrue(clip.loudness["encoded_ok"])
        self.assertTrue(clip.loudness_ok)


@unittest.skipUnless(has_libass(), "ffmpeg with libass is not installed")
class CutTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="shorts-test-"))
        self.job = self.tmp / "demo"
        self.job.mkdir()
        (self.job / workdir.JOB_MARKER).touch()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def probe(self, path: Path) -> dict:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration",
                              "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
        return {s["codec_type"]: s for s in json.loads(out)["streams"]}

    def test_cuts_three_shorts_into_the_job(self):
        video = make_video(self.job, 10)
        opts = ShortOptions(width=270, height=480, preset="ultrafast")
        result = make_shorts(video, "en", scenes_doc(10), opts)
        self.assertTrue(result.ok, result.json())
        self.assertEqual(len(result.clips), 3)
        for clip in result.clips:
            self.assertEqual(clip.path.parent, self.job / "shorts")
            streams = self.probe(clip.path)
            self.assertEqual((streams["video"]["width"], streams["video"]["height"]), (270, 480))
            seconds = float(streams["video"]["duration"])
            self.assertTrue(45 <= seconds <= 60, seconds)
            self.assertAlmostEqual(float(streams["audio"]["duration"]), seconds, delta=0.05)
            self.assertEqual(count_video_frames(clip.path), clip.window.end_frame - clip.window.start_frame)
            self.assertLessEqual(abs(clip.measured["integrated_lufs"] - TARGET_LUFS), LUFS_TOLERANCE)
            self.assertLessEqual(clip.measured["true_peak_dbtp"], MAX_TRUE_PEAK_DBTP)
            cues = parse_srt(clip.path.with_suffix(".srt").read_text(encoding="utf-8"))
            self.assertTrue(cues)
            self.assertTrue(all(0 <= c.start_s < c.end_s <= seconds + 0.01 for c in cues))
            self.assertTrue(all(len(row) <= 20 for c in cues for row in c.text.split("\n")))
            # Every cue starts with speech: at most a frame or two before the tone of its line in the clip.
            starts = [a - clip.window.start_s for _, a, _ in line_spans(10)]
            self.assertTrue(any(abs(cues[0].start_s - s) < 0.1 for s in starts), cues[0])
        report = json.loads(result.report.read_text(encoding="utf-8"))
        self.assertEqual((report["wanted"], report["found"]), (3, 3))
        self.assertEqual(set(workdir.final_videos(self.job)) - {"demo.en.mp4"},
                         {f"shorts/demo-{i}.en.mp4" for i in (1, 2, 3)})  # so clean --after-upload covers them

    def test_untitled_windows_are_refused_unless_allowed(self):
        video = make_video(self.job, 10)
        (self.job / "scenes.json").write_text(json.dumps(titled_scenes_doc(10, (2,))), encoding="utf-8")
        (self.job / "shorts").mkdir()
        (self.job / "shorts" / "demo-1.en.mp4").write_bytes(b"old")  # an earlier cut stays when the new one is refused
        with self.assertRaises(ShortsError) as caught:
            make_shorts(video, "en", titled_scenes_doc(10, (2,)), ShortOptions(count=2, preset="ultrafast"))
        self.assertIn("no short_title", str(caught.exception))
        self.assertEqual((self.job / "shorts" / "demo-1.en.mp4").read_bytes(), b"old")
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["shorts", str(video), "--count", "2", "--dry-run"])
        self.assertEqual(code, 1, err.getvalue())
        self.assertIn("short_title 'Short 2', short_vi", out.getvalue())  # the dry run still prints the windows
        self.assertIn("no short_title", out.getvalue())
        self.assertIn("FAIL 1 of 2 Shorts window(s)", err.getvalue())
        self.assertIn("'Part 2'", err.getvalue())
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["shorts", str(video), "--count", "2", "--dry-run", "--allow-untitled"])
        self.assertEqual(code, 0, err.getvalue())
        self.assertIn("NOTE 1 of 2 Shorts window(s)", err.getvalue())
        self.assertEqual(out.getvalue().count("OK   demo-"), 2)
        result = make_shorts(video, "en", titled_scenes_doc(10, (2,)),
                             ShortOptions(count=2, allow_untitled=True), dry_run=True)
        self.assertEqual(len(result.clips), 2)
        self.assertIsNotNone(result.untitled)

    def test_a_dry_run_reports_every_failure(self):
        video = make_video(self.job, 4)  # 80 s: one window fits, and it has no Short line
        (self.job / "scenes.json").write_text(json.dumps(titled_scenes_doc(4, (1,))), encoding="utf-8")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = cli.main(["shorts", str(video), "--count", "2", "--dry-run"])
        self.assertEqual(code, 1)
        self.assertIn("FAIL 1 of 1 Shorts window(s)", err.getvalue())
        self.assertIn("FAIL only 1 of 2 Shorts windows", err.getvalue())

    def test_titles_are_required_by_the_job_not_only_by_the_scenes(self):
        video = make_video(self.job, 10)
        (self.job / "scenes.json").write_text(json.dumps(scenes_doc(10)), encoding="utf-8")  # no Short line at all
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(cli.main(["shorts", str(video), "--count", "2", "--dry-run"]), 0)  # a lesson
        self.assertIn("NOTE the scenes give no short_title", err.getvalue())
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = cli.main(["shorts", str(video), "--count", "2", "--dry-run", "--require-short-titles"])
        self.assertEqual(code, 1)
        self.assertIn("FAIL 2 of 2 Shorts window(s)", err.getvalue())
        self.assertIn("Vietnamese line): none", err.getvalue())
        (self.job / "explainer").mkdir()
        (self.job / "explainer" / "topic.json").write_text("{}", encoding="utf-8")  # an explainer job
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            self.assertEqual(cli.main(["shorts", str(video), "--count", "2", "--dry-run"]), 1)
        self.assertIn("FAIL 2 of 2 Shorts window(s)", err.getvalue())
        # A render in another language than the Short lines: they exist, so the guard is on.
        vi_only = scenes_doc(10)
        vi_only["languages"] = ["en", "vi"]
        for scene in vi_only["scenes"]:
            for key in ("narration", "chapter"):
                if key in scene:
                    scene[key]["vi"] = scene[key]["en"]
            scene["visual"]["text"]["vi"] = "x"
        vi_only["title"]["vi"] = "Demo"
        vi_only["scenes"][0]["short_title"] = {"vi": "Chỉ tiếng Việt", "en": "Only for VI"}
        vi_only["scenes"][0]["short_title"].pop("en")
        result = make_shorts(video, "en", vi_only, ShortOptions(count=2), dry_run=True)
        self.assertIn("no short_title (en)", result.untitled)

    @below_floor
    def test_a_cut_with_allow_untitled_says_so(self):
        video = make_video(self.job, 6)  # 120 s: two windows, one in Part 1 with its Short line
        (self.job / "scenes.json").write_text(json.dumps(titled_scenes_doc(6, (1,))), encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["shorts", str(video), "--count", "2", "--preset", "ultrafast", "--allow-untitled"])
        self.assertEqual(code, 0, err.getvalue())
        self.assertIn("NOTE 1 of 2 Shorts window(s)", err.getvalue())
        self.assertEqual(sorted(p.name for p in (self.job / "shorts").glob("*.mp4")), ["demo-1.en.mp4", "demo-2.en.mp4"])
        report = json.loads((self.job / "shorts" / "demo.en.shorts.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(str(c["short_title"]) for c in report["clips"]), ["None", "Short 1"])

    @below_floor
    def test_short_video_is_reported_and_not_padded(self):
        video = make_video(self.job, 4)
        (self.job / "shorts").mkdir()
        (self.job / "shorts" / "demo-3.en.mp4").write_bytes(b"old")  # from an earlier, longer cut
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["shorts", str(video), "--preset", "ultrafast"])
        self.assertEqual(code, 1)
        self.assertIn("only 1 of 3 Shorts windows", err.getvalue())
        self.assertEqual(sorted(p.name for p in (self.job / "shorts").glob("*.mp4")), ["demo-1.en.mp4"])

    @below_floor
    def test_cli_refusals(self):
        video = make_video(self.job, 3)
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            self.assertEqual(cli.main(["shorts", str(self.job / "demo.en.burned.mp4")]), 1)
            video.with_suffix(".timeline.json").unlink()
            self.assertEqual(cli.main(["shorts", str(video), "--dry-run"]), 1)
            self.assertEqual(cli.main(["shorts", str(self.job / "noname.mp4")]), 2)
        self.assertIn("burned in", err.getvalue())
        self.assertIn("demo.en.timeline.json", err.getvalue())


if __name__ == "__main__":
    unittest.main()
