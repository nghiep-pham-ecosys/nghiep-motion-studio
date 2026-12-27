"""Issue 123 in the pipeline: CPU by default, the GPU only on opt-in, the CPU probe before the voice step, a draft
fact check that runs every step, and the voice step tried again after a CUDA error. A fake runner; no GPU."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from motion_studio import guard  # noqa: E402
from motion_studio import pipeline as P  # noqa: E402
from motion_studio.pipeline import PipelineError  # noqa: E402
from test_pipeline import Fixture  # noqa: E402

OPT_IN = {guard.ALLOW_GPU_ENV: "1"}
NO_PROBE = {"selfcheck": lambda python: None}


def by_cmd(calls):
    return {c[3]: c for c in calls}


class Devices(Fixture):
    def test_cpu_is_the_default(self):
        _, calls, _ = self.pipeline(**NO_PROBE)
        self.assertEqual(by_cmd(calls)["narrate"][-2:], ["--device", "cpu"])
        self.assertEqual(by_cmd(calls)["subtitles"][-2:], ["--device", "cpu"])

    def test_auto_runs_on_the_cpu_without_the_opt_in(self):
        _, calls, out = self.pipeline(device="auto", **NO_PROBE)
        self.assertEqual(by_cmd(calls)["narrate"][-2:], ["--device", "cpu"])
        self.assertTrue(any(guard.ALLOW_GPU_ENV in line for line in out))

    def test_cuda_and_nvenc_need_the_opt_in(self):
        with self.assertRaisesRegex(PipelineError, guard.ALLOW_GPU_ENV):
            self.pipeline(device="cuda")
        with self.assertRaisesRegex(PipelineError, "h264_nvenc"):
            self.pipeline(encoder="h264_nvenc")
        _, calls, _ = self.pipeline(environ=OPT_IN, device="cuda", encoder="h264_nvenc")
        self.assertEqual(by_cmd(calls)["narrate"][-2:], ["--device", "cuda"])
        self.assertEqual(by_cmd(calls)["render"][-2:], ["--encoder", "h264_nvenc"])


class CpuProbe(Fixture):
    def test_the_probe_runs_once_before_the_first_cpu_model_step(self):
        seen = []
        report, calls, _ = self.pipeline(selfcheck=lambda python: seen.append(python))
        self.assertTrue(report.ok)
        self.assertEqual(seen, [self.tts])

    def test_an_open_device_stops_the_run_before_the_voice(self):
        report, calls, out = self.pipeline(selfcheck=lambda python: "the CPU probe opened /dev/dxg")
        self.assertFalse(report.ok)
        self.assertEqual(report.failed_step, "voice")
        self.assertNotIn("narrate", by_cmd(calls))
        self.assertTrue(any("/dev/dxg" in line for line in out))

    def test_no_probe_on_the_gpu(self):
        _, _, _ = self.pipeline(environ=OPT_IN, device="cuda",
                                selfcheck=lambda python: self.fail("no CPU probe on a GPU run"))


class DraftFactCheck(Fixture):
    def unticked(self):
        path = self.topic_dir / "factcheck.test.md"
        path.write_text(path.read_text().replace("[x]", "[ ]"))

    def test_an_unchecked_fact_check_stops_the_scenes_step(self):
        self.unticked()
        report, calls, out = self.pipeline(**NO_PROBE)
        self.assertEqual(report.failed_step, "scenes")
        self.assertTrue(any("--draft-factcheck" in line for line in out))

    def test_draft_mode_runs_every_step_and_passes_the_flag_to_the_gate(self):
        self.unticked()
        report, calls, out = self.pipeline(draft_factcheck=True, **NO_PROBE)
        self.assertTrue(report.ok)
        self.assertIn("--draft-factcheck", by_cmd(calls)["gate"])
        self.assertIn("shorts", by_cmd(calls))
        self.assertTrue(any("draft fact check" in line for line in out))

    def test_the_job_records_where_the_reviewed_fact_check_lives(self):
        report, _, _ = self.pipeline(**NO_PROBE)
        origin = Path(report.job_dir) / "factcheck.origin.json"
        self.assertIn("factcheck.test.md", origin.read_text())


class VoiceRetry(Fixture):
    def run_codes(self, codes, environ, device=None):
        seq = iter(codes)
        calls = []

        def runner(argv, env):
            calls.append(argv[3])
            return next(seq) if argv[3] == "narrate" else 0

        from motion_studio.pipeline import Pipeline, load_topic
        from unittest import mock

        env = {"MOTION_STUDIO_WORK_DIR": str(self.work), "TEST_REF_EN": str(self.topic_dir / "img" / "dot.svg"),
               **environ}
        pipe = Pipeline(load_topic(self.topic), runner=runner, environ=env, tts_python=self.tts, python="py",
                        out=lambda t: None, err=lambda t: None, device=device or ("cuda" if guard.ALLOW_GPU_ENV in environ else "cpu"),
                        **NO_PROBE)
        pipe._audio_problem = pipe._length_problem = lambda scenes_file, lang: None
        with mock.patch("motion_studio.pipeline.Pipeline.preflight", return_value=[]):
            report = pipe.run()
        return report, calls.count("narrate")

    def test_a_cuda_error_is_tried_again_on_the_gpu(self):
        report, tries = self.run_codes([P.CUDA_EXIT, P.CUDA_EXIT, 0], OPT_IN)
        self.assertTrue(report.ok)
        self.assertEqual(tries, 3)

    def test_at_most_three_more_times(self):
        report, tries = self.run_codes([P.CUDA_EXIT] * 10, OPT_IN)
        self.assertFalse(report.ok)
        self.assertEqual(tries, 1 + P.VOICE_RETRIES)

    def test_a_clone_bridge_is_a_gpu_voice_step_without_the_opt_in(self):
        # the WSL side runs on the CPU, the named worker venv can be a bridge to a GPU outside WSL
        report, tries = self.run_codes([P.CUDA_EXIT, 0], {guard.CLONE_VENV_ENV: "/bridge"}, device="cpu")
        self.assertTrue(report.ok)
        self.assertEqual(tries, 2)

    def test_no_retry_on_a_cpu_voice_step_or_for_other_errors(self):
        self.assertEqual(self.run_codes([P.CUDA_EXIT, 0], {})[1], 1)
        self.assertEqual(self.run_codes([1, 0], OPT_IN)[1], 1)


if __name__ == "__main__":
    unittest.main()
