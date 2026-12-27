"""Tests for the explainer builder (``motion-studio explainer``) and the ``card`` visual.

Synthetic sources only (Example Co handbooks and made-up numbers), plus the committed pilots, built read-only.
"""

import json
import math
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from motion_studio import explainer as E, ytcopy  # noqa: E402
from motion_studio.gate import Limits, check_factcheck, narration_hash  # noqa: E402
from motion_studio.narrate import narrate  # noqa: E402
from motion_studio.pipeline import load_topic  # noqa: E402
from motion_studio.render import count_video_frames, ffmpeg_available  # noqa: E402
from motion_studio.schema import from_dict, validate  # noqa: E402
from motion_studio.theme import LIGHT  # noqa: E402
from motion_studio.visuals import ADAPTERS, GENERATED_KINDS, BuildRequest  # noqa: E402
from motion_studio.visuals import card as C  # noqa: E402
from motion_studio.visuals import dialogue as D  # noqa: E402
from test_dialogue import tone_burst  # noqa: E402
from test_images import fake_library  # noqa: E402
from test_tts import SeededTTS  # noqa: E402

HAVE_FFMPEG = ffmpeg_available()
REQUIRE_FFMPEG = os.environ.get("MOTION_STUDIO_REQUIRE_FFMPEG") == "1"

POST = """---
date: 2026-11-30
series: ai-engineering
part: 9
title: "Example Co search: rank 12 of 40, then 2"
work: example-search
---

## linkedin

12 of 40. That is where the plain index ranked the right page at Example Co.

Adding the title moved it to rank 2. A top 3 now includes it.

## x

12 of 40, then 2.
"""

SCRIPT = '''"""A toy search."""


def add_title(title, text):
    return f"{title}. {text}"


def score(words, page):
    return sum(1 for w in words if w in page)
'''

EXPECTED = "40 pages\nplain: rank 12\nwith title: rank 2\n"

WORK = """# ledger
repos:
  public: [example]
entries:
  - id: example-search
    repo: example
    ref: https://example.com/example/pull/7
    merged: 2026-11-20
    what: >-
      A toy search over 40 pages
      with the title added to each page.
  - id: other
    repo: example
    ref: https://example.com/example/pull/8
    merged: 2026-11-21
    what: Something else.
"""

TALK = """<!-- a synthetic talk -->
Title: Example Co search, explained

## The problem {cafe}
Lan: The plain index ranked the right page 12th of 40.
Minh: That is far from the top.
Lan: Why? Because the page never says the words of the question.

## The code {desk}
[code toy.py 4-5 | add_title(): the fix]
Minh: The fix is two lines.
Lan: It puts the title in front of the text,
  and nothing else changes.
[chart Rank of the right page | max 40 | Plain = 12 (rank 12) | With title = 2 (rank 2)]
Minh: From rank 12 to rank 2.

## Quiz
[card Question | Which rank after the fix?]
Lan: Which rank after the fix? [pause 6]
Minh: Rank 2.
"""

LESSON = """# Lesson 2026-11-30: Example queues

## Concept
A queue holds work for up to 14 days.

## Worked example
Example Co puts 3 workers behind one queue.

## Edge cases
- A message seen twice: the timeout is too short.

## Quiz
1. How many workers read the queue?
   Answer: 3 workers.
2. How long can a message wait?
   Answer: Up to 14 days.
"""


def write_post(base: Path, post: str = POST, work: str = WORK) -> Path:
    folder = base / "content" / "2026-W49" / "2026-11-30-example"
    folder.mkdir(parents=True)
    (folder / "post.md").write_text(post, encoding="utf-8")
    (folder / "toy.py").write_text(SCRIPT, encoding="utf-8")
    (folder / "toy.expected").write_text(EXPECTED, encoding="utf-8")
    (base / "content" / "work.yaml").write_text(work, encoding="utf-8")
    return folder


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.lib = fake_library(self.base / "lib")
        self.folder = write_post(self.base)
        self.source = E.load_source(self.folder)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def build(self, talk: str = TALK) -> E.Built:
        return E.build_scenes(self.source, E.parse_talk(talk), self.lib)


class SourceTests(Fixture):
    def test_post_reads_front_matter_files_and_its_work_only(self) -> None:
        s = self.source
        self.assertEqual((s.kind, s.date, s.slug), ("post", "2026-11-30", "2026-11-30-example"))
        self.assertEqual(s.title, "Example Co search: rank 12 of 40, then 2")
        self.assertEqual([w["id"] for w in s.work], ["example-search"])
        self.assertEqual(s.work[0]["what"], "A toy search over 40 pages with the title added to each page.")
        self.assertEqual(list(s.texts), ["post.md", "toy.py", "toy.expected", "work.yaml (example-search)"])
        self.assertTrue(s.url.endswith("/notes/2026-11-30-example/"))

    def test_a_post_without_work_or_with_unknown_work_is_refused(self) -> None:
        folder = self.folder
        (folder / "post.md").write_text(POST.replace("work: example-search\n", ""), encoding="utf-8")
        with self.assertRaisesRegex(E.ExplainerError, "no work:"):
            E.load_source(folder)
        (folder / "post.md").write_text(POST.replace("example-search", "missing-id"), encoding="utf-8")
        with self.assertRaisesRegex(E.ExplainerError, "missing-id"):
            E.load_source(folder)

    def test_lesson_needs_its_sections_and_quiz_answers(self) -> None:
        path = self.base / "queues.md"
        path.write_text(LESSON, encoding="utf-8")
        s = E.load_source(path)
        self.assertEqual((s.kind, s.date, s.title, s.slug), ("lesson", "2026-11-30", "Example queues", "queues"))
        self.assertEqual(E.quiz_items(E.lesson_sections(LESSON)["quiz"])[1], ("How long can a message wait?",
                                                                            "Up to 14 days."))
        path.write_text(LESSON.replace("## Edge cases", "## Notes"), encoding="utf-8")
        with self.assertRaisesRegex(E.ExplainerError, "Edge cases"):
            E.load_source(path)
        path.write_text(LESSON.replace("   Answer: 3 workers.\n", ""), encoding="utf-8")
        with self.assertRaisesRegex(E.ExplainerError, "no 'Answer:' line"):
            E.load_source(path)


class TalkTests(unittest.TestCase):
    def test_sections_places_lines_and_views(self) -> None:
        talk = E.parse_talk(TALK)
        self.assertEqual(talk.title, "Example Co search, explained")
        self.assertEqual([(s.heading, s.place) for s in talk.sections],
                         [("The problem", "cafe"), ("The code", "desk"), ("Quiz", E.ROTATION[2])])
        code = talk.sections[1].lines
        self.assertEqual(code[1].text, "It puts the title in front of the text, and nothing else changes.")
        self.assertEqual(code[0].view, ("code", "toy.py 4-5 | add_title(): the fix"))
        self.assertEqual(code[2].view[0], "chart")
        quiz = talk.sections[2].lines
        self.assertEqual((quiz[0].who, quiz[0].pause, quiz[0].text), ("her", 6.0, "Which rank after the fix?"))
        self.assertEqual(quiz[1].who, "him")

    def test_bad_talks_name_the_line(self) -> None:
        cases = {
            "Lan: before any section\n": "before the first",
            "## A\n[video x.mp4]\nLan: Hi.\n": "unknown directive",
            "## A {beach}\nLan: Hi.\n": "unknown place",
            "## A\nLan: TODO say something.\n": "TODO",
            "## A\nBob: Hi.\n": "start with",
            "## A\n## B\nLan: Hi.\n": "empty: A",
            "## A\nLan: Why?\n[pause 8]\n": "talk line 3: .*end of a spoken line",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(E.ExplainerError, message):
                E.parse_talk(text)

    def test_a_pause_is_read_after_the_wrapped_lines_are_joined(self) -> None:
        for text, words, seconds in (("Lan: Why? [pause 8]", "Why?", 8.0), ("Lan: Why? [Pause 2.5 ]", "Why?", 2.5),
                                     ("Lan: Why does\n  it wait? [pause 30]", "Why does it wait?", 30.0),
                                     ("Lan: We pause here.", "We pause here.", 0.0)):
            with self.subTest(text=text):
                line = E.parse_talk(f"## A\n{text}\n").sections[0].lines[0]
                self.assertEqual((line.text, line.pause), (words, seconds))

    def test_a_pause_that_does_not_parse_is_refused_and_never_spoken(self) -> None:
        for mark in ("[pause 0]", "[pause 0.0]", "[pause 30.5]", "[pause 999999]"):
            with self.subTest(mark=mark), self.assertRaisesRegex(E.ExplainerError, "talk line 2: .*at most 30 seconds"):
                E.parse_talk(f"## A\nLan: Why? {mark}\n")
        for body in ("Why? [pause -1]", "Why? [pause abc]", "Why? [pause]", "Why? [pause 8s]", "Why? [pause: 8]",
                     "Why? [pause 2,5]", "Why? [pause nan]", "Why? [pause 8", "Why? [ PAUSE x ]", "Why? [pause 8].",
                     "Why? [pause 8] Because.", "Why? [pause 8]\n  Because.", "Why? [pause 3] [pause 4]",
                     "Why?\n  and [pause: 8]"):
            with self.subTest(body=body), self.assertRaisesRegex(E.ExplainerError, "talk line 2: cannot read the pause"):
                E.parse_talk(f"## A\nLan: {body}\n")
        with self.assertRaisesRegex(E.ExplainerError, "follows spoken words"):
            E.parse_talk("## A\nLan: [pause 8]\n")


class NumberTests(Fixture):
    def test_numbers_and_names(self) -> None:
        self.assertEqual(E.numbers_in("BM25 put it 14th of 28, top-3, k1 is 1.5, 3,000 a day, on 2026-11-16."),
                         ["2026-11-16", "14", "28", "3", "1.5", "3000"])
        self.assertEqual(E.numbers_in("SAA-C03, EC2, S3 and a v2 API"), [])

    def test_each_number_names_the_line_that_shares_its_words(self) -> None:
        index = E.number_index(self.source.texts)
        found = E.best_place("2", "With title, rank 2.", index)
        self.assertEqual((found.name, found.line), ("toy.expected", 3))
        self.assertIsNone(E.best_place("99", "rank 99", index))

    def test_a_number_without_a_source_is_refused(self) -> None:
        for bad in ("Lan: It took 77 hours.\n", "[points Facts | rank 13]\nLan: Hi.\n",
                    "[chart Ranks | Plain = 13]\nLan: Hi.\n", "[card Facts | 99 pages]\nLan: Hi.\n"):
            with self.subTest(bad=bad), self.assertRaisesRegex(E.ExplainerError, "no source"):
                self.build("## A\n" + bad)

    def test_code_and_output_lines_are_their_own_source(self) -> None:
        built = self.build("## A\n[output toy.expected 1-3]\nLan: The output, line by line.\n")
        self.assertEqual(built.doc["scenes"][0]["visual"]["panel"]["lines"], EXPECTED.splitlines())
        self.assertIn("Output card: toy.expected lines 1-3 equal a fresh run of its script - source: toy.expected:1",
                      built.file_claims)


class BuilderTests(Fixture):
    def setUp(self) -> None:
        super().setUp()
        self.built = self.build()
        self.doc = self.built.doc

    def test_one_scene_per_sentence_and_a_chapter_per_section(self) -> None:
        scenes = self.doc["scenes"]
        self.assertEqual([s["chapter"]["en"] for s in scenes if "chapter" in s], ["The problem", "The code", "Quiz"])
        self.assertEqual([s["id"] for s in scenes[:4]], ["the-problem-1", "the-problem-2", "the-problem-3",
                                                         "the-problem-4"])
        self.assertEqual(scenes[2]["narration"]["en"], "Why?")
        self.assertEqual(self.doc["title"]["en"], "Example Co search, explained")

    def test_panels_make_cards_and_plain_lines_stay_illustrated(self) -> None:
        kinds = [(s["id"], s["visual"]["kind"]) for s in self.doc["scenes"]]
        self.assertEqual({k for i, k in kinds if i.startswith("the-problem")}, {"illustrated"})
        self.assertEqual({k for i, k in kinds if i.startswith("the-code")}, {"card"})
        code = self.doc["scenes"][4]["visual"]["panel"]
        self.assertEqual(code, {"type": "code", "title": "add_title(): the fix", "first_line": 4, "highlight": [],
                                "lines": SCRIPT.splitlines()[3:5], "source": "toy.py, lines 4-5"})
        chart = self.doc["scenes"][-3]["visual"]["panel"]
        self.assertEqual(chart["bars"], [{"label": "Plain", "value": 12.0, "text": "rank 12"},
                                         {"label": "With title", "value": 2.0, "text": "rank 2"}])
        self.assertEqual(chart["max"], 40.0)
        quiz = self.doc["scenes"][-2]["visual"]
        self.assertEqual(quiz["kind"], "illustrated")
        self.assertEqual(quiz["board"]["title"], "Question")
        self.assertEqual(quiz["pause"], {"scale": 0.0, "add_s": 6.0, "cue": "Answer aloud"})

    def test_no_ai_chips_and_preset_voices_only(self) -> None:
        for scene in self.doc["scenes"]:
            v = scene["visual"]
            self.assertNotIn("label", v)  # no AI chip (decided 2026-12-23)
            self.assertNotIn("badge", v)
            self.assertEqual(v["talk"], scene["speaker"])
            self.assertEqual(v["name"], {"her": "Lan", "him": "Minh"}[v["talk"]])
        voices = {k: v["en"] for k, v in self.doc["speakers"].items()}
        self.assertEqual(voices, {"her": {"engine": "kokoro", "voice": "af_heart"},
                                  "him": {"engine": "kokoro", "voice": "am_michael"}})

    def test_scenes_are_valid_with_their_files(self) -> None:
        base = self.base / "job"
        (base / "library").mkdir(parents=True)
        for scene in self.doc["scenes"]:
            (base / scene["visual"]["image"]).write_bytes(b"")
        from_dict(self.doc, base)

    def test_long_sentences_are_refused(self) -> None:
        long = "Lan: " + "This sentence goes on and on, " * 4 + "and ends.\n"
        with self.assertRaisesRegex(E.ExplainerError, "too long for one subtitle cue"):
            self.build("## A\n" + long)

    def test_a_pause_on_a_card_is_a_plain_hold_after_the_last_sentence(self) -> None:
        scenes = self.build("## A\n[points Facts | rank 12]\nLan: Think. Answer now. [pause 5]\nMinh: Yes.\n").doc["scenes"]
        self.assertEqual([s["visual"].get("pause") for s in scenes], [None, {"add_s": 5.0}, None])
        self.assertEqual([s["narration"]["en"] for s in scenes], ["Think.", "Answer now.", "Yes."])

    def test_code_panels_check_their_range_and_file(self) -> None:
        for bad, message in (("toy.py 1-40", "show at most"), ("toy.py 5-4", "backwards"), ("toy.py 8-12", "has 9 lines"),
                             ("../work.yaml 1-2", "no file"), ("toy.py 4-5 hl 7-7", "outside")):
            with self.subTest(bad=bad), self.assertRaisesRegex(E.ExplainerError, message):
                self.build(f"## A\n[code {bad}]\nLan: Look.\n")


class FactcheckTests(Fixture):
    def test_draft_lists_every_number_with_its_source_unchecked(self) -> None:
        built = self.build()
        text = E.draft_factcheck(self.source, built)
        self.assertIn(f"Narration: {narration_hash(built.doc)[:12]}", text)
        self.assertIn("- [ ] The work behind the post: example-search in example, merged 2026-11-20", text)
        self.assertIn("source: https://example.com/example/pull/7", text)
        self.assertIn('- [ ] "The plain index ranked the right page 12th of 40." (the-problem-1) - source: '
                      "12 at post.md:11, 40 at post.md:11", text)
        self.assertIn("- [ ] Code card: toy.py lines 4-5, shown unchanged - source: toy.py:4", text)
        claims = [ln for ln in text.splitlines() if ln.startswith("- [")]
        self.assertTrue(claims and all(ln.startswith("- [ ]") and " - source: " in ln for ln in claims))

    def test_the_gate_refuses_the_draft_until_it_is_reviewed(self) -> None:
        built = self.build()
        job = self.base / "job"
        job.mkdir()
        (job / "scenes.json").write_text(json.dumps(built.doc), encoding="utf-8")
        draft = E.draft_factcheck(self.source, built)
        (job / "factcheck.md").write_text(draft, encoding="utf-8")
        check = check_factcheck(job / "scenes.json", Limits())
        self.assertFalse(check.ok)
        self.assertIn("unchecked claim", check.summary)
        reviewed = draft.replace("Reviewed-by:", "Reviewed-by: Example Reviewer").replace("- [ ]", "- [x]")
        (job / "factcheck.md").write_text(reviewed, encoding="utf-8")
        self.assertIn("Re-checked", check_factcheck(job / "scenes.json", Limits()).summary)  # the draft has the line
        reviewed = reviewed.replace("Re-checked:", "Re-checked: 2026-11-30 second agent")
        (job / "factcheck.md").write_text(reviewed, encoding="utf-8")
        self.assertTrue(check_factcheck(job / "scenes.json", Limits()).ok)


class WriteSourceTests(Fixture):
    def test_writes_a_topic_the_pipeline_reads(self) -> None:
        talk = self.base / "example.talk.md"
        talk.write_text(TALK, encoding="utf-8")
        out = self.base / "out"
        written = E.write_source(self.folder, talk, out, library=self.lib.folder)
        self.assertEqual(written.job, "en-2026-11-30-example-explainer")
        topic = json.loads(written.topic.read_text(encoding="utf-8"))
        self.assertEqual((topic["shorts"], topic["gate"]), (2, {"min_s": 480.0, "max_s": 900.0}))
        self.assertIs(topic["short_titles"], True)  # issue 133: the shorts step refuses a window without a Short line
        self.assertEqual(topic["playlist"], "lab-to-prod-ai-engineering")
        voices = json.loads((out / "voices.json").read_text(encoding="utf-8"))
        self.assertEqual(voices["playlists"]["presets"]["lab-to-prod-ai-engineering"]["title"],
                         "Lab to Prod — AI engineering in practice")
        for _, _, about in E.PLAYLISTS.values():  # the topic may say AI; the description has no AI label
            self.assertNotIn("AI", about)
        self.assertTrue((out / "script.md").read_text(encoding="utf-8").startswith("# Example Co search, explained"))
        self.assertFalse(written.factcheck_ready)
        loaded = load_topic(written.topic)
        self.assertEqual(loaded.job, written.job)
        reviewed = self.base / "example.factcheck.md"
        reviewed.write_text("Reviewed-by: someone\n", encoding="utf-8")
        self.assertTrue(E.write_source(self.folder, talk, out, library=self.lib.folder).factcheck_ready)
        self.assertEqual((out / "factcheck.md").read_text(encoding="utf-8"), "Reviewed-by: someone\n")

    def test_lesson_job_name_and_playlist(self) -> None:
        path = self.base / "queues.md"
        path.write_text(LESSON, encoding="utf-8")
        talk = self.base / "queues.talk.md"
        talk.write_text("## Concept\nLan: A queue holds work for up to 14 days.\nMinh: With 3 workers.\n",
                        encoding="utf-8")
        written = E.write_source(path, talk, self.base / "out2", library=self.lib.folder)
        self.assertEqual(written.job, "en-2026-11-30-queues-explainer")
        self.assertEqual(json.loads(written.topic.read_text(encoding="utf-8"))["playlist"], "study-notes-explained")
        with self.assertRaisesRegex(E.ExplainerError, "ending in -explainer"):
            E.job_name(E.load_source(path), E.parse_talk("Job: en-queues\n## A\nLan: Hi.\n"))

    def test_draft_talk_has_the_cards_and_refuses_to_build_until_written(self) -> None:
        draft = E.draft_talk(self.source)
        self.assertIn("[code toy.py 4-5 | add_title()]", draft)
        self.assertIn("[output toy.expected 1-3]", draft)
        self.assertIn("Lan: 12 of 40.", draft)
        self.assertNotIn("AI", draft)  # no spoken AI line in a new talk (decided 2026-12-23)
        with self.assertRaisesRegex(E.ExplainerError, "TODO"):
            E.parse_talk(draft)
        path = self.base / "queues.md"
        path.write_text(LESSON, encoding="utf-8")
        self.assertIn("Lan: Question 2. How long can a message wait? [pause 8]\nMinh: Up to 14 days.",
                      E.draft_talk(E.load_source(path)))


NOTES = """---
series: example
title: "Example Co notes, unit 1"
date: 2026-11-30
credit: "Based on the Example Co handbook, CC BY-SA 4.0"
link: "Handbook: https://example.com/handbook"
playlist: example-en
playlist_title: "Example Co, unit by unit"
---

# Example Co notes, unit 1

A tensor of 12 numbers, 0 to 11, reshaped to 3 rows of 4.
"""

RUN = ">>> x = arange(12)\n>>> x.sum()\n66\n"

NARRATED = """Job: en-example-u01
Lang: {lang}
Narrator: Example Host | host.png

## The tensor
[code run/cells.txt 1-3 | Sum of 0 to 11]
Host: We count 12 numbers. Their sum is 66.
[points Shape | 3 rows of 4]
Host: Then 3 rows of 4.
"""


COPY_TALK = """Title: Example Co search, explained
Hook: The plain index ranked the right page 12th of 40 at Example Co.
  Adding the title moved it to rank 2.
Bullets:
- Why the page ranked 12th
- The two-line fix
SummaryVI: Chỉ mục thường xếp trang đúng ở hạng 12 trên 40.
Sources:
- Toy search notes (Acme): https://acme.example/search

## The problem {cafe}
Short: Why the right page ranked 12th of 40 | The index never saw the words. | Vì sao trang đúng xếp hạng 12?
Lan: The plain index ranked the right page 12th of 40.
Minh: That is far from the top.

## The code {desk}
Lan: It puts the title in front of the text.
"""


class CopyTests(Fixture):
    """The YouTube copy fields of a talk become the youtube block and the Short fields of scenes.json."""

    def test_talk_header_fields_and_a_section_short(self) -> None:
        talk = E.parse_talk(COPY_TALK)
        self.assertEqual(talk.copy["hook"], "The plain index ranked the right page 12th of 40 at Example Co. "
                                            "Adding the title moved it to rank 2.")
        self.assertEqual(talk.copy["bullets"], ["Why the page ranked 12th", "The two-line fix"])
        self.assertEqual(talk.title, "Example Co search, explained")
        doc = E.build_scenes(self.source, talk, self.lib).doc
        first = doc["scenes"][0]
        self.assertEqual(first["short_title"], {"en": "Why the right page ranked 12th of 40"})
        self.assertEqual((first["short_line"], first["short_vi"]),
                         ({"en": "The index never saw the words."}, "Vì sao trang đúng xếp hạng 12?"))
        self.assertFalse(any("short_title" in s for s in doc["scenes"][1:]))
        self.assertEqual(narration_hash(doc), narration_hash(self.build(COPY_TALK.replace("Short:", "<!-- x -->"))
                                                             .doc))  # the copy never changes the narration

    def repos(self, visibility: str) -> None:
        manifest = self.base / "repos.yaml"
        manifest.write_text(f"repos:\n  - {{ name: example, path: x, visibility: {visibility} }}\n", encoding="utf-8")
        env = mock.patch.dict(os.environ, {ytcopy.REPOS_ENV: str(manifest)})
        env.start()
        self.addCleanup(env.stop)

    def test_merged_work_of_a_private_repo_is_never_linked(self) -> None:
        self.repos("private")
        copy = E.video_copy(self.source, E.parse_talk(COPY_TALK))
        self.assertEqual(copy["links"], ["Blog note: https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/"
                                         "2026-11-30-example/"])

    def test_write_source_puts_the_block_after_the_title_with_the_known_links(self) -> None:
        self.repos("public")
        talk = self.base / "example.talk.md"
        talk.write_text(COPY_TALK, encoding="utf-8")
        written = E.write_source(self.folder, talk, self.base / "out", library=self.lib.folder)
        doc = json.loads(written.scenes.read_text(encoding="utf-8"))
        self.assertEqual(list(doc)[:3], ["version", "title", "youtube"])
        copy = doc["youtube"]
        self.assertEqual(copy["links"], ["Blog note: https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/"
                                         "2026-11-30-example/", "The merged work: https://example.com/example/pull/7"])
        self.assertEqual(copy["sources"], ["Toy search notes (Acme): https://acme.example/search"])
        validate(doc)

    def test_bad_copy_lines_are_refused(self) -> None:
        with self.assertRaisesRegex(E.ExplainerError, "inside its section"):
            E.parse_talk("Short: a title\n## A\nLan: Hi.\n")
        with self.assertRaisesRegex(E.ExplainerError, "no URL"):
            E.parse_talk("Links:\n- the blog\n## A\nLan: Hi.\n")
        with self.assertRaisesRegex(E.ExplainerError, "talk line 2"):
            E.parse_talk("## A\nShort: a | b | c | d\nLan: Hi.\n")

    def test_a_study_lesson_gives_its_header_fields_and_sources(self) -> None:
        lesson = LESSON.replace("# Lesson 2026-11-30: Example queues\n",
                                "# Lesson 2026-11-30: Example queues\n\nSummaryVI: Hàng đợi giữ việc tới 14 ngày.\n"
                                "Readings: Acme, \"Queues in practice\", https://acme.example/queues\n")
        path = self.base / "samples" / "specialty-2030-01-01" / "queues.md"
        path.parent.mkdir(parents=True)
        path.write_text(lesson, encoding="utf-8")
        talk = path.with_name("queues.talk.md")
        talk.write_text("Hook: A queue holds work for up to 14 days.\n\n## Concept\nLan: A queue holds work for up "
                        "to 14 days.\n", encoding="utf-8")
        copy = E.video_copy(E.load_source(path), E.load_talk(talk), talk)
        self.assertEqual(copy["hook"], "A queue holds work for up to 14 days.")
        self.assertEqual(copy["summary_vi"], "Hàng đợi giữ việc tới 14 ngày.")
        self.assertEqual(copy["sources"], ['Acme, "Queues in practice": https://acme.example/queues'])
        self.assertEqual(copy["links"], ["Lesson notes and fact check: https://github.com/nghiep-pham-ecosys/"
                                         "nghiep-motion-studio/tree/main/samples/specialty-2030-01-01"])


class NarratedTests(unittest.TestCase):
    """Study notes and a talk read by the owner's clone, in English or Vietnamese."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.unit = self.base / "unit-01"
        (self.unit / "run").mkdir(parents=True)
        (self.unit / "notes.md").write_text(NOTES, encoding="utf-8")
        (self.unit / "run" / "cells.txt").write_text(RUN, encoding="utf-8")
        (self.unit / "host.png").write_bytes(b"\x89PNG\r\n\x1a\n")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def talk(self, text: str) -> Path:
        path = self.unit / "u.talk.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_notes_source_reads_front_matter_and_files_below(self) -> None:
        src = E.load_source(self.unit / "notes.md")
        self.assertEqual((src.kind, src.title, src.date), ("notes", "Example Co notes, unit 1", "2026-11-30"))
        self.assertEqual(sorted(src.texts), ["notes.md", "run/cells.txt"])

    def test_vietnamese_talk_is_read_by_the_clone(self) -> None:
        written = E.write_source(self.unit / "notes.md", self.talk(NARRATED.format(lang="vi")), self.base / "out")
        self.assertEqual(written.job, "en-example-u01")
        doc = json.loads(written.scenes.read_text(encoding="utf-8"))
        self.assertEqual(doc["languages"], ["vi"])
        self.assertNotIn("speakers", doc)
        self.assertEqual(len(doc["scenes"]), 3)
        for scene in doc["scenes"]:
            self.assertNotIn("speaker", scene)
            self.assertEqual(list(scene["narration"]), ["vi"])
            v = scene["visual"]
            self.assertEqual((v["kind"], v["image"], v["name"]), ("card", "media/host.png", "Example Host"))
            self.assertNotIn("label", v)  # no AI chip (decided 2026-12-23)
            self.assertNotIn("badge", v)
        self.assertEqual(doc["scenes"][0]["chapter"], {"vi": "The tensor"})
        self.assertTrue((self.base / "out" / "media" / "host.png").is_file())
        from_dict(doc, self.base / "out")
        topic = json.loads(written.topic.read_text(encoding="utf-8"))
        self.assertEqual((topic["languages"], topic["cast"], topic["playlist"]),
                         (["vi"], {"vi": {"preset": "host"}}, "example-en"))
        self.assertEqual(load_topic(written.topic).job, "en-example-u01")
        voices = json.loads((self.base / "out" / "voices.json").read_text(encoding="utf-8"))
        repo = json.loads((ROOT / "voices.json").read_text(encoding="utf-8"))
        self.assertEqual(voices["narrator"], repo["narrator"])  # the clone, as the repository names it
        self.assertEqual(voices["playlists"]["presets"]["example-en"]["title"], "Example Co, unit by unit")
        self.assertIn("study notes notes.md", (self.base / "out" / "factcheck.md").read_text(encoding="utf-8"))

    def test_a_seed_keeps_its_scene_in_a_rebuild_and_only_that_line_is_made_again(self) -> None:
        def build(text: str):
            written = E.write_source(self.unit / "notes.md", self.talk(text), self.base / "out")
            doc = json.loads(written.scenes.read_text(encoding="utf-8"))
            tts = SeededTTS()
            made = narrate(from_dict(doc, written.folder), "en", tts, "tone-220")
            texts = [(written.folder / name).read_text(encoding="utf-8") for name in ("factcheck.md", "script.md")]
            return doc, texts, {s.id: s.lines[0].file for s in made.scenes}, tts.said

        plain = NARRATED.format(lang="en")
        seeded = plain.replace("sum is 66.", "sum is 66. [seed 1237] [pause 2]")
        before, texts, files, _ = build(plain.replace("is 66.", "is 66. [pause 2]"))
        doc, seeded_texts, new_files, said = build(seeded)
        self.assertEqual([s.pop("voice_seed", None) for s in doc["scenes"]], [None, 1237, None])
        self.assertEqual((doc, seeded_texts), (before, texts))  # nowhere else: voice, screen, description, fact check
        self.assertEqual(said, [(1237, "Their sum is 66.")])
        self.assertEqual([k for k in files if files[k] != new_files[k]], ["the-tensor-2"])
        again, _, same_files, said = build(seeded)
        self.assertEqual([s.get("voice_seed") for s in again["scenes"]], [None, 1237, None])
        self.assertEqual((same_files, said), (new_files, []))

    def test_a_seed_belongs_to_the_sentence_before_it(self) -> None:
        head = NARRATED.format(lang="en").split("Host: We")[0]
        for body, words, found in (
                ("One. [seed 0] Two. [Seed 4294967295 ]", "One. Two.", {0: 0, 1: 4294967295}),
                ("One. Two\n  goes on. [seed 7]\n  Three", "One. Two goes on. Three", {1: 7}),
                ("Use e.g. this. [seed 7]", "Use e.g. this.", {0: 7})):
            with self.subTest(body=body):
                line = E.parse_talk(f"{head}Host: {body}\n").sections[0].lines[0]
                self.assertEqual((line.text, {n: s.value for n, s in line.seeds.items()}), (words, found))
        for body, message in {
                "One [seed 7] two.": "right after a whole", "[seed 7] One.": "right after a whole",
                "One. [seed 7] [seed 8]": "right after a whole", "Use e.g. [seed 7] this.": "right after a whole",
                "One. [seed 7].": "right after a whole", "One. [seed 4294967296]": "over 4294967295",
                "One. [seed]": "cannot read", "One. [seed -1]": "cannot read", "One. [seed1237]": "cannot read",
                "One. [seed: 7]": "cannot read", "One. [seed 7": "cannot read", "One. [seed 7@9]": "cannot read",
                "One. [pause 2] [seed 7]": "before the .pause"}.items():
            with self.subTest(body=body), self.assertRaisesRegex(E.ExplainerError, f"talk line 7: .*{message}"):
                E.parse_talk(f"{head}Host: {body}\n")

    def test_a_seed_elsewhere_or_on_a_preset_voice_is_refused(self) -> None:
        for text, line in (("Title: A [seed 7]\n## A\nLan: Hi.\n", 1), ("## A [seed 7]\nLan: Hi.\n", 1),
                           ("## A\n[points P | x [seed 7]]\nLan: Hi.\n", 2), ("## A\nLan: Hi.\n[seed 7]\n", 3),
                           ("## A\nShort: a | b | c [seed 7]\nLan: Hi.\n", 2),
                           ("Title: A [seed x]\n## A\nLan: Hi.\n", 1), ("## The peak [seed]\nLan: Hi.\n", 1),
                           ("## A\n[points P | x [seed: 7]]\nLan: Hi.\n", 2), ("## A\nLan: Hi.\n[seed1237]\n", 3),
                           ("## A\nShort: a | b | c [seed -1]\nLan: Hi.\n", 2)):
            with self.subTest(text=text), self.assertRaisesRegex(E.ExplainerError, f"talk line {line}: .*spoken line"):
                E.parse_talk(text)
        with self.assertRaisesRegex(E.ExplainerError, r"talk line 3: \[seed 7\] .*kokoro, the voice of Minh, takes no seed"):
            E.parse_talk("## A\nLan: Hi.\nMinh: Hello. [seed 7]\n")

    def test_spoken_sentences_names_the_scenes_of_the_build(self) -> None:
        text = NARRATED.format(lang="en") + "\n## The tensor\n[points Shape | 3 rows]\nHost: One. **Two** is it.\n"
        talk = E.parse_talk(text)
        doc = E.build_scenes(E.load_source(self.unit / "notes.md"), talk, None).doc
        self.assertEqual({sid: E.plain(s) for sid, (_, _, s) in E.spoken_sentences(talk).items()},
                         {s["id"]: s["narration"]["en"] for s in doc["scenes"]})

    def test_a_pose_set_inset_changes_pose_with_the_line(self) -> None:
        from unittest import mock

        from motion_studio import characters as C

        sets = self.base / "sets"
        (sets / "anchor").mkdir(parents=True)
        stills = [("explain", ["explain"]), ("count-fingers", ["number", "list"]), ("wave-hello", ["greeting"])]
        for pose, _ in stills:
            (sets / "anchor" / f"anchor-{pose}.jpg").write_bytes(b"\xff\xd8\xff")
        (sets / "anchor" / "set.json").write_text(json.dumps({"version": 1, "character": "anchor", "stills": [
            {"pose": p, "intents": i, "file": f"anchor-{p}.jpg"} for p, i in stills]}), encoding="utf-8")
        talk = self.talk(NARRATED.format(lang="en").replace("| host.png", "| @anchor"))
        with mock.patch.object(C, "POSE_SETS", sets):
            written = E.write_source(self.unit / "notes.md", talk, self.base / "out")
        doc = json.loads(written.scenes.read_text(encoding="utf-8"))
        images = [s["visual"]["image"] for s in doc["scenes"]]
        # three number lines: the counting pose, then another pose (never twice in a row), then counting again
        self.assertEqual(images, ["media/anchor-count-fingers.jpg", "media/anchor-explain.jpg",
                                  "media/anchor-count-fingers.jpg"])
        self.assertEqual(sorted(p.name for p in (self.base / "out" / "media").iterdir()),
                         ["anchor-count-fingers.jpg", "anchor-explain.jpg"])
        with mock.patch.object(C, "POSE_SETS", sets), self.assertRaisesRegex(E.ExplainerError, "Narrator"):
            E.write_source(self.unit / "notes.md", self.talk(NARRATED.format(lang="en").replace("| host.png",
                                                                                                "| @nobody")),
                           self.base / "out2")

    def test_description_has_the_credit(self) -> None:
        src = E.load_source(self.unit / "notes.md")
        text = E.description_intro(src, "en", narrated=True)
        self.assertIn("Based on the Example Co handbook, CC BY-SA 4.0", text)
        self.assertEqual(E.description_intro(src, "vi", narrated=True), text)  # the notes' own fields, any language

    def test_descriptions_have_no_ai_paragraph(self) -> None:
        # no AI text (decided 2026-12-11 and 2026-12-23)
        from motion_studio.publish import describe

        src = E.load_source(self.unit / "notes.md")
        for lang in ("en", "vi"):
            for narrated in (True, False):
                desc = describe(E.description_intro(src, lang, narrated), [(0, "Welcome"), (60, "Part 2")])
                self.assertIn("Chapters\n0:00 Welcome\n1:00 Part 2", desc)
                for word in ("made with ai", "có dùng ai", "ai voice", "synthetic"):
                    self.assertNotIn(word, desc.lower(), (lang, narrated))

    def test_narrated_talks_refuse_mixing_bare_lines_and_numbers_without_source(self) -> None:
        notes = self.unit / "notes.md"
        bad = {
            "a narrated talk has only 'Host:' lines": NARRATED.format(lang="en") + "Lan: Hello.\n",
            "shows a panel on every line": NARRATED.format(lang="en") + "[still]\nHost: Hello.\n",
            "need the header 'Narrator": "## A\n[points P | x]\nHost: Hello.\n",
            "Lan and Minh speak English only": "Lang: vi\n## A\nLan: Xin chào.\n",
            "Lang is one of": "Lang: fr\n## A\nLan: Hello.\n",
        }
        for message, text in bad.items():
            with self.subTest(message=message), self.assertRaisesRegex(E.ExplainerError, message):
                E.write_source(notes, self.talk(text), self.base / "out")
        with self.assertRaisesRegex(E.ExplainerError, "no source"):
            E.write_source(notes, self.talk(NARRATED.format(lang="en").replace("is 66", "is 67")), self.base / "out")
        with self.assertRaisesRegex(E.ExplainerError, "names its Job"):
            E.write_source(notes, self.talk(NARRATED.format(lang="en").replace("Job: en-example-u01\n", "")),
                           self.base / "out")


class NoAiLabelTests(unittest.TestCase):
    """Decided 2026-12-23: no AI label in a video. Scripts of videos not yet rendered say none (older dated scripts are
    history: their videos are rendered or uploaded, so they keep the line they were made with)."""

    LABEL = r"\b(AI voices?|made with AI|cloned by (a local )?AI|nhân bản bằng (một mô hình )?AI|Giọng AI|Làm bằng AI)\b"
    FROM = "2026-12-26"  # the first video set rendered after the decision

    def test_scripts_from_the_decision_on_carry_no_ai_label(self) -> None:
        checked = 0
        for path in sorted((ROOT / "samples").glob("*-20??-??-??/*.md")):
            day = path.parent.name[-10:]
            if day < self.FROM or not path.name.endswith((".talk.md", ".lesson.md")):
                continue
            checked += 1
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                self.assertNotRegex(line, re.compile(self.LABEL, re.I), f"{path.relative_to(ROOT)}:{n}")
        self.assertGreaterEqual(checked, 3)  # the 2026-12-28 set at least


class PilotTests(unittest.TestCase):
    """The committed pilots build: every number of their talks has a source (fake library, so no GPU images)."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.lib = fake_library(Path(self.tmp.name) / "lib")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def check(self, source: Path, talk: Path, job: str) -> dict:
        src, t = E.load_source(source), E.load_talk(talk)
        built = E.build_scenes(src, t, self.lib)
        self.assertEqual(E.job_name(src, t), job)
        chapters = [s for s in built.doc["scenes"] if "chapter" in s]
        self.assertGreaterEqual(len(chapters), 6)
        words = sum(len(s["narration"]["en"].split()) for s in built.doc["scenes"])
        self.assertTrue(1200 <= words <= 2000, words)  # about 8-15 min with the pauses
        reviewed = talk.with_name(talk.name.replace(".talk.md", ".factcheck.md"))
        if reviewed.is_file():  # a reviewed fact check names the narration this builder makes
            self.assertIn(f"Narration: {narration_hash(built.doc)[:12]}", reviewed.read_text(encoding="utf-8"))
        return built.doc

    def test_post_pilot(self) -> None:
        folder = ROOT / "samples" / "explainer-2026-11-27"
        doc = self.check(folder / "2026-11-27-ai-eng-p4", folder / "ai-eng-p4.talk.md", "en-2026-11-27-ai-eng-p4-explainer")
        panels = {s["visual"]["panel"]["type"] for s in doc["scenes"] if s["visual"]["kind"] == "card"}
        self.assertEqual(panels, {"code", "output", "chart", "points", "flow", "image"})

    def test_d2l_unit_1_in_both_languages(self) -> None:
        # The notes live in the private d2l-notes repo, cloned next to this one; CI has only the talk files.
        folder = ROOT / "samples" / "d2l" / "unit-01"
        notes = ROOT.parent / "d2l-notes" / "units" / "unit-01"
        if not (notes / "notes.en.md").is_file():
            self.skipTest("the d2l notes are in the private d2l-notes repo, not cloned here")
        for lang in ("en", "vi"):
            with self.subTest(lang=lang):
                src, t = E.load_source(notes / f"notes.{lang}.md"), E.load_talk(folder / f"{lang}.talk.md")
                built = E.build_scenes(src, t, None)
                self.assertEqual((E.job_name(src, t), built.doc["languages"]), (f"{lang}-d2l-u01", [lang]))
                self.assertGreaterEqual(sum(1 for s in built.doc["scenes"] if "chapter" in s), 6)

    def test_lesson_pilot(self) -> None:
        folder = ROOT / "samples" / "specialty-2026-11-27"
        self.check(folder / "saa-sqs-sns-eventbridge.md", folder / "saa-sqs-sns-eventbridge.talk.md",
                   "en-2026-11-27-saa-explainer")


class CardLayoutTests(unittest.TestCase):
    def test_code_rows_wrap_long_lines_at_a_space(self) -> None:
        line = "def bm25(docs, query, k1=1.5, b=0.75):  # " + "a long comment " * 8
        size, rows = C.code_rows([line, "    return 0"], 10, [[11, 11]], 900, 600, LIGHT)
        self.assertEqual(size, 30.0)
        self.assertEqual(rows[0][0], 10)
        self.assertIsNone(rows[1][0])  # a continuation row has no line number
        self.assertTrue("".join(t for t, *_ in rows[1][2]).startswith("    "))
        self.assertEqual([(n, lit) for n, lit, _ in rows if n], [(10, False), (11, True)])
        text = "".join(t for _, _, spans in rows[:-1] for t, *_ in spans)
        self.assertEqual(text.replace("    ", " ").split(), line.split())

    def test_highlighter_colours_keywords_strings_and_numbers(self) -> None:
        spans = C.code_spans('def f(x): return "a" + 1  # note', LIGHT)
        colour = {t.strip(): c for t, c, *_ in spans}
        self.assertEqual(colour["def"], C._style(LIGHT.code["Keyword"])[0])
        self.assertEqual(colour['"a"'], C._style(LIGHT.code["String"])[0])
        self.assertEqual(colour["1"], C._style(LIGHT.code["Number"])[0])
        self.assertEqual(colour["# note"], C._style(LIGHT.code["Comment"])[0])
        self.assertEqual(colour["f"], C._style(LIGHT.code["Name.Function"])[0])

    def test_chart_scales_to_max_and_flow_spreads_columns(self) -> None:
        bars = C.chart_layout([{"label": "a", "value": 14, "text": "14 of 28"}, {"label": "b", "value": 4}], 28, 700)
        self.assertEqual(bars, [("a", 350.0, "14 of 28"), ("b", 100.0, "4")])
        boxes = C.flow_boxes([["q"], ["a", "b", "c"]], (0, 0, 1000, 600))
        self.assertEqual(len(boxes[1]), 3)
        self.assertLess(boxes[0][0][0] + boxes[0][0][2], boxes[1][0][0])

    def test_frame_shows_the_chips_name_source_and_caption(self) -> None:
        v = {"kind": "card", "image": "x.jpg", "talk": "him", "name": "Minh", "part": "2 · Code",
             "label": "Draft", "badge": "Preview", "caption": {"text": "Two **lines**."},
             "panel": {"type": "points", "title": "Facts", "items": ["one"], "source": "toy.py, lines 4-5"}}
        svg = C.frame_svg(v, LIGHT, 1920, 1080)
        for text in ("Draft", "Preview", "Minh", "2 · Code", "toy.py, lines 4-5", "Facts", "lines"):
            self.assertIn(text, svg)

    def test_frame_has_no_blur_filter_and_the_shadow_layer_has_only_the_shadows(self) -> None:
        v = {"kind": "card", "image": "x.jpg", "talk": "her", "caption": {"text": "Hi."},
             "panel": {"type": "points", "items": ["one"]}}
        frame = C.frame_svg(v, LIGHT, 1920, 1080)
        self.assertNotIn("filter", frame)  # the per-scene SVG is cheap to rasterise (issue 79)
        self.assertNotIn(f'fill="{LIGHT.background}"', frame)  # transparent: laid over the shadow layer
        shadows = C.shadow_svg(v, LIGHT, 1920, 1080)
        self.assertIn(f'fill="{LIGHT.background}"', shadows)
        self.assertNotIn("feDropShadow", shadows)  # the boxes themselves are not in the layer
        self.assertNotIn("SourceGraphic", shadows)
        self.assertEqual(shadows.count('filter="url(#shadow)"'), 3)  # panel, inset frame, caption box
        no_caption = {k: x for k, x in v.items() if k != "caption"}
        self.assertEqual(C.shadow_svg(no_caption, LIGHT, 1920, 1080).count('filter="url(#shadow)"'), 2)
        # the layer depends on the layout, not on what the panel shows
        other = dict(v, panel={"type": "code", "lines": ["x = 1"]}, name="Minh", part="2 · Code")
        self.assertEqual(C.shadow_svg(other, LIGHT, 1920, 1080), shadows)

    def test_schema_knows_the_card(self) -> None:
        doc = {"version": 1, "title": {"en": "t"}, "languages": ["en"], "scenes": [
            {"id": "a", "narration": {"en": "Hi."}, "duration_s": 1,
             "visual": {"kind": "card", "image": "s.jpg", "talk": "her",
                        "panel": {"type": "chart", "bars": [{"label": "x", "value": 2}], "max": 4}}}]}
        self.assertEqual(validate(doc), [])
        doc["scenes"][0]["visual"]["panel"]["type"] = "table"
        self.assertTrue(validate(doc))
        doc["scenes"][0]["visual"]["panel"]["type"] = "chart"
        for pause, ok in (({"add_s": 30}, True), ({"add_s": 0}, False), ({"add_s": 31}, False), ({}, False),
                          ({"add_s": 5, "cue": "Your turn"}, False)):  # a card draws no cue
            doc["scenes"][0]["visual"]["pause"] = pause
            self.assertEqual(validate(doc) == [], ok, pause)
        self.assertIn("card", GENERATED_KINDS)
        self.assertIsInstance(ADAPTERS["card"], C.CardAdapter)


@unittest.skipUnless(HAVE_FFMPEG or REQUIRE_FFMPEG, "ffmpeg is not installed")
class CardClipTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        (self.base / "lib").mkdir()
        for name in ("still.jpg", "picture.png"):
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                            "testsrc2=s=640x360:d=1", "-frames:v", "1", str(self.base / "lib" / name)], check=True)
        self.wav = self.base / "line.wav"
        tone_burst(self.wav, 0.2, 0.6, 0.2)  # 1.0 s

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def clip(self, panel: dict) -> Path:
        v = {"kind": "card", "image": "lib/still.jpg", "talk": "her", "focus": [0.3, 0.4], "name": "Lan",
             "caption": {"text": "Hello."}, "panel": panel}
        req = BuildRequest(scene_id="s", lang="en", visual=v, base_dir=self.base, width=320, height=180, fps=10,
                           background=LIGHT.background, target_s=1.0, theme=LIGHT, audio=self.wav)
        work = self.base / f"w-{panel['type']}"
        work.mkdir()
        out = self.base / f"{panel['type']}.mp4"
        C.CardAdapter().build(req, out, work)
        self.assertEqual(count_video_frames(out), math.ceil(D.clip_seconds(v, 1.0, 1.0) * 10 - 1e-6))
        return out

    def test_code_and_image_cards_render(self) -> None:
        self.clip({"type": "code", "title": "toy.py", "lines": SCRIPT.splitlines()[3:5], "first_line": 4,
                   "highlight": [[5, 5]]})
        self.clip({"type": "image", "src": "lib/picture.png", "title": "The post"})

    def test_cards_share_one_cached_shadow_layer(self) -> None:
        self.clip({"type": "points", "items": ["one", "two"], "active": 1})
        self.clip({"type": "chart", "bars": [{"label": "a", "value": 2}], "shown": [0], "active": 0})
        layers = list((self.base / C.SHADOW_DIR).glob("shadow-*.png"))
        self.assertEqual(len(layers), 1)
        # under the panel's bottom edge the layer is darker than the page, far from every box it is the page
        rgb = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(layers[0]), "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        def pixel(x: float, y: float) -> tuple[int, ...]:
            i = (round(y * 180 / C.BASE_H) * 320 + round(x * 320 / C.BASE_W)) * 3
            return tuple(rgb[i:i + 3])
        page = tuple(int(LIGHT.background[k:k + 2], 16) for k in (1, 3, 5))
        self.assertEqual(pixel(1900, 1070), page)
        x, y, w, h = C.PANEL
        self.assertLess(sum(pixel(x + w / 2, y + h + 9)), sum(page) - 6)


if __name__ == "__main__":
    unittest.main()
