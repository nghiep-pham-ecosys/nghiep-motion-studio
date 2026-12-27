import io
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
import wave
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from guardskip import below_floor  # noqa: E402

from motion_studio import cli, gate  # noqa: E402
from motion_studio.render import (  # noqa: E402
    MAX_TRUE_PEAK_DBTP,
    SAMPLE_RATE,
    TARGET_LUFS,
    TARGET_TRUE_PEAK_DBTP,
    RenderError,
    RenderOptions,
    ffmpeg_available,
    aac_args,
    declick_filter,
    fit_encoded_peak,
    loudnorm_report,
    measure_mix_cmd,
    missing_audio,
    mux_cmd,
    normalize_mix_cmd,
    outlier_ceiling,
    plan,
    render,
    scene_audio_cmd,
    scene_video_job,
    window_peaks,
)
from motion_studio.schema import from_dict, load  # noqa: E402

SAMPLE = ROOT / "samples" / "three-scenes" / "scenes.json"
REQUIRE_FFMPEG = os.environ.get("MOTION_STUDIO_REQUIRE_FFMPEG") == "1"
FAST = RenderOptions(preset="ultrafast", crf=30)


def doc_with(scenes: list, fps: int = 30, languages=("en",)) -> dict:
    langs = list(languages)
    return {
        "version": 1,
        "title": {lang: "Acme demo" for lang in langs},
        "languages": langs,
        "output": {"width": 1920, "height": 1080, "fps": fps},
        "scenes": scenes,
    }


def title_scene(sid: str, seconds: float, langs=("en",)) -> dict:
    return {
        "id": sid,
        "narration": {lang: "Some words." for lang in langs},
        "duration_s": seconds,
        "visual": {"kind": "title", "text": {lang: f"Scene {sid}" for lang in langs}},
    }


def silence(path: Path, seconds: float = 0.1) -> None:
    """A WAV of silence: what a quiet scene in a narrated file needs."""
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 8000, 0, "NONE", ""))
        w.writeframes(bytes(2 * int(8000 * seconds)))


class MissingAudioTest(unittest.TestCase):
    """A narrated file with a scene that has no audio is refused before any frame; a silent file is not (issue 164)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        silence(self.dir / "a.wav")
        self.doc = doc_with([title_scene(s, 0.5, ("en", "vi")) for s in "abc"], languages=("en", "vi"))

    def problem(self, lang="en"):
        return missing_audio(from_dict(self.doc, self.dir, check_files=False), lang)

    def test_a_file_without_any_audio_is_silent_on_purpose(self):
        self.assertIsNone(self.problem())

    def test_a_scene_without_audio_next_to_voiced_ones(self):
        self.doc["scenes"][0]["audio"] = {"en": "a.wav"}
        self.assertRegex(self.problem(), r"2 of 3 .* no en narration audio: b, c; .*narrate <scenes.json> --lang en")
        self.assertIsNone(self.problem("vi"), "the other language has no narration at all")

    def test_a_named_file_that_does_not_exist(self):
        for scene in self.doc["scenes"]:
            scene["audio"] = {"en": "a.wav"}
        self.assertIsNone(self.problem())
        self.doc["scenes"][1]["audio"] = {"en": "gone.wav"}
        self.assertIn("audio: b (gone.wav not found);", self.problem())

    def test_the_timing_file_of_the_voice_step_marks_a_narrated_file(self):
        (self.dir / "audio" / "tts").mkdir(parents=True)
        (self.dir / "audio" / "tts" / "timing.en.json").write_text("{}")
        self.assertIn("a, b, c", self.problem())
        self.assertIsNone(self.problem("vi"))

    def test_a_long_list_is_cut(self):
        self.doc["scenes"] = [title_scene(f"s{i}", 1, ("en", "vi")) for i in range(14)]
        self.doc["scenes"][0]["audio"] = {"en": "a.wav"}
        self.assertIn("s10 and 3 more;", self.problem())

    def test_render_refuses_before_it_writes_anything(self):
        self.doc["scenes"][0]["audio"] = {"en": "a.wav"}
        out = self.dir / "out" / "x.mp4"
        with self.assertRaisesRegex(RenderError, "audio: b, c;"):
            render(from_dict(self.doc, self.dir), "en", out, FAST)
        self.assertFalse(out.parent.exists())

    def test_the_command_checks_every_language_first(self):
        self.doc["scenes"][0]["audio"] = {"vi": "a.wav"}  # en is silent on purpose, vi misses two scenes
        path = self.dir / "scenes.json"
        path.write_text(json.dumps(self.doc))
        err = io.StringIO()
        with redirect_stderr(err), mock.patch("motion_studio.cli.render") as drawn:
            code = cli._cmd_render(cli.build_parser().parse_args(["render", str(path), "-o", str(self.dir / "out")]))
        self.assertEqual((code, drawn.call_count), (1, 0))
        self.assertIn("no vi narration audio: b, c;", err.getvalue())


class PlanTest(unittest.TestCase):
    def test_frames_round_up_and_start_times_add_up(self):
        scenes = from_dict(doc_with([title_scene("a", 1.01), title_scene("b", 2.0)]), Path("."), check_files=False)
        timeline = plan(scenes, "en", RenderOptions())
        self.assertEqual([t.frames for t in timeline], [31, 60])
        self.assertEqual([t.start_frame for t in timeline], [0, 31])
        self.assertAlmostEqual(timeline[1].start_s, 31 / 30)
        self.assertEqual([t.samples for t in timeline], [31 * 1600, 60 * 1600])

    def test_exact_durations_do_not_gain_a_frame(self):
        scenes = from_dict(doc_with([title_scene("a", 0.1), title_scene("b", 3.0)]), Path("."), check_files=False)
        self.assertEqual([t.frames for t in plan(scenes, "en", RenderOptions())], [3, 90])

    def test_samples_never_drift_with_odd_fps(self):
        scenes_list = [title_scene(f"s{i}", 1.0 + i / 7) for i in range(50)]
        scenes = from_dict(doc_with(scenes_list, fps=7), Path("."), check_files=False)
        timeline = plan(scenes, "en", RenderOptions())
        total_frames = sum(t.frames for t in timeline)
        self.assertEqual(sum(t.samples for t in timeline), round(total_frames * SAMPLE_RATE / 7))

    def test_audio_extends_scene_and_adds_tail(self):
        scene = title_scene("a", 1.0)
        scene["audio"] = {"en": "a.wav"}
        scenes = from_dict(doc_with([scene]), Path("."), check_files=False)
        timeline = plan(scenes, "en", RenderOptions(tail_s=0.5), audio_length=lambda p: 2.0)
        self.assertEqual(timeline[0].frames, 75)  # 2.0 s audio + 0.5 s tail at 30 fps

    def test_duration_wins_when_longer_than_audio(self):
        scene = title_scene("a", 5.0)
        scene["audio"] = {"en": "a.wav"}
        scenes = from_dict(doc_with([scene]), Path("."), check_files=False)
        self.assertEqual(plan(scenes, "en", RenderOptions(), audio_length=lambda p: 1.0)[0].frames, 150)

    def test_scene_without_audio_in_this_language_uses_duration(self):
        scene = title_scene("a", 2.0, langs=("en", "vi"))
        scene["audio"] = {"en": "a.wav"}
        scenes = from_dict(doc_with([scene], languages=("en", "vi")), Path("."), check_files=False)
        self.assertEqual(plan(scenes, "vi", RenderOptions(), audio_length=lambda p: 9.0)[0].frames, 60)

    def test_unknown_language(self):
        scenes = from_dict(doc_with([title_scene("a", 1.0)]), Path("."), check_files=False)
        with self.assertRaises(ValueError):
            plan(scenes, "vi", RenderOptions())

    def test_start_past_clip_end_is_rejected(self):
        for loop in (False, True):
            for start in (1.0, 5.0):
                scene = {"id": "c", "narration": {"en": "x"}, "duration_s": 2,
                         "visual": {"kind": "video", "src": "clip.mp4", "start_s": start, "loop": loop}}
                scenes = from_dict(doc_with([scene]), Path("."), check_files=False)
                with self.assertRaisesRegex(ValueError, "at or past the end of clip.mp4"):
                    plan(scenes, "en", RenderOptions(), clip_length=lambda p: 1.0)

    def test_options_are_checked(self):
        for bad in ({"jobs": -1}, {"crf": 60}, {"tail_s": -1}, {"tail_s": float("nan")}):
            with self.assertRaises(ValueError, msg=bad):
                RenderOptions(**bad)


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.scenes = load(SAMPLE)
        self.timeline = plan(self.scenes, "vi", RenderOptions())

    def test_title_card_writes_text_to_a_file(self):
        job = scene_video_job(self.scenes, self.scenes.scenes[0], "vi", self.timeline[0], "v.mp4", RenderOptions())
        cmd = job.cmd
        self.assertEqual(job.files, {"title-0000.txt": "Dây chuyền này\nhoạt động thế nào"})
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("textfile=title-0000.txt", vf)
        self.assertIn("expansion=none", vf)
        self.assertEqual(cmd[cmd.index("-frames:v") + 1], "90")

    def test_svg_gets_a_raster_size_and_motion_uses_zoompan(self):
        cmd = scene_video_job(self.scenes, self.scenes.scenes[1], "vi", self.timeline[1], "v.mp4", RenderOptions()).cmd
        self.assertEqual(cmd[cmd.index("-height") + 1], "2160")
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("zoompan=", vf)
        self.assertIn("pad=3840:2160", vf, "fit at 2x so zoompan keeps the SVG detail")
        self.assertNotIn("-loop", cmd)

    def test_still_image_loops(self):
        cmd = scene_video_job(self.scenes, self.scenes.scenes[2], "vi", self.timeline[2], "v.mp4", RenderOptions()).cmd
        self.assertIn("-loop", cmd)
        vf = cmd[cmd.index("-vf") + 1]
        self.assertNotIn("zoompan", vf)
        self.assertIn("trunc(iw*sar/2)*2", vf, "non-square pixels are made square first")
        self.assertIn("overlay=", vf, "image is composited over the background")
        self.assertIn("out_color_matrix=bt709", vf)
        self.assertIn("bt709", cmd)

    def test_loop_with_start_cuts_the_tail_once(self):
        scene = {"id": "c", "narration": {"en": "x"}, "duration_s": 2,
                 "visual": {"kind": "video", "src": "clip.mp4", "start_s": 0.5, "loop": True}}
        scenes = from_dict(doc_with([scene]), Path("."), check_files=False)
        timing = plan(scenes, "en", RenderOptions(), clip_length=lambda p: 3.0)[0]
        job = scene_video_job(scenes, scene, "en", timing, "v.mp4", RenderOptions())
        self.assertEqual(len(job.pre), 1)
        self.assertIn("-ss", job.pre[0])
        self.assertNotIn("-ss", job.cmd)
        self.assertEqual(job.cmd[job.cmd.index("-stream_loop") + 3], "loop-0000.mkv")

    def test_silence_when_no_audio(self):
        cmd = scene_audio_cmd(self.scenes.scenes[0], "vi", self.timeline[0], "a.wav", RenderOptions())
        self.assertIn("anullsrc=r=48000:cl=stereo", cmd)
        self.assertIn(f"atrim=end_sample={90 * 1600}", cmd[cmd.index("-af") + 1])

    def test_mux_copies_video_and_tags_language(self):
        cmd = mux_cmd(self.scenes, "vi", Path("/tmp/x.mp4"), RenderOptions())
        self.assertEqual(cmd[cmd.index("-c:v") + 1], "copy")
        self.assertIn("language=vie", cmd)
        self.assertIn("title=Dây chuyền này hoạt động thế nào", cmd)

    def test_mux_takes_the_normalised_mix(self):
        cmd = mux_cmd(self.scenes, "vi", Path("/tmp/x.mp4"), RenderOptions())
        self.assertEqual(cmd[cmd.index("video.ffconcat") + 2], "mix.wav")
        self.assertNotIn("audio.ffconcat", cmd)

    def test_font_name_cannot_break_the_filter(self):
        with self.assertRaises(ValueError):
            RenderOptions(font="Evil:fontfile=/etc/passwd")


LOUDNORM_STDERR = """[Parsed_loudnorm_0 @ 0x1]
{
	"input_i" : "%s",
	"input_tp" : "%s",
	"input_lra" : "0.00",
	"input_thresh" : "-70.00",
	"output_i" : "-inf",
	"output_tp" : "-inf",
	"output_lra" : "0.00",
	"output_thresh" : "-70.00",
	"normalization_type" : "dynamic",
	"target_offset" : "inf"
}
"""


class LoudnessCommandTest(unittest.TestCase):
    def test_targets_have_one_home(self):
        self.assertIs(gate.TARGET_LUFS, TARGET_LUFS)
        self.assertIs(gate.MAX_TRUE_PEAK_DBTP, MAX_TRUE_PEAK_DBTP)
        self.assertEqual((TARGET_LUFS, MAX_TRUE_PEAK_DBTP), (-14.0, -1.0))
        self.assertLess(TARGET_TRUE_PEAK_DBTP, MAX_TRUE_PEAK_DBTP, "headroom for the AAC encode")

    def test_report_parses_silence_as_minus_infinity(self):
        report = loudnorm_report("size=N/A\n" + LOUDNORM_STDERR % ("-inf", "-inf"))
        self.assertEqual(report["input_i"], float("-inf"))
        self.assertEqual(report["target_offset"], float("inf"))
        self.assertEqual(report["normalization_type"], "dynamic")
        with self.assertRaises(RenderError):
            loudnorm_report("no report here")

    def test_pass_one_measures_and_pass_two_applies_linear(self):
        opts = RenderOptions()
        first = measure_mix_cmd("audio.ffconcat", opts)
        af = first[first.index("-af") + 1]
        self.assertIn("loudnorm=I=-14:TP=-2:LRA=11:print_format=json", af)
        self.assertNotIn("error", first, "the report is printed at info level")
        measured = loudnorm_report(LOUDNORM_STDERR % ("-31.07", "-29.5"))
        measured.update(input_thresh=-41.3, target_offset=0.12)
        second = normalize_mix_cmd("audio.ffconcat", measured, 48000, "mix.wav", opts)
        af = second[second.index("-af") + 1]
        for part in ("measured_I=-31.07", "measured_TP=-29.50", "measured_LRA=0.00", "measured_thresh=-41.30",
                     "offset=0.12", "linear=true", "aresample=48000", "apad=whole_len=48000", "atrim=end_sample=48000"):
            self.assertIn(part, af)
        self.assertEqual(second[-1], "mix.wav")

    def test_true_peak_target_and_declick_reach_both_passes(self):
        opts = RenderOptions()
        first = measure_mix_cmd("audio.ffconcat", opts, -3.5, declick_filter(-8.0))
        af = first[first.index("-af") + 1]
        self.assertTrue(af.startswith("aresample=192000,alimiter=limit=0.398107:attack=0.1:release=20:level=disabled:"
                                      "latency=1,loudnorm=I=-14:TP=-3.5:"), af)
        measured = loudnorm_report(LOUDNORM_STDERR % ("-31.07", "-29.5"))
        measured.update(input_thresh=-41.3, target_offset=0.12)
        second = normalize_mix_cmd("audio.ffconcat", measured, 48000, "mix.wav", opts, -3.5, declick_filter(-8.0))
        af = second[second.index("-af") + 1]
        self.assertIn("alimiter=limit=0.398107", af)
        self.assertIn("loudnorm=I=-14:TP=-3.5:", af)
        self.assertEqual(declick_filter(None), "")
        self.assertIn("limit=0.062500", declick_filter(-40.0), "alimiter's lowest limit")

    def test_every_aac_encode_turns_off_noise_substitution(self):
        args = aac_args("192k")
        self.assertEqual(args[args.index("-aac_pns") + 1], "0")
        self.assertEqual(args[args.index("-ac") + 1], "2")
        mono = aac_args("58k", channels=1)
        self.assertEqual((mono[mono.index("-aac_pns") + 1], mono[mono.index("-ac") + 1]), ("0", "1"))
        cmd = mux_cmd(load(SAMPLE), "en", Path("out.mp4"), RenderOptions())
        self.assertEqual(cmd[cmd.index("-aac_pns") + 1], "0")


class PrintLoudnessTest(unittest.TestCase):
    def test_declick_passes_and_a_file_outside_the_limits_are_reported(self):
        loudness = {"status": "normalised", "mode": "dynamic", "target_lufs": -14.0, "target_true_peak_dbtp": -3.64,
                    "input_i": -27.3, "output_i": -14.1, "output_tp": -3.64, "declick_ceiling_dbfs": -13.56,
                    "declick_windows": 1, "encoded_ok": False, "peak_passes": 2, "encoded_i": -14.7,
                    "encoded_tp": -0.8}
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            cli._print_loudness(Path("x.en.mp4"), loudness)
        self.assertIn("NOTE x.en.mp4 clicks limited above -13.56 dBFS before loudnorm (1 window(s) of 50 ms)",
                      out.getvalue())
        self.assertIn("WARN x.en.mp4 encoded audio: -14.7 LUFS, true peak -0.8 dBTP, after 2 correction pass(es) with "
                      "loudnorm TP=-3.64; outside the render limits", err.getvalue())
        loudness.update(encoded_ok=True, peak_passes=0, encoded_i=-14.2, encoded_tp=-1.5)
        out = io.StringIO()
        with redirect_stdout(out):
            cli._print_loudness(Path("x.en.mp4"), loudness)
        self.assertIn("OK   x.en.mp4 encoded audio: -14.2 LUFS, true peak -1.5 dBTP\n", out.getvalue())


class OutlierTest(unittest.TestCase):
    def test_an_isolated_click_is_an_outlier_and_speech_peaks_are_not(self):
        speech = [0.2, 0.25, 0.3, 0.28, 0.22, 0.3, 0.26, 0.0, 0.0] * 20
        self.assertIsNone(outlier_ceiling(speech), "ordinary peaks are left alone")
        ceiling = outlier_ceiling(speech + [0.95])
        self.assertAlmostEqual(ceiling, 20 * math.log10(0.3) + 3.0, places=6)
        self.assertLess(ceiling, 20 * math.log10(0.95))
        self.assertIsNone(outlier_ceiling([0.0] * 100 + [0.9]), "too few loud windows to tell")

    def test_window_peaks_read_every_file_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for n, values in enumerate(([0, 1000, -3000, 0], [16384, 0])):
                path = Path(tmp) / f"{n}.wav"
                with wave.open(str(path), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(40)  # 2 samples per 50 ms window
                    w.writeframes(b"".join(v.to_bytes(2, "little", signed=True) for v in values))
                paths.append(path)
            self.assertEqual(window_peaks(paths), [1000 / 32768, 3000 / 32768, 0.5])


class FitEncodedPeakTest(unittest.TestCase):
    """The safety net, with ffmpeg replaced by a model: the encoded peak follows loudnorm's true-peak target."""

    def run_loop(self, first_tp: float, overshoot_db: float, lufs: float = -14.1):
        calls = {"renormalize": [], "encode": 0}
        state = {"tp": first_tp}

        def renormalize(tp):
            calls["renormalize"].append(tp)
            state["tp"] = tp + overshoot_db
            return {"status": "normalised", "target_true_peak_dbtp": tp, "mode": "dynamic"}

        def encode():
            calls["encode"] += 1

        def fake_run(cmd, cwd=None):
            return subprocess.CompletedProcess(cmd, 0, "", LOUDNORM_STDERR % (f"{lufs:.2f}", f"{state['tp']:.2f}"))

        with mock.patch("motion_studio.render._run", side_effect=fake_run):
            out = fit_encoded_peak(Path("."), Path("x.mp4"), renormalize, encode, RenderOptions())
        return out, calls

    def test_a_file_under_the_limit_is_left_alone(self):
        out, calls = self.run_loop(-1.7, 0.3)
        self.assertEqual(out, {"encoded_ok": True, "peak_passes": 0, "encoded_i": -14.1, "encoded_tp": -1.7})
        self.assertEqual(calls, {"renormalize": [], "encode": 0})

    def test_an_encoded_overshoot_is_normalised_again_with_a_lower_target(self):
        out, calls = self.run_loop(0.95, 2.9)  # the failing lesson: +0.95 dBTP after the encode
        self.assertEqual(out["peak_passes"], 1)
        self.assertEqual(calls["encode"], 1)
        self.assertAlmostEqual(calls["renormalize"][0], TARGET_TRUE_PEAK_DBTP - (0.95 + 1.5), places=6)
        self.assertTrue(out["encoded_ok"])
        self.assertLessEqual(out["encoded_tp"], MAX_TRUE_PEAK_DBTP)
        self.assertEqual(out["renormalised"]["target_true_peak_dbtp"], calls["renormalize"][0])

    def test_gives_up_and_says_so(self):
        out, calls = self.run_loop(3.0, 30.0)  # an encode that never comes down: the gate gets to refuse it
        self.assertEqual(out["peak_passes"], calls["encode"])
        self.assertLessEqual(calls["encode"], 2)
        self.assertFalse(out["encoded_ok"])

    def test_loudness_outside_half_a_unit_is_not_ok(self):
        out, _ = self.run_loop(-2.0, 0.3, lufs=-14.7)
        self.assertFalse(out["encoded_ok"])
        self.assertEqual(out["peak_passes"], 0, "the safety net corrects peaks, it does not chase loudness")


def ffprobe_json(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)


@unittest.skipUnless(ffmpeg_available() or REQUIRE_FFMPEG, "ffmpeg not installed")
class RenderIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def assertStreams(self, path: Path, frames: int, fps: int = 30):
        info = ffprobe_json(path)
        video = [s for s in info["streams"] if s["codec_type"] == "video"]
        audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
        self.assertEqual(len(video), 1)
        self.assertEqual(len(audio), 1)
        v, a = video[0], audio[0]
        self.assertEqual((v["codec_name"], v["width"], v["height"]), ("h264", 1920, 1080))
        self.assertEqual(v["pix_fmt"], "yuv420p")
        self.assertEqual(v["r_frame_rate"], f"{fps}/1")
        self.assertEqual(int(v["nb_frames"]), frames)
        self.assertEqual((a["codec_name"], int(a["sample_rate"]), a["channels"]), ("aac", 48000, 2))
        # audio and video end together (well under the 200 ms drift budget)
        self.assertLess(abs(float(v["duration"]) - float(a["duration"])), 0.05)
        return info

    def test_sample_renders_to_1080p_mp4(self):
        scenes = load(SAMPLE)
        for lang in ("en", "vi"):
            out = self.dir / f"sample.{lang}.mp4"
            result = render(scenes, lang, out, FAST)
            self.assertEqual(result.output, out.resolve())
            self.assertAlmostEqual(result.duration_s, 10.0)
            info = self.assertStreams(out, frames=300)
            self.assertAlmostEqual(float(info["format"]["duration"]), 10.0, delta=0.05)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["sample.en.mp4", "sample.vi.mp4"])

    def test_audio_video_clip_and_motions(self):
        ff = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        # 1.3 s mono narration at 22.05 kHz: resampled, upmixed and padded by the renderer
        subprocess.run(ff + ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=22050:duration=1.3", "line.wav"], cwd=self.dir, check=True)
        # 0.5 s 640x360 clip at 25 fps with its own audio: scaled, padded, frame held, audio dropped
        subprocess.run(
            ff + ["-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=0.5",
                  "-f", "lavfi", "-i", "sine=duration=0.5", "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "clip.mp4"],
            cwd=self.dir, check=True,
        )
        subprocess.run(ff + ["-f", "lavfi", "-i", "testsrc2=size=800x600", "-frames:v", "1", "card.png"], cwd=self.dir, check=True)
        scenes_list = [
            {"id": "voice", "narration": {"en": "Hello."}, "audio": {"en": "line.wav"},
             "visual": {"kind": "title", "text": {"en": "Voice line"}}},
            {"id": "clip", "narration": {"en": "A clip."}, "duration_s": 1.0,
             "visual": {"kind": "video", "src": "clip.mp4"}},
            {"id": "loop", "narration": {"en": "A loop."}, "duration_s": 1.2,
             "visual": {"kind": "video", "src": "clip.mp4", "loop": True, "start_s": 0.2}},
        ]
        for motion in ("zoom-in", "zoom-out", "pan-left", "pan-right", "none"):
            scenes_list.append({"id": f"img-{motion}", "narration": {"en": "An image."}, "duration_s": 0.5,
                                "visual": {"kind": "image", "src": "card.png", "motion": motion}})
        silence(self.dir / "quiet.wav")
        for scene in scenes_list[1:]:  # shorter than the scene, so duration_s still sets the length
            scene["audio"] = {"en": "quiet.wav"}
        scenes = from_dict(doc_with(scenes_list), self.dir)
        out = self.dir / "mixed.mp4"
        result = render(scenes, "en", out, FAST)
        frames = [t.frames for t in result.timeline]
        self.assertEqual(frames[:3], [54, 30, 36])  # 1.3 + 0.5 tail = 1.8 s -> 54 frames
        self.assertStreams(out, frames=sum(frames))

    def test_output_is_tagged_bt709(self):
        scenes = from_dict(doc_with([title_scene("a", 0.5), title_scene("b", 0.5)]), self.dir)
        out = self.dir / "tags.mp4"
        render(scenes, "en", out, FAST)
        v = [s for s in ffprobe_json(out)["streams"] if s["codec_type"] == "video"][0]
        self.assertEqual(
            (v.get("color_space"), v.get("color_primaries"), v.get("color_transfer"), v.get("color_range")),
            ("bt709", "bt709", "bt709", "tv"),
        )

    def pixel(self, path: Path, x: int, y: int, t: float = 0.1) -> tuple:
        raw = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", str(path),
             "-vf", f"scale=in_color_matrix=bt709:in_range=tv,format=rgb24,crop=2:2:{x}:{y}",
             "-frames:v", "1", "-f", "rawvideo", "-"],
            capture_output=True, check=True,
        ).stdout
        return tuple(raw[:3])

    def test_transparent_images_show_the_background(self):
        (self.dir / "dot.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400">'
            '<circle cx="200" cy="200" r="150" fill="#ff0000"/></svg>', encoding="utf-8")
        scenes_list = [
            {"id": f"m-{m}", "narration": {"en": "x"}, "duration_s": 0.5,
             "visual": {"kind": "image", "src": "dot.svg", "motion": m, "background": "#00ff00"}}
            for m in ("none", "zoom-in")
        ]
        scenes = from_dict(doc_with(scenes_list), self.dir)
        out = self.dir / "alpha.mp4"
        render(scenes, "en", out, FAST)
        for t in (0.1, 0.6):
            corner, centre = self.pixel(out, 100, 100, t), self.pixel(out, 960, 540, t)
            self.assertTrue(corner[1] > 200 and corner[0] < 40, f"corner at {t}s is {corner}, expected green")
            self.assertTrue(centre[0] > 200 and centre[1] < 40, f"centre at {t}s is {centre}, expected red")

    def test_loop_restarts_at_start_s(self):
        # 2 s clip at 25 fps whose brightness encodes the frame number; keyframes every 10 frames.
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x240:r=25:d=2",
             "-vf", "geq=lum='N*4':cb=128:cr=128", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0",
             "-g", "10", "-bf", "0", "-pix_fmt", "yuv420p", "num.mp4"],
            cwd=self.dir, check=True,
        )
        scene = {"id": "loop", "narration": {"en": "x"}, "duration_s": 3,
                 "visual": {"kind": "video", "src": "num.mp4", "start_s": 1.5, "loop": True}}
        out = self.dir / "loop.mp4"
        render(from_dict(doc_with([scene], fps=25), self.dir), "en", out, FAST)
        stats = subprocess.run(
            ["ffprobe", "-v", "error", "-f", "lavfi", "-i", f"movie={out.name},signalstats",
             "-show_entries", "frame_tags=lavfi.signalstats.YAVG", "-of", "csv=p=0"],
            cwd=self.dir, capture_output=True, text=True, check=True,
        ).stdout.split()
        stats = [y.strip(",") for y in stats if y.strip(",")]
        # Brightness rises with the source frame number (the exact mapping depends on range conversion).
        levels = [float(y) for y in stats]
        self.assertEqual(len(levels), 75)
        period = 12  # source frames 38..49: start_s 1.5 s at 25 fps up to the end of the 2 s clip
        for k in range(1, period):
            self.assertGreater(levels[k], levels[k - 1], f"first pass not increasing: {levels[:period]}")
        self.assertLess(levels[period], levels[period - 1], "the clip wraps after 12 frames")
        for k in range(len(levels) - period):
            # every pass is the same as the first: restarts at start_s, not at an earlier keyframe
            self.assertAlmostEqual(levels[k + period], levels[k], delta=1.5, msg=f"frame {k + period} differs")

    def test_start_past_clip_end_fails(self):
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=30:duration=1",
             "-c:v", "libx264", "-preset", "ultrafast", "short.mp4"], cwd=self.dir, check=True)
        scene = {"id": "late", "narration": {"en": "x"}, "duration_s": 2,
                 "visual": {"kind": "video", "src": "short.mp4", "start_s": 5}}
        with self.assertRaisesRegex(ValueError, "past the end"):
            render(from_dict(doc_with([scene]), self.dir), "en", self.dir / "late.mp4", FAST)
        self.assertFalse((self.dir / "late.mp4").exists())

    def test_failed_render_leaves_no_output(self):
        scenes = from_dict(doc_with([title_scene("a", 0.5)]), self.dir)
        out = self.dir / "fail.mp4"
        from motion_studio.render import RenderError

        with self.assertRaises(RenderError):
            render(scenes, "en", out, RenderOptions(preset="no-such-preset"))
        self.assertEqual(list(self.dir.iterdir()), [])

    @below_floor
    def test_cli_render_writes_mp4_and_timeline(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["render", str(SAMPLE), "--lang", "vi", "-o", str(self.dir), "--preset", "ultrafast"])
        self.assertEqual(code, 0, err.getvalue())
        self.assertTrue((self.dir / "three-scenes.vi.mp4").is_file())
        timeline = json.loads((self.dir / "three-scenes.vi.timeline.json").read_text(encoding="utf-8"))
        self.assertEqual([s["id"] for s in timeline["scenes"]], ["intro", "pipeline", "robot"])
        self.assertEqual(timeline["duration_s"], 10.0)

    @below_floor
    def test_cli_render_from_inside_the_sample_folder_names_outputs_after_it(self):
        old = os.getcwd()
        os.chdir(SAMPLE.parent)
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = cli.main(["render", "scenes.json", "--lang", "en", "-o", str(self.dir), "--preset", "ultrafast"])
        finally:
            os.chdir(old)
        self.assertEqual(code, 0)
        self.assertTrue((self.dir / "three-scenes.en.mp4").is_file())


def tone_scenes(folder: Path, sources: dict[str, str]):
    """A 320x180 file with one title scene per lavfi audio source (written as WAVs), then a silent scene."""
    scenes = []
    for name, src in sources.items():
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src, f"{name}.wav"],
                       cwd=folder, check=True)
        scene = title_scene(name, 1.0)
        scene["audio"] = {"en": f"{name}.wav"}
        scenes.append(scene)
    silence(folder / "quiet-end.wav")
    scenes.append({**title_scene("quiet-end", 1.0), "audio": {"en": "quiet-end.wav"}})
    doc = doc_with(scenes)
    doc["output"] = {"width": 320, "height": 180, "fps": 30}
    return from_dict(doc, folder)


@unittest.skipUnless(ffmpeg_available() or REQUIRE_FFMPEG, "ffmpeg not installed")
class LoudnessIntegrationTest(unittest.TestCase):
    """Synthetic narration that is too quiet or too loud comes out inside the gate's loudness limits."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def render_and_gate(self, name: str, sources: dict[str, str]):
        out = self.dir / f"{name}.en.mp4"
        result = render(tone_scenes(self.dir, sources), "en", out, FAST)
        check = gate.check_loudness(out, gate.Limits())
        info = ffprobe_json(out)
        v, a = (next(s for s in info["streams"] if s["codec_type"] == kind) for kind in ("video", "audio"))
        self.assertLess(abs(float(v["duration"]) - float(a["duration"])), 0.05, "the mix keeps its length")
        self.assertAlmostEqual(float(v["duration"]), result.duration_s, delta=0.05)
        return result, check

    def test_too_quiet_is_raised_to_the_target(self):
        result, check = self.render_and_gate("quiet", {"q": "sine=f=440:r=48000:d=5,volume=-10dB"})  # about -32 LUFS
        self.assertEqual(result.loudness["status"], "normalised")
        self.assertLess(result.loudness["input_i"], -25)
        self.assertTrue(check.ok, check.summary)
        self.assertAlmostEqual(check.details["integrated_lufs"], TARGET_LUFS, delta=0.5)

    def test_too_loud_is_lowered_and_peaks_are_limited(self):
        sources = {"loud": "anoisesrc=r=48000:d=4:a=1:c=pink,volume=10dB",  # clipped noise, louder than -9 LUFS
                   "click": "aevalsrc='0.99*sin(2*PI*220*t)*lt(mod(t\\,1)\\,0.05)':s=48000:d=4"}  # peaks, little loudness
        result, check = self.render_and_gate("loud", sources)
        self.assertEqual(result.loudness["status"], "normalised")
        self.assertGreater(result.loudness["input_i"], -9)
        self.assertTrue(check.ok, check.summary)
        self.assertLessEqual(check.details["true_peak_dbtp"], MAX_TRUE_PEAK_DBTP)
        self.assertIn('"loudness"', result.timeline_json())

    def encoded_side_peak(self, path: Path) -> float:
        """Peak of L minus R in the encoded audio, in dBFS (the narration is mono, so it should be tiny)."""
        proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-i", str(path), "-map", "0:a:0",
                               "-af", "pan=mono|c0=c0-c1,volumedetect", "-f", "null", "-"],
                              capture_output=True, text=True, check=True)
        return float(proc.stderr.split("max_volume:")[1].split("dB")[0])

    def test_dense_quiet_speech_with_a_sharp_burst_meets_both_limits_after_the_encode(self):
        # Issue 103: a quiet (about -27 LUFS, so loudnorm goes dynamic), peak-heavy speech-like bed: voiced harmonics
        # and noise under a peaky syllable envelope, plus a 0.5 ms square burst at 12 kHz. The burst is limited
        # before loudnorm and the encoder adds no L/R noise bursts, but the first encode still measures about
        # +0.1 dBTP (loudnorm reports -2.0): the safety-net pass (TP target about -3.6) is what brings the file
        # to about -1.5 dBTP with the loudness on target.
        voice = ("(0.1*(sin(2*PI*140*t)+0.6*sin(2*PI*280*t)+0.4*sin(2*PI*420*t)+0.25*sin(2*PI*2300*t))"
                 "+0.03*(2*random(0)-1))*pow(abs(sin(2*PI*3.3*t)),4)")
        sources = {"bed": f"aevalsrc='{voice}':s=48000:d=8",
                   "burst": "aevalsrc='0.95*(-1+2*gt(sin(2*PI*12000*t)\\,0))*between(t\\,0.5\\,0.5005)':s=48000:d=2",
                   "bed2": f"aevalsrc='{voice}':s=48000:d=6"}
        result, check = self.render_and_gate("burst", sources)
        self.assertEqual(result.loudness["mode"], "dynamic")
        self.assertLess(result.loudness["input_i"], -25)
        self.assertIn("declick_ceiling_dbfs", result.loudness, "the burst is an outlier")
        self.assertGreaterEqual(result.loudness["declick_windows"], 1)
        self.assertEqual(result.loudness["peak_passes"], 1, "one safety-net pass")
        self.assertLess(result.loudness["target_true_peak_dbtp"], TARGET_TRUE_PEAK_DBTP)
        self.assertTrue(result.loudness["encoded_ok"], result.loudness)
        self.assertTrue(check.ok, check.summary)
        self.assertLessEqual(check.details["true_peak_dbtp"], MAX_TRUE_PEAK_DBTP)
        self.assertAlmostEqual(check.details["integrated_lufs"], TARGET_LUFS, delta=0.5)
        self.assertEqual(result.loudness["encoded_tp"], round(check.details["true_peak_dbtp"], 2))
        self.assertLess(self.encoded_side_peak(self.dir / "burst.en.mp4"), -30, "no noise bursts between L and R")

    def test_silent_render_works_and_says_so(self):
        out = self.dir / "three-scenes.en.mp4"
        result = render(load(SAMPLE), "en", out, FAST)
        self.assertEqual(result.loudness["status"], "silent")
        self.assertEqual(result.loudness["input_i"], "-inf")
        json.loads(result.timeline_json())  # -inf is stored as text: still valid JSON
        audio = [s for s in ffprobe_json(out)["streams"] if s["codec_type"] == "audio"]
        self.assertEqual(len(audio), 1, "a silent render still has its audio track")

    @below_floor
    def test_cli_reports_loudness_and_the_off_switch(self):
        def run(*extra):
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = cli.main(["render", str(SAMPLE), "--lang", "en", "-o", str(self.dir), "--preset", "ultrafast",
                                 "--subtitles", "none", *extra])
            return code, out.getvalue() + err.getvalue()

        code, text = run()
        self.assertEqual(code, 0, text)
        self.assertIn("WARN three-scenes.en.mp4 loudness not normalised: the audio is silent", text)
        code, text = run("--no-loudnorm")
        self.assertEqual(code, 0, text)
        self.assertIn("(--no-loudnorm)", text)
        timeline = json.loads((self.dir / "three-scenes.en.timeline.json").read_text(encoding="utf-8"))
        self.assertEqual(timeline["loudness"], {"status": "off"})


class CliOptionsTest(unittest.TestCase):
    def setUp(self):  # render without -o goes to the work dir: point it at a temp folder, never the real cache
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = mock.patch.dict(os.environ, {"MOTION_STUDIO_WORK_DIR": tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            try:
                code = cli.main(list(argv))
            except SystemExit as exc:  # argparse usage errors
                code = exc.code
        return code, err.getvalue()

    def test_bad_numbers_are_usage_errors(self):
        for argv in (["--jobs", "-1"], ["--crf", "99"]):
            code, err = self.run_cli("render", str(SAMPLE), *argv)
            self.assertEqual(code, 2, argv)
            self.assertNotIn("Traceback", err)

    @below_floor
    def test_bad_font_prints_fail(self):
        code, err = self.run_cli("render", str(SAMPLE), "--font", "Bad:Font")
        self.assertEqual(code, 2)
        self.assertIn("FAIL font name", err)

    @below_floor
    def test_unknown_language(self):
        code, err = self.run_cli("render", str(SAMPLE), "--lang", "fr")
        self.assertEqual(code, 2)
        self.assertIn("fr not in", err)

    def test_output_stem(self):
        self.assertEqual(cli.output_stem(SAMPLE), "three-scenes")
        self.assertEqual(cli.output_stem(Path("a/b/demo.json")), "demo")


if __name__ == "__main__":
    unittest.main()
