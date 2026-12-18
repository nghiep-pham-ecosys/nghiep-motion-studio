"""Issue 77: the pipeline builds clips in parallel and passes --device to the drift check. No GPU needed.

The visuals step gets 3 jobs (2 when memory is short); its clips stay libx264. faster-whisper is replaced by a fake
module, so the CUDA fallback of ``device auto`` is tested without CUDA. CPU stays the default of the single commands.
"""

import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from motion_studio import cli  # noqa: E402
from motion_studio import cudalibs  # noqa: E402
from motion_studio import pipeline as P  # noqa: E402
from motion_studio import subtitles as S  # noqa: E402
from motion_studio.pipeline import PipelineError  # noqa: E402
from test_pipeline import Fixture  # noqa: E402


class PipelineArgsTest(Fixture):
    def setUp(self):
        super().setUp()
        self.doc["scenes"][2]["visual"] = {"kind": "diagram", "nodes": [{"id": "a", "label": "A", "col": 0, "row": 0}]}
        self.write_scenes(self.doc)

    def commands(self, **kwargs) -> dict[str, list[str]]:
        _, calls, _ = self.pipeline(**kwargs)
        return {c[3]: c for c in calls}

    def test_visuals_get_three_jobs_with_enough_memory(self):
        by_cmd = self.commands(memory=lambda: 6000)
        self.assertEqual(by_cmd["visuals"][-2:], ["--jobs", "3"])
        self.assertEqual(by_cmd["render"][by_cmd["render"].index("--jobs") + 1], "1", "render keeps its own --jobs")

    def test_visuals_get_two_jobs_when_memory_is_short_or_unknown(self):
        for avail in (4999, None):
            with self.subTest(avail=avail):
                self.assertEqual(self.commands(memory=lambda: avail)["visuals"][-2:], ["--jobs", "2"])

    def test_visual_jobs_override_the_memory_rule(self):
        self.assertEqual(self.commands(visual_jobs=1, memory=lambda: 9000)["visuals"][-2:], ["--jobs", "1"])
        with self.assertRaisesRegex(PipelineError, "visual jobs"):
            self.pipeline(visual_jobs=0)

    def test_clips_stay_libx264_when_render_uses_nvenc(self):
        by_cmd = self.commands(encoder="h264_nvenc", memory=lambda: 6000, environ={"MOTION_STUDIO_ALLOW_GPU": "1"})
        self.assertNotIn("--encoder", by_cmd["visuals"])
        self.assertEqual(by_cmd["render"][-2:], ["--encoder", "h264_nvenc"])

    def test_device_auto_reaches_the_voice_and_subtitles_steps(self):
        by_cmd = self.commands(device="auto", environ={"MOTION_STUDIO_ALLOW_GPU": "1"})
        self.assertEqual(by_cmd["subtitles"][-3:], ["--check-drift", "--device", "auto"])
        self.assertEqual(by_cmd["narrate"][-2:], ["--device", "auto"])
        for step in ("visuals", "render", "gate", "shorts"):
            self.assertNotIn("--device", by_cmd[step], step)

    def test_device_choice_and_a_bad_device(self):
        for device in ("cpu", "cuda"):
            by_cmd = self.commands(device=device, environ={"MOTION_STUDIO_ALLOW_GPU": "1"})
            self.assertEqual((by_cmd["subtitles"][-1], by_cmd["narrate"][-1]), (device, device))
        with self.assertRaisesRegex(PipelineError, "device 'tpu'"):
            self.pipeline(device="tpu")


class MemoryTest(unittest.TestCase):
    def test_auto_visual_jobs(self):
        self.assertEqual([P.auto_visual_jobs(m) for m in (8000, 5000, 4999, None)], [3, 3, 2, 2])

    def test_available_mb_reads_meminfo(self):
        with tempfile.TemporaryDirectory() as tmp:
            info = Path(tmp) / "meminfo"
            info.write_text("MemTotal:       10178560 kB\nMemAvailable:    5242880 kB\n", encoding="utf-8")
            self.assertEqual(P.available_mb(info), 5120)
            info.write_text("MemTotal: 1 kB\n", encoding="utf-8")
            self.assertIsNone(P.available_mb(info))
            self.assertIsNone(P.available_mb(Path(tmp) / "missing"))


class CliArgsTest(unittest.TestCase):
    def test_pipeline_commands_take_visual_jobs_and_device(self):
        parser = cli.build_parser()
        for argv in (["video", "t.json"], ["lesson", "l.md"], ["explainer", "src"]):
            args = parser.parse_args(argv)
            self.assertEqual((args.visual_jobs, args.device), (None, "cpu"), argv)
            args = parser.parse_args(argv + ["--visual-jobs", "2", "--device", "auto"])
            self.assertEqual((args.visual_jobs, args.device), (2, "auto"), argv)
            with self.assertRaises(SystemExit), mock.patch("sys.stderr"):
                parser.parse_args(argv + ["--visual-jobs", "0"])

    def test_single_commands_stay_on_the_cpu(self):
        parser = cli.build_parser()
        self.assertEqual(parser.parse_args(["subtitles", "v.en.mp4"]).device, "cpu")
        self.assertEqual(parser.parse_args(["gate", "v.en.mp4", "--scenes", "s.json"]).device, "cpu")

    def test_video_passes_the_options_to_the_pipeline(self):
        seen = {}

        class FakePipeline:
            def __init__(self, topic, **kwargs):
                seen.update(kwargs)

            def run(self, dry_run=False):
                return types.SimpleNamespace(ok=True)

        with mock.patch.object(P, "Pipeline", FakePipeline), mock.patch.object(P, "load_topic", return_value=None), \
                mock.patch.dict("os.environ", {"MOTION_STUDIO_ALLOW_GPU": "1"}):
            code = cli.main(["video", "t.json", "--visual-jobs", "2", "--device", "cuda"])
        self.assertEqual(code, 0)
        self.assertEqual((seen["visual_jobs"], seen["device"]), (2, "cuda"))


class FakeSegment:
    def __init__(self, words):
        self.words = words


class FakeModel:
    """Stands in for faster_whisper.WhisperModel; ``fail`` maps a device to where it raises (load or run)."""

    made: list = []
    fail: dict = {}

    def __init__(self, model, device, compute_type):
        self.device = device
        FakeModel.made.append(device)
        if FakeModel.fail.get(device) == "load":
            raise RuntimeError("Library libcublas.so.12 is not found or cannot be loaded")

    def transcribe(self, audio, **kw):
        if FakeModel.fail.get(self.device) == "run":
            raise RuntimeError("Library libcublas.so.12 is not found or cannot be loaded")
        return [FakeSegment([types.SimpleNamespace(start=0.1, end=0.4, word=" hi")])], None


class WhisperDeviceTest(unittest.TestCase):
    def recognise(self, device: str, gpus: int, fail: dict):
        FakeModel.made, FakeModel.fail = [], fail
        fw = types.SimpleNamespace(WhisperModel=FakeModel)
        ct2 = types.SimpleNamespace(get_cuda_device_count=lambda: gpus)
        notes = []
        self.preloads = []
        with mock.patch.dict(sys.modules, {"faster_whisper": fw, "ctranslate2": ct2}), \
                mock.patch.object(cudalibs, "preload_cuda_libraries", side_effect=lambda: self.preloads.append(1)), \
                mock.patch.object(S, "decode_16k", return_value=None), \
                mock.patch.object(S, "activity", return_value=None), \
                mock.patch.object(S, "snap_to_speech", side_effect=lambda words, act: words):
            words = S.whisper_recogniser("tiny", device, log=notes.append)(Path("x.wav"), "en")
        return words, FakeModel.made, notes

    def test_auto_takes_the_gpu_when_there_is_one(self):
        words, made, notes = self.recognise("auto", 1, {})
        self.assertEqual((made, notes), (["cuda"], []))
        self.assertEqual(words, [S.Word(0.1, 0.4, " hi")])
        self.assertEqual(len(self.preloads), 1, "the CUDA libraries are preloaded before the cuda model")

    def test_auto_without_a_gpu_is_the_cpu(self):
        _, made, notes = self.recognise("auto", 0, {})
        self.assertEqual((made, notes), (["cpu"], []))
        self.assertEqual(self.preloads, [], "no CUDA library is loaded for the CPU")

    def test_auto_falls_back_to_the_cpu_when_cuda_fails(self):
        for where in ("load", "run"):  # cuBLAS missing shows at load or only at the first transcription
            with self.subTest(where=where):
                words, made, notes = self.recognise("auto", 1, {"cuda": where})
                self.assertEqual(made, ["cuda", "cpu"])
                self.assertEqual(len(notes), 1)
                self.assertIn("libcublas", notes[0])
                self.assertIn("goes on with the CPU", notes[0])
                self.assertEqual(words, [S.Word(0.1, 0.4, " hi")])

    def test_cuda_asked_for_fails_without_a_fallback(self):
        for where in ("load", "run"):
            with self.subTest(where=where), self.assertRaisesRegex(S.SubtitleError, "on cuda"):
                self.recognise("cuda", 1, {"cuda": where})

    def test_cpu_is_the_default(self):
        _, made, _ = self.recognise("cpu", 1, {})
        self.assertEqual(made, ["cpu"])
        self.assertEqual(S.whisper_recogniser.__defaults__[1], "cpu")


if __name__ == "__main__":
    unittest.main()
