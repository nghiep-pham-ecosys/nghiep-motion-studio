"""Keep a CPU run away from the GPU device.

Asking torch whether CUDA is available (``torch.cuda.is_available()``) initialises CUDA through
``cudaGetDeviceCount``, and under WSL that opens the GPU device ``/dev/dxg`` even when ``CUDA_VISIBLE_DEVICES`` is
empty. ``torch.cuda.device_count()`` does not: with an empty ``CUDA_VISIBLE_DEVICES`` it answers 0 through NVML.
Libraries ask at import time: thinc (under spacy, under Kokoro's G2P) calls ``device_count()`` and then, through its
mixed-precision check (``torch.cuda.amp.common.amp_definitely_not_available``), ``is_available()`` as soon as it is
imported. With ``PYTORCH_NVML_BASED_CUDA_CHECK=1``, ``is_available()`` answers through NVML instead, and with no
visible device it answers False without opening ``/dev/dxg``. Both must be set before the first import of torch, so
a command calls ``stay_on_cpu`` first. (Checked against torch 2.11.0 and thinc 8.3.14.)
"""

from __future__ import annotations

import os
from typing import MutableMapping

CPU_ENV = {"CUDA_VISIBLE_DEVICES": "", "PYTORCH_NVML_BASED_CUDA_CHECK": "1"}


def stay_on_cpu(device: str, environ: MutableMapping[str, str] | None = None) -> bool:
    """For ``device == "cpu"``: hide every GPU from torch and the libraries it loads. True when it did."""
    if device != "cpu":
        return False
    env = os.environ if environ is None else environ
    env.update(CPU_ENV)
    return True
