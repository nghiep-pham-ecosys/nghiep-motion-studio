"""motion-studio thumbnail: the text limits, the layout, the character's outline, the picture and its check."""

import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import cli, thumbnail as th  # noqa: E402
from motion_studio.characters import load_registry  # noqa: E402
from motion_studio.theme import contrast_ratio  # noqa: E402

FFMPEG = shutil.which("ffmpeg")
if FFMPEG is None and os.environ.get("MOTION_STUDIO_REQUIRE_FFMPEG"):
    raise RuntimeError("ffmpeg is required for these tests")


def overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


class LayoutTest(unittest.TestCase):
    def test_at_least_three_styles_that_differ_in_ground_and_boxes(self):
        self.assertGreaterEqual(len(th.STYLES), 3)
        self.assertEqual(len({s.ground for s in th.STYLES.values()}), len(th.STYLES))
        self.assertEqual(len({(s.line1, s.host) for s in th.STYLES.values()}), len(th.STYLES))

    def test_boxes_are_in_the_frame_and_keep_the_length_corner_free(self):
        for s in th.STYLES.values():
            for box in (s.line1, s.line2):
                self.assertTrue(0 <= box[0] < box[2] <= th.W and 0 <= box[1] < box[3] <= th.H, s.name)
            for box in (s.line1, s.line2, s.host):
                self.assertFalse(overlap(box, th.CORNER), f"{s.name}: {box}")
            self.assertFalse(overlap(s.line1, s.line2), s.name)

    def test_every_text_colour_has_strong_contrast(self):
        for s in th.STYLES.values():
            for n in (0, 1):
                for colour in (s.plain[n], s.accent[n]):
                    self.assertGreaterEqual(contrast_ratio(colour, s.ground[n]), 5, f"{s.name} line {n + 1} {colour}")

    def test_line_limits(self):
        self.assertEqual(th.clean_line("  is  not 86% ", "line 2"), "is not 86%")
        self.assertEqual(th.clean_line("x" * 22, "line 1"), "x" * 22)
        for text, message in (("x" * 23, "23 characters"), ("  ", "empty"), ("a\x07b", "control")):
            with self.assertRaisesRegex(th.ThumbnailError, message):
                th.clean_line(text, "line 1")

    def test_fit_condenses_before_it_shrinks(self):
        self.assertEqual(th.fit((0, 0, 100, 50), (0, 0, 400, 100)), (2, 2))  # the height limits
        sx, sy = th.fit((0, 0, 400, 50), (0, 0, 400, 100))
        self.assertAlmostEqual(sx, 1)
        self.assertAlmostEqual(sy, 1 / th.SQUEEZE)

    def test_a_break_leaves_no_stub(self):
        self.assertEqual(th._rows("It moved to 8443"), [["It moved to 8443"], ["It moved", "to 8443"], ["It moved to", "8443"]])
        self.assertEqual(th._rows("443?"), [["443?"]])

    def test_default_style_depends_on_the_text_only(self):
        self.assertEqual(th.default_style("a", "b"), th.default_style("a", "b"))
        self.assertGreater(len({th.default_style(str(n), "x") for n in range(20)}), 2)


class CutoutTest(unittest.TestCase):
    def test_every_thumbnail_character_and_pose_has_an_outline_of_its_current_picture(self):
        for cid, char in load_registry().items():
            if "thumbnail" in char.places:
                for pose, _, picture in th.poses(cid):
                    cut = th.cutout(cid, pose)  # raises when the picture changed after the outline was traced
                    self.assertEqual(cut.picture, picture)
                    self.assertEqual(th.image_info(picture)[1:], cut.size)
                    self.assertRegex(cut.path, r"^(M[\d, ]+Z)+$")

    def test_the_pose_follows_the_text_and_unknown_names_are_refused(self):
        self.assertEqual(th.cutout("host", text="A or B?").pose, "question")
        self.assertEqual(th.cutout("kid-girl").pose, th.STILL)
        for args, message in ((("nobody",), "unknown character"), (("host", "dance"), "no pose 'dance'")):
            with self.assertRaisesRegex(th.ThumbnailError, message):
                th.cutout(*args)

    def test_the_figure_stays_out_of_the_corner_and_its_face_stays_in_the_frame(self):
        for cid in load_registry():
            for pose, _, _ in th.poses(cid):
                cut = th.cutout(cid, pose)
                for s in th.STYLES.values():
                    scale, x, y, flip = th.place(cut, s)
                    xs = [int(v) for v in re.findall(r"(\d+),", cut.path)]
                    right = x + scale * (cut.size[0] - min(xs) if flip else max(xs))
                    if s.side == "left":
                        self.assertLess(right + 10, th.CORNER[0], f"{s.name} {cid}/{pose}")
                    face = x + scale * cut.size[0] * (1 - cut.face_x if flip else cut.face_x)
                    self.assertTrue(70 < face < th.W - 70, f"{s.name} {cid}/{pose}: face at {face:.0f}")


@unittest.skipIf(FFMPEG is None, "ffmpeg is not installed")
class DrawTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def pixels(self, path, crop):
        x0, y0, x1, y1 = crop
        raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-vf", f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return [raw[c::3] for c in range(3)]

    def test_every_style_draws_a_valid_picture_with_a_plain_corner(self):
        for name in th.STYLES:
            done = th.draw("0.86", "is not 86%", self.dir / f"{name}.png", style=name)
            self.assertEqual(th.check_image(done.path), ("png", 1280, 720))
            self.assertEqual((done.style, done.character), (name, "host"))
            for channel in self.pixels(done.path, th.CORNER):
                self.assertLess(max(channel) - min(channel), 24, f"{name}: something is drawn in the corner")
        self.assertFalse(list(self.dir.glob(".*")), "no temporary file is left")

    def test_jpeg_and_the_accent(self):
        a = th.draw("A or B?", "Recall decides", self.dir / "a.jpg", style="night", accent=1)
        b = th.draw("A or B?", "Recall decides", self.dir / "b.jpg", style="night", accent=2)
        self.assertEqual(th.check_image(a.path), ("jpeg", 1280, 720))
        self.assertNotEqual(a.path.read_bytes(), b.path.read_bytes())

    def test_text_that_would_be_too_small_is_refused_and_writes_nothing(self):
        out = self.dir / "x.png"
        with self.assertRaisesRegex(th.ThumbnailError, "line 2 .* does not fit the night style"):
            th.draw("0.86", "W" * 22, out, style="night")
        self.assertFalse(out.exists())

    def test_the_sample_lines_are_readable_in_every_style(self):
        for text in ("It moved to 8443", "not O(n log n)", "Recall decides", "0 had proof"):
            for s in th.STYLES.values():
                rows, area, sx, sy = th.lay_out(text, "line 2", s.line2, s)
                self.assertGreaterEqual(sy * th.MEASURE, th.MIN_SIZE)
                self.assertGreaterEqual(sx / sy, th.SQUEEZE - 1e-9)
                self.assertLessEqual(sx * (area[2] - area[0]), s.line2[2] - s.line2[0] + 1e-6)
                self.assertLessEqual(sy * (area[3] - area[1]), s.line2[3] - s.line2[1] + 1e-6)

    def test_markup_in_the_text_is_drawn_as_text(self):
        self.assertTrue(th.draw("a < b & c", "x > 'y'", self.dir / "m.png", style="desk").path.is_file())

    def test_cli(self):
        out, err = io.StringIO(), io.StringIO()
        argv = ["thumbnail", "--line1", "443?", "--line2", "It moved to 8443", "--style", "poster", "--pose",
                "surprised", "--out", str(self.dir / "c.png")]
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(cli.main(argv), 0)
            self.assertEqual(cli.main([*argv[:2], "x" * 23, *argv[3:]]), 1)
        self.assertIn("style poster, host/surprised", out.getvalue())
        self.assertIn("FAIL line 1", err.getvalue())


if __name__ == "__main__":
    unittest.main()
