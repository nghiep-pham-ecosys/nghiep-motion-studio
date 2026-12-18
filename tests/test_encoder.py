"""The optional NVENC encoder: command construction, the preset and quality mapping, auto's probe. No GPU needed."""

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from motion_studio import cli, encoder as enc  # noqa: E402
from motion_studio.pipeline import PipelineError  # noqa: E402
from motion_studio.render import RenderOptions, plan, scene_video_job  # noqa: E402
from motion_studio.schema import load  # noqa: E402
from motion_studio.shorts import ShortOptions, Window, encode_cmd, layout  # noqa: E402
from motion_studio.subtitles import burn_cmd  # noqa: E402
from motion_studio.theme import get_theme  # noqa: E402
from test_pipeline import Fixture  # noqa: E402

SAMPLE = ROOT / "samples" / "three-scenes" / "scenes.json"
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def after(cmd: list[str], flag: str) -> str:
    return cmd[cmd.index(flag) + 1]


class ResetProbe(unittest.TestCase):
    def setUp(self):
        enc._probed.clear()
        self.addCleanup(enc._probed.clear)


class MappingTest(unittest.TestCase):
    def test_x264_args_are_unchanged(self):
        self.assertEqual(enc.video_args("libx264", "medium", 20), ["-c:v", "libx264", "-preset", "medium", "-crf", "20"])

    def test_nvenc_args(self):
        args = enc.video_args("h264_nvenc", "medium", 20)
        self.assertEqual(after(args, "-c:v"), "h264_nvenc")
        self.assertEqual(after(args, "-preset"), "p5")
        self.assertEqual(after(args, "-rc"), "vbr")
        self.assertEqual(after(args, "-cq"), str(20 + enc.CQ_OFFSET))
        self.assertEqual(after(args, "-b:v"), "0")
        self.assertEqual(after(args, "-profile:v"), "high")
        self.assertNotIn("-crf", args)

    def test_preset_table(self):
        self.assertEqual(enc.nvenc_preset("ultrafast"), "p1")
        self.assertEqual(enc.nvenc_preset("fast"), "p4")
        self.assertEqual(enc.nvenc_preset("medium"), "p5")
        self.assertEqual(enc.nvenc_preset("veryslow"), "p7")
        self.assertEqual(enc.nvenc_preset("p3"), "p3")  # NVENC names pass through
        self.assertEqual(sorted(set(enc.NVENC_PRESETS.values())), [f"p{i}" for i in range(1, 8)])
        with self.assertRaises(enc.EncoderError):
            enc.nvenc_preset("p9")

    def test_cq_stays_in_range(self):
        self.assertEqual(enc.nvenc_cq(0), max(0, enc.CQ_OFFSET))
        self.assertEqual(enc.nvenc_cq(51), min(51, 51 + enc.CQ_OFFSET))

    def test_nvenc_jobs_are_capped(self):
        self.assertEqual(enc.cap_jobs("h264_nvenc", 8), enc.NVENC_MAX_JOBS)
        self.assertEqual(enc.cap_jobs("h264_nvenc", 1), 1)
        self.assertEqual(enc.cap_jobs("libx264", 8), 8)

    def test_default_comes_from_the_environment(self):
        self.assertEqual(enc.default_encoder({}), "libx264")
        self.assertEqual(enc.default_encoder({enc.ENCODER_ENV: " auto "}), "auto")
        with self.assertRaises(enc.EncoderError):
            enc.default_encoder({enc.ENCODER_ENV: "x265"})

    def test_options_check_the_encoder(self):
        self.assertEqual(RenderOptions().encoder, "libx264")
        self.assertEqual(ShortOptions().encoder, "libx264")
        for make in (RenderOptions, ShortOptions):
            with self.assertRaises(ValueError):
                make(encoder="x265")
            with self.assertRaises(ValueError):
                make(encoder="h264_nvenc", preset="nope")
            make(encoder="libx264", preset="nope")  # x264 presets are ffmpeg's business, as before


class CommandTest(unittest.TestCase):
    """Both encoders keep yuv420p, the BT.709 flags, the frame count and the timescale."""

    def setUp(self):
        self.scenes = load(SAMPLE)
        self.timeline = plan(self.scenes, "en", RenderOptions())

    def scene_cmd(self, **kw):
        opts = RenderOptions(**kw)
        return scene_video_job(self.scenes, self.scenes.scenes[0], "en", self.timeline[0], "v.mp4", opts).cmd

    def test_scene_encode(self):
        x264, nvenc = self.scene_cmd(), self.scene_cmd(encoder="h264_nvenc", preset="slow", crf=23)
        self.assertEqual(after(x264, "-c:v"), "libx264")
        self.assertEqual(after(x264, "-crf"), "20")
        self.assertEqual(after(nvenc, "-c:v"), "h264_nvenc")
        self.assertEqual(after(nvenc, "-preset"), "p6")
        self.assertEqual(after(nvenc, "-cq"), str(23 + enc.CQ_OFFSET))
        for cmd in (x264, nvenc):
            self.assertEqual(after(cmd, "-pix_fmt"), "yuv420p")
            i = cmd.index("-colorspace")
            self.assertEqual(cmd[i:i + len(BT709)], BT709)
            self.assertEqual(after(cmd, "-frames:v"), str(self.timeline[0].frames))
            self.assertEqual(after(cmd, "-video_track_timescale"), str(self.scenes.fps * 1000))
            self.assertIn("format=yuv420p", after(cmd, "-vf"))
        # only the codec options differ
        strip = lambda c: [a for a in c[:c.index("-c:v")]] + c[c.index("-pix_fmt"):]  # noqa: E731
        self.assertEqual(strip(x264), strip(nvenc))

    def test_burn(self):
        x264 = burn_cmd(Path("v.mp4"), "subs.srt", Path("o.mp4"), 1920, 1080)
        nvenc = burn_cmd(Path("v.mp4"), "subs.srt", Path("o.mp4"), 1920, 1080, encoder="h264_nvenc")
        self.assertEqual(after(x264, "-c:v"), "libx264")
        self.assertEqual(after(nvenc, "-c:v"), "h264_nvenc")
        for cmd in (x264, nvenc):
            self.assertEqual(after(cmd, "-pix_fmt"), "yuv420p")
            self.assertEqual(after(cmd, "-color_range"), "tv")
            self.assertEqual(after(cmd, "-c:a"), "copy")

    def test_short(self):
        w = Window(30, 1530, 30, "chapter", "sentence", "Part 1")
        lay = layout(1080, 1920, 1920, 1080)
        theme = get_theme(None)
        x264 = encode_cmd(Path("v.mp4"), w, lay, theme, True, Path("o.mp4"), ShortOptions())
        nvenc = encode_cmd(Path("v.mp4"), w, lay, theme, True, Path("o.mp4"), ShortOptions(encoder="h264_nvenc"))
        self.assertEqual(after(x264, "-c:v"), "libx264")
        self.assertEqual(after(nvenc, "-c:v"), "h264_nvenc")
        for cmd in (x264, nvenc):
            self.assertEqual(after(cmd, "-frames:v"), "1500")
            self.assertEqual(after(cmd, "-pix_fmt"), "yuv420p")
            self.assertEqual(after(cmd, "-color_primaries"), "bt709")


class AutoTest(ResetProbe):
    def test_auto_falls_back_when_the_probe_fails(self):
        logs = []
        got = enc.resolve("auto", "ffmpeg-x", probe=lambda _: "test encode failed: no device", log=logs.append)
        self.assertEqual(got, "libx264")
        self.assertEqual(len(logs), 1)
        self.assertIn("libx264", logs[0])
        self.assertIn("no device", logs[0])

    def test_auto_picks_nvenc_and_probes_once(self):
        calls, logs = [], []
        probe = lambda f: calls.append(f)  # noqa: E731  (returns None: the encoder works)
        self.assertEqual(enc.resolve("auto", "ffmpeg-y", probe=probe, log=logs.append), "h264_nvenc")
        self.assertEqual(enc.resolve("auto", "ffmpeg-y", probe=probe, log=logs.append), "h264_nvenc")
        self.assertEqual(calls, ["ffmpeg-y"])
        self.assertEqual(len(logs), 1)

    def test_fixed_encoders_never_probe(self):
        boom = mock.Mock(side_effect=AssertionError("probed"))
        self.assertEqual(enc.resolve("libx264", probe=boom), "libx264")
        self.assertEqual(enc.resolve("h264_nvenc", probe=boom), "h264_nvenc")
        with self.assertRaises(enc.EncoderError):
            enc.resolve("x265")

    def test_auto_command_uses_the_probe_result(self):
        with mock.patch.object(enc, "probe_nvenc", return_value="ffmpeg has no h264_nvenc encoder"), \
                redirect_stderr(io.StringIO()) as err:
            args = enc.video_args("auto", "medium", 20, "ffmpeg-z")
        self.assertEqual(after(args, "-c:v"), "libx264")
        self.assertIn("NOTE encoder auto: libx264", err.getvalue())

    def test_probe(self):
        def fake(listing="", code=0, stderr="", exc=None):
            def run(cmd, **_):
                if exc:
                    raise exc
                if "-encoders" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, stdout=listing)
                return subprocess.CompletedProcess(cmd, code, stdout="", stderr=stderr)
            return run

        listed = " V....D h264_nvenc   NVIDIA NVENC H.264 encoder (codec h264)\n"
        self.assertIsNone(enc.probe_nvenc(run=fake(listed)))
        self.assertIn("no h264_nvenc", enc.probe_nvenc(run=fake(" V..... libx264  x264\n")))
        why = enc.probe_nvenc(run=fake(listed, 1, "[h264_nvenc] Cannot load libnvidia-encode.so.1\n"))
        self.assertIn("libnvidia-encode", why)
        self.assertIn("probe failed", enc.probe_nvenc(run=fake(exc=FileNotFoundError("ffmpeg"))))


class CliTest(unittest.TestCase):
    def test_every_encoding_command_takes_encoder(self):
        parser = cli.build_parser()
        for argv in (["render", "s.json"], ["shorts", "v.en.mp4"], ["subtitles", "v.en.mp4"], ["video", "t.json"],
                     ["lesson", "l.md"], ["explainer", "src"]):
            self.assertEqual(parser.parse_args(argv + ["--encoder", "h264_nvenc"]).encoder, "h264_nvenc", argv)
            self.assertIsNone(parser.parse_args(argv).encoder, argv)

    def test_env_var_is_the_default(self):
        args = cli.build_parser().parse_args(["render", "s.json"])
        with mock.patch.dict("os.environ", {enc.ENCODER_ENV: "h264_nvenc"}):
            self.assertEqual(cli._encoder(args), "h264_nvenc")
        with mock.patch.dict("os.environ", {enc.ENCODER_ENV: ""}):
            self.assertEqual(cli._encoder(args), "libx264")
        args.encoder = "auto"
        with mock.patch.dict("os.environ", {enc.ENCODER_ENV: "h264_nvenc"}):
            self.assertEqual(cli._encoder(args), "auto")  # the flag wins


class PipelineTest(Fixture):
    def test_encoder_reaches_render_and_shorts(self):
        _, calls, _ = self.pipeline(encoder="h264_nvenc", environ={"MOTION_STUDIO_ALLOW_GPU": "1"})
        by_cmd = {c[3]: c for c in calls}
        for step in ("render", "shorts"):
            self.assertEqual(by_cmd[step][-2:], ["--encoder", "h264_nvenc"], step)
        for step in ("narrate", "subtitles", "gate"):
            self.assertNotIn("--encoder", by_cmd[step], step)

    def test_no_encoder_adds_nothing(self):
        _, calls, _ = self.pipeline()
        self.assertFalse(any("--encoder" in c for c in calls))

    def test_bad_encoder_is_refused(self):
        with self.assertRaises(PipelineError):
            self.pipeline(encoder="x265")


if __name__ == "__main__":
    unittest.main()
