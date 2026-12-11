"""Issue 86: cuBLAS from the venv's nvidia wheels is preloaded for faster-whisper on the GPU. No GPU needed.

A fake site-packages folder holds empty files in the layout of the ``nvidia-*`` wheels, and a fake loader stands in
for ``ctypes.CDLL``: it records what is opened and fails for the sonames the "system" does not have.
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio.cudalibs import CUDA_LIBRARIES, nvidia_lib_dirs, preload_cuda_libraries  # noqa: E402


class FakeLoader:
    def __init__(self, system=(), broken=()):
        self.system, self.broken, self.opened = set(system), set(broken), []

    def __call__(self, name: str) -> object:
        if "/" not in name and name not in self.system:
            raise OSError(f"{name}: cannot open shared object file: No such file or directory")
        if Path(name).name in self.broken:
            raise OSError(f"{name}: invalid ELF header")
        self.opened.append(name)
        return object()


class CudaLibsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name) / "site-packages"
        self.empty = Path(tmp.name) / "other"
        self.empty.mkdir()
        for rel in ("cublas/lib/libcublas.so.12", "cublas/lib/libcublasLt.so.12", "cudnn/lib/libcudnn.so.9",
                    "cudnn/lib/libcudnn_ops.so.9", "nccl/lib/libnccl.so.2"):
            path = self.site / "nvidia" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"")
        (self.site / "nvidia" / "__init__.py").write_text("")

    def preload(self, loader, paths=None):
        return preload_cuda_libraries(paths=paths or [str(self.empty), str(self.site)], load=loader)

    def test_finds_every_wheel_lib_folder(self):
        dirs = nvidia_lib_dirs([str(self.empty), str(self.site)])
        self.assertEqual([d.parent.name for d in dirs], ["cublas", "cudnn", "nccl"])

    def test_loads_the_wheel_copies_by_path_dependencies_first(self):
        loader = FakeLoader()
        loaded = self.preload(loader)
        self.assertEqual([p.name for p in loaded], ["libcublasLt.so.12", "libcublas.so.12", "libcudnn.so.9"])
        self.assertEqual(loader.opened, [str(p) for p in loaded])
        self.assertTrue(all(Path(p).is_absolute() for p in loader.opened))
        self.assertNotIn("libnccl.so.2", [p.name for p in loaded], "only what ctranslate2 asks for")

    def test_system_cuda_is_left_alone(self):
        loader = FakeLoader(system=CUDA_LIBRARIES)
        self.assertEqual(self.preload(loader), [])
        self.assertEqual(loader.opened, list(CUDA_LIBRARIES), "opened by soname only, nothing from the wheels")

    def test_only_the_missing_libraries_come_from_the_wheels(self):
        loader = FakeLoader(system={"libcudnn.so.9"})
        loaded = self.preload(loader)
        self.assertEqual([p.name for p in loaded], ["libcublasLt.so.12", "libcublas.so.12"])

    def test_no_wheels_and_broken_files_are_not_errors(self):
        self.assertEqual(self.preload(FakeLoader(), paths=[str(self.empty)]), [])
        loaded = self.preload(FakeLoader(broken={"libcudnn.so.9"}))
        self.assertEqual([p.name for p in loaded], ["libcublasLt.so.12", "libcublas.so.12"])

    def test_the_first_folder_on_the_path_wins(self):
        second = self.empty / "nvidia" / "cublas" / "lib"
        second.mkdir(parents=True)
        for name in ("libcublas.so.12", "libcublasLt.so.12"):
            (second / name).write_bytes(b"")
        loaded = self.preload(FakeLoader(), paths=[str(self.empty), str(self.site)])
        self.assertEqual(loaded[0].parent, second)
        self.assertEqual(loaded[1].parent, second)

    def test_the_real_soname_list(self):
        self.assertEqual(CUDA_LIBRARIES[:2], ("libcublasLt.so.12", "libcublas.so.12"))


if __name__ == "__main__":
    unittest.main()
