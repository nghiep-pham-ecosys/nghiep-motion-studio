"""Make one day's videos with one gated, rerun-safe command (``motion-studio render-day``, issue 130).

The day's samples are the folders ``lesson-DATE``, ``explainer-DATE`` and ``specialty-DATE``. The steps run one at a
time in this order: a check of the clone voice bridge, the voices (with the dead-tail trim for a cloned narrator),
the line checks, then for each video the render, the subtitles, the gate and the Shorts. A finished step leaves a mark
and a rerun skips it. ``--phase voice`` stops after the line checks, so that lines can be repaired before
``--phase render``.

The memory gate: a step starts after two good readings in a row, one minute apart, and is stopped when memory stays low
or Windows stops answering (:func:`must_stop`): its process group, and the clone workers on Windows that carry the tag
of this run in their command line. Then the gate waits again, at most MAX_MEMORY_PAUSES times per step. Finished voice lines stay in their
cache, so a stopped voice step goes on where it was.

The decisions (readings, quiet window, step list) are plain functions; everything that touches the machine is in
:class:`Machine`, which the tests replace.
"""

from __future__ import annotations

import contextlib
import datetime as _dt
import fcntl
import hashlib
import os
import re
import shlex
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator, Mapping, Sequence

from . import explainer, guard, lesson, linecheck
from .cpuonly import CPU_ENV
from .encoder import ENCODER_ENV
from .pipeline import default_tts_python
from .tts.chatterbox_tts import DEFAULT_HOME, TAG_ENV, VENV_ENV
from .uploadday import UploadDayError, check_date

ROOT = Path(__file__).resolve().parents[2]
REF_EN_ENV = "MOTION_STUDIO_REF_WAV_EN"
BRIDGE = DEFAULT_HOME / "clone-en-win"  # the bridge to the clone worker on Windows (docs/voices.md)
LOOK = "illustrated"
THREADS = 6
THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")
KINDS = {"lesson": "lesson", "project": "explainer", "specialty": "specialty"}  # step suffix -> sample folder
PHASES = ("all", "voice", "render")
QUIET, MEMORY, GPU = "quiet", "memory", "gpu"  # how a step can end besides its exit code
MAX_MEMORY_PAUSES = 3  # of one step in one run; then a person must free memory
MAX_UNANSWERED = 3  # readings in a row without an answer from Windows
CHECK_S = 60  # between two readings
FIRST_CHECK_S = 20  # the first look at a running step: does it touch the GPU?
STOP_WAIT_S = 5  # from SIGTERM to SIGKILL

OK, FAILED, GPU_OPENED, BLOCKED, BAD_INPUT, BUSY, SHORT_OF_MEMORY = 0, 2, 3, 4, 5, 6, 7
EXIT_CODES = {
    OK: "every step of the phase is done",
    FAILED: "a step failed",
    GPU_OPENED: "a process in WSL holds the GPU device open",
    BLOCKED: "the clone voice bridge does not work; there is no fallback voice",
    BAD_INPUT: "a bad date, no samples, a missing voice setting, a start limit under the guard's floor, or --phase "
               "render before the voices are done or with a line the gate refuses for its length",
    BUSY: "another render-day is running",
    SHORT_OF_MEMORY: "one step was paused MAX_MEMORY_PAUSES times for memory",
}


class RenderDayError(RuntimeError):
    """The day cannot be planned; the message says why."""


# --- the memory gate ------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Limits:
    """MB of memory: at least ``start_*`` to start a step, less than ``stop_*`` is a low reading."""

    start_wsl: int = 4608
    start_win: int = 2048
    stop_wsl: int = 2048
    stop_win: int = 700


@dataclass(frozen=True)
class Reading:
    wsl: int | None  # MB available
    win: int | None  # MB free on Windows
    worker: int = 0  # MB of the clone workers on Windows
    busy: str = ""  # another build
    quiet: _dt.time | None = None  # the end of the quiet window it is in


def good(r: Reading, limits: Limits) -> bool:
    """Whether a step may start at this reading; memory that cannot be read is not good."""
    return (r.quiet is None and not r.busy and r.wsl is not None and r.wsl >= limits.start_wsl
            and r.win is not None and r.win >= limits.start_win)


def may_start(readings: Sequence[Reading], limits: Limits) -> bool:
    return len(readings) >= 2 and all(good(r, limits) for r in readings[-2:])


def low(r: Reading, limits: Limits) -> bool | None:
    """Whether memory is low; None when one side cannot be read and the other is fine."""
    if (r.wsl is not None and r.wsl < limits.stop_wsl) or (r.win is not None and r.win < limits.stop_win):
        return True
    return None if r.wsl is None or r.win is None else False


def must_stop(readings: Sequence[Reading], limits: Limits) -> bool:
    """A low reading followed by a low or an unanswered one, or MAX_UNANSWERED unanswered ones in a row: Windows stops
    answering exactly when its memory is short."""
    states = [low(r, limits) for r in readings]
    return (len(states) >= 2 and states[-2] is True and states[-1] is not False
            or states[-MAX_UNANSWERED:] == [None] * MAX_UNANSWERED)


# --- quiet windows --------------------------------------------------------------------------------------------------


Window = tuple[_dt.time, _dt.time]


def parse_quiet(text: str) -> Window:
    """``13:40-16:45``; an end before the start is on the next day."""
    try:
        start, end = (_dt.datetime.strptime(part.strip(), "%H:%M").time() for part in text.split("-"))
    except ValueError:
        raise ValueError(f"bad quiet window {text!r}; give HH:MM-HH:MM, e.g. 13:40-16:45") from None
    if start == end:
        raise ValueError(f"quiet window {text!r} is empty")
    return start, end


def quiet_until(now: _dt.datetime, windows: Sequence[Window]) -> _dt.time | None:
    """The end of the quiet window that ``now`` is in, or None. The end itself is outside."""
    t = now.time()
    for start, end in windows:
        if (start <= t < end) if start < end else (t >= start or t < end):
            return end
    return None


# --- another build ---------------------------------------------------------------------------------------------------


_BUILD = re.compile(r"next build|next-server|playwright|ffmpeg|motion_studio|tsc -b|vite build|pnpm (run )?build|"
                    r"npm run build|docker build|cargo build|typst compile")


def other_build(processes: Mapping[int, str], own: Sequence[int] = ()) -> str:
    """The first build or render in ``processes`` (pid -> command line) that is not one of ``own``, else ""."""
    for pid, cmd in sorted(processes.items()):
        if pid not in own and "shell-snapshots" not in cmd and _BUILD.search(cmd):  # an agent's shell quotes commands
            return f"{pid} {cmd}"[:80]
    return ""


def processes(proc: Path = Path("/proc")) -> dict[int, str]:
    out = {}
    for entry in proc.iterdir():
        if entry.name.isdigit():
            with contextlib.suppress(OSError):
                out[int(entry.name)] = (entry / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
    return out


def ancestors(pid: int, proc: Path = Path("/proc")) -> list[int]:
    """``pid`` and every process above it."""
    out = []
    while pid > 0 and pid not in out:
        out.append(pid)
        try:
            pid = int((proc / str(pid) / "stat").read_text(errors="replace").rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return out


# --- the day's videos and steps --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Video:
    kind: str  # a key of KINDS
    job: str
    args: tuple[str, ...]  # the pipeline command that builds it
    lang: str = "en"
    clone: bool = False  # read by the English clone: needs the bridge and the dead-tail trim
    sources: tuple[Path, ...] = ()  # the files its script comes from


@dataclass(frozen=True)
class Step:
    name: str
    phase: str  # "voice" or "render"
    commands: tuple[tuple[str, ...], ...]  # run in order, the first failure ends the step
    key: str = ""  # the state of the script; a mark with another key is out of date
    clone: bool = False  # it may start the clone worker on Windows

    @property
    def shell(self) -> str:
        return " && ".join(shlex.join(c) for c in self.commands)


def _only(folder: Path, pattern: str) -> Path:
    found = sorted(folder.glob(pattern))
    if len(found) != 1:
        raise RenderDayError(f"{folder} must hold one {pattern} file, it holds {len(found)}")
    return found[0]


def _arg(path: Path) -> str:
    """``path`` as a step's argument: relative inside this checkout, where the steps run."""
    return str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)


def _talk_source(talk: Path) -> Path:
    """The lesson or notes file next to a talk, else the one post folder there."""
    path = talk.with_name(talk.name.removesuffix(".talk.md") + ".md")
    return path if path.is_file() else _only(talk.parent, "*/post.md").parent


def find_videos(day: str, samples: Path) -> list[Video]:
    """The videos of ``day``, in step order. A kind without a folder is left out."""
    try:
        check_date(day)
    except UploadDayError as exc:
        raise RenderDayError(str(exc)) from exc
    videos = []
    try:
        for kind, prefix in KINDS.items():
            folder = Path(samples) / f"{prefix}-{day}"
            if not folder.is_dir():
                continue
            if kind == "lesson":
                path = _only(folder, "*.lesson.md")
                job = lesson.job_name(path, lesson.load_lesson(path), LOOK)
                videos.append(Video(kind, job, ("lesson", _arg(path), "--look", LOOK), sources=(path,)))
                continue
            path = _only(folder, "*.talk.md")
            source, talk = _talk_source(path), explainer.load_talk(path)
            job = explainer.job_name(explainer.load_source(source), talk)
            script = source / "post.md" if source.is_dir() else source
            videos.append(Video(kind, job, ("explainer", _arg(source), "--talk", _arg(path)), talk.lang,
                                talk.narrated and talk.lang == "en", (path, script)))
    except (lesson.LessonError, explainer.ExplainerError, OSError) as exc:
        raise RenderDayError(str(exc)) from exc
    if not videos:
        raise RenderDayError(f"no {', '.join(f'{p}-{day}' for p in KINDS.values())} folder in {samples}")
    return videos


def script_key(video: Video) -> str:
    digest = hashlib.sha256()
    for path in video.sources:
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()[:16]


def plan_steps(videos: Sequence[Video], out: Path, python: str, tts_python: str) -> list[Step]:
    """Every step of the day in order. ``out`` is the day's folder for the bridge WAV and the line reports."""
    def cli(*args: str, interpreter: str = python) -> tuple[str, ...]:
        return (interpreter, "-m", "motion_studio", *args)

    def build(video: Video, *args: str) -> tuple[str, ...]:
        cpu = () if video.kind == "lesson" else ("--encoder", "libx264", "--device", "cpu")
        return cli(*video.args, "--tts-python", tts_python, *args, *cpu)

    keys = {v.kind: script_key(v) for v in videos}
    steps = []
    if any(v.clone for v in videos):
        steps.append(Step("bridge-check", "voice", (cli("bridge-check", str(out / "bridge-check.wav")),), clone=True))
    for v in videos:
        trim = (cli("trim-tails", v.job),) if v.clone else ()
        steps.append(Step(f"voice-{v.kind}", "voice", (build(v, "--until", "voice"), *trim), keys[v.kind], v.clone))
    for v in videos:
        check = cli("line-check", v.job, "--lang", v.lang, "--out", str(line_report(out, v)), interpreter=tts_python)
        steps.append(Step(f"line-check-{v.kind}", "voice", (check,), keys[v.kind]))
    for v in videos:
        render = ((build(v, "--jobs", "2"),) if v.kind == "lesson" else
                  (build(v, "--until", "subtitles", "--visual-jobs", "2"), build(v, "--from", "gate")))
        steps.append(Step(f"render-{v.kind}", "render", render, keys[v.kind], v.clone))  # voices again, from the cache
    return steps


def line_report(out: Path, video: Video) -> Path:
    return out / f"line-check-{video.kind}.txt"


def in_phase(steps: Sequence[Step], phase: str) -> list[Step]:
    return [s for s in steps if phase in ("all", s.phase)]


def redo_names(name: str, steps: Sequence[Step]) -> list[str]:
    """``name`` and the later steps of the same video."""
    names = [s.name for s in steps]
    if name not in names:
        raise RenderDayError(f"no step {name!r} on this day; steps: {', '.join(names)}")
    kind = name.rsplit("-", 1)[1]
    return [name] + [n for n in names[names.index(name) + 1:] if n.rsplit("-", 1)[1] == kind]


class Marks:
    """The finished steps: one file per step that holds the step's key."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def done(self, step: Step) -> bool:
        try:
            return (self.folder / step.name).read_text(encoding="utf-8").strip() == step.key
        except OSError:
            return False

    def add(self, step: Step) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / step.name).write_text(step.key + "\n", encoding="utf-8")

    def drop(self, name: str) -> None:
        (self.folder / name).unlink(missing_ok=True)


# --- the machine -----------------------------------------------------------------------------------------------------


class Running:
    """A started step: its own process group, so that everything it starts can be stopped with it."""

    def __init__(self, argv: Sequence[str], env: Mapping[str, str], log: Path) -> None:
        with open(log, "ab") as stream:
            self.proc = subprocess.Popen(argv, env=dict(env), cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stream,
                                         stderr=subprocess.STDOUT, start_new_session=True)

    def wait(self, seconds: float) -> int | None:
        """The exit code, or None when the step still runs after ``seconds``."""
        try:
            return self.proc.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            return None

    def stop(self) -> None:
        self._signal(signal.SIGTERM)
        self.wait(STOP_WAIT_S)
        self._signal(signal.SIGKILL)  # also what is left of the group after its leader ended
        self.proc.wait()

    def _signal(self, sig: int) -> None:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(self.proc.pid, sig)


class Machine:
    """Everything the run reads from or does to the machine."""

    def now(self) -> _dt.datetime:
        return _dt.datetime.now()

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def memory(self) -> tuple[int | None, int | None, int]:
        """MB available in WSL, free on Windows, and used by the clone workers there."""
        state = guard.windows_state()
        workers = guard.working_set_mb(guard.clone_workers(state.rows)) if state else 0
        return guard.available_mb(), state.free_mb if state else None, workers

    def other_build(self) -> str:
        return other_build(processes(), ancestors(os.getpid()))

    def gpu_holder(self) -> int | None:
        return guard.gpu_holder()

    def stop_workers(self, tag: str) -> guard.StoppedWorkers | None:
        return guard.stop_clone_workers(tag)

    def start(self, step: Step, env: Mapping[str, str], log: Path) -> Running:
        return Running(["nice", "-n", "19", *guard.hide_gpu_argv(["sh", "-c", step.shell])], env, log)


def step_env(environ: Mapping[str, str], ref_wav: str, clone_venv: str, tag: str) -> dict[str, str]:
    """The environment of a step: the CPU only, few threads, the clone voice through the bridge, and the run's tag for
    its clone workers."""
    src = str(ROOT / "src")
    env = {**environ, **CPU_ENV, **{name: str(THREADS) for name in THREAD_VARS}, ENCODER_ENV: "libx264", TAG_ENV: tag,
           "PYTHONPATH": os.pathsep.join(p for p in (src, environ.get("PYTHONPATH", "")) if p)}
    env.pop(guard.ALLOW_GPU_ENV, None)
    if ref_wav:
        env[REF_EN_ENV] = ref_wav
    if clone_venv:
        env[VENV_ENV] = clone_venv
    return env


# --- the bridge check -----------------------------------------------------------------------------------------------


def bridge_check(out: Path, ref_wav: str) -> str:
    """Speak one short line with the clone voice through the bridge, into ``out``; raises TTSError when it fails."""
    from .tts.chatterbox_tts import ChatterboxTTS

    started = time.monotonic()
    tts = ChatterboxTTS(ref_wav, device="cpu")  # the bridge picks the device on its own side
    try:
        ready = time.monotonic() - started
        line = tts.synthesize("This is a short check of the cloned voice.", "clone-standard", "en", Path(out))
    finally:
        tts.close()
    return (f"{line.duration_s:.2f} s of audio at {line.sample_rate} Hz; the worker was ready after {ready:.0f} s, "
            f"all took {time.monotonic() - started:.0f} s")


# --- the run ---------------------------------------------------------------------------------------------------------


@dataclass
class DayRun:
    folder: Path  # <work dir>/render-day/<date>
    env: Mapping[str, str]
    limits: Limits = field(default_factory=Limits)
    quiet: Sequence[Window] = ()
    machine: Machine = field(default_factory=Machine)
    out: Callable[[str], None] = print

    @property
    def log(self) -> Path:
        return self.folder / "log.txt"

    def say(self, text: str) -> None:
        self._append("status.txt", f"{self.machine.now():%d/%m %H:%M:%S} {text}")
        self.out(text)

    def _append(self, name: str, line: str) -> None:
        with open(self.folder / name, "a", encoding="utf-8") as stream:
            stream.write(line + "\n")

    def read(self, what: str, waiting: bool) -> Reading:
        """One reading. In a quiet window nothing is asked of Windows."""
        end = quiet_until(self.machine.now(), self.quiet)
        if end is not None:
            return Reading(None, None, quiet=end)
        wsl, win, worker = self.machine.memory()
        r = Reading(wsl, win, worker, self.machine.other_build() if waiting else "")
        self._append("memory.txt", f"{self.machine.now():%d/%m %H:%M:%S} {what} wsl={_mb(wsl)} win={_mb(win)} "
                                   f"worker={worker}" + (f" busy={r.busy}" if r.busy else ""))
        return r

    def wait_ready(self, step: Step) -> None:
        readings: list[Reading] = []
        while True:
            readings = [*readings[-1:], self.read(f"wait {step.name}", waiting=True)]
            end = readings[-1].quiet
            if end is not None and (len(readings) == 1 or readings[0].quiet is None):
                self.say(f"WAIT {step.name}: quiet window until {end:%H:%M}")
            if may_start(readings, self.limits):
                return
            self.machine.sleep(CHECK_S)

    def _stop(self, step: Step, running: Running) -> None:
        """Stop the step, then the clone workers on Windows that carry this run's tag."""
        running.stop()
        if not step.clone:
            return
        stopped = self.machine.stop_workers(self.env[TAG_ENV])
        if stopped is None:
            self.say("WARN Windows does not answer: a clone worker may still run there")
            return
        if stopped.gone:
            self.say(f"WINKILL {' '.join(map(str, stopped.gone))}")
        if stopped.left:
            self.say(f"WARN clone worker {' '.join(map(str, stopped.left))} may still run on Windows")

    def run_step(self, step: Step) -> int | str:
        """Run and watch one step: its exit code, or QUIET, MEMORY or GPU when it was stopped or refused."""
        self._append("log.txt", f"=== {step.name} {self.machine.now():%d/%m %H:%M:%S}")
        refused = self.folder / "memory-refused"
        refused.unlink(missing_ok=True)
        running = self.machine.start(step, {**self.env, guard.MEMORY_MARK_ENV: str(refused)}, self.log)
        readings: list[Reading] = []
        finished = False
        try:
            while True:
                code = running.wait(CHECK_S if readings else FIRST_CHECK_S)
                if code is not None:
                    finished = True
                    self.say(f"PEAK {step.name} {peaks(readings)}")
                    if code != 0 and refused.exists():
                        self.say(f"PAUSED {step.name}: the heavy-job guard refused to start for lack of memory")
                        return MEMORY
                    return code
                r = self.read(f"run {step.name}", waiting=False)
                if r.quiet is not None:
                    self.say(f"PAUSED {step.name}: quiet window")
                    return QUIET
                holder = self.machine.gpu_holder()
                if holder is not None:
                    self.say(f"DXG {step.name}: pid {holder} holds {guard.DXG}; stopped, gate off")
                    return GPU
                if not readings:
                    self.say(f"CHECK {step.name}: nothing in WSL holds {guard.DXG} after {FIRST_CHECK_S} s")
                readings.append(r)
                if must_stop(readings, self.limits):
                    self.say(f"PAUSED {step.name}: memory wsl={_mb(r.wsl)} win={_mb(r.win)}")
                    return MEMORY
        finally:
            if not finished:  # also when this command itself is stopped: never leave a step without its watch
                self._stop(step, running)

    def run(self, steps: Sequence[Step], marks: Marks) -> int:
        for step in steps:
            if marks.done(step):
                self.out(f"SKIP {step.name}: done before")
                continue
            code: int | str = QUIET
            pauses = 0
            while code in (QUIET, MEMORY):
                self.wait_ready(step)
                self.say(f"START {step.name}")
                code = self.run_step(step)
                pauses += code == MEMORY
                if pauses == MAX_MEMORY_PAUSES:
                    self.say(f"GAVE UP {step.name}: paused {pauses} times for memory; free some and run this again")
                    return SHORT_OF_MEMORY
            if code == GPU:
                return GPU_OPENED
            if code != 0:
                if step.name == "bridge-check":
                    self.say(f"BLOCKED {step.name}: the clone voice bridge does not work (see {self.log})")
                    return BLOCKED
                self.say(f"FAILED {step.name}: exit {code} (see {self.log})")
                return FAILED
            marks.add(step)
            self.say(f"DONE {step.name}")
        self.say("ALL DONE")
        return OK


def _mb(value: int | None) -> str:
    return "?" if value is None else str(value)


def peaks(readings: Sequence[Reading]) -> str:
    wsl = min((r.wsl for r in readings if r.wsl is not None), default=None)
    win = min((r.win for r in readings if r.win is not None), default=None)
    return (f"min_wsl_avail={_mb(wsl)}MB min_win_free={_mb(win)}MB "
            f"max_win_worker_ws={max((r.worker for r in readings), default=0)}MB")


@contextlib.contextmanager
def one_at_a_time(path: Path) -> Iterator[bool]:
    """Hold the render-day lock; False when another render-day holds it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        yield True


@contextlib.contextmanager
def _hangup_stops() -> Iterator[None]:
    """A closed terminal ends the run like SIGTERM does (the step has its own session and would go on unwatched).
    Under ``nohup`` it stays ignored."""
    old = signal.getsignal(signal.SIGHUP)
    if old is not signal.SIG_DFL:
        yield
        return
    signal.signal(signal.SIGHUP, guard.on_sigterm)
    try:
        yield
    finally:
        signal.signal(signal.SIGHUP, old)


def clone_setting(environ: Mapping[str, str], ref_wav: str | None) -> tuple[str, Path]:
    """The reference clip ("" when none is set) and the venv or bridge of the cloned narrator."""
    clip = ref_wav or environ.get(REF_EN_ENV, "")
    return str(Path(clip).expanduser()) if clip else "", Path(environ.get(VENV_ENV) or BRIDGE).expanduser()


def clone_problem(ref_wav: str, clone_venv: Path) -> str:
    """Why the cloned narrator cannot speak, or ""."""
    if not ref_wav:
        return f"the narrator's voice needs a reference clip: set ${REF_EN_ENV} or give --ref-wav-en"
    if not Path(ref_wav).is_file():
        return f"no reference clip at {ref_wav}"
    if not (clone_venv / "bin" / "python").is_file():
        return f"no clone voice bridge at {clone_venv} (set ${VENV_ENV})"
    return ""


def long_problem(root: Path, videos: Sequence[Video]) -> str:
    """The voiced lines that the gate would refuse for their length after the render, or ""."""
    named = [f"{v.kind}:{x.id} ({x.seconds:.1f} s) {x.text!r}" for v in videos
             for x in linecheck.long_lines(Path(root) / v.job, v.lang)]
    if not named:
        return ""
    return f"{len(named)} line(s) far too long for the gate: {'; '.join(named)}; repair them first (repair-lines)"


def run_day(day: str, root: Path, *, phase: str = "all", limits: Limits = Limits(), quiet: Sequence[Window] = (),
            redo: Sequence[str] = (), dry_run: bool = False, samples: Path | None = None,
            tts_python: Path | None = None, ref_wav: str | None = None, environ: Mapping[str, str] | None = None,
            machine: Machine | None = None, out: Callable[[str], None] = print,
            err: Callable[[str], None] = lambda text: print(text, file=sys.stderr)) -> int:
    """Plan the day and run the steps of ``phase``; returns one of EXIT_CODES."""
    environ = os.environ if environ is None else environ
    folder = Path(root) / "render-day" / day
    marks = Marks(folder / "done")
    ref_wav, clone_venv = clone_setting(environ, ref_wav)
    try:
        videos = find_videos(day, samples or ROOT / "samples")
        steps = plan_steps(videos, folder, sys.executable, str(tts_python or default_tts_python(environ)))
        dropped = {n for name in redo for n in redo_names(name, steps)}
    except (RenderDayError, OSError) as exc:
        err(f"FAIL {exc}")
        return BAD_INPUT
    done = {s.name for s in steps if marks.done(s) and s.name not in dropped}
    clone = any(v.clone for v in videos)
    problem = clone_problem(ref_wav, clone_venv) if clone else ""
    unvoiced = [s.name for s in steps if s.phase == "voice" and s.name not in done] if phase == "render" else []
    if unvoiced:
        problem = problem or f"--phase render before {', '.join(unvoiced)}; run --phase voice first"
    elif phase == "render":
        problem = problem or long_problem(root, [v for v in videos if f"render-{v.kind}" not in done])
    chosen = in_phase(steps, phase)
    if limits.start_wsl < guard.MIN_AVAILABLE_MB:
        problem = (f"--start-wsl-mb {limits.start_wsl} is under the {guard.MIN_AVAILABLE_MB} MB the heavy-job guard needs: "
                   "every step would be refused")
    if dry_run:
        for v in videos:
            out(f"PLAN {v.kind}: job {v.job}" + (" (cloned narrator)" if v.clone else ""))
        for kind in KINDS:
            if kind not in {v.kind for v in videos}:
                out(f"NOTE no {KINDS[kind]}-{day} folder: no {kind} video")
        out(f"PLAN start after two readings {CHECK_S} s apart with WSL available >= {limits.start_wsl} MB, Windows free "
            f">= {limits.start_win} MB and no other build")
        out(f"PLAN stop after two low readings in a row: Windows free < {limits.stop_win} MB or WSL available < "
            f"{limits.stop_wsl} MB")
        for start, end in quiet:
            out(f"PLAN quiet window {start:%H:%M}-{end:%H:%M}: no start, a running step is stopped")
        out(f"PLAN status, log and marks in {folder}")
        for s in chosen:
            out(f"{'SKIP' if s.name in done else 'RUN '} {s.name}: {s.shell}")
        if problem:
            out(f"NOTE a real run would stop here: {problem}")
        return OK
    if problem:
        err(f"FAIL {problem}")
        return BAD_INPUT
    with one_at_a_time(folder.parent / "lock") as free:
        if not free:
            err("FAIL another render-day is running; one at a time")
            return BUSY
        folder.mkdir(parents=True, exist_ok=True)
        for name in dropped:
            marks.drop(name)
        run = DayRun(folder, step_env(environ, ref_wav, str(clone_venv) if clone else "", guard.new_worker_tag()),
                     limits, quiet, machine or Machine(), out)
        run.say(f"GATE ON {day} {phase} (pid {os.getpid()}, need wsl>={limits.start_wsl} win>={limits.start_win})")
        with _hangup_stops():
            code = run.run(chosen, marks)
        if code == OK and phase != "render":
            for v in videos:
                out(f"NOTE lines to listen to before the render: {line_report(folder, v)}")
            if clone:
                out(f"NOTE new takes for the listed lines of the cloned narrator: just repair-lines {day}")
        return code
