"""Quality gate: checks a rendered ``<name>.<lang>.mp4`` before it can go any further.

One check per rule, each pass or fail, written to ``<name>.<lang>.gate.json``
(machine-readable) and printed as one line per check (for a person):

- ``duration``: video and audio streams present, their lengths agree, the
  video matches the render's ``.timeline.json`` and lies inside the expected
  window (10-20 minutes by default);
- ``loudness``: integrated loudness -14 LUFS within a tolerance, true peak
  under a limit (ffmpeg ``loudnorm`` analysis, which measures per EBU R128);
- ``black-frames``: no run of black frames (ffmpeg ``blackdetect``);
- ``subtitle-drift``: the ``.srt`` exists and the ``.drift.json`` written by
  ``motion-studio subtitles --check-drift`` (or by ``gate --check-drift``) is
  newer than the video and the SRT and passes the drift limits, re-evaluated
  here with this module's limits, never the file's own;
- ``line-reads`` (issue 138): no narration line is read twice (the words the
  drift check heard) or lasts far longer than its text needs (``reads.py``);
  the failing line ids are listed, so only those are voiced again;
- ``fact-check``: ``factcheck.md`` next to ``scenes.json`` names a reviewer
  and a date, matches the current narration (by hash) and lists enough
  checked claims, each with a source, and none unchecked;
- ``static-stretch``, ``camera-moves`` and ``still-repeats`` (issue 75): the
  picture keeps moving (no long run of scenes with the same frame and no
  camera move), the camera moves vary (several kinds, none dominant), and the
  order of illustrated stills does not repeat the last jobs in the work dir.
  They fail a scenes.json built with the camera fields (``move`` on an
  illustrated still, ``camera`` on a card); on an older one they only warn.

A check that warns still passes (``ok``) and prints ``WARN``. The gate fails
closed: a check that cannot run (a missing file, an ffmpeg error, an
unreadable report) fails. Thresholds and their reasons are in docs/spec.md,
"Quality gate".
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import re
import shlex
import subprocess
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any, Callable

from .render import MAX_TRUE_PEAK_DBTP, TARGET_LUFS  # one home for the loudness targets: render normalises to them

# --- thresholds (docs/spec.md, "Quality gate") -----------------------------------------------------------------------

MIN_DURATION_S = 600.0  # 10 minutes
MAX_DURATION_S = 1200.0  # 20 minutes
STREAM_TOLERANCE_S = 0.1  # audio vs video length, and video vs timeline; AAC frames are 21 ms, a frame is 33 ms
LUFS_TOLERANCE = 1.0  # LU either side of the target
BLACK_MIN_S = 0.1  # 3 frames at 30 fps: shorter runs are not visible
BLACK_PIX_TH = 0.05  # luma below 16 + 0.05 * 219 = 27 (limited range) is black; the dark theme background is 36
BLACK_PIC_TH = 0.98  # share of black pixels for a frame to count as black
FACTCHECK_NAME = "factcheck.md"
# The checks of issue 123 (the Re-checked stamp here; line, length and card checks in the builders) refuse only videos
# dated on or after this day; earlier ones, already reviewed for the daily rhythm, get a warning (docs/spec.md).
STRICT_FROM = "2026-12-26"
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
MIN_CLAIMS = 3
HASH_CHARS = 12  # how many hex characters of the narration hash factcheck.md must give
# Variety (issue 75). "After" is every lesson and explainer sample built with issues 73 and 74, "before" the jobs
# in the work dir built without them; the numbers and the reasons are in docs/spec.md, "Quality gate".
MAX_STATIC_S = 15.0  # longest run with one frame and no move; after: 0 s; before: up to 41 s on card explainers
MIN_MOVES = 3  # kinds of camera move; after: 4 (lessons, cards) or 6 (explainers); before: 0 or 1
MAX_MOVE_SHARE = 0.45  # share of the most common move; after: at most 35 %; before: 53-100 %
NGRAM = 10  # a run of this many stills in a row
MAX_STILL_OVERLAP = 0.20  # share of the job's 10-still runs seen in the last jobs; after: at most 2 %; before: 41-72 %
MAX_SAME_INDEX = 0.25  # stills at the same index as one of the last jobs; after: at most 18 %; before: up to 31 %
PREVIOUS_JOBS = 5  # how many earlier jobs of the work dir the stills are compared with
CAMERA_KINDS = ("card", "illustrated")  # the kinds whose builders set a camera move (issues 73 and 74)
MIN_MOVE_SCENES = 10  # fewer card or illustrated scenes than this: camera-moves does not apply
VARIETY_MODES = ("auto", "warn", "fail")  # auto: fail a scenes.json with the camera fields, warn an older one


class GateError(RuntimeError):
    """A measurement could not be made (a tool failed or its output was not understood)."""


@dataclass(frozen=True)
class Limits:
    min_duration_s: float = MIN_DURATION_S
    max_duration_s: float = MAX_DURATION_S
    stream_tolerance_s: float = STREAM_TOLERANCE_S
    target_lufs: float = TARGET_LUFS
    lufs_tolerance: float = LUFS_TOLERANCE
    max_true_peak_dbtp: float = MAX_TRUE_PEAK_DBTP
    black_min_s: float = BLACK_MIN_S
    black_pix_th: float = BLACK_PIX_TH
    black_pic_th: float = BLACK_PIC_TH
    min_claims: int = MIN_CLAIMS
    max_static_s: float = MAX_STATIC_S
    min_moves: int = MIN_MOVES
    max_move_share: float = MAX_MOVE_SHARE
    max_still_overlap: float = MAX_STILL_OVERLAP
    max_same_index: float = MAX_SAME_INDEX
    variety: str = "auto"


@dataclass
class Check:
    name: str
    ok: bool
    summary: str
    details: dict[str, Any] = field(default_factory=dict)
    warn: bool = False  # passed, but only because the rule is a warning here

    def line(self) -> str:
        return f"{'FAIL' if not self.ok else 'WARN' if self.warn else 'PASS'} {self.name}: {self.summary}"


@dataclass
class GateReport:
    video: str
    lang: str
    limits: Limits
    checks: list[Check]
    draft_factcheck: bool = False  # gate --draft-factcheck: the fact check may fail; the report still does

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(c.ok for c in self.checks)

    @property
    def draft_ok(self) -> bool:
        """Every check passes but the fact check (a draft render for review; never staged)."""
        failed = [c.name for c in self.checks if not c.ok]
        return bool(self.checks) and failed in ([], ["fact-check"])

    def summary(self) -> str:
        rows = [c.line() for c in self.checks]
        failed = [c.name for c in self.checks if not c.ok]
        warned = [c.name for c in self.checks if c.ok and c.warn]
        verdict = "GATE PASS" if self.ok else f"GATE FAIL ({', '.join(failed)})"
        if not self.ok and self.draft_factcheck and self.draft_ok:
            verdict = "GATE DRAFT (fact-check only: check the claims, then run the gate again before staging)"
        if warned:
            verdict += f" WARN ({', '.join(warned)})"
        return "\n".join(rows + [f"{verdict} {self.video}"])

    def json(self) -> str:
        data = {"video": self.video, "lang": self.lang, "ok": self.ok, "limits": asdict(self.limits),
                "checks": [asdict(c) for c in self.checks]}
        if self.draft_factcheck:
            data["draft_factcheck"] = True
        return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def sidecar(video: Path, suffix: str) -> Path:
    """``out/x.en.mp4`` -> ``out/x.en<suffix>``."""
    return Path(video).with_suffix(suffix)


def record_state(video: Path) -> str:
    """The gate record next to a video: ``missing`` (or unreadable), ``failed``, ``stale`` (older than the video) or
    ``ok``. stage-upload checks more (:func:`.publish.check_gate`)."""
    record = sidecar(video, ".gate.json")
    try:
        data = json.loads(record.read_text(encoding="utf-8"))
        older = record.stat().st_mtime < Path(video).stat().st_mtime
    except (OSError, ValueError):
        return "missing"
    if not isinstance(data, dict):
        return "missing"
    if data.get("ok") is not True:
        return "failed"
    return "stale" if older else "ok"


def recorded_window(job: Path) -> tuple[float, float] | None:
    """The duration window of the job's topic file, as its run report ``<job>.video.json`` keeps it, or None."""
    job = Path(job).resolve()
    try:
        window = json.loads((job / f"{job.name}.video.json").read_text(encoding="utf-8"))["gate_window"]
        return float(window["min_s"]), float(window["max_s"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def window_args(window: tuple[float, float]) -> list[str]:
    """The ``gate`` flags of a duration window; none for the default one."""
    if tuple(window) == (MIN_DURATION_S, MAX_DURATION_S):
        return []
    return ["--min-s", f"{window[0]:.10g}", "--max-s", f"{window[1]:.10g}"]


def gate_command(video: Path, scenes: Path | None = None, window: tuple[float, float] | None = None) -> str:
    """The command that writes the gate record of ``video``, to print for a person. ``scenes`` defaults to the job's
    scenes.json, ``window`` to the one in the run report; when neither says, a note asks for the topic's window."""
    video = Path(video)
    window = window or recorded_window(video.parent)
    argv = ["motion-studio", "gate", str(video), "--scenes", str(scenes or video.parent / "scenes.json")]
    if window is None:
        return shlex.join(argv) + " (add --min-s and --max-s if the topic file sets a gate window)"
    return shlex.join(argv + window_args(window))


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        raise GateError(f"{cmd[0]} not found; install ffmpeg (6.1 or newer)") from exc


def _tail(text: str, n: int = 8) -> str:
    return "\n".join(text.strip().splitlines()[-n:])


# --- duration ----------------------------------------------------------------------------------------------------------


def probe(video: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
    proc = _run([ffprobe, "-v", "error", "-show_entries", "format=duration:stream=codec_type,duration",
                 "-of", "json", str(video)])
    if proc.returncode != 0:
        raise GateError(f"ffprobe cannot read {video}: {_tail(proc.stderr)}")
    try:
        return json.loads(proc.stdout)
    except ValueError as exc:
        raise GateError(f"ffprobe gave no JSON for {video}") from exc


def _stream_s(info: dict[str, Any], kind: str) -> float | None:
    for stream in info.get("streams", []):
        if stream.get("codec_type") == kind:
            try:
                return float(stream["duration"])
            except (KeyError, TypeError, ValueError):
                return None
    return None


def check_duration(video: Path, limits: Limits, timeline: Path | None = None, ffprobe: str = "ffprobe") -> Check:
    timeline = timeline or sidecar(video, ".timeline.json")
    info = probe(video, ffprobe)
    v, a = _stream_s(info, "video"), _stream_s(info, "audio")
    details: dict[str, Any] = {"video_s": v, "audio_s": a, "window_s": [limits.min_duration_s, limits.max_duration_s]}
    problems = []
    if v is None:
        problems.append("no video stream")
    if a is None:
        problems.append("no audio stream")
    if v is not None and a is not None and abs(v - a) > limits.stream_tolerance_s:
        problems.append(f"audio {a:.3f} s and video {v:.3f} s differ by more than {limits.stream_tolerance_s} s")
    if v is not None and not limits.min_duration_s <= v <= limits.max_duration_s:
        problems.append(f"{v:.1f} s is outside {limits.min_duration_s:.0f}-{limits.max_duration_s:.0f} s")
    if not timeline.is_file():
        problems.append(f"no {timeline.name} (render writes it)")
    else:
        try:
            planned = float(json.loads(timeline.read_text(encoding="utf-8"))["duration_s"])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            problems.append(f"unreadable {timeline.name}: {exc}")
        else:
            details["timeline_s"] = planned
            if v is not None and abs(v - planned) > limits.stream_tolerance_s:
                problems.append(f"video {v:.3f} s does not match the planned {planned:.3f} s of {timeline.name}")
    if problems:
        return Check("duration", False, "; ".join(problems), details)
    return Check("duration", True, f"{v:.2f} s (audio {a:.2f} s), inside {limits.min_duration_s:.0f}-"
                 f"{limits.max_duration_s:.0f} s, matches {timeline.name}", details)


# --- loudness ------------------------------------------------------------------------------------------------------------


def _db(text: Any) -> float:
    value = float(str(text).strip())  # "-inf" parses to -inf
    if math.isnan(value):
        raise ValueError("nan")
    return value


def measure_loudness(video: Path, ffmpeg: str = "ffmpeg") -> dict[str, float]:
    """Integrated loudness (LUFS), true peak (dBTP) and loudness range (LU) of the first audio track."""
    proc = _run([ffmpeg, "-hide_banner", "-nostdin", "-i", str(video), "-map", "0:a:0", "-vn",
                 "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    if proc.returncode != 0:
        raise GateError(f"loudness analysis of {video} failed: {_tail(proc.stderr)}")
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr)
    if not match:
        raise GateError(f"no loudnorm report for {video}")
    data = json.loads(match.group(0))
    try:
        return {"integrated_lufs": _db(data["input_i"]), "true_peak_dbtp": _db(data["input_tp"]),
                "lra_lu": _db(data["input_lra"])}
    except (KeyError, ValueError) as exc:
        raise GateError(f"unreadable loudnorm report for {video}: {exc}") from exc


PEAK_WINDOW_S = 0.1  # windows of the peak search
PEAK_RATE = 192000  # 4x oversampling of 48 kHz: the window peaks come close to the true peak


def locate_peak(video: Path, ffmpeg: str = "ffmpeg") -> tuple[float, float]:
    """``(start_s, level_dbfs)`` of the loudest ``PEAK_WINDOW_S`` window of the first audio track, oversampled."""
    af = (f"aresample={PEAK_RATE},asetnsamples=n={int(PEAK_RATE * PEAK_WINDOW_S)}:p=0,astats=metadata=1:reset=1,"
          "ametadata=print:key=lavfi.astats.Overall.Peak_level:file=-")
    proc = _run([ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", "-i", str(video), "-map", "0:a:0", "-vn",
                 "-af", af, "-f", "null", "-"])
    if proc.returncode != 0:
        raise GateError(f"peak search of {video} failed: {_tail(proc.stderr)}")
    best: tuple[float, float] | None = None
    t = None
    for line in proc.stdout.splitlines():
        if m := re.search(r"pts_time:\s*([\d.]+)", line):
            t = float(m.group(1))
        elif line.startswith("lavfi.astats.Overall.Peak_level=") and t is not None:
            try:
                level = _db(line.split("=", 1)[1])
            except ValueError:
                continue
            if best is None or level > best[1]:
                best = (t, level)
    if best is None:
        raise GateError(f"no peak levels for {video}")
    return best


def peak_line(video: Path, t: float) -> dict[str, Any]:
    """The narration line (``.lines.json``) or scene (``.timeline.json``) at ``t`` seconds of the video."""
    try:
        lines = json.loads(sidecar(video, ".lines.json").read_text(encoding="utf-8"))
        near = min(lines, key=lambda ln: 0.0 if ln["start_s"] <= t <= ln["end_s"]
                   else min(abs(t - ln["start_s"]), abs(t - ln["end_s"])))
        return {"scene": near["scene"], "text": near["text"], "start_s": near["start_s"]}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    try:
        scenes = json.loads(sidecar(video, ".timeline.json").read_text(encoding="utf-8"))["scenes"]
        hit = [s for s in scenes if s["start_s"] <= t < s["start_s"] + s["duration_s"]] or scenes[-1:]
        return {"scene": hit[0]["id"], "start_s": hit[0]["start_s"]} if hit else {}
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return {}


def check_loudness(video: Path, limits: Limits, ffmpeg: str = "ffmpeg") -> Check:
    m = measure_loudness(video, ffmpeg)
    i, tp = m["integrated_lufs"], m["true_peak_dbtp"]
    problems = []
    if not math.isfinite(i):
        problems.append(f"no sound (integrated {i} LUFS)")
    elif not abs(i - limits.target_lufs) <= limits.lufs_tolerance:
        problems.append(f"integrated {i:.1f} LUFS, wanted {limits.target_lufs:.0f} +/- {limits.lufs_tolerance:g} LU")
    peak: dict[str, Any] = {}
    if not tp <= limits.max_true_peak_dbtp:
        text = f"true peak {tp:.1f} dBTP above {limits.max_true_peak_dbtp:g} dBTP"
        try:
            at, _ = locate_peak(video, ffmpeg)
            peak = {"at_s": round(at, 2), **peak_line(video, at)}
            where = f"scene {peak['scene']}" if peak.get("scene") else "no line map"
            if peak.get("text"):
                where += f", line {peak['text'][:80]!r}"
            text += (f"; loudest at {at:.1f} s ({where}): reword that line, the clone voice gives the same "
                     "waveform for the same text")
        except GateError:
            pass
        problems.append(text)
    details = {k: (v if math.isfinite(v) else str(v)) for k, v in m.items()}
    if peak:
        details["peak"] = peak
    if problems:
        return Check("loudness", False, "; ".join(problems), details)
    return Check("loudness", True, f"integrated {i:.1f} LUFS, true peak {tp:.1f} dBTP, range {m['lra_lu']:.1f} LU",
                 details)


# --- black frames -------------------------------------------------------------------------------------------------------

_BLACK = re.compile(r"black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)")


def black_runs(video: Path, limits: Limits, ffmpeg: str = "ffmpeg") -> list[tuple[float, float]]:
    """Runs of black frames as (start, end) seconds."""
    vf = f"blackdetect=d={limits.black_min_s}:pix_th={limits.black_pix_th}:pic_th={limits.black_pic_th}"
    proc = _run([ffmpeg, "-hide_banner", "-nostdin", "-i", str(video), "-map", "0:v:0", "-an", "-vf", vf,
                 "-f", "null", "-"])
    if proc.returncode != 0:
        raise GateError(f"black-frame scan of {video} failed: {_tail(proc.stderr)}")
    return [(float(a), float(b)) for a, b in _BLACK.findall(proc.stderr)]


def check_black(video: Path, limits: Limits, ffmpeg: str = "ffmpeg") -> Check:
    runs = black_runs(video, limits, ffmpeg)
    details = {"runs": [{"start_s": a, "end_s": b} for a, b in runs]}
    if runs:
        listed = ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in runs[:5]) + (" ..." if len(runs) > 5 else "")
        return Check("black-frames", False, f"{len(runs)} black run(s): {listed}", details)
    return Check("black-frames", True, f"no black run of {limits.black_min_s:g} s or more", details)


# --- subtitle drift ----------------------------------------------------------------------------------------------------


def check_drift(video: Path) -> Check:
    """Read ``<name>.<lang>.drift.json`` and judge it again with the limits in subtitles.py."""
    from .subtitles import DriftReport

    srt, report = sidecar(video, ".srt"), sidecar(video, ".drift.json")
    if not srt.is_file():
        return Check("subtitle-drift", False, f"no {srt.name}")
    if not report.is_file():
        return Check("subtitle-drift", False, f"no {report.name}; run `motion-studio subtitles {video} --check-drift` "
                     "(just drift) or `gate --check-drift`")
    newest = max(video.stat().st_mtime, srt.stat().st_mtime)
    if report.stat().st_mtime < newest:
        return Check("subtitle-drift", False, f"{report.name} is older than the video or its SRT; check drift again")
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
        names = {f.name for f in fields(DriftReport)} - {"limit_s", "p90_limit_s", "worst", "window_s"}
        drift = DriftReport(**{k: data[k] for k in names}, window_s=float(data.get("window_s", 0.0)))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return Check("subtitle-drift", False, f"unreadable {report.name}: {exc}")
    details = {k: getattr(drift, k) for k in sorted(names)} | {
        "window_s": drift.window_s, "limit_s": drift.limit_s, "p90_limit_s": drift.p90_limit_s}
    return Check("subtitle-drift", drift.ok, drift.summary(), details)


def run_drift(video: Path, lang: str, recognise: Callable[[Path, str], list], model: str,
              window_s: float = 0.0) -> None:
    """Measure drift with faster-whisper and write ``.drift.json`` (cues from the SRT next to the video)."""
    from .subtitles import drift, parse_srt, write_drift

    srt = sidecar(video, ".srt")
    cues = parse_srt(srt.read_text(encoding="utf-8"))
    words = recognise(video, lang)
    write_drift(video, drift(cues, words, lang, model, window_s), words)


# --- line reads (issue 138) ---------------------------------------------------------------------------------------------


def check_reads(video: Path) -> Check:
    """No narration line read twice or far over its expected length (``.lines.json`` and the drift check's words)."""
    from .reads import MAX_LENGTH_RATIO, bad_reads

    lines_path, report = sidecar(video, ".lines.json"), sidecar(video, ".drift.json")
    if not lines_path.is_file():
        return Check("line-reads", False, f"no {lines_path.name}: render a narrated scenes.json, or run "
                     "`motion-studio subtitles --scenes <scenes.json> --align`")
    lines = json.loads(lines_path.read_text(encoding="utf-8"))
    again = f"run `motion-studio subtitles {video} --check-drift` (just drift) or `gate --check-drift`"
    heard = json.loads(report.read_text(encoding="utf-8")).get("heard") if report.is_file() else None
    stale = report.is_file() and report.stat().st_mtime < max(video.stat().st_mtime, lines_path.stat().st_mtime)
    missing = ""
    if heard is None:
        missing = f"no heard words per line in {report.name}; {again}"
    elif stale or len(heard) != len(lines):
        missing = f"{report.name} does not belong to this video's lines; {again}"
    # The length rule needs no recogniser, so it still names its lines when the words are missing.
    bad = bad_reads(lines, [""] * len(lines) if missing else heard)
    details = {"lines": len(lines), "max_length_ratio": MAX_LENGTH_RATIO, "bad": bad}
    problems = [missing] if missing else []
    if bad:
        named = "; ".join(f"{b['id']} at {b['start_s']:.1f} s ({' and '.join(b['reasons'])}: {b['audio_s']:.1f} s, "
                          f"expected {b['expected_s']:.1f} s) {b['text']!r}" for b in bad)
        problems.append(f"{len(bad)} line(s) to voice again: {named}. Reword only these lines (the clone voice gives "
                        "the same audio for the same text), then run from the voice step")
    if problems:
        return Check("line-reads", False, "; ".join(problems), details)
    return Check("line-reads", True, f"{len(lines)} line(s), none read twice or over {MAX_LENGTH_RATIO:g}x its "
                 "expected length", details)


# --- fact check ----------------------------------------------------------------------------------------------------------


def narration_hash(doc: dict[str, Any]) -> str:
    """sha256 of every scene's id and narration (all languages): what factcheck.md was written against."""
    body = [[s.get("id"), s.get("narration")] for s in doc.get("scenes", [])]
    text = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


_CLAIM = re.compile(r"^\s*[-*]\s+\[( |x|X)\]\s+(.*\S)\s*$")
_ITEM = re.compile(r"^\s*([-*]|\d+[.)])\s")
_SOURCE = re.compile(r"https?://\S+|\bsource:\s*\S", re.IGNORECASE)
_RECHECKED = re.compile(r"^Re-checked:[ \t]*(\d{4}-\d{2}-\d{2})[ \t]+(\S.*)$", re.M | re.I)
ORIGIN_NAME = "factcheck.origin.json"  # where the reviewed fact check of a job lives (written by the builders)


def strict(*dated: str | None) -> bool:
    """Whether the issue-123 checks refuse (True) or only warn: by the first YYYY-MM-DD found in ``dated`` (a date
    field, a job or sample folder name), on or after STRICT_FROM. Nothing dated: strict."""
    for text in dated:
        for found in _ISO_DATE.findall(text or ""):
            try:
                day = _dt.date.fromisoformat(found)
            except ValueError:
                continue
            return day >= _dt.date.fromisoformat(STRICT_FROM)
    return True


def claims(text: str) -> list[tuple[str, str]]:
    """``(box, text)`` of every ``- [ ] ...`` / ``- [x] ...`` claim. An indented line under a claim that starts no
    new item continues it, so a ``source:`` wrapped onto the next line still counts (lesson: one line per claim)."""
    out: list[list[str]] = []
    current: list[str] | None = None
    for line in text.splitlines():
        if m := _CLAIM.match(line):
            current = [m.group(1), m.group(2)]
            out.append(current)
        elif current is not None and line[:1] in (" ", "\t") and line.strip() and not _ITEM.match(line):
            current[1] += " " + line.strip()
        else:
            current = None
    return [(box, body) for box, body in out]


def origin_hint(scenes_file: Path, job_copy: Path) -> str:
    """When a builder recorded where the reviewed fact check lives: how the job copy differs from it."""
    try:
        data = json.loads((Path(scenes_file).parent / ORIGIN_NAME).read_text(encoding="utf-8"))
        reviewed = Path(str(data["reviewed"]))
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    if not reviewed.is_file():
        return f"the reviewed fact check belongs at {reviewed} (check the claims there, then build again)"
    if not job_copy.is_file():
        return f"the job has no copy of the reviewed {reviewed}: cp {reviewed} {job_copy}"
    if reviewed.read_bytes() != job_copy.read_bytes():
        return f"the job's copy differs from the reviewed {reviewed}: cp {reviewed} {job_copy} (or build again)"
    return ""


def check_factcheck(scenes_file: Path, limits: Limits) -> Check:
    path = Path(scenes_file).parent / FACTCHECK_NAME
    try:
        doc = json.loads(Path(scenes_file).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return Check("fact-check", False, f"cannot read {scenes_file}: {exc}")
    want = narration_hash(doc)[:HASH_CHARS]
    if not path.is_file():
        hint = origin_hint(scenes_file, path)
        return Check("fact-check", False, f"no {path}" + (f"; {hint}" if hint else ""), {"narration": want})
    text = path.read_text(encoding="utf-8")
    field_of = lambda key: (m.group(1).strip() if (m := re.search(rf"^{key}:[ \t]*(.*)$", text, re.M | re.I)) else "")  # noqa: E731
    problems = []
    reviewer, date, narration = field_of("Reviewed-by"), field_of("Date"), field_of("Narration")
    if not reviewer:
        problems.append("no 'Reviewed-by:' line")
    try:
        _dt.date.fromisoformat(date)
    except ValueError:
        problems.append("no 'Date: YYYY-MM-DD' line")
    if narration.lower()[:HASH_CHARS] != want:
        problems.append(f"'Narration: {narration or '(missing)'}' does not match the current narration ({want}); "
                        "check the claims again")
    found = claims(text)
    checked = [c for box, c in found if box.lower() == "x"]
    unchecked = [c for box, c in found if box == " "]
    rechecked = _RECHECKED.search(text)
    if rechecked:
        try:
            _dt.date.fromisoformat(rechecked.group(1))
        except ValueError:
            rechecked = None
    warning = ""
    if not rechecked:
        missing = ("no 'Re-checked: YYYY-MM-DD <who>' line: before ticking, someone other than the writer compares "
                   "every claim and the narration with the cited source")
        if strict(date, Path(scenes_file).resolve().parent.name):
            problems.append(missing)
        else:
            warning = f"{missing} (required from {STRICT_FROM})"
    no_source = [c for c in checked if not _SOURCE.search(c)]
    if len(checked) < limits.min_claims:
        problems.append(f"{len(checked)} checked claim(s), at least {limits.min_claims} needed")
    if unchecked:
        problems.append(f"{len(unchecked)} unchecked claim(s)")
    if no_source:
        problems.append(f"{len(no_source)} claim(s) without a source")
    details = {"file": str(path), "narration": want, "reviewer": reviewer, "date": date, "checked": len(checked),
               "unchecked": len(unchecked), "without_source": len(no_source),
               "rechecked": f"{rechecked.group(1)} {rechecked.group(2).strip()}" if rechecked else ""}
    if problems and (hint := origin_hint(scenes_file, path)):
        problems.append(hint)
    if warning:
        details["warning"] = warning
    if problems:
        return Check("fact-check", False, "; ".join(problems + ([f"warning: {warning}"] if warning else [])), details)
    summary = f"{len(checked)} claim(s) checked with sources, reviewed {date}"
    if warning:
        return Check("fact-check", True, f"{summary}; {warning}", details, warn=True)
    return Check("fact-check", True, summary, details)


# --- variety (issue 75) -------------------------------------------------------------------------------------------------


def _read_doc(scenes_file: Path) -> dict[str, Any]:
    return json.loads(Path(scenes_file).read_text(encoding="utf-8"))


def legacy_reason(doc: dict[str, Any]) -> str:
    """Why ``doc`` predates the camera fields ("" when it does not): an illustrated still without ``move`` (issue 74)
    or a card without ``camera`` (issue 73)."""
    visuals = [s.get("visual", {}) for s in doc.get("scenes", [])]
    stills = sum(1 for v in visuals if v.get("kind") == "illustrated" and "move" not in v)
    cards = sum(1 for v in visuals if v.get("kind") == "card" and "camera" not in v)
    parts = ([f"{stills} illustrated scene(s) without `move`"] if stills else []) + \
        ([f"{cards} card scene(s) without `camera`"] if cards else [])
    return "; ".join(parts)


def _strict(doc: dict[str, Any], limits: Limits) -> tuple[bool, str]:
    """Whether the variety rules fail (True) or warn, and why they only warn."""
    if limits.variety not in VARIETY_MODES:
        raise ValueError(f"variety mode {limits.variety!r} is not one of {', '.join(VARIETY_MODES)}")
    if limits.variety == "warn":
        return False, "--variety warn"
    reason = legacy_reason(doc)
    if limits.variety == "fail" or not reason:
        return True, ""
    return False, f"built before the camera fields: {reason}"


def _judge(name: str, problems: list[str], summary: str, details: dict[str, Any], strict: bool, why: str) -> Check:
    if not problems:
        return Check(name, True, summary, details)
    if strict:
        return Check(name, False, "; ".join(problems), details)
    return Check(name, True, "; ".join(problems) + f" (warning only: {why})", details, warn=True)


def scene_durations(doc: dict[str, Any], timeline: Path) -> list[float]:
    """Seconds of each scene from the render's ``.timeline.json`` (by scene id). Without per-scene times there, a scene
    without audio takes its ``duration_s``; a narrated scene's ``duration_s`` is only a floor, so it cannot."""
    planned: dict[str, float] | None = None
    if timeline.is_file():
        data = json.loads(timeline.read_text(encoding="utf-8"))
        if "scenes" in data:
            planned = {str(s["id"]): float(s["duration_s"]) for s in data["scenes"]}
    out = []
    for scene in doc.get("scenes", []):
        sid = scene.get("id")
        if planned is not None:
            if sid not in planned:
                raise GateError(f"scene {sid!r} is not in {timeline.name}; render again")
            out.append(planned[sid])
        elif "duration_s" in scene and not scene.get("audio"):
            out.append(float(scene["duration_s"]))
        else:
            raise GateError(f"no length for scene {sid!r}: no scene times in {timeline.name}")
    return out


def check_static(doc: dict[str, Any], durations: list[float], limits: Limits) -> Check:
    """The longest run of scenes with the same frame (apart from the subtitle) and no camera move. A long run of
    cards fails; a long run of a kind no builder moves yet (a title card, an image without ``motion``) only warns,
    unless ``--variety fail``."""
    from .follow import static_stretches

    strict, why = _strict(doc, limits)
    scenes = doc.get("scenes", [])
    kind_of = {s.get("id"): s.get("visual", {}).get("kind") for s in scenes}
    runs = static_stretches(scenes, durations, count_camera=True)
    longest, ids = runs[0] if runs else (0.0, [])
    details = {"longest_s": round(longest, 2), "scenes": ids[:3] + (["..."] if len(ids) > 3 else []),
               "limit_s": limits.max_static_s}
    over = [(sec, run) for sec, run in runs if sec > limits.max_static_s]
    if not over:
        return Check("static-stretch", True, f"longest stretch without a move {longest:.1f} s "
                     f"(at most {limits.max_static_s:g} s)", details)
    details["over"] = [{"seconds": round(sec, 2), "first": run[0], "last": run[-1], "scenes": len(run),
                        "kind": kind_of.get(run[0])} for sec, run in over]
    problems = [f"{len(over)} stretch(es) without a move over {limits.max_static_s:g} s, longest {longest:.1f} s "
                f"({ids[0]}" + (f" .. {ids[-1]}" if len(ids) > 1 else "") + f", {kind_of.get(ids[0])})"]
    if not any(kind_of.get(run[0]) in CAMERA_KINDS for _, run in over) and limits.variety != "fail":
        strict, why = False, "no builder moves a title card or a plain image yet"
    return _judge("static-stretch", problems, "", details, strict, why)


CARD_MOVES = {"in": "push-in", "out": "pull-out", "left": "pan-left", "right": "pan-right"}


def camera_move(visual: dict[str, Any]) -> str | None:
    """The camera move of a card or illustrated scene ("none" for a card whose camera does not run), else None."""
    from .follow import moves

    kind = visual.get("kind")
    if kind == "illustrated":
        return str(visual.get("move", "push-in"))  # push-in is the renderer's default, the only move before issue 74
    if kind == "card":
        cam = visual.get("camera") or {}
        return CARD_MOVES.get(cam.get("move"), str(cam.get("move"))) if moves(visual) else "none"
    return None


def check_moves(doc: dict[str, Any], limits: Limits) -> Check:
    """How many kinds of camera move the card and illustrated scenes use, and the share of the most common."""
    strict, why = _strict(doc, limits)
    names = [m for s in doc.get("scenes", []) if (m := camera_move(s.get("visual", {}))) is not None]
    if len(names) < MIN_MOVE_SCENES:
        return Check("camera-moves", True, f"does not apply ({len(names)} card or illustrated scene(s), "
                     f"fewer than {MIN_MOVE_SCENES})", {"scenes": len(names)})
    counts: dict[str, int] = {}
    for name in names:
        counts[name] = counts.get(name, 0) + 1
    moving = {k: v for k, v in counts.items() if k != "none"}
    top, top_n = max(counts.items(), key=lambda kv: kv[1])
    share = top_n / len(names)
    details = {"scenes": len(names), "counts": dict(sorted(counts.items(), key=lambda kv: -kv[1])),
               "distinct": len(moving), "most_common": top, "share": round(share, 4),
               "min_moves": limits.min_moves, "max_share": limits.max_move_share}
    problems = []
    if len(moving) < limits.min_moves:
        problems.append(f"{len(moving)} kind(s) of camera move, at least {limits.min_moves} wanted")
    if share > limits.max_move_share:
        problems.append(f"{top} on {share:.0%} of {len(names)} scenes, over {limits.max_move_share:.0%}")
    return _judge("camera-moves", problems, f"{len(moving)} kinds of move; most common {top} on {share:.0%} of "
                  f"{len(names)} scenes", details, strict, why)


def stills(doc: dict[str, Any]) -> list[str]:
    """The file names of the illustrated stills, in scene order (a card's host picture never changes, so it is out)."""
    return [Path(str(v["image"])).name for s in doc.get("scenes", [])
            if (v := s.get("visual", {})).get("kind") == "illustrated" and v.get("image")]


def ngrams(seq: list[str], n: int = NGRAM) -> list[tuple[str, ...]]:
    return [tuple(seq[i:i + n]) for i in range(len(seq) - n + 1)]


def still_overlap(seq: list[str], others: list[list[str]], n: int = NGRAM) -> float:
    """Share of the ``n``-still runs of ``seq`` that also appear in one of ``others``."""
    mine = ngrams(seq, n)
    if not mine:
        return 0.0
    seen = {g for other in others for g in ngrams(other, n)}
    return sum(1 for g in mine if g in seen) / len(mine)


def same_index(seq: list[str], other: list[str]) -> float:
    """Share of the scenes of ``seq`` that show the same still as ``other`` at the same index."""
    if not seq:
        return 0.0
    return sum(1 for a, b in zip(seq, other) if a == b) / len(seq)


def previous_jobs(video: Path, scenes_file: Path, count: int = PREVIOUS_JOBS) -> list[tuple[str, list[str]]]:
    """The ``count`` newest other jobs of the video's work dir whose scenes.json is older than ``scenes_file`` and
    shows at least ``NGRAM`` illustrated stills, as ``(job name, stills)``. None when the video is not in a job."""
    from .workdir import is_job, jobs

    job = Path(video).resolve().parent
    if not is_job(job):
        return []
    mine = Path(scenes_file).stat().st_mtime
    found = []
    for other in jobs(job.parent):
        path = other / "scenes.json"
        if other.resolve() == job or not path.is_file() or path.stat().st_mtime >= mine:
            continue
        try:
            seq = stills(_read_doc(path))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue  # a broken old job is not this video's problem
        if len(seq) >= NGRAM:
            found.append((path.stat().st_mtime, other.name, seq))
    found.sort(key=lambda f: -f[0])
    return [(name, seq) for _, name, seq in found[:count]]


def check_stills(doc: dict[str, Any], previous: list[tuple[str, list[str]]], limits: Limits) -> Check:
    """The still order against the last jobs: runs of ``NGRAM`` stills seen before, and stills at the same index."""
    strict, why = _strict(doc, limits)
    seq = stills(doc)
    if len(seq) < NGRAM:
        return Check("still-repeats", True, f"does not apply ({len(seq)} illustrated still(s), fewer than {NGRAM})",
                     {"stills": len(seq)})
    if not previous:
        return Check("still-repeats", True, "no earlier job with illustrated stills in the work dir",
                     {"stills": len(seq), "compared": []})
    overlap = still_overlap(seq, [p for _, p in previous])
    same = {name: same_index(seq, p) for name, p in previous}
    worst = max(same, key=lambda k: same[k])
    mean = sum(same.values()) / len(same)
    details = {"stills": len(seq), "compared": [name for name, _ in previous], "ngram": NGRAM,
               "overlap": round(overlap, 4), "same_index": {k: round(v, 4) for k, v in same.items()},
               "same_index_mean": round(mean, 4), "max_overlap": limits.max_still_overlap,
               "max_same_index": limits.max_same_index}
    problems = []
    if overlap > limits.max_still_overlap:
        problems.append(f"{overlap:.0%} of the {NGRAM}-still runs seen in the last {len(previous)} job(s), "
                        f"over {limits.max_still_overlap:.0%}")
    if same[worst] > limits.max_same_index:
        problems.append(f"{same[worst]:.0%} of the stills at the same index as {worst}, "
                        f"over {limits.max_same_index:.0%}")
    return _judge("still-repeats", problems, f"{NGRAM}-still overlap {overlap:.1%}, same index mean {mean:.1%} "
                  f"max {same[worst]:.1%} against the last {len(previous)} job(s)", details, strict, why)


# --- the gate ------------------------------------------------------------------------------------------------------------


def _guard(name: str, fn: Callable[[], Check]) -> Check:
    """Run one check; any error fails it (the gate fails closed)."""
    try:
        return fn()
    except (GateError, OSError, ValueError, KeyError, TypeError) as exc:
        return Check(name, False, f"could not run: {exc}")


def run_gate(video: Path, scenes_file: Path, lang: str, limits: Limits | None = None, *, ffmpeg: str = "ffmpeg",
             ffprobe: str = "ffprobe", draft_factcheck: bool = False) -> GateReport:
    video, limits = Path(video), limits or Limits()
    doc = lambda: _read_doc(scenes_file)  # noqa: E731  (read in each check, so a broken file fails only those)
    checks = [
        _guard("duration", lambda: check_duration(video, limits, ffprobe=ffprobe)),
        _guard("loudness", lambda: check_loudness(video, limits, ffmpeg)),
        _guard("black-frames", lambda: check_black(video, limits, ffmpeg)),
        _guard("subtitle-drift", lambda: check_drift(video)),
        _guard("line-reads", lambda: check_reads(video)),
        _guard("static-stretch", lambda: check_static(doc(), scene_durations(doc(), sidecar(video, ".timeline.json")),
                                                      limits)),
        _guard("camera-moves", lambda: check_moves(doc(), limits)),
        _guard("still-repeats", lambda: check_stills(doc(), previous_jobs(video, scenes_file), limits)),
        _guard("fact-check", lambda: check_factcheck(Path(scenes_file), limits)),
    ]
    return GateReport(video=str(video), lang=lang, limits=limits, checks=checks, draft_factcheck=draft_factcheck)
