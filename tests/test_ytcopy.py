"""The YouTube copy fields and layouts (docs/youtube-description-template.md). Synthetic data only (Acme)."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import ytcopy as Y  # noqa: E402


class FieldTests(unittest.TestCase):
    def test_fields_lists_and_wrapped_lines(self):
        reader = Y.read_header([
            "Title: not a copy field",
            "Hook: Acme cut its build from 14 to 4 minutes.",
            "  One cache did it.",
            "Bullets:",
            "- The cache key",
            "* The numbers",
            "",
            "Credits: Voice model: mine | Based on Acme notes (CC BY 4.0)",
            "Sources:",
            "- Acme cache docs: https://acme.example/cache",
            "## A heading ends the header",
        ], "test")
        block = reader.block()
        self.assertEqual(block["hook"], "Acme cut its build from 14 to 4 minutes. One cache did it.")
        self.assertEqual(block["bullets"], ["The cache key", "The numbers"])
        self.assertEqual(block["credits"], ["Voice model: mine", "Based on Acme notes (CC BY 4.0)"])
        self.assertEqual(list(block), ["hook", "bullets", "sources", "credits"])  # template order

    def test_a_key_or_a_heading_ends_a_wrapped_field(self):
        reader = Y.read_header(["Hook: One line.", "Job: en-x", "SummaryVI: Một câu.", "# Heading"], "test")
        self.assertEqual(reader.block(), {"hook": "One line.", "summary_vi": "Một câu."})

    def test_shorts_and_their_errors(self):
        reader = Y.read_header(["Short words: Ten words #Shorts | Said twice. | Mười từ."], "test")
        self.assertEqual(reader.shorts, {"words": {"title": "Ten words", "line": "Said twice.", "vi": "Mười từ."}})
        self.assertEqual(Y.parse_short("Only a title", "x"), {"title": "Only a title"})
        with self.assertRaisesRegex(Y.CopyError, "Short: title"):
            Y.parse_short(" | line", "x")

    def test_limits(self):
        with self.assertRaisesRegex(Y.CopyError, "at most 8 bullets"):
            Y.clean({"bullets": [f"b{n}" for n in range(9)]})
        with self.assertRaisesRegex(Y.CopyError, "over 1200"):
            Y.clean({"hook": "x" * 1201})

    def test_defaults_add_known_links_once_and_keep_written_sources(self):
        block = Y.with_defaults({"links": ["Blog: https://acme.example/a"]},
                                links=["Blog note: https://acme.example/a", "Notes: https://acme.example/b"],
                                sources=["S: https://acme.example/s"], credits=["C"])
        self.assertEqual(block["links"], ["Blog: https://acme.example/a", "Notes: https://acme.example/b"])
        self.assertEqual((block["sources"], block["credits"]), (["S: https://acme.example/s"], ["C"]))
        kept = Y.with_defaults({"sources": ["Mine: https://acme.example/m"]}, sources=["S: https://acme.example/s"])
        self.assertEqual(kept["sources"], ["Mine: https://acme.example/m"])

    def test_samples_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            inside = Path(tmp) / "samples" / "lesson-2030-01-02" / "x.lesson.md"
            self.assertEqual(Y.samples_link(inside, "Notes"),
                             "Notes: " + Y.SAMPLES_URL + "lesson-2030-01-02")
            self.assertIsNone(Y.samples_link(Path(tmp) / "elsewhere" / "x.md", "Notes"))


class SourcesTests(unittest.TestCase):
    def test_sources_slides_and_readings_paragraphs(self):
        text = "\n".join([
            "# Lesson 2030-01-02: Acme queues",
            "Slides: https://acme.example/slides.pdf",
            "",
            "Readings: Doe, \"Queues\" (Acme), https://acme.example/queues · Roe, Retries,",
            "https://acme.example/retries",
            "",
            "## Concept",
            "Sources:",
            "",
            "- Visibility timeout: https://acme.example/timeout and the quota page,",
            "  https://acme.example/quota-limits.html",
            "",
            "Plain text after the list.",
        ])
        self.assertEqual(Y.lesson_sources(text), [
            "Slides: https://acme.example/slides.pdf",
            "Doe, \"Queues\" (Acme): https://acme.example/queues",
            "Roe, Retries: https://acme.example/retries",
            "Visibility timeout: https://acme.example/timeout",
            "the quota page: https://acme.example/quota-limits.html",
        ])


class VoiceTests(unittest.TestCase):
    def test_voices_used_follow_scene_speaker_and_mix(self):
        doc = {"speakers": {"narrator": {"en": {"engine": "clone-en", "voice": "clone"}},
                            "guest": {"en": {"engine": "kokoro", "voice": "af_heart"}}},
               "voice_mix": {"policy": "narrator", "narrator": "narrator"},
               "scenes": [{"narration": {"en": "Hi."}}, {"narration": {"en": "Hello."}, "speaker": "guest"},
                          {"narration": {"en": "Bye."}, "voice": {"en": {"engine": "kokoro", "voice": "af_heart@0.8"}}}]}
        self.assertEqual(Y.voices_used(doc, "en"), [("clone-en", "clone"), ("kokoro", "af_heart")])
        self.assertEqual(Y.voice_credit(Y.voices_used(doc, "en")),
                         "Voice models: Chatterbox (MIT), cloned from my own voice; Kokoro-82M (Apache-2.0).")
        doc["scenes"] = doc["scenes"][:1]  # the guest is cast but never read: no credit for it
        self.assertEqual(Y.voice_credit(Y.voices_used(doc, "en")),
                         "Voice model: Chatterbox (MIT), cloned from my own voice.")
        self.assertIsNone(Y.voice_credit([]))
        self.assertEqual(Y.voice_credit([("vieneu", "clone")]),
                         "Voice model: VieNeu-TTS (Apache-2.0), cloned from my own voice.")
        self.assertEqual(Y.voice_credit([("clone", "clone")]), Y.voice_credit([("vieneu", "clone")]))
        self.assertEqual(Y.voice_credit([("vieneu", "Ly")]), "Voice model: VieNeu-TTS (Apache-2.0).")

    def test_repo_visibility_reads_the_manifest_and_its_overlay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "repos.yaml").write_text("repos:\n  - { name: acme-app, path: a, visibility: public }\n"
                                             "  - { name: acme-notes, path: b, visibility: private }\n")
            (root / "private" / "ops").mkdir(parents=True)
            (root / "private" / "ops" / "repos.private.yaml").write_text(
                "repos:\n  - { name: acme-secret, path: c, visibility: private }\n")
            from unittest import mock
            with mock.patch.dict("os.environ", {}, clear=False):
                import os
                os.environ.pop(Y.REPOS_ENV, None)
                got = Y.repo_visibility(root / "deep" / "folder")
            self.assertEqual(got, {"acme-app": "public", "acme-notes": "private", "acme-secret": "private"})


class LayoutTests(unittest.TestCase):
    def test_long_layout_order_and_fallbacks(self):
        text = Y.long_description({"summary_vi": "Một câu."}, [(0, "Intro"), (40, "Cache"), (90, "Numbers"),
                                                              (200, "Recap")], "Acme builds", "A list", "Voice model: X.")
        self.assertEqual(text, "Acme builds\n\nIn this video\n- Cache\n- Numbers\n\nTiếng Việt\nMột câu.\n\n"
                               "Chapters\n0:00 Intro\n0:40 Cache\n1:30 Numbers\n3:20 Recap\n\n"
                               "Credits\n- Voice model: X.\n\nPlaylist: A list")
        self.assertEqual(Y.missing({}), ["the hook (Hook:)", "the Vietnamese block (SummaryVI:)",
                                         "the Links or Sources block (Links:, Sources:)"])
        self.assertNotIn("made with ai", text.lower())

    def test_short_layout(self):
        self.assertEqual(Y.short_description("One  sentence.", "Acme builds", "abcdef123", "A list", "Một dòng."),
                         "One sentence.\nFull video: Acme builds https://youtu.be/abcdef123\nPlaylist: A list\n"
                         "Tiếng Việt: Một dòng.")
        self.assertEqual(Y.short_description("One.", "Acme builds"), "One.\nFull video: Acme builds")


if __name__ == "__main__":
    unittest.main()
