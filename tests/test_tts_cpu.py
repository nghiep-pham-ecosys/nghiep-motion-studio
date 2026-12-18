"""A voice engine on the CPU never asks torch whether a GPU exists: that question opens the GPU device under WSL."""

import os
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from guardskip import below_floor  # noqa: E402


def fake_torch(initialized: bool) -> types.SimpleNamespace:
    cuda = types.SimpleNamespace(
        is_available=mock.Mock(side_effect=AssertionError("is_available() must not run here")),
        is_initialized=mock.Mock(return_value=initialized),
        empty_cache=mock.Mock(),
    )
    return types.SimpleNamespace(cuda=cuda)


class CloseNeverProbesTheGpu(unittest.TestCase):
    def check(self, close) -> None:
        for initialized in (False, True):
            torch = fake_torch(initialized)
            with mock.patch.dict(sys.modules, {"torch": torch}):
                close()
            torch.cuda.is_available.assert_not_called()
            self.assertEqual(torch.cuda.empty_cache.called, initialized)

    def test_chatterbox_backend(self) -> None:
        from motion_studio.tts.chatterbox_backend import ChatterboxBackend

        backend = ChatterboxBackend.__new__(ChatterboxBackend)
        self.check(backend.close)

    def test_kokoro(self) -> None:
        from motion_studio.tts.kokoro_tts import KokoroTTS

        engine = KokoroTTS.__new__(KokoroTTS)
        engine._pipelines = {}
        self.check(engine.close)

    def test_vieneu(self) -> None:
        from motion_studio.tts.vieneu_tts import VieNeuTTS

        engine = VieNeuTTS.__new__(VieNeuTTS)
        self.check(engine.close)

    def test_chatterbox_cpu_device_needs_no_probe(self) -> None:
        from motion_studio.tts.chatterbox_backend import ChatterboxBackend

        with mock.patch.dict(sys.modules, {"torch": fake_torch(False)}):
            self.assertEqual(ChatterboxBackend._pick_device("cpu"), "cpu")


class StayOnCpu(unittest.TestCase):
    def test_cpu_hides_the_gpu_before_any_import(self) -> None:
        from motion_studio.cpuonly import stay_on_cpu

        env: dict[str, str] = {"CUDA_VISIBLE_DEVICES": "0"}
        self.assertTrue(stay_on_cpu("cpu", env))
        self.assertEqual(env, {"CUDA_VISIBLE_DEVICES": "", "PYTORCH_NVML_BASED_CUDA_CHECK": "1"})

    def test_other_devices_leave_the_environment_alone(self) -> None:
        from motion_studio.cpuonly import stay_on_cpu

        for device in ("auto", "cuda"):
            env = {"CUDA_VISIBLE_DEVICES": "0"}
            self.assertFalse(stay_on_cpu(device, env))
            self.assertEqual(env, {"CUDA_VISIBLE_DEVICES": "0"})

    @below_floor
    def test_narrate_sets_it_before_loading_an_engine(self) -> None:
        from motion_studio import cli

        seen = {}

        def stop(*_a, **_k):
            seen["env"] = {k: os.environ.get(k) for k in ("CUDA_VISIBLE_DEVICES", "PYTORCH_NVML_BASED_CUDA_CHECK")}
            raise SystemExit(0)

        with mock.patch.dict(os.environ, {}, clear=False), mock.patch("motion_studio.narrate.narrate", stop), \
                mock.patch("motion_studio.cli.load", side_effect=stop):
            try:
                cli.main(["narrate", "missing.json", "--lang", "en", "--device", "cpu"])
            except SystemExit:
                pass
        self.assertEqual(seen.get("env"), {"CUDA_VISIBLE_DEVICES": "", "PYTORCH_NVML_BASED_CUDA_CHECK": "1"})


if __name__ == "__main__":
    unittest.main()
