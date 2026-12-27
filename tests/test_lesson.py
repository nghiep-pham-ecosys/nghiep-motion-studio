"""Tests for the lesson parser, the scene builder (parts, roles, pauses) and the lesson outputs. Synthetic data only."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from motion_studio import lesson as L  # noqa: E402
from motion_studio.gate import narration_hash  # noqa: E402
from motion_studio.narrate import narrate  # noqa: E402
from motion_studio.pipeline import load_topic, load_voices, resolve_cast  # noqa: E402
from motion_studio.schema import from_dict  # noqa: E402
from motion_studio.tts.mock import MockTTS  # noqa: E402
from motion_studio.visuals.dialogue import hold_seconds  # noqa: E402
from motion_studio.voice_mix import VoiceChoice  # noqa: E402
from test_tts import SeededTTS  # noqa: E402

LESSON = """# Lesson 2030-01-02: a test lesson, from the post "Acme ships a widget"

### (a) Words

| Word | Meaning | Example |
| --- | --- | --- |
| widget | món đồ nhỏ | Acme ships a widget. |
| gadget | thiết bị | The gadget is new. |

### (b) Script

`/` short, `//` long, **bold** = stress.

> Every day / Acme ships **one widget**. //
>
> It is small, / and it works. // Customers like it

**Hard words:** *widget* /ˈwɪdʒ.ɪt/ · end**ed**.

### (c) Model answer

Question: *"How do you ship a widget?"* Frame: **cách làm → đánh đổi**.

> **Approach:** I test it first. Then I ship it.
>
> **Trade-off:** Tests cost time.

Follow-up: *"How do you know it works?"* → gợi ý: đo lỗi; hỏi khách hàng.

### (d) IELTS Speaking

Band 7 notes in Vietnamese.

**Part 1** (short answers)

> **Q: Do you like widgets?**
> Yes, I do. They are useful.
>
> **Q: Why?**
> Because they save time.

**Part 2** — cue card

*Describe a widget you use. You should say: what it is, and why you like it.*

> I'd like to talk about a widget.
>
> It is small. I use it every day.

**Part 3** (discussion)

> **Q: Will widgets change work?**
> I think so. They already do.

**Useful phrases:** to my surprise · it saves time · every day

### (e) IELTS Writing

*Prompt:* **Some people think widgets make work easier. To what extent do you agree?**

> Widgets are everywhere. Many people use them.
>
> In conclusion, widgets help.

**Why band 7:**

- **Task Response:** rõ quan điểm.
- Muốn lên band 8: ví dụ cụ thể hơn.
"""


def build(text: str = LESSON) -> tuple[L.Lesson, dict]:
    lesson = L.parse_lesson(text)
    return lesson, L.build_scenes(lesson)


def scenes_of(doc: dict, part: str) -> list[dict]:
    return [s for s in doc["scenes"] if s["id"].startswith(part + "-") and not s["id"].startswith(part + "-again")]


class ParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.lesson = L.parse_lesson(LESSON)

    def test_header_and_source(self) -> None:
        self.assertEqual(self.lesson.date, "2030-01-02")
        self.assertEqual(self.lesson.source, "Acme ships a widget")

    def test_words_table(self) -> None:
        self.assertEqual([w.term for w in self.lesson.words], ["widget", "gadget"])
        self.assertEqual(self.lesson.words[0].gloss, "món đồ nhỏ")
        self.assertEqual(self.lesson.words[1].example, "The gadget is new.")

    def test_pause_marks_and_bold(self) -> None:
        first, second = self.lesson.script
        self.assertEqual([(p.text, p.mark) for p in first],
                         [("Every day", "/"), ("Acme ships **one widget**.", "//")])
        self.assertEqual([p.mark for p in second], ["/", "//", "//"])  # a paragraph without a final mark ends long
        self.assertEqual(second[-1].text, "Customers like it")
        self.assertEqual(L.plain(first[1].text), "Acme ships one widget.")

    def test_script_notes(self) -> None:
        self.assertEqual(self.lesson.script_notes[0][0], "Hard words")

    def test_model_answer_and_follow_up(self) -> None:
        self.assertEqual(self.lesson.question, "How do you ship a widget?")
        self.assertEqual(self.lesson.frame, ["cách làm", "đánh đổi"])
        self.assertEqual(self.lesson.answer, [("Approach", "I test it first. Then I ship it."),
                                              ("Trade-off", "Tests cost time.")])
        self.assertEqual(self.lesson.follow_up, "How do you know it works?")
        self.assertEqual(self.lesson.hint, "đo lỗi; hỏi khách hàng.")

    def test_ielts_speaking(self) -> None:
        self.assertEqual([qa.question for qa in self.lesson.part1], ["Do you like widgets?", "Why?"])
        self.assertEqual(self.lesson.part1[0].answer, "Yes, I do. They are useful.")
        self.assertTrue(self.lesson.cue_card.startswith("Describe a widget you use."))
        self.assertEqual(self.lesson.part2, ["I'd like to talk about a widget.", "It is small. I use it every day."])
        self.assertEqual(self.lesson.part3[0].answer, "I think so. They already do.")
        self.assertEqual(self.lesson.phrases, ["to my surprise", "it saves time", "every day"])

    def test_essay(self) -> None:
        self.assertTrue(self.lesson.prompt.startswith("Some people think widgets"))
        self.assertEqual(self.lesson.essay, ["Widgets are everywhere. Many people use them.", "In conclusion, widgets help."])
        self.assertEqual(self.lesson.essay_notes, [("Task Response", "rõ quan điểm."), ("", "Muốn lên band 8: ví dụ cụ thể hơn.")])

    def test_missing_section_is_named(self) -> None:
        with self.assertRaisesRegex(L.LessonError, r"\(e\)"):
            L.parse_lesson(LESSON.split("### (e)")[0])

    def test_bad_words_row(self) -> None:
        with self.assertRaisesRegex(L.LessonError, "3 cells"):
            L.parse_lesson(LESSON.replace("| gadget | thiết bị | The gadget is new. |", "| gadget | thiết bị |"))

    def test_translations_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.vi.tsv"
            path.write_text("# comment\nAcme ships a widget.\tAcme giao một món đồ.\n", encoding="utf-8")
            self.assertEqual(L.read_translations(path), {"Acme ships a widget.": "Acme giao một món đồ."})
            path.write_text("no tab here\n", encoding="utf-8")
            with self.assertRaises(L.LessonError):
                L.read_translations(path)


class SampleLineTests(unittest.TestCase):
    """What the examiner says about the speaking sample (``**Sample:** ...`` in section (d))."""

    def spoken(self, text: str) -> tuple[L.Lesson, str]:
        lesson = L.parse_lesson(text)
        scenes = L.build_scenes(lesson)["scenes"]
        return lesson, next(s["narration"]["en"] for s in scenes if s["id"] == "speaking-line-1")

    def test_default_line(self) -> None:
        self.assertTrue(self.spoken(LESSON)[1].endswith("is the candidate. This is a band 7 sample."))

    def test_own_line_is_spoken_and_not_a_note(self) -> None:
        text = LESSON.replace("**Part 1**", "**Sample:** This sample aims at band 7.\n\n**Part 1**", 1)
        lesson, line = self.spoken(text)
        self.assertTrue(line.endswith("is the candidate. This sample aims at band 7."))
        self.assertNotIn("Sample", lesson.speaking_notes)


class OpeningTests(unittest.TestCase):
    """``Title:``, ``Open:`` and ``**Scene:**``: the situation first, then a short intro."""

    OWN = LESSON.replace("### (a)", "Title: Say No to a Widget\nOpen:\n- Minh: No widget. Sorry.\n"
                         "- Lan: Try this. We can ship it on Friday.\n\n### (a)", 1).replace(
                             "Follow-up:", "**Scene:** Now a call with a customer.\n\nFollow-up:", 1)

    def test_without_the_fields_nothing_changes(self) -> None:
        lesson, doc = build()
        self.assertEqual((lesson.video_title, lesson.opening, lesson.scene_line), ("", [], ""))
        self.assertTrue(doc["title"]["en"].startswith("English for engineers: "))
        self.assertTrue(doc["scenes"][0]["narration"]["en"].startswith("Hello, and welcome"))

    def test_the_situation_plays_before_the_intro(self) -> None:
        _, doc = build(self.OWN)
        lines = [s["narration"]["en"] for s in doc["scenes"]]
        self.assertEqual(doc["title"]["en"], "Say No to a Widget")
        self.assertEqual(lines[:2], ["No widget. Sorry.", "Try this. We can ship it on Friday."])
        self.assertEqual([s["visual"]["talk"] for s in doc["scenes"][:2]], ["him", "her"])
        self.assertEqual(doc["scenes"][0]["chapter"]["en"], "Intro")
        self.assertFalse(any("welcome" in line for line in lines))
        self.assertFalse(any(" AI" in line for line in lines))  # no spoken AI line (decided 2026-12-23)
        self.assertEqual(lines[-2:], ["That's all for today. See you in the next lesson.", "Bye, and keep practising."])
        self.assertIn("Now a call with a customer.", lines)
        self.assertFalse(any("job interview" in line for line in lines))

    def refused(self, message: str, *edits: tuple[str, str]) -> None:
        text = self.OWN
        for old, new in edits:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        with self.assertRaisesRegex(L.LessonError, message):
            L.parse_lesson(text)

    def test_blank_lines_in_the_opening_are_fine(self) -> None:
        want = L.parse_lesson(self.OWN).opening
        for old, new in (("Open:\n", "Open:\n\n"), ("- Lan: Try", "\n- Lan: Try")):
            self.assertEqual(L.parse_lesson(self.OWN.replace(old, new, 1)).opening, want)

    def test_the_next_header_field_ends_the_opening(self) -> None:
        lesson = L.parse_lesson(self.OWN.replace("### (a)", "Hook: One widget.\nBullets:\n- A widget\n\n### (a)", 1))
        self.assertEqual(len(lesson.opening), 2)
        self.assertEqual(lesson.copy["bullets"], ["A widget"])

    def test_an_opening_line_of_nobody_is_refused(self) -> None:
        self.refused("Open: write '- Lan", ("- Minh: No widget", "- Bob: No widget"))

    def test_an_opening_on_one_line_is_refused(self) -> None:
        self.refused("Open: write it once", ("Open:\n- Minh:", "Open: Minh:"))

    def test_an_opening_without_lines_is_refused(self) -> None:
        self.refused("Open: no lines", ("- Minh: No widget. Sorry.\n", ""),
                     ("- Lan: Try this. We can ship it on Friday.\n", ""))

    def test_a_second_opening_is_refused(self) -> None:
        self.refused("Open: write it once", ("- Lan: Try", "Open:\n- Lan: Try"))

    def test_a_small_letter_is_refused(self) -> None:
        self.refused("capital letter", ("Open:", "open:"))
        self.refused("capital letter", ("Title:", "title:"))

    def test_a_title_between_the_opening_lines_is_refused(self) -> None:
        self.refused("outside 'Open:'", ("Title: Say No to a Widget\n", ""),
                     ("- Lan: Try", "Title: Say No\n- Lan: Try"))

    def test_an_empty_title_is_refused(self) -> None:
        self.refused("Title: write it once", ("Title: Say No to a Widget", "Title:"))

    def test_a_second_title_is_refused(self) -> None:
        self.refused("Title: write it once", ("Title: Say No", "Title: One\nTitle: Say No"))

    def test_a_long_title_is_refused(self) -> None:
        self.refused("at most 100", ("Say No to a Widget", "x" * 101))

    def test_an_empty_scene_is_refused(self) -> None:
        self.refused("outside the quote", ("**Scene:** Now a call with a customer.", "**Scene:**"))

    def test_a_small_letter_scene_is_refused(self) -> None:
        self.refused("outside the quote", ("**Scene:**", "**scene:**"))

    def test_a_scene_inside_the_quote_is_refused(self) -> None:
        self.refused("outside the quote", ("**Scene:**", "> **Scene:**"))
        self.refused("outside the quote", ("> **Approach:**", "> **Scene:** A call.\n>\n> **Approach:**"))


class BuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.lesson, self.doc = build()

    def test_valid_scenes_with_ten_parts_in_order(self) -> None:
        chapters = [s["chapter"]["en"] for s in self.doc["scenes"] if "chapter" in s]
        self.assertEqual(chapters, [c for _, c, _ in L.PARTS])
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "characters").mkdir()
            for name in L.CHARACTER_FILES:
                (base / "characters" / name).write_text((ROOT / "samples" / "characters" / name).read_text())
            from_dict(self.doc, base)  # schema + files

    def test_every_scene_names_a_character_voice_never_the_clone(self) -> None:
        speakers = self.doc["speakers"]
        for scene in self.doc["scenes"]:
            self.assertIn(scene["speaker"], speakers)
            self.assertEqual(scene["visual"]["talk"], scene["speaker"].split("-")[0])
            self.assertNotIn("label", scene["visual"])  # no AI chip (decided 2026-12-23)
            self.assertNotIn("badge", scene["visual"])
        voices = {v["en"]["voice"] for v in speakers.values()}
        self.assertEqual(voices, {"af_heart", "am_michael", "af_heart@0.8", "am_michael@0.8"})
        self.assertTrue(all(v["en"]["engine"] == "kokoro" for v in speakers.values()))

    def test_roles_match_the_look(self) -> None:
        d = self.doc
        talk = lambda part, tag: {s["visual"]["talk"] for s in scenes_of(d, part) if f"-{tag}-" in s["id"]}  # noqa: E731
        self.assertEqual(talk("words", "word"), {"her"})  # she teaches
        self.assertEqual(talk("words", "repeat"), {"him"})  # he repeats
        self.assertEqual(talk("recap", "word"), {"her"})
        self.assertEqual(talk("recap", "repeat"), {"him"})
        self.assertEqual(talk("listen", "sentence"), {"him"})  # his story
        self.assertEqual(talk("shadowing", "phrase"), {"him"})
        self.assertEqual(talk("answer", "question"), {"her"})  # she interviews
        self.assertEqual(talk("answer", "answer"), {"him"})  # he answers
        self.assertEqual(talk("follow-up", "question"), {"her"})
        self.assertEqual(talk("follow-up", "answer"), {"him"})
        self.assertEqual(talk("speaking", "question"), {"her"})  # examiner
        self.assertEqual(talk("speaking", "answer"), {"him"})  # candidate
        self.assertEqual(talk("writing", "essay"), {"him"})  # he reads the essay
        self.assertEqual(talk("writing", "note"), {"her"})  # she explains the notes
        # shadowing: she gives the pause cue (the cue bubble is drawn at her side) on every phrase
        self.assertTrue(all(s["visual"]["pause"]["cue"] == "Your turn" for s in scenes_of(d, "shadowing")
                            if "-phrase-" in s["id"]))

    def test_backgrounds_per_part(self) -> None:
        for key, _, scenery in L.PARTS:
            for s in scenes_of(self.doc, key):
                self.assertEqual(s["visual"]["scenery"], f"characters/{scenery}.svg")

    def test_pauses_scale_with_marks(self) -> None:
        phrases = [s for s in scenes_of(self.doc, "shadowing") if "-phrase-" in s["id"]]
        short = next(s for s in phrases if s["narration"]["en"] == "Every day")["visual"]["pause"]
        long = next(s for s in phrases if s["narration"]["en"] == "Acme ships one widget.")["visual"]["pause"]
        for speech in (0.5, 1.0, 2.0, 4.0):  # whatever the phrase's length, // waits longer than /
            self.assertLess(hold_seconds(short, speech), hold_seconds(long, speech))
            self.assertGreater(hold_seconds(short, speech), speech)  # long enough to repeat the phrase
        self.assertTrue(all(s["speaker"] == "him-slow" for s in phrases))  # shadowing is slow

    def test_repeat_silences_after_words_and_sentences(self) -> None:
        for part, tag in (("words", "repeat"), ("words", "slow"), ("answer", "repeat"), ("speaking", "repeat")):
            got = [s for s in scenes_of(self.doc, part) if f"-{tag}-" in s["id"]]
            self.assertTrue(got, (part, tag))
            for s in got:
                pause = s["visual"]["pause"]
                self.assertEqual(pause["cue"], "Your turn")
                self.assertGreaterEqual(hold_seconds(pause, 1.0), 1.5)
        # listening parts have no pause
        self.assertFalse(any("pause" in s["visual"] for s in scenes_of(self.doc, "listen")))
        prep = [s for s in scenes_of(self.doc, "speaking") if s["visual"].get("pause", {}).get("add_s") == 60]
        self.assertEqual(len(prep), 1)  # Part 2: one minute to prepare

    def test_words_show_meaning_and_example_normal_then_slow(self) -> None:
        words = scenes_of(self.doc, "words")
        first = [s for s in words if s["id"].endswith("-1") and "-line-" not in s["id"]]
        self.assertEqual([s["id"].rsplit("-", 1)[0] for s in first],
                         ["words-word", "words-repeat", "words-example", "words-slow"])
        self.assertEqual(first[0]["visual"]["caption"]["sub"], "món đồ nhỏ")
        self.assertEqual(first[2]["speaker"], "her")
        self.assertEqual(first[3]["speaker"], "him-slow")
        self.assertEqual(first[2]["narration"]["en"], first[3]["narration"]["en"])

    def test_bold_words_reach_the_screen_not_the_voice(self) -> None:
        scene = next(s for s in scenes_of(self.doc, "shadowing") if "Acme ships" in s["narration"]["en"])
        self.assertIn("**one widget**", scene["visual"]["caption"]["text"])
        self.assertNotIn("*", scene["narration"]["en"])

    def test_translations_add_the_vietnamese_line(self) -> None:
        lesson = L.parse_lesson(LESSON, {"Then I ship it.": "Rồi tôi giao nó."})
        doc = L.build_scenes(lesson)
        hits = [s for s in doc["scenes"] if s["visual"]["caption"].get("sub") == "Rồi tôi giao nó."]
        self.assertTrue(hits)


class SourceAndOutputTests(unittest.TestCase):
    def write_lesson(self, tmp: Path, factcheck: bool) -> Path:
        folder = tmp / "lessons" / "day"
        folder.mkdir(parents=True)
        (tmp / "lessons" / "characters").mkdir()
        for name in L.CHARACTER_FILES:
            (tmp / "lessons" / "characters" / name).write_text((ROOT / "samples" / "characters" / name).read_text())
        path = folder / "acme.lesson.md"
        path.write_text(LESSON, encoding="utf-8")
        if factcheck:
            (folder / "acme.factcheck.md").write_text("Reviewed-by: test\n", encoding="utf-8")
        return path

    def test_write_source_makes_a_topic_the_pipeline_reads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_lesson(Path(tmp), factcheck=False)
            src = L.write_source(path, Path(tmp) / "out")
            topic = load_topic(src.topic)
            self.assertEqual(topic.job, "en-2030-01-02-acme")
            self.assertEqual((topic.min_s, topic.max_s), L.GATE_WINDOW)
            voices = load_voices(topic.voices)
            cast = resolve_cast(voices, topic.cast["en"], "en", {}, allow_stand_in=False)  # no clip needed
            self.assertFalse(cast.stand_in)
            self.assertEqual((cast.narrator["voice"], cast.guest["voice"]), ("af_heart", "am_michael"))
            self.assertTrue(cast.note().startswith("voices: narrator kokoro af_heart"), cast.note())
            self.assertNotIn("AI", cast.note())
            self.assertNotIn("clone (", cast.note())
            self.assertFalse(src.factcheck_ready)
            text = (src.folder / "factcheck.md").read_text(encoding="utf-8")
            doc = json.loads(src.scenes.read_text(encoding="utf-8"))
            self.assertIn(f"Narration: {narration_hash(doc)[:12]}", text)
            self.assertIn("- [ ] widget means: món đồ nhỏ", text)  # unchecked: the gate stops until a person checks
            self.assertNotIn("playlist", json.loads(src.topic.read_text(encoding="utf-8")))

    def test_reviewed_factcheck_is_copied(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_lesson(Path(tmp), factcheck=True)
            src = L.write_source(path, Path(tmp) / "out")
            self.assertTrue(src.factcheck_ready)
            self.assertEqual((src.folder / "factcheck.md").read_text(encoding="utf-8"), "Reviewed-by: test\n")

    def fake_timeline(self, doc: dict, seconds: float = 30.0) -> dict:
        scenes, t = [], 0.0
        for s in doc["scenes"]:
            scenes.append({"id": s["id"], "start_s": t, "duration_s": seconds})
            t += seconds
        return {"duration_s": t, "scenes": scenes}

    def test_description_chapters_match_the_parts(self) -> None:
        lesson, doc = build()
        timeline = self.fake_timeline(doc)
        starts = {s["id"]: s["start_s"] for s in timeline["scenes"]}
        want = [(int(starts[s["id"]]), s["chapter"]["en"]) for s in doc["scenes"] if "chapter" in s]
        self.assertEqual(L.chapter_marks(doc, timeline), want)
        text = L.description(lesson, doc, timeline)
        self.assertIn("Chapters\n0:00 Intro\n", text)
        for label in ("AI voice", "Made with AI"):  # no AI text (decided 2026-12-11 and 2026-12-23)
            self.assertNotIn(label, text)
        for t, name in want:
            self.assertIn(f"{t // 60}:{t % 60:02d} {name}" if t < 3600 else name, text)

    def test_ffmetadata_has_one_chapter_per_part(self) -> None:
        meta = L.ffmetadata("T", [(0, "Intro"), (40, "Words")], 100.0, "Voices: Kokoro af_heart and am_michael")
        self.assertEqual(meta.count("[CHAPTER]"), 2)
        self.assertIn("START=40000\nEND=100000\ntitle=Words", meta)

    def test_bilingual_srt_adds_the_vi_line_once_per_scene(self) -> None:
        _, doc = build()
        timeline = self.fake_timeline(doc, 10.0)
        word = next(i for i, s in enumerate(doc["scenes"]) if s["id"] == "words-word-1")
        t = word * 10.0
        srt = (f"1\n00:{int(t // 60):02d}:{t % 60:06.3f} --> 00:{int(t // 60):02d}:{t % 60 + 1:06.3f}\nwidget.\n"
               .replace(".", ",", 1).replace(".", ","))
        srt = srt.replace("widget,", "widget.")
        text, added = L.bilingual_srt(srt, doc, timeline)
        self.assertEqual(added, 1)
        self.assertIn("widget.\nmón đồ nhỏ", text)


class AudioOnlySizeTests(unittest.TestCase):
    def test_a_62_min_lesson_fits_under_the_cap(self) -> None:
        kbps = L.audio_kbps(62 * 60)
        self.assertLessEqual(kbps, 60)
        self.assertGreaterEqual(kbps, L.AUDIO_MIN_KBPS)
        self.assertLess(L.audio_bytes(62 * 60, kbps), 28 * 1024 * 1024)

    def test_a_short_lesson_stops_at_the_ceiling(self) -> None:
        self.assertEqual([L.audio_kbps(m * 60) for m in (0.1, 10, 30)], [96, 96, 96])

    def test_a_lesson_too_long_for_clear_speech_is_refused(self) -> None:
        with self.assertRaisesRegex(L.LessonError, r"120 min .* 28 MiB, below the 48 kbps .* at most (\d+) min") as ctx:
            L.audio_kbps(120 * 60)
        longest = int(re.search(r"at most (\d+) min", str(ctx.exception)).group(1))
        self.assertGreaterEqual(L.audio_kbps(longest * 60), L.AUDIO_MIN_KBPS)  # the advice holds
        for bad in (0, -1, float("nan")):
            with self.assertRaises(L.LessonError):
                L.audio_kbps(bad)

    def test_an_output_over_the_cap_is_refused_and_not_kept(self) -> None:
        def encode(size: int):
            def run(cmd: list[str]) -> None:
                with open(cmd[-1], "wb") as f:
                    f.truncate(size)  # sparse: no real disk use
            return run

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "a.en.m4a"
            args = (Path("v.mp4"), Path("m"), out, 3720.0)
            L.write_audio(*args, run=encode(L.AUDIO_CAP_BYTES - 1))
            self.assertEqual(out.stat().st_size, L.AUDIO_CAP_BYTES - 1)
            with self.assertRaisesRegex(L.LessonError, "28.0 MiB at 5\\d kbps, over the 28 MiB cap"):
                L.write_audio(*args, run=encode(L.AUDIO_CAP_BYTES))
            self.assertEqual(list(Path(tmp).iterdir()), [])  # nor the good file of the earlier run

    def test_a_failed_audio_export_still_leaves_the_text_files(self) -> None:
        lesson, doc = build()
        step = 5.0
        timeline = {"duration_s": step * len(doc["scenes"]), "scenes": [
            {"id": s["id"], "start_s": i * step, "duration_s": step} for i, s in enumerate(doc["scenes"])]}
        at = int(step * next(i for i, s in enumerate(doc["scenes"]) if s["id"] == "words-word-1"))
        srt = f"1\n00:00:{at:02d},000 --> 00:00:{at + 1:02d},000\nwidget.\n"

        def refuse(cmd: list[str]) -> None:
            raise L.LessonError("no encoder")

        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp)
            (job / "scenes.json").write_text(json.dumps(doc), encoding="utf-8")
            (job / "acme.en.timeline.json").write_text(json.dumps(timeline), encoding="utf-8")
            (job / "acme.en.srt").write_text(srt, encoding="utf-8")
            with self.assertRaisesRegex(L.LessonError, "no encoder"):
                L.write_extras(lesson, job, "acme", run=refuse)
            left = {p.name for p in job.iterdir()}
            self.assertLessEqual({"acme.en-vi.srt", "acme.en.intro.txt", "acme.en.description.txt"}, left)
            self.assertEqual([n for n in left if n.startswith(".") or n.endswith(".m4a")], [])


@unittest.skipUnless(shutil.which("ffmpeg") or os.environ.get("MOTION_STUDIO_REQUIRE_FFMPEG") == "1",
                     "ffmpeg is not installed")
class AudioOnlyEncodeTests(unittest.TestCase):
    def filtered_peak_dbfs(self, gain_db: float) -> float:
        """The peak after the export filter of a tone that has ``gain_db`` as its peak on both sides."""
        amp = 10 ** (gain_db / 20)
        err = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-f", "lavfi", "-i",
                              f"aevalsrc='{amp}*sin(2*PI*440*t)|{amp}*sin(2*PI*440*t)':d=2:s=48000", "-af",
                              f"{L.AUDIO_FILTER},ebur128=peak=true", "-f", "null", "-"],
                             capture_output=True, text=True, check=True).stderr
        return float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)[-1])

    def test_the_downmix_keeps_the_level_and_holds_the_peaks(self) -> None:
        self.assertAlmostEqual(self.filtered_peak_dbfs(-10.0), -10.0, delta=0.2)  # ``-ac 1`` would give -7
        self.assertAlmostEqual(self.filtered_peak_dbfs(-1.0), -4.0, delta=0.3)

    def test_write_extras_keeps_chapters_in_a_mono_file(self) -> None:
        lesson, doc = build()
        step = 5.0  # every chapter needs 10 s
        with tempfile.TemporaryDirectory() as tmp:
            job, name = Path(tmp), "acme"
            total = step * len(doc["scenes"])
            timeline = {"duration_s": total, "scenes": [
                {"id": s["id"], "start_s": i * step, "duration_s": step} for i, s in enumerate(doc["scenes"])]}
            (job / "scenes.json").write_text(json.dumps(doc), encoding="utf-8")
            (job / f"{name}.en.timeline.json").write_text(json.dumps(timeline), encoding="utf-8")
            subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "lavfi", "-i",
                            f"sine=440:d={total}:r=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
                            str(job / f"{name}.en.mp4")], check=True)
            extras = L.write_extras(lesson, job, name)
            info = json.loads(subprocess.run(
                ["ffprobe", "-v", "error", "-show_chapters", "-show_streams", "-show_format", "-of", "json",
                 str(extras.audio)], capture_output=True, text=True, check=True).stdout)
            audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
            self.assertEqual((audio["codec_name"], audio["channels"]), ("aac", 1))
            self.assertAlmostEqual(float(audio["duration"]), total, delta=0.1)
            self.assertEqual([(int(float(c["start_time"])), c["tags"]["title"]) for c in info["chapters"]],
                             L.chapter_marks(doc, timeline))
            self.assertGreater(len(info["chapters"]), 5)
            self.assertEqual([p.name for p in job.iterdir() if p.name.startswith(".")], [])


HEADER = """Hook: I shipped a widget at Acme in 3 days. This lesson practises telling that story in English.
Bullets: 1 word with an example | A short story to shadow
SummaryVI: Bài học tiếng Anh về một món đồ nhỏ của Acme.
Links:
- Blog note: https://acme.example/notes/widget/
Short words: One word: widget | The word of the lesson, said twice. | Một từ: widget.
"""


class CopyTests(unittest.TestCase):
    """The YouTube copy fields in the lesson header (before ### (a))."""

    def lesson_with(self, header: str) -> L.Lesson:
        head, rest = LESSON.split("\n", 1)
        return L.parse_lesson(f"{head}\n\n{header}{rest}")

    def test_header_fields_and_a_short_per_part(self) -> None:
        lesson = self.lesson_with(HEADER)
        self.assertEqual(lesson.copy["bullets"], ["1 word with an example", "A short story to shadow"])
        self.assertEqual(lesson.shorts["words"]["title"], "One word: widget")
        doc = L.with_copy(L.build_scenes(lesson), lesson, None)
        self.assertEqual(doc["youtube"]["hook"], "I shipped a widget at Acme in 3 days. This lesson practises "
                                                 "telling that story in English.")
        words = next(s for s in doc["scenes"] if (s.get("chapter") or {}).get("en") == "Words")
        self.assertEqual((words["short_title"], words["short_vi"]), ({"en": "One word: widget"}, "Một từ: widget."))
        from_dict(doc, Path("."), check_files=False)
        self.assertEqual(narration_hash(doc), narration_hash(build()[1]))  # the copy never changes the narration

    def test_a_short_names_a_known_part(self) -> None:
        with self.assertRaisesRegex(L.LessonError, "one of intro, words"):
            self.lesson_with("Short wordz: a title\n")
        with self.assertRaisesRegex(L.LessonError, "name the part"):
            self.lesson_with("Short: a title\n")

    def test_the_description_preview_follows_the_template(self) -> None:
        lesson = self.lesson_with(HEADER)
        doc = L.with_copy(L.build_scenes(lesson), lesson, None)
        timeline = SourceAndOutputTests.fake_timeline(None, doc)
        text = L.description(lesson, doc, timeline)
        self.assertTrue(text.startswith("I shipped a widget at Acme in 3 days."))
        self.assertIn("\n\nTiếng Việt\nBài học tiếng Anh", text)
        self.assertIn("Credits\n- Voice model: Kokoro-82M (Apache-2.0) for both characters.", text)


SEEDED = {  # text of LESSON -> with a mark, the scenes that get it
    "The gadget is new.": ("The gadget is new. [seed 1]", ["words-example-2"]),
    "**one widget**. //": ("**one widget**. [seed 2] //", ["listen-sentence-1", "listen-again-sentence-1"]),
    "it works. //": ("it works. // [seed 3]", ["listen-sentence-2", "listen-again-sentence-2"]),
    "ship a widget?": ("ship a widget? [seed 4]", ["answer-question-1"]),
    "Then I ship it.": ("Then I ship it. [seed 5]", ["answer-answer-2", "answer-repeat-2"]),
    "know it works?": ("know it works? [seed 6]", ["follow-up-question-1"]),
    "Do you like widgets?": ("Do you like widgets? [seed 7]", ["speaking-question-1"]),
    "Because they save time.": ("Because they save time. [seed 8]", ["speaking-answer-3"]),
    "It is small. I use": ("It is small. [seed 9] I use", ["speaking-answer-5", "speaking-repeat-2"]),
    "easier. To what": ("easier. [seed 10] To what", ["writing-prompt-1"]),
    "widgets help.": ("widgets help. [seed 11]", ["writing-essay-3"]),
}


class SeedTests(unittest.TestCase):
    """``[seed N]`` in a lesson, with one character on an engine that takes a seed (no lesson has one today)."""

    CLONED = {L.HER: "clone-en", L.HIM: "clone-en"}

    def write(self, folder: Path, text: str) -> tuple[dict, str]:
        path = folder / "day" / "acme.lesson.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        src = L.write_source(path, folder / "out", characters=ROOT / "samples" / "characters")
        return json.loads(src.scenes.read_text(encoding="utf-8")), (src.folder / "factcheck.md").read_text("utf-8")

    def test_every_kind_of_spoken_line_and_nothing_else_changes(self) -> None:
        text = LESSON.replace("\n### (a)", "\nOpen:\n- Minh: It broke. Again. [seed 12]\n\n### (a)", 1)
        want = {"intro-open-1": 12}
        for old, (new, ids) in SEEDED.items():
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
            want.update(dict.fromkeys(ids, int(re.search(r"seed (\d+)", new)[1])))
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(L.ENGINES, self.CLONED):
            doc, facts = self.write(Path(tmp), text)
            self.assertEqual({s["id"]: s.pop("voice_seed") for s in doc["scenes"] if "voice_seed" in s}, want)
            self.assertEqual((doc, facts), self.write(Path(tmp), re.sub(r" \[seed \d+\]", "", text)))

    def test_only_the_seeded_line_is_made_again(self) -> None:
        def voices(doc: dict, folder: Path) -> tuple[dict, list]:
            tts, preset = SeededTTS(), MockTTS()
            choices = [VoiceChoice("clone-en" if s["speaker"].startswith(L.HIM) else "mock", "tone-220")
                       for s in doc["scenes"]]
            made = narrate(from_dict(doc, folder), "en", {"clone-en": tts, "mock": preset}, choices=choices)
            return {s.id: [ln.file for ln in s.lines] for s in made.scenes}, tts.said

        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(L.ENGINES, {L.HIM: "clone-en"}):
            out, seeded = Path(tmp) / "out", LESSON.replace("Then I ship it.", "Then I ship it. [seed 1237]")
            before, _ = voices(self.write(Path(tmp), LESSON)[0], out)
            after, said = voices(self.write(Path(tmp), seeded)[0], out)
            self.assertEqual([k for k in before if before[k] != after[k]], ["answer-answer-2", "answer-repeat-2"])
            self.assertEqual(said, [(1237, "Then I ship it.")] * 2)
            self.assertEqual(voices(self.write(Path(tmp), seeded)[0], out), (after, []))  # a rebuild

    def test_a_preset_voice_refuses_a_seed_and_names_the_line(self) -> None:
        text = LESSON.replace("Then I ship it.", "Then I ship it. [seed 1237]")
        line = next(n for n, ln in enumerate(text.splitlines(), 1) if "[seed" in ln)
        with self.assertRaisesRegex(L.LessonError, rf"lesson line {line}: \[seed 1237\] .*Then I ship it.*kokoro, the voice "
                                                   "of Minh, takes no seed"):
            build(text)

    def test_marks_that_no_line_can_take_are_refused(self) -> None:
        for old, new, message in (
                ("| widget |", "| widget [seed 7] |", "no single voice line"),
                ("món đồ nhỏ", "món đồ nhỏ [seed 7]", "no single voice line"),
                ("món đồ nhỏ | Acme ships a widget.", "món đồ nhỏ [seed 7] | Acme ships a widget. [seed 7]",
                 "no single voice line"),
                ("**Approach:**", "**Approach [seed 7]:**", "no single voice line"),
                ("đo lỗi", "đo lỗi [seed 7]", "no single voice line"),
                ("to my surprise", "to my surprise [seed 7]", "no single voice line"),
                ("Band 7 notes in", "Band 7 notes [seed 7] in", "no single voice line"),
                ("Tests cost time.", "Tests [seed 7] cost time.", "right after a whole"),
                ("Acme ships a widget. |", "Acme ships. [seed 7] It works. |", "goes at the end here"),
                ("Tests cost time.", "Tests cost time. [seed x]", "cannot read"),
                ("### (a) Words", "Title: Widgets [seed x]\n\n### (a) Words", "cannot read"),
                ("### (b) Script", "### (b) Script [seed]", "cannot read"),
                ("món đồ nhỏ", "món đồ nhỏ [seed: 7]", "cannot read"),
                ("Yes, I do.", "Then I ship it. [seed 7] Then I ship it. [seed 8]", "gives the same sentence")):
            text = LESSON.replace(old, new, 1)
            line = next(n for n, ln in enumerate(text.splitlines(), 1) if "[seed" in ln)
            with self.subTest(new=new), self.assertRaisesRegex(L.LessonError, f"lesson line {line}: .*{message}"):
                L.parse_lesson(text)


class PilotLessonTests(unittest.TestCase):
    """The committed pilot lesson parses and builds (its own content, read-only)."""

    def test_pilot_builds(self) -> None:
        path = ROOT / "samples" / "lesson-2026-11-26" / "ai-eng-p3.lesson.md"
        lesson = L.load_lesson(path)
        self.assertEqual(len(lesson.words), 12)
        doc = L.build_scenes(lesson)
        self.assertEqual(sum(1 for s in doc["scenes"] if "chapter" in s), 10)
        self.assertEqual(doc["scenes"][5]["narration"]["en"], "Let's start.")  # no AI voice line (2026-12-23)
        reviewed = path.with_name("ai-eng-p3.factcheck.md")
        if reviewed.is_file():  # the reviewed fact check names the narration this builder made on 2026-11-26:
            # the same lines, with the intro's AI voice sentence that 2026-12-23 dropped (the sample is history)
            doc["scenes"][5]["narration"]["en"] = "Both of our voices are AI voices. Let's start."
            self.assertIn(f"Narration: {narration_hash(doc)[:12]}", reviewed.read_text(encoding="utf-8"))


class ShortLessonTests(unittest.TestCase):
    """A lesson without (d) and (e): no IELTS parts, eight chapters, a 9-15 minute gate."""

    SHORT = LESSON.split("### (d)")[0]

    def test_parses_without_ielts(self) -> None:
        lesson = L.parse_lesson(self.SHORT)
        self.assertFalse(lesson.has_ielts)
        self.assertEqual((lesson.part1, lesson.essay, lesson.prompt), ([], [], ""))
        self.assertTrue(L.parse_lesson(LESSON).has_ielts)

    def test_eight_chapters_numbered_in_order(self) -> None:
        doc = L.build_scenes(L.parse_lesson(self.SHORT))
        chapters = [s["chapter"]["en"] for s in doc["scenes"] if s.get("chapter")]
        self.assertEqual(chapters, ["Intro", "Words", "Listen", "Shadowing", "Listen again", "Model answer",
                                    "Follow-up", "Recap"])
        labels = list(dict.fromkeys(s["visual"]["part"] for s in doc["scenes"]))
        self.assertEqual(labels[0], "1 · Intro")
        self.assertEqual(labels[-1], "8 · Recap")
        spoken = " ".join(s["narration"]["en"] for s in doc["scenes"])
        self.assertNotIn("IELTS", spoken)
        outline = doc["scenes"][0]["visual"]["board"]["lines"]
        self.assertEqual(len(outline), 8)
        from_dict(doc, Path("."), check_files=False)

    def test_full_lesson_keeps_ten_chapters(self) -> None:
        doc = L.build_scenes(L.parse_lesson(LESSON))
        self.assertEqual(len([s for s in doc["scenes"] if s.get("chapter")]), 10)

    def test_gate_fact_check_and_description_follow_the_length(self) -> None:
        short, full = L.parse_lesson(self.SHORT), L.parse_lesson(LESSON)
        self.assertEqual(L.topic_file("job", short)["gate"], {"min_s": 540.0, "max_s": 900.0})
        self.assertEqual(L.topic_file("job", full)["gate"], {"min_s": 1200.0, "max_s": 1800.0})
        doc = L.build_scenes(short)
        self.assertNotIn("IELTS", L.draft_factcheck(short, doc))
        intro = L.description_intro(short)
        self.assertTrue(intro.startswith("A short English lesson"))
        self.assertNotIn("IELTS", intro)

    def test_one_ielts_section_alone_is_refused(self) -> None:
        with self.assertRaisesRegex(L.LessonError, "both IELTS sections"):
            L.parse_lesson(LESSON.split("### (e)")[0])

    def test_a_short_cannot_start_in_a_missing_part(self) -> None:
        head, rest = self.SHORT.split("\n", 1)
        with self.assertRaisesRegex(L.LessonError, "no IELTS part"):
            L.parse_lesson(f"{head}\n\nShort speaking: a title | a line | một dòng\n{rest}")


if __name__ == "__main__":
    unittest.main()
