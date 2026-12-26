"""Tests for cards that follow the spoken line (issue 73): the matching rules, the camera, the static stretch measure,
the card drawing of the per-scene state and a real clip with a camera move and a breathing still."""

import copy
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from motion_studio import follow as F  # noqa: E402
from motion_studio.render import count_video_frames, ffmpeg_available  # noqa: E402
from motion_studio.schema import validate  # noqa: E402
from motion_studio.theme import LIGHT  # noqa: E402
from motion_studio.visuals import BuildRequest  # noqa: E402
from motion_studio.visuals import card as C  # noqa: E402
from motion_studio.visuals import dialogue as D  # noqa: E402
from test_dialogue import tone_burst  # noqa: E402

HAVE_FFMPEG = ffmpeg_available()
REQUIRE_FFMPEG = os.environ.get("MOTION_STUDIO_REQUIRE_FFMPEG") == "1"

ITEMS = ["**Input:** a task plus an environment", "**Interaction:** many turns of action and observation",
         "**Output:** a trajectory plus a changed environment"]
CODE = ["def rank(docs, query):", "    scores = [bm25(d, query) for d in docs]", "    top = sorted(scores)[-3:]",
        "    return top", "", "print(rank(DOCS, 'acme search'))  # 28"]


class WordTests(unittest.TestCase):
    def test_words_drop_stop_words_and_read_symbols(self) -> None:
        self.assertEqual(F.words("The **Input:** is 70 % of τ-bench, plus three tasks"),
                         ["input", "70", "percent", "tau", "bench", "plus", "3", "task"])
        self.assertEqual(F.words("MMLU has about 14,000 examples"), ["mmlu", "14000", "example"])

    def test_a_word_in_every_item_tells_nothing(self) -> None:
        s = F.scores("The environment matters.", ITEMS)
        self.assertEqual(s[1], 0.0)
        self.assertGreater(s[0], 0.0)
        self.assertEqual(s[0], s[2])  # environment is in items 0 and 2
        self.assertEqual(F.scores("A plus sign.", ["a plus b", "c plus d"]), [0.0, 0.0])


class PointsTests(unittest.TestCase):
    def test_the_spoken_item_is_active_and_kept_until_the_next_one(self) -> None:
        sentences = ["How is an agent benchmark different?", "Three ways.", "The input is not just a prompt.",
                     "It is more than that.", "The interaction is not one response.", "And the output is not text."]
        states = F.points_states(ITEMS, sentences)
        self.assertEqual(states, [{}, {}, {"active": 0}, {"active": 0}, {"active": 1}, {"active": 2}])

    def test_ties_keep_the_current_item_then_take_the_next(self) -> None:
        items = ["Easy to run", "Easy to verify", "Durable"]
        self.assertEqual(F.best_item("Is it easy?", items), 0)
        self.assertEqual(F.best_item("Is it easy?", items, current=1), 1)
        self.assertEqual(F.best_item("A plain sentence.", items, current=1), None)
        self.assertEqual(F.best_item("Easy to verify: checked by a script.", items, current=0), 1)

    def test_a_common_word_alone_is_no_match(self) -> None:
        items = ["What a benchmark is", "Agent benchmark", "A good benchmark", "Wrong benchmarks", "Recap"]
        self.assertIsNone(F.best_item("The lecture is about benchmark design.", items))  # in 4 of 5 items

    def test_a_single_item_matches_its_words_and_number_words(self) -> None:
        self.assertEqual(F.points_states(["Question 1 | Three ways?"], ["Question one.", "Thanks."]),
                         [{"active": 0}, {"active": 0}])


class ChartTests(unittest.TestCase):
    BARS = [{"label": "System A", "value": 70.0, "text": "70"}, {"label": "System B", "value": 67.0}]

    def test_bars_appear_when_named(self) -> None:
        states = F.chart_states(self.BARS, ["Here is an example.", "System B scores 67.", "At face value, 70 beats 67.",
                                            "But the gap is small."])
        self.assertEqual(states, [{"shown": []}, {"shown": [1], "active": 1}, {"shown": [0, 1], "active": 0},
                                  {"shown": [0, 1], "active": 0}])

    def test_a_chart_never_named_shows_every_bar(self) -> None:
        self.assertEqual(F.chart_states(self.BARS, ["Look at this.", "Nice."]), [{}, {}])


class CodeTests(unittest.TestCase):
    def test_identifiers_and_numbers_pick_the_lines(self) -> None:
        self.assertEqual(F.code_lines(CODE, 10, "Then bm25 scores each document."), [11])
        self.assertEqual(F.code_lines(CODE, 10, "It prints 28."), [15])
        self.assertEqual(F.code_lines(CODE, 10, "sorted keeps the top three."), [12])

    def test_line_references_win_inside_the_window_only(self) -> None:
        self.assertEqual(F.code_lines(CODE, 10, "Look at lines 12 to 13."), [12, 13])
        self.assertEqual(F.code_lines(CODE, 10, "Line 40 is elsewhere, bm25 is here."), [11])

    def test_common_names_and_keywords_point_at_nothing(self) -> None:
        self.assertEqual(F.code_lines(CODE, 10, "Then def returns the result."), [])  # keywords, no names
        self.assertEqual(F.code_lines(CODE, 10, "The query goes in."), [10, 11])  # a name on 2 of 6 lines
        lines = [f"x{k} = query + {k}" for k in range(6)]
        self.assertEqual(F.code_lines(lines, 1, "Every line uses query."), [])

    def test_highlight_follows_the_line_and_falls_back_to_the_cards(self) -> None:
        panel = {"type": "code", "lines": CODE, "first_line": 10, "highlight": [[13, 13]]}
        states = F.code_states(panel, ["Here is the function.", "bm25 scores each one.", "That is fast.",
                                       "It prints 28."])
        self.assertEqual([s["highlight"] for s in states], [[[13, 13]], [[11, 11]], [[11, 11]], [[15, 15]]])
        self.assertEqual(F.ranges([4, 5, 7, 5]), [[4, 5], [7, 7]])


def card(sid: str, text: str, panel: dict) -> dict:
    return {"id": sid, "narration": {"en": text}, "duration_s": 1,
            "visual": {"kind": "card", "image": "s.png", "talk": "him", "caption": {"text": text}, "panel": panel}}


class FollowCardsTests(unittest.TestCase):
    def scenes(self) -> list[dict]:
        points = {"type": "points", "title": "Agent benchmark", "items": ITEMS}
        chart = {"type": "chart", "title": "Scores", "bars": ChartTests.BARS}
        return [card("a1", "Three ways.", points), card("a2", "The input is a task.", points),
                card("a3", "The output is a trajectory.", points), card("b1", "System A gets 70.", chart),
                {"id": "c1", "narration": {"en": "Hi."}, "duration_s": 1, "visual": {"kind": "illustrated",
                                                                                     "image": "s.png", "talk": "her"}},
                card("d1", "The interaction comes back.", points)]

    def test_each_scene_gets_its_state_and_a_share_of_its_panels_move(self) -> None:
        scenes = self.scenes()
        shared = scenes[0]["visual"]["panel"]
        F.follow_cards(scenes, "en")
        panels = [s["visual"].get("panel", {}) for s in scenes]
        self.assertEqual([p.get("active") for p in panels], [None, 0, 2, 0, None, 1])
        self.assertNotIn("active", shared)  # the shared panel is copied, never changed
        cams = [s["visual"].get("camera") for s in scenes]
        self.assertEqual([c and c["move"] for c in cams], ["in", "in", "in", "right", None, "out"])
        self.assertEqual((cams[0]["from"], cams[2]["to"]), (0.0, 1.0))
        self.assertEqual(cams[0]["to"], cams[1]["from"])
        self.assertEqual((cams[3]["from"], cams[3]["to"], cams[3]["amount"]), (0.0, 1.0, F.PAN_ZOOM))
        self.assertLessEqual(cams[0]["amount"], F.PUSH_MAX)
        doc = {"version": 1, "title": {"en": "t"}, "languages": ["en"], "scenes": scenes}
        self.assertEqual(validate(doc), [])

    def test_the_schema_refuses_a_state_outside_the_panel(self) -> None:
        scenes = self.scenes()
        F.follow_cards(scenes, "en")
        doc = {"version": 1, "title": {"en": "t"}, "languages": ["en"], "scenes": scenes}
        for path, value, message in ((("panel", "active"), 3, "not an item"), (("panel", "shown"), [2], "does not have"),
                                     (("camera", "from"), 0.9, "runs past")):
            bad = copy.deepcopy(doc)
            target = bad["scenes"][0 if path[0] == "camera" or path[1] == "active" else 3]["visual"]
            target[path[0]][path[1]] = value
            with self.subTest(path=path):
                self.assertTrue(any(message in e for e in validate(bad)))
        bad = copy.deepcopy(doc)
        bad["scenes"][0]["visual"]["camera"]["move"] = "spin"
        self.assertTrue(validate(bad))


class StaticStretchTests(unittest.TestCase):
    def test_same_frame_without_a_camera_move_adds_up(self) -> None:
        points = {"type": "points", "title": "T", "items": ITEMS}
        scenes = [card("a", "One.", points), card("b", "Two.", points), card("c", "Three.", dict(points, active=1)),
                  card("d", "Four.", dict(points, active=1))]
        runs = F.static_stretches(scenes, [3.0, 4.0, 2.0, 2.5])
        self.assertEqual(runs[0], (7.0, ["a", "b"]))
        self.assertEqual(runs[1], (4.5, ["c", "d"]))
        scenes[1]["visual"]["camera"] = {"move": "in", "amount": 0.03, "from": 0.2, "to": 0.6}
        self.assertEqual(F.static_stretches(scenes, [3.0, 4.0, 2.0, 2.5])[0], (4.5, ["c", "d"]))
        self.assertEqual(F.static_stretches(scenes, [3.0, 4.0, 2.0, 2.5], count_camera=False)[0], (7.0, ["a", "b"]))

    def test_an_illustrated_still_always_moves(self) -> None:
        scenes = [{"id": "x", "visual": {"kind": "illustrated", "image": "s.png"}}]
        self.assertEqual(F.static_stretches(scenes, [9.0]), [])

    def test_clips_and_images_with_motion_move_titles_do_not(self) -> None:
        self.assertTrue(F.moves({"kind": "video", "src": "a.mp4"}))
        self.assertTrue(F.moves({"kind": "diagram", "nodes": []}))
        self.assertTrue(F.moves({"kind": "image", "src": "a.png", "motion": "zoom-in"}))
        self.assertFalse(F.moves({"kind": "image", "src": "a.png"}))
        self.assertFalse(F.moves({"kind": "title", "text": {"en": "Acme"}}))


class CardDrawingTests(unittest.TestCase):
    def visual(self, panel: dict) -> dict:
        return {"kind": "card", "image": "x.png", "talk": "him", "caption": {"text": "Hi."}, "panel": panel}

    def test_points_dim_the_items_after_the_active_one(self) -> None:
        panel = {"type": "points", "title": "T", "items": ["one", "two", "three"]}
        self.assertNotIn(f'opacity="{C.DIM}"', C.frame_svg(self.visual(panel), LIGHT, 1920, 1080))
        svg = C.frame_svg(self.visual(dict(panel, active=1)), LIGHT, 1920, 1080)
        self.assertEqual(svg.count(f'<g opacity="{C.DIM}">'), 1)
        self.assertLess(svg.index('fill-opacity="0.12"'), svg.index(">two<"))
        self.assertLess(svg.index(">two<"), svg.index(f'<g opacity="{C.DIM}">'))

    def test_chart_draws_tracks_for_bars_not_named(self) -> None:
        panel = {"type": "chart", "title": "T", "bars": ChartTests.BARS, "shown": [0], "active": 0}
        svg = C.frame_svg(self.visual(panel), LIGHT, 1920, 1080)
        self.assertIn(">70<", svg)
        self.assertNotIn(">67<", svg)
        self.assertIn('stroke-width="5"', svg)

    def test_the_content_view_grows_by_the_zoom(self) -> None:
        panel = {"type": "points", "title": "T", "items": ["one"]}
        box = C.move_box(panel)
        view = C.move_view(box, 0.05)
        self.assertAlmostEqual(view[2], box[2] * 1.05)
        self.assertAlmostEqual(view[0] + view[2] / 2, box[0] + box[2] / 2)
        svg = C.content_svg(self.visual(panel), LIGHT, 200, 100, view)
        self.assertIn(">one<", svg)
        self.assertNotIn(">T<", svg)  # the title stays still, outside the moving box

    def test_camera_and_breath_expressions(self) -> None:
        z = C.camera_zoompan({"move": "in", "amount": 0.05, "from": 0.25, "to": 0.5}, 31, 30, 640, 360)
        self.assertIn("z='1+0.0500*", z)
        self.assertIn("(0.2500+0.2500*on/30)", z)
        self.assertIn("d=31:s=640x360:fps=30", z)
        self.assertEqual(C.camera_zoompan({"move": "in", "amount": 0.05, "from": 0.25, "to": 0.5}, 31, 30, 640, 360, 31), z)
        held = C.camera_zoompan({"move": "in", "amount": 0.05, "from": 0.25, "to": 0.5}, 91, 30, 640, 360, 31)
        self.assertIn("(0.2500+0.2500*min(on\\,30)/30)", held)  # the same pace, then still
        self.assertIn("d=91:", held)
        pan = C.camera_zoompan({"move": "left", "amount": 0.04}, 10, 30, 64, 36)
        self.assertIn("z='1.0400'", pan)
        with self.assertRaises(Exception):
            C.camera_zoompan({"move": "spin", "amount": 0.04}, 10, 30, 64, 36)
        env = [0.0] * 10 + [0.5] * 20 + [0.0] * 10
        knots = C.breath(env, 40, 30)
        self.assertEqual(knots[0], (0, 0.0))
        self.assertEqual(max(v for _, v in knots), 1.0)
        self.assertEqual([f for f, _ in knots], list(range(0, 40, 5)))
        expr = C.breath_expr([(0, 0.0), (5, 1.0), (10, 1.0), (15, 0.0)])
        self.assertEqual(expr, "0+1.00*clip((on-0)/5\\,0\\,1)-1.00*clip((on-10)/5\\,0\\,1)")
        self.assertEqual(C.breath([0.0] * 5, 5, 30), [(0, 0.0)])


@unittest.skipUnless(HAVE_FFMPEG or REQUIRE_FFMPEG, "ffmpeg is not installed")
class MovingCardClipTests(unittest.TestCase):
    def test_a_moving_card_with_a_breathing_still_has_every_frame(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for name in ("still.jpg", "picture.png"):
                subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                                "testsrc2=s=640x360:d=1", "-frames:v", "1", str(base / name)], check=True)
            wav = base / "line.wav"
            tone_burst(wav, 0.2, 0.6, 0.2)
            for k, (panel, move) in enumerate((({"type": "points", "title": "T", "items": ["one", "two"], "active": 1},
                                                "in"),
                                               ({"type": "image", "src": "picture.png"}, "left"))):
                v = {"kind": "card", "image": "still.jpg", "talk": "her", "caption": {"text": "Hello."}, "panel": panel,
                     "camera": {"move": move, "amount": 0.05, "from": 0.0, "to": 0.5}}
                req = BuildRequest(scene_id="s", lang="en", visual=v, base_dir=base, width=320, height=180, fps=10,
                                   background=LIGHT.background, target_s=1.0, theme=LIGHT, audio=wav)
                work = base / f"w{k}"
                work.mkdir()
                out = base / f"c{k}.mp4"
                C.CardAdapter().build(req, out, work)
                with self.subTest(move=move):
                    self.assertEqual(count_video_frames(out), math.ceil(D.clip_seconds(v, 1.0, 1.0) * 10 - 1e-6))


if __name__ == "__main__":
    unittest.main()
