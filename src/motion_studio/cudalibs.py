"""Make the CUDA libraries of pip's ``nvidia-*`` wheels loadable for ctranslate2 (faster-whisper on the GPU).

The ctranslate2 wheel links the CUDA runtime statically, but it opens cuBLAS
at run time by its soname (``dlopen("libcublas.so.12")``). The dynamic loader
looks only in the system folders and ``LD_LIBRARY_PATH``, not in
``site-packages/nvidia/*/lib`` where the ``nvidia-cublas-cu12`` wheel (pulled
in by torch) puts it. So ``--device cuda`` failed with "Library
libcublas.so.12 is not found or cannot be loaded" even though the library was
in the venv.

``preload_cuda_libraries`` opens each library ctranslate2 may ask for with
``RTLD_GLOBAL`` from the first ``nvidia/*/lib`` folder that has it. A later
``dlopen`` by soname then finds the copy that is already loaded. A library the
loader can already find by its soname (system CUDA, ``LD_LIBRARY_PATH``) is
left to the loader, so machines with system CUDA see no change.
"""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path
from typing import Callable, Iterable

# What ctranslate2 4.x (CUDA 12 builds) opens by name, dependencies first. cuDNN 9 is used only by builds that
# convolve with it; a missing optional library is skipped and ctranslate2 reports it if it needs it.
CUDA_LIBRARIES = ("libcublasLt.so.12", "libcublas.so.12", "libcudnn.so.9")

Loader = Callable[[str], object]


def _load_global(name: str) -> object:
    return ctypes.CDLL(name, mode=ctypes.RTLD_GLOBAL)


def nvidia_lib_dirs(paths: Iterable[str] | None = None) -> list[Path]:
    """Every ``<path>/nvidia/<package>/lib`` folder under the import path (``sys.path`` by default), in order."""
    found: list[Path] = []
    for entry in sys.path if paths is None else paths:
        root = Path(entry or ".") / "nvidia"
        if root.is_dir():
            found.extend(sorted(d for d in root.glob("*/lib") if d.is_dir() and d not in found))
    return found


def preload_cuda_libraries(paths: Iterable[str] | None = None, names: Iterable[str] = CUDA_LIBRARIES,
                           load: Loader = _load_global) -> list[Path]:
    """Load each library of ``names`` the loader cannot find by itself from the venv's ``nvidia`` wheels.

    Returns the files loaded from the wheels (empty when the system already
    provides every library, or when no wheel has them). Never raises for a
    missing or broken library: the model load then reports what it misses.
    """
    dirs: list[Path] | None = None
    loaded: list[Path] = []
    for name in names:
        try:
            load(name)  # system CUDA or LD_LIBRARY_PATH: nothing to do
            continue
        except OSError:
            pass
        if dirs is None:
            dirs = nvidia_lib_dirs(paths)
        for folder in dirs:
            path = folder / name
            if not path.is_file():
                continue
            try:
                load(str(path))
            except OSError:
                continue
            loaded.append(path)
            break
    return loaded
