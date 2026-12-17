"""Keep a CPU run away from the GPU device.

Asking torch whether a GPU exists (``torch.cuda.is_available()`` or ``device_count()``) initialises CUDA, and under
WSL that opens the GPU device ``/dev/dxg`` even when ``CUDA_VISIBLE_DEVICES`` is empty. Libraries ask at import
time: thinc (under spacy, under Kokoro's G2P) calls ``torch.cuda.device_count()`` as soon as it is imported. With
``PYTORCH_NVML_BASED_CUDA_CHECK=1`` torch answers through NVML instead, and with no visible device it answers 0
without opening ``/dev/dxg``. Both must be set before the first import of torch, so a command calls
``stay_on_cpu`` first.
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
