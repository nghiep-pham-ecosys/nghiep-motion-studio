"""A marked thinking pause (issue 157), from the talk file to the render: synthetic lines, the mock voice, tiny frames."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import explainer as E, linecheck, shorts  # noqa: E402
from motion_studio.narrate import line_timeline, narrate, save_scenes, timing_path  # noqa: E402
from motion_studio.pipeline import planned_seconds  # noqa: E402
from motion_studio.reads import bad_reads  # noqa: E402
from motion_studio.render import RenderOptions, ffmpeg_available, render  # noqa: E402
from motion_studio.schema import load  # noqa: E402
from motion_studio.subtitles import activity, cues_from_lines  # noqa: E402
from motion_studio.tts.base import read_wav, write_wav  # noqa: E402
from motion_studio.tts.mock import MockTTS  # noqa: E402

HAVE_FFMPEG = ffmpeg_available()
REQUIRE_FFMPEG = os.environ.get("MOTION_STUDIO_REQUIRE_FFMPEG") == "1"
PAUSE_S = 6.0
GAP_S, TAIL_S = 0.25, 0.5  # after a line with and without a pause

NOTES = """---
series: example
title: Example Co queues
date: 2026-12-28
---

A queue holds work until a worker takes it.
"""
MARKED = """Job: en-example-pause
Lang: en
Narrator: Example Host | host.png

## The question
[points Queue | a queue holds work | a worker takes it]
Host: A queue holds work. Why? [pause 6]
Host: A worker takes it later.

## The answer
[points Answer | the worker is slow]
Host: The worker is slow.
"""
PLAIN = MARKED.replace(" [pause 6]", "")


def without_pauses(doc: dict) -> dict:
    out = json.loads(json.dumps(doc))
    for scene in out["scenes"]:
        scene["visual"].pop("pause", None)
    return out


class Job:
    """One narrated talk, built, voiced by the mock engine and (``render``) rendered at 64x36, 10 fps."""

    def __init__(self, base: Path, name: str, talk: str) -> None:
        unit = base / f"{name}-unit"
        unit.mkdir()
        (unit / "notes.md").write_text(NOTES, encoding="utf-8")
        (unit / "u.talk.md").write_text(talk, encoding="utf-8")
        shutil.copy2(base / "host.png", unit / "host.png")
        self.folder, self.name = base / name, name
        self.scenes_file = E.write_source(unit / "notes.md", unit / "u.talk.md", self.folder).scenes
        self.built = json.loads(self.scenes_file.read_text(encoding="utf-8"))
        small = {**self.built, "output": {"width": 64, "height": 36, "fps": 10}}
        self.scenes_file.write_text(json.dumps(small), encoding="utf-8")
        self.voice()

    def voice(self) -> None:
        scenes = load(self.scenes_file)
        self.narration = narrate(scenes, "en", MockTTS(), "tone-220")
        self.scenes = save_scenes(scenes, self.scenes_file, "en")
        self.timing = json.loads(timing_path(self.folder, "en").read_text(encoding="utf-8"))

    def voices(self) -> dict[str, bytes]:
        return {p.name: p.read_bytes() for p in sorted((self.folder / "audio" / "tts").rglob("*.wav"))}

    def render(self) -> None:
        self.video = self.folder / f"{self.name}.en.mp4"
        result = render(self.scenes, "en", self.video, RenderOptions(preset="ultrafast", crf=40, jobs=1))
        self.timeline = json.loads(result.timeline_json())
        self.lines = line_timeline(self.timing, self.timeline)


@unittest.skipUnless(HAVE_FFMPEG or REQUIRE_FFMPEG, "ffmpeg is not installed")
class PausedCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.base = Path(tmp.name)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=64x64:d=1",
                        "-frames:v", "1", str(cls.base / "host.png")], check=True)
        cls.marked, cls.plain = Job(cls.base, "marked", MARKED), Job(cls.base, "plain", PLAIN)
        cls.marked.render()
        cls.plain.render()

    def test_the_mark_changes_only_the_pause_field(self) -> None:
        self.assertEqual([s["visual"].get("pause") for s in self.marked.built["scenes"]],
                         [None, {"add_s": PAUSE_S}, None, None])
        # panel states, camera shares, chapters and spoken text are those of the talk without the mark
        self.assertEqual(without_pauses(self.marked.built), self.plain.built)

    def test_the_voice_files_and_their_cache_keys_are_the_same(self) -> None:
        self.assertEqual(self.marked.voices(), self.plain.voices())
        self.assertEqual(self.marked.timing, self.plain.timing)

    def test_a_talk_without_a_mark_keeps_narration_plus_tail(self) -> None:
        for scene, voiced in zip(self.plain.timeline["scenes"], self.plain.timing["scenes"]):
            self.assertAlmostEqual(scene["duration_s"], max(1.0, voiced["duration_s"] + TAIL_S), delta=0.11)

    def test_everything_after_the_pause_moves_by_the_same_time(self) -> None:
        a, b = self.marked, self.plain
        shift = a.timeline["duration_s"] - b.timeline["duration_s"]
        spoken = a.timing["scenes"][1]["duration_s"]
        self.assertAlmostEqual(a.timeline["scenes"][1]["duration_s"], spoken + GAP_S + PAUSE_S, delta=0.11)
        self.assertAlmostEqual(planned_seconds(a.scenes, "en") - planned_seconds(b.scenes, "en"), shift, delta=0.11)
        for k, (x, y) in enumerate(zip(a.timeline["scenes"], b.timeline["scenes"])):
            self.assertAlmostEqual(x["start_s"] - y["start_s"], shift if k > 1 else 0.0, places=3)
        chapters = [shorts.chapter_starts(j.scenes.doc, j.timeline, "en") for j in (a, b)]
        self.assertEqual([t for _, t in chapters[0]], ["The question", "The answer"])
        self.assertAlmostEqual(chapters[0][1][0] - chapters[1][1][0], shift, places=3)

        heard = activity(a.video)  # the rendered sound itself
        cues = cues_from_lines(a.lines, act=heard)
        self.assertEqual([c.text for c in cues], [ln["text"] for ln in a.lines])
        for cue, line in zip(cues, a.lines):
            self.assertAlmostEqual(cue.start_s, line["start_s"], delta=0.08)
        why, after = a.lines[1], a.lines[2]
        self.assertGreater(after["start_s"] - why["end_s"], PAUSE_S)
        self.assertLess(cues[1].end_s, why["end_s"] + 1.0)  # the subtitle does not stay up for the pause
        self.assertFalse(any(heard.voiced[int((why["end_s"] + 0.1) / heard.frame_s):
                                          int((after["start_s"] - 0.1) / heard.frame_s)]))

    def test_shorts_cuts_beside_the_pause_stay_next_to_the_speech(self) -> None:
        a = self.marked
        duration, fps = a.timeline["duration_s"], a.timeline["fps"]
        chapters = shorts.chapter_starts(a.scenes.doc, a.timeline, "en")
        marks = shorts.place(shorts.candidates(a.timeline, chapters, a.lines), activity(a.video), fps, duration)
        why, after = a.lines[1], a.lines[2]
        beside = [m for m in marks if why["end_s"] < m.t <= after["start_s"]]
        self.assertTrue(beside)
        for mark in beside:  # a clip that ends here leaves the pause out; one that starts here starts at the answer
            self.assertAlmostEqual(mark.end_frame / fps, why["end_s"] + shorts.TAIL_S, delta=0.15)
            self.assertAlmostEqual(mark.start_frame / fps, after["start_s"] - shorts.LEAD_S, delta=0.15)

    def test_a_marked_pause_passes_the_line_checks_and_the_same_silence_unmarked_fails(self) -> None:
        said = []
        self.assertEqual(bad_reads(self.marked.lines, [ln["text"] for ln in self.marked.lines]), [])
        self.assertEqual((linecheck.trim_job(self.marked.folder, said.append), said), (0, []))

        padded = Job(self.base, "padded", PLAIN)  # the silence put into the cached voice line by hand
        rel = padded.timing["scenes"][1]["lines"][0]["file"]
        samples, rate = read_wav(padded.folder / rel)
        write_wav(padded.folder / rel, samples + type(samples)("h", bytes(2 * int(PAUSE_S * rate))), rate)
        padded.voice()
        self.assertEqual(padded.narration.synthesized, 0)
        lines = line_timeline(padded.timing, {"scenes": [{"id": s["id"], "start_s": 0.0} for s in padded.timing["scenes"]]})
        bad = bad_reads(lines, [ln["text"] for ln in lines])
        self.assertEqual([(b["text"], b["reasons"]) for b in bad], [("Why?", ["too long"])])
        self.assertEqual(linecheck.trim_job(padded.folder, said.append), 1)
        self.assertRegex(said[0], re.escape(Path(rel).name) + ": tail")


if __name__ == "__main__":
    unittest.main()
