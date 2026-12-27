"""Check the voice lines of a job before its render: cut dead tails, read each line back (issue 130).

A clone voice sometimes leaves seconds of silence after a line, says a word wrong or reads a line twice. The quality
gate finds the worst of these only after the render, so ``render-day`` looks between the voices and the render:

- ``trim-tails`` cuts silence at the end of a cached line. A line with any sound after dead air is only reported:
  that sound can be its last word.
- ``line-check`` hears every line with a small speech model, hears the suspects again with a large one, and writes
  the lines a person should listen to, those with dead air among them. It changes nothing.

Both read the line files that ``narrate`` keeps in its cache, so a trimmed line reaches the video when the render run
joins the lines again.
"""

from __future__ import annotations

import array
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Sequence

from . import reads
from .narrate import timing_path
from .tts.base import read_wav, write_wav

QUIET = 60  # 16-bit samples below this are silence
DEAD_AIR_S = 2.5  # a longer silence is a fault, not a pause
KEEP_TAIL_S = 0.35

FAST_MODEL, SURE_MODEL = "base", "large-v3-turbo"
THREADS = 6


# --- dead tails -----------------------------------------------------------------------------------------------------


def cut_tail(samples: Sequence[int], rate: int, longest: float = DEAD_AIR_S) -> tuple[array.array | None, str]:
    """``samples`` without a silence of more than ``longest`` seconds at the end (None: nothing to cut), and what was
    found."""
    loud = [i for i, x in enumerate(samples) if abs(x) >= QUIET]
    if not loud:
        return None, "all silent"
    end = loud[-1] + 1
    for x, y in zip(loud, loud[1:]):
        if (y - x) / rate > DEAD_AIR_S:
            return None, (f"dead air at {x / rate:.2f}-{y / rate:.2f} s, then sound until {end / rate:.2f} s; "
                          "not cut, listen to it")
    if (len(samples) - end) / rate <= longest:
        return None, ""
    return array.array("h", samples[:end]) + array.array("h", bytes(2 * int(KEEP_TAIL_S * rate))), "tail"


def trim_job(job: Path, out: Callable[[str], None] = print) -> int:
    """Cut the dead tails of every cached line of ``job``; the number of lines cut."""
    cut = 0
    for path in sorted((Path(job) / "audio" / "tts" / "lines").glob("*.wav")):
        samples, rate = read_wav(path)
        shorter, note = cut_tail(samples, rate)
        if shorter is not None:
            write_wav(path, shorter, rate)
            cut += 1
            out(f"TRIM {path.name}: {note}, {len(samples) / rate:.2f} -> {len(shorter) / rate:.2f} s")
        elif note:
            out(f"WARN {path.name}: {note}")
    return cut


# --- the line check --------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Line:
    id: str  # <scene>/<line in scene>
    text: str
    path: Path
    seconds: float
    engine: str = "?"
    voice: str = ""
    dead_air: str = ""  # what trim-tails found and did not cut


@dataclass(frozen=True)
class Finding:
    line: Line
    reasons: tuple[str, ...]  # empty: the second listen heard the script
    heard: str
    heard_again: str

    def text(self) -> str:
        state = ", ".join(self.reasons) or "ok on the second listen"
        return (f"{'LISTEN' if self.reasons else 'ok    '} {self.line.id} [{self.line.engine}] {self.line.seconds:.2f} s "
                f"({state}) | {self.line.text} => {self.heard} => {self.heard_again}")


Listen = Callable[[Path], str]

_DIGITS = "zero one two three four five six seven eight nine".split()


def words_only(text: str) -> str:
    """``text`` as bare lower-case letters and digits; a single digit counts as its word."""
    text = re.sub(r"\b\d\b", lambda m: _DIGITS[int(m[0])], text.lower())
    return "".join(c for c in text if c.isalnum())


def too_long(line: Line) -> bool:
    usual = reads.expected_s(line.text)
    return line.seconds > reads.MAX_LENGTH_RATIO * usual and line.seconds - usual >= reads.MIN_EXCESS_S


def reasons(line: Line, heard: str) -> tuple[str, ...]:
    """Why a person should listen to ``line``, of which a model heard ``heard``."""
    out = []
    if reads.holds_twice(line.text, heard):
        out.append("read twice")
    elif words_only(heard) != words_only(line.text):
        out.append("words differ")
    if too_long(line):
        out.append("too long")
    if line.dead_air:
        out.append(line.dead_air)
    return tuple(out)


def check_lines(lines: Iterable[Line], fast: Listen, sure: Callable[[], Listen]) -> list[Finding]:
    """Hear every line with ``fast``, then the suspects with ``sure`` (made only when there is one)."""
    suspects = [(line, heard) for line in lines if reasons(line, heard := fast(line.path))]
    if not suspects:
        return []
    listen = sure()
    return [Finding(line, reasons(line, again := listen(line.path)), heard, again) for line, heard in suspects]


def job_lines(job: Path, lang: str) -> list[Line]:
    """The cached lines of a voiced job, from its timing file."""
    timing = json.loads(timing_path(Path(job), lang).read_text(encoding="utf-8"))
    out = []
    for scene in timing["scenes"]:
        for line in scene["lines"]:
            path = Path(job) / line["file"]
            samples, rate = read_wav(path)
            shorter, note = cut_tail(samples, rate)
            out.append(Line(f"{scene['id']}/{line['index']}", line["text"], path, len(samples) / rate,
                            scene.get("engine") or "?", scene.get("voice") or "", "" if shorter is not None else note))
    return out


def long_lines(job: Path, lang: str = "en") -> list[Line]:
    """The cached lines of ``job`` that the gate's length rule refuses after a render; no speech model runs."""
    path = timing_path(Path(job), lang)
    if not path.is_file():
        return []
    out = []
    for scene in json.loads(path.read_text(encoding="utf-8"))["scenes"]:
        for line in scene["lines"]:
            samples, rate = read_wav(Path(job) / line["file"])
            found = Line(f"{scene['id']}/{line['index']}", line["text"], Path(job) / line["file"], len(samples) / rate)
            if too_long(found):
                out.append(found)
    return out


def recogniser(model: str, lang: str, beam: int, **options: bool) -> Callable[[Path], list]:
    """The segments a local faster-whisper model hears on the CPU (run in the TTS venv)."""
    from faster_whisper import WhisperModel

    from .subtitles import decode_16k

    asr = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=THREADS)

    def segments(path: Path) -> list:
        return list(asr.transcribe(decode_16k(path), language=lang, beam_size=beam, condition_on_previous_text=False,
                                   **options)[0])

    return segments


def whisper(model: str, lang: str, beam: int) -> Listen:
    segments = recogniser(model, lang, beam)
    return lambda path: " ".join(s.text.strip() for s in segments(path))


def report(job: str, count: int, findings: Sequence[Finding]) -> str:
    bad = [f for f in findings if f.reasons]
    rows = [f.text() for f in [*bad, *(f for f in findings if not f.reasons)]]
    return "\n".join([f"{job}: {len(bad)} of {count} line(s) to listen to", *rows]) + "\n"


def check_job(job: Path, lang: str = "en") -> str:
    lines = job_lines(job, lang)
    findings = check_lines(lines, whisper(FAST_MODEL, lang, 1), lambda: whisper(SURE_MODEL, lang, 5))
    return report(Path(job).name, len(lines), findings)
