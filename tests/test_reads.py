"""Tests for the lines read twice or far too long (issue 138). Synthetic lines only, no model."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from motion_studio.gate import check_reads, run_drift  # noqa: E402
from motion_studio.reads import bad_reads, expected_s, heard_by_line, holds_twice  # noqa: E402
from motion_studio.subtitles import Word  # noqa: E402


def line(text, length, start=0.0, scene="a"):
    return {"scene": scene, "text": text, "start_s": start, "end_s": start + length}


def spoken(text, start, step=0.3):
    return [Word(start + i * step, start + (i + 1) * step, w) for i, w in enumerate(text.split())]


class HoldsTwiceTest(unittest.TestCase):
    def test_a_second_copy_is_found(self):
        for text, heard in (("First, the pump.", "First the pump, first the pump."),
                            ("The lockfile is fine.", "The lock file is fine. The lock file is fine."),
                            ("The cache was never empty.", "The cash was never empty, the cache was never empty."),
                            ("Acme waits.", "Acme waits. Acme waits. Acme waits."),
                            ("Máy bơm chạy.", "Máy bơm chạy, máy bơm chạy.")):
            with self.subTest(text=text):
                self.assertTrue(holds_twice(text, heard))

    def test_one_reading_is_not(self):
        for text, heard in (("It cost 8192 dollars.", "It cost eight thousand one hundred and ninety two dollars."),
                            ("403.", "four oh three"),
                            ("17 and 17.", "seventeen and seventeen"),
                            ("Again and again.", "Again and again."),
                            ("No, no, no, no.", "No, no, no, no."),
                            ("The pump is on, the pump is off.", "The pump is on, the pump is off."),
                            ("The pump has the answer.", "The pump has the answer. The answer."),
                            ("Acme waits.", ""), ("...", "well well")):
            with self.subTest(text=text):
                self.assertFalse(holds_twice(text, heard))


class BadReadsTest(unittest.TestCase):
    def test_only_the_failing_lines_are_listed(self):
        lines = [line("Acme makes rockets.", 1.6), line("First, the pump.", 3.2, 2.0),
                 line("It works.", 9.0, 6.0, "b"), line("Acme makes rockets.", 1.6, 16.0, "b")]
        bad = bad_reads(lines, ["Acme makes rockets.", "First the pump, first the pump.", "It works.",
                                "Acme makes rockets."])
        self.assertEqual([(b["id"], b["reasons"]) for b in bad], [("a/1", ["read twice"]), ("b/0", ["too long"])])

    def test_a_dropped_second_copy_is_still_too_long(self):
        self.assertEqual(bad_reads([line("First, the pump.", 4.9)], ["First, the pump."])[0]["reasons"], ["too long"])

    def test_spelled_out_text_and_slow_short_lines_pass(self):
        lines = [line("14 times gives 16384.", 4.0), line("Yes,", 1.6), line("The API uses AWS SSM.", 3.4)]
        self.assertEqual(bad_reads(lines, ["14 times gives 16,384.", "Yes", "The API uses AWS SSM."]), [])
        self.assertGreater(expected_s("16384"), expected_s("small"))

    def test_a_phrase_repeated_on_purpose_passes(self):
        text = "It depends on the pump."
        lines = [line(text, 2.0, 0.0), line(text, 2.0, 2.3), line(text, 3.0, 4.6)]
        self.assertEqual(bad_reads(lines, [text] * 3), [])
        self.assertEqual(bad_reads(lines, [text, f"{text} {text}", text]), [])  # too short to hold two readings
        self.assertEqual(bad_reads(lines, [text, "", f"{text} {text}"]), [])  # the neighbour's words, timed late
        self.assertEqual([b["id"] for b in bad_reads(lines, [text, text, f"{text} {text}"])], ["a/2"])

    def test_counts_must_agree(self):
        with self.assertRaises(ValueError):
            bad_reads([line("Acme waits.", 1.0)], [])


class GateReadsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.video = Path(tmp.name) / "demo.en.mp4"
        self.video.write_bytes(b"")
        self.video.with_suffix(".srt").write_text(
            "1\n00:00:00,000 --> 00:00:01,600\nAcme makes rockets.\n\n"
            "2\n00:00:02,000 --> 00:00:05,200\nFirst, the pump.\n", encoding="utf-8")
        self.video.with_suffix(".lines.json").write_text(
            json.dumps([line("Acme makes rockets.", 1.6), line("First, the pump.", 3.2, 2.0, "b")]), encoding="utf-8")

    def measure(self, second):
        words = spoken("Acme makes rockets.", 0.1) + spoken(second, 2.1)
        run_drift(self.video, "en", lambda _v, _l: words, "base")

    def test_the_drift_words_are_reused(self):
        self.measure("First, the pump.")
        self.assertTrue(check_reads(self.video).ok, check_reads(self.video).summary)
        self.measure("First, the pump, first, the pump.")
        result = check_reads(self.video)
        self.assertFalse(result.ok)
        self.assertEqual([b["id"] for b in result.details["bad"]], ["b/0"])
        self.assertIn("b/0 at 2.0 s (read twice", result.summary)

    def test_missing_or_stale_input_fails(self):
        self.assertIn("no heard words", check_reads(self.video).summary)
        self.measure("First, the pump.")
        os.utime(self.video.with_suffix(".drift.json"), (1, 1))
        self.assertIn("does not belong", check_reads(self.video).summary)
        self.video.with_suffix(".lines.json").unlink()
        self.assertIn("no demo.en.lines.json", check_reads(self.video).summary)

    def test_words_go_to_the_nearest_line(self):
        lines = [line("One.", 1.0), line("Two.", 1.0, 2.0)]
        self.assertEqual(heard_by_line(lines, [Word(1.0, 1.2, " One."), Word(1.7, 1.9, " Two.")]), ["One.", "Two."])
        self.assertEqual(heard_by_line([], [Word(0, 1, "x")]), [])


if __name__ == "__main__":
    unittest.main()
