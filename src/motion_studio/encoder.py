"""The H.264 encoder of every video encode: libx264 on the CPU (the default) or h264_nvenc on an NVIDIA GPU.

Only the encode moves to the GPU. Every filter (drawtext, zoompan, scale, subtitles, ass, overlay) still runs on the
CPU, and both encoders write the same stream: H.264 High, yuv420p, BT.709 limited range (the flags stay with the
callers). The quality and speed options are x264's (``--crf``, ``--preset``); for NVENC they are mapped:

* ``--crf N`` -> ``-rc vbr -cq N+CQ_OFFSET -b:v 0`` (constant quality, no bitrate cap);
* the x264 preset names -> ``-preset p1..p7`` (``NVENC_PRESETS``; ``p1``..``p7`` are also accepted as they are);
* plus ``-tune hq -profile:v high``.

``auto`` probes once per ffmpeg binary: ``ffmpeg -encoders`` must list h264_nvenc and a 1-frame test encode must
succeed (a driver without libnvidia-encode fails there); otherwise libx264. One line on stderr says which.

Consumer GeForce cards limit how many NVENC sessions run at once, so parallel scene encodes are capped at
``NVENC_MAX_JOBS``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from typing import Callable, Mapping

X264 = "libx264"
NVENC = "h264_nvenc"
AUTO = "auto"
ENCODERS = (X264, NVENC, AUTO)
ENCODER_ENV = "MOTION_STUDIO_ENCODER"

# x264 preset name -> NVENC preset (p1 fastest .. p7 best). medium -> p5: see "GPU encode" in README.md.
NVENC_PRESETS = {
    "ultrafast": "p1", "superfast": "p1", "veryfast": "p2", "faster": "p3", "fast": "p4",
    "medium": "p5", "slow": "p6", "slower": "p7", "veryslow": "p7", "placebo": "p7",
}
CQ_OFFSET = 4  # NVENC -cq = x264 -crf + 4: cq 24 looked like crf 20 (SSIM, PSNR; "GPU encode" in README.md)
NVENC_MAX_JOBS = 3  # parallel NVENC encodes; consumer GeForce cards limit concurrent sessions

_probed: dict[str, str] = {}


class EncoderError(ValueError):
    """An unknown encoder or an option the chosen encoder cannot map."""


def check(encoder: str) -> str:
    if encoder not in ENCODERS:
        raise EncoderError(f"encoder {encoder!r} must be one of {', '.join(ENCODERS)}")
    return encoder


def default_encoder(environ: Mapping[str, str] | None = None) -> str:
    """The encoder when no ``--encoder`` is given: ``$MOTION_STUDIO_ENCODER``, else libx264."""
    environ = os.environ if environ is None else environ
    value = environ.get(ENCODER_ENV, "").strip()
    if not value:
        return X264
    try:
        return check(value)
    except EncoderError as exc:
        raise EncoderError(f"${ENCODER_ENV}: {exc}") from exc


def nvenc_preset(preset: str) -> str:
    if preset in NVENC_PRESETS.values():
        return preset
    try:
        return NVENC_PRESETS[preset]
    except KeyError:
        raise EncoderError(f"preset {preset!r} has no NVENC equivalent (use an x264 preset name or p1..p7)") from None


def nvenc_cq(crf: int) -> int:
    return max(0, min(51, crf + CQ_OFFSET))


def probe_nvenc(ffmpeg: str = "ffmpeg", run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> str | None:
    """None when h264_nvenc works with this ffmpeg, else why not (one line)."""
    try:
        listed = run([ffmpeg, "-hide_banner", "-encoders"], capture_output=True, text=True, check=False, timeout=30)
        if NVENC not in (listed.stdout or ""):
            return f"{ffmpeg} has no {NVENC} encoder"
        test = run(
            [ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", "-f", "lavfi",
             "-i", "color=c=black:s=256x256:r=30", "-frames:v", "1", "-pix_fmt", "yuv420p", "-c:v", NVENC, "-f", "null", "-"],
            capture_output=True, text=True, check=False, timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"probe failed: {exc}"
    if test.returncode != 0:
        lines = (test.stderr or "").strip().splitlines()
        return f"test encode failed: {lines[-1] if lines else f'exit {test.returncode}'}"
    return None


def resolve(encoder: str, ffmpeg: str = "ffmpeg", *, probe: Callable[[str], str | None] | None = None,
            log: Callable[[str], None] | None = None) -> str:
    """The concrete encoder: ``auto`` becomes h264_nvenc or libx264 (probed once per ffmpeg, one log line)."""
    check(encoder)
    if encoder != AUTO:
        return encoder
    if ffmpeg in _probed:
        return _probed[ffmpeg]
    why = (probe or probe_nvenc)(ffmpeg)
    chosen = X264 if why else NVENC
    _probed[ffmpeg] = chosen
    (log or (lambda text: print(text, file=sys.stderr)))(
        f"NOTE encoder auto: {chosen}" + (f" ({why})" if why else " (GPU encode; filters stay on the CPU)")
    )
    return chosen


def video_args(encoder: str, preset: str, crf: int, ffmpeg: str = "ffmpeg") -> list[str]:
    """``-c:v`` and its quality options (``-pix_fmt`` and the BT.709 flags stay with the caller)."""
    encoder = resolve(encoder, ffmpeg)
    if encoder == X264:
        return ["-c:v", X264, "-preset", preset, "-crf", str(crf)]
    return ["-c:v", NVENC, "-preset", nvenc_preset(preset), "-tune", "hq", "-rc", "vbr", "-cq", str(nvenc_cq(crf)),
            "-b:v", "0", "-profile:v", "high"]


def cap_jobs(encoder: str, jobs: int) -> int:
    """Parallel encodes allowed for ``encoder`` (resolved): NVENC at most ``NVENC_MAX_JOBS``."""
    return min(jobs, NVENC_MAX_JOBS) if encoder == NVENC else jobs
