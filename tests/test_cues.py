"""Tests for the rule tagger: the intent of a spoken line and the camera move of an illustrated still."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cues as C  # noqa: E402


class IntentTests(unittest.TestCase):
    def test_each_intent(self) -> None:
        cases = {
            "Hello, and welcome to English for engineers.": "greeting",
            "That's all for today. See you in the next lesson.": "greeting",
            "Bye, and keep practising.": "greeting",
            "Thank you. Now Part 3.": "greeting",
            "How do you ship a widget?": "question",
            "“Why did the build fail?”": "question",
            "Why is this a band 7 essay? Here are the notes.": "question",
            "Part one: ten words. Listen, then repeat after Minh.": "turn",
            "Now repeat the answer after Minh, sentence by sentence.": "turn",
            "Useful phrases from these answers. Repeat after me.": "turn",
            "Now a job interview. I ask, and Minh answers.": "turn",
            "Please start speaking now.": "turn",
            "The cache cut the cost by 40 %.": "number",
            "It took three tries.": "number",
            "It is cheap, but it is slow.": "contrast",
            "Use a queue instead of a cron job.": "contrast",
            "First, read the log.": "list",
            "Check the input, the output, and the cost.": "list",
            "Exactly, that is the point.": "agree",
            "I agree with the plan.": "agree",
            "The agent stops when the next call could pass the cost cap.": "explain",
            "It is only a lower bound.": "explain",
        }
        for text, want in cases.items():
            self.assertEqual(C.intent(text), want, text)
            self.assertIn(want, C.INTENTS)

    def test_bold_marks_and_spaces_do_not_matter(self) -> None:
        self.assertEqual(C.intent("  **Why**   not?  "), "question")
        self.assertEqual(C.intents(["Hi.", "It works."]), ["greeting", "explain"])

    def test_reactions(self) -> None:
        self.assertEqual({n for n in C.INTENTS if C.wants_reaction(n)}, {"question", "turn"})


class MoveTests(unittest.TestCase):
    def test_the_rules(self) -> None:
        names = ["greeting", "question", "question", "number", "contrast", "turn", "turn"]
        opens = [True] + [False] * 6
        two = [True, True, False, False, False, True, True]
        self.assertEqual(C.camera_moves(names, opens, two),
                         ["pull-out", "pan", "push-in", "punch-in", "pull-out", "pan", "pan"])

    def test_plain_lines_take_turns(self) -> None:
        moves = C.camera_moves(["explain"] * 6, [False] * 6, [True, True, True, False, False, False])
        self.assertEqual(moves, ["push-in", "pull-out", "pan", "push-in", "pull-out", "punch-in"])
        self.assertTrue(set(moves) <= set(C.MOVES))

    def test_a_run_of_numbers_does_not_keep_one_move(self) -> None:
        moves = C.camera_moves(["number"] * 6, [False] * 6, [False] * 6)
        self.assertEqual(moves, ["punch-in", "push-in", "punch-in", "pull-out", "punch-in", "push-in"])
        moves = C.camera_moves(["contrast", "contrast", "agree", "agree"], [False] * 4, [False] * 4)
        self.assertEqual(moves, ["pull-out", "push-in", "punch-in", "pull-out"])

if __name__ == "__main__":
    unittest.main()
