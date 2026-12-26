"""Guards for heavy jobs on a shared laptop: one GPU job and one CPU job at a time, a memory floor, the GPU only on
an explicit opt-in, and a CPU run checked at the GPU device itself.

Why (docs/spec.md, "Heavy-job guard"): parallel model loads and renders filled the memory and restarted WSL; GPU
work inside WSL ended in Windows bug checks, so the GPU stays off there until a fix is tested; and a run asked to
stay on the CPU still opened the GPU device ``/dev/dxg`` because a library asked torch about CUDA.

* **Locks.** Two ``flock`` files in ``LOCK_DIR`` (``~/.cache/nghiep-motion-studio/locks``, or
  ``$MOTION_STUDIO_LOCK_DIR``): ``gpu.lock`` and ``cpu.lock``. A heavy command (``narrate``, ``visuals``, ``render``,
  ``subtitles`` with a model or a burn, ``shorts``, ``gate --check-drift``, ``voices``, ``images-library``, the pose
  worker) holds exactly one of them while it runs, and waits when another process holds it. So one GPU job and one
  CPU job can run side by side, never two of a kind. A command never takes the second lock while it holds one (two
  nested flocks block each other), and the pipeline takes none itself: each step command takes its own. Within one
  process the lock is re-entrant. The lock file names its holder (pid, command, start time) for the waiting line.
* **Memory floor.** After the lock is taken: at least ``MIN_AVAILABLE_MB`` of ``MemAvailable`` and no swap storm
  (``pswpin + pswpout`` over one second), else the command stops before it loads anything.
* **GPU opt-in.** ``MOTION_STUDIO_ALLOW_GPU=1`` turns the GPU on. Without it ``--device cuda`` and the
  ``h264_nvenc`` encoder are refused, ``--device auto`` runs on the CPU and the ``auto`` encoder is libx264.
* **Not under /tmp.** A long job (the pipeline commands ``video``, ``lesson`` and ``explainer``, and every heavy
  step above) refuses inputs, venvs and output folders under ``/tmp`` or ``/var/tmp`` (and ``$TMPDIR`` when it lies
  under ``/tmp``), each path checked as written and resolved (a venv's ``bin/python`` links out of the venv): a WSL
  restart after an out-of-memory stop wiped ``/tmp`` in the middle of a multi-hour render, with its venv and inputs.
  Tests, whose work dir is a temporary folder, set ``MOTION_STUDIO_ALLOW_TMP_INPUTS=1`` (``just test`` and CI do).
* **At the device.** A CPU run starts a watchdog that looks every second for an open ``/dev/dxg`` (by device number)
  in the process and its children and stops the run at once; the pipeline also runs a short probe in the TTS venv
  before its voice and subtitles steps (``cpu_selfcheck``).
"""

from __future__ import annotations

import contextlib
import datetime as _dt
import fcntl
import json
import os
import re
import secrets
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Iterator, Mapping, Sequence

from .cpuonly import CPU_ENV

GPU, CPU = "gpu", "cpu"
KINDS = (GPU, CPU)
ALLOW_GPU_ENV = "MOTION_STUDIO_ALLOW_GPU"
LOCK_DIR_ENV = "MOTION_STUDIO_LOCK_DIR"
ALLOW_TMP_ENV = "MOTION_STUDIO_ALLOW_TMP_INPUTS"  # "1": long jobs may read and write under /tmp (tests only)
MEMORY_MARK_ENV = "MOTION_STUDIO_MEMORY_MARK"  # a file to create when the memory floor refuses (render-day sets it)
CLONE_VENV_ENV = "MOTION_STUDIO_CLONE_EN_VENV"  # a named clone venv may be a bridge to a GPU worker outside WSL
MIN_AVAILABLE_MB = 4000  # MemAvailable before a heavy step (two heavy jobs fit in 10 GB only above this)
MAX_SWAP_PAGES = 25  # pages swapped in + out over SWAP_SAMPLE_S (100 KiB/s): more means the machine is thrashing
SWAP_CHECK_BELOW_MB = 6000  # swap refuses only while MemAvailable is under this (with more, a burst is harmless)
SWAP_SAMPLE_S = 1.0
GUARD_EXIT = 3  # exit code of a command the guard refused or stopped
DXG = Path("/dev/dxg")  # the WSL GPU device
WATCH_INTERVAL_S = 1.0

_held: dict[str, int] = {}  # kind -> depth, for re-entry within one process
_held_lock = threading.Lock()


class GuardError(RuntimeError):
    """The guard refused a step: the message says why and what to do."""


class MemoryRefusal(GuardError):
    """Too little memory now; the same command may run later."""


# --- not under /tmp ---------------------------------------------------------------------------------------------


TMP_DIRS = ("/tmp", "/var/tmp")


def tmp_roots() -> list[Path]:
    """Folders a WSL restart empties: ``/tmp`` and ``/var/tmp``, plus the temp dir (``$TMPDIR``) when it lies under
    ``/tmp``. Each as written and resolved, never ``/`` itself."""
    roots: list[Path] = []

    def add(path: Path) -> None:
        for form in (path, path.resolve()):
            if form != Path(form.anchor) and form not in roots:
                roots.append(form)

    for value in TMP_DIRS:
        add(Path(value))
    temp, tmp = Path(os.path.abspath(tempfile.gettempdir())), [Path("/tmp"), Path("/tmp").resolve()]
    if _inside(temp, tmp) or _inside(temp.resolve(), tmp):
        add(temp)
    return roots


def _inside(path: Path, roots: list[Path]) -> bool:
    return any(path == root or root in path.parents for root in roots)


def under_tmp(path: str | os.PathLike, roots: list[Path] | None = None) -> bool:
    """Whether ``path`` lies under a tmp root, as written (a venv's ``bin/python`` is a link out of the venv) or
    resolved (a link elsewhere that points into /tmp)."""
    roots = tmp_roots() if roots is None else roots
    raw = Path(os.path.abspath(os.path.expanduser(os.fspath(path))))
    return _inside(raw, roots) or _inside(raw.resolve(), roots)


def check_not_tmp(paths: Mapping[str, str | os.PathLike | None], what: str,
                  environ: Mapping[str, str] | None = None, roots: list[Path] | None = None) -> None:
    """Refuse a long job whose inputs, venv or output folder lie under /tmp, unless ``$ALLOW_TMP_ENV`` is 1.
    ``paths`` maps a label (``scenes``, ``--tts-python``, ``work dir``) to a path; empty values are skipped."""
    environ = os.environ if environ is None else environ
    if environ.get(ALLOW_TMP_ENV, "").strip() == "1":
        return
    found = [f"{label} {value}" for label, value in paths.items() if value and under_tmp(value, roots)]
    if found:
        raise GuardError(f"{what}: {', '.join(found)} under /tmp. A WSL restart (out of memory) empties /tmp in the "
                         "middle of a long job, with its inputs and venv. Move them to ~/.cache/nghiep-motion-studio/ "
                         f"or the repository and run again ({ALLOW_TMP_ENV}=1 is for tests only)")


# --- GPU opt-in ---------------------------------------------------------------------------------------------------


def gpu_allowed(environ: Mapping[str, str] | None = None) -> bool:
    environ = os.environ if environ is None else environ
    return environ.get(ALLOW_GPU_ENV, "").strip() == "1"


def resolve_device(device: str, environ: Mapping[str, str] | None = None,
                   note: Callable[[str], None] | None = None) -> str:
    """The device a step really gets: ``cpu`` stays; ``auto`` is ``cpu`` without the opt-in; ``cuda`` needs it."""
    if device in ("cpu", "", None):
        return "cpu"
    if device not in ("auto", "cuda"):
        raise GuardError(f"device {device!r} must be cpu, auto or cuda")
    if gpu_allowed(environ):
        return device
    if device == "auto":
        if note:
            note(f"NOTE --device auto runs on the CPU: the GPU is off unless {ALLOW_GPU_ENV}=1")
        return "cpu"
    raise GuardError(f"--device cuda needs {ALLOW_GPU_ENV}=1: the GPU is off in WSL until a fix is tested "
                     "(docs/spec.md, 'Heavy-job guard'); use --device cpu")


def resolve_encoder(encoder: str, environ: Mapping[str, str] | None = None,
                    note: Callable[[str], None] | None = None) -> str:
    """``h264_nvenc`` needs the opt-in; ``auto`` is libx264 without it."""
    if encoder == "h264_nvenc" and not gpu_allowed(environ):
        raise GuardError(f"the h264_nvenc encoder needs {ALLOW_GPU_ENV}=1: the GPU is off in WSL until a fix is "
                         "tested; use --encoder libx264")
    if encoder == "auto" and not gpu_allowed(environ):
        if note:
            note(f"NOTE --encoder auto is libx264: the GPU is off unless {ALLOW_GPU_ENV}=1")
        return "libx264"
    return encoder


def require_gpu(what: str, environ: Mapping[str, str] | None = None) -> None:
    if not gpu_allowed(environ):
        raise GuardError(f"{what} runs on the GPU and needs {ALLOW_GPU_ENV}=1: the GPU is off in WSL until a fix "
                         "is tested (docs/spec.md, 'Heavy-job guard')")


def kind_for(device: str = "cpu", encoder: str = "libx264") -> str:
    """The lock of a step on ``device`` with ``encoder``: the GPU lock when either uses the GPU."""
    return GPU if device != "cpu" or encoder in ("h264_nvenc", "auto") else CPU


# --- memory ---------------------------------------------------------------------------------------------------------


def available_mb(meminfo: Path = Path("/proc/meminfo")) -> int | None:
    """MemAvailable in MB, or None where it cannot be read (not Linux)."""
    try:
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def _swap_pages(vmstat: Path = Path("/proc/vmstat")) -> int | None:
    try:
        values = dict(line.split()[:2] for line in vmstat.read_text(encoding="utf-8").splitlines() if " " in line)
        return int(values["pswpin"]) + int(values["pswpout"])
    except (OSError, ValueError, KeyError):
        return None


def swap_activity(sample_s: float = SWAP_SAMPLE_S, read: Callable[[], int | None] = _swap_pages,
                  sleep: Callable[[float], None] = time.sleep) -> int | None:
    """Pages swapped in and out over ``sample_s`` seconds (None where it cannot be read)."""
    first = read()
    if first is None:
        return None
    sleep(sample_s)
    second = read()
    return None if second is None else max(0, second - first)


def memory_problem(memory: Callable[[], int | None] = available_mb,
                   swap: Callable[[], int | None] = swap_activity, min_mb: int = MIN_AVAILABLE_MB) -> str | None:
    """Why a heavy step must not start now, or None."""
    avail = memory()
    if avail is not None and avail < min_mb:
        return (f"only {avail} MB of memory available, {min_mb} MB needed before a heavy step; close other jobs, "
                "browsers or sessions and run it again")
    if avail is not None and avail >= SWAP_CHECK_BELOW_MB:
        return None
    first = swap()
    if first is None or first <= MAX_SWAP_PAGES:
        return None
    second = swap()  # a second sample: one burst (a page-in at start-up) is not a storm
    if second is not None and second > MAX_SWAP_PAGES:
        return (f"the machine is swapping ({first} then {second} pages in {SWAP_SAMPLE_S:g} s) with "
                f"{'unknown' if avail is None else avail} MB available; wait until it settles")
    return None


# --- locks ----------------------------------------------------------------------------------------------------------


def lock_dir(environ: Mapping[str, str] | None = None) -> Path:
    environ = os.environ if environ is None else environ
    value = environ.get(LOCK_DIR_ENV, "").strip()
    return Path(value).expanduser() if value else Path.home() / ".cache" / "nghiep-motion-studio" / "locks"


def lock_path(kind: str, environ: Mapping[str, str] | None = None) -> Path:
    if kind not in KINDS:
        raise GuardError(f"lock {kind!r} must be one of {', '.join(KINDS)}")
    return lock_dir(environ) / f"{kind}.lock"


def holder(kind: str, environ: Mapping[str, str] | None = None) -> dict | None:
    """What the lock file says about its holder (it can be stale when nobody holds the lock)."""
    try:
        data = json.loads(lock_path(kind, environ).read_text(encoding="utf-8") or "null")
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _describe(info: dict | None) -> str:
    if not info:
        return "another process"
    return f"pid {info.get('pid')} ({info.get('what', '?')}, since {info.get('since', '?')})"


@contextlib.contextmanager
def hold(kind: str, what: str, *, environ: Mapping[str, str] | None = None, wait: bool = True,
         memory: Callable[[], int | None] = available_mb, swap: Callable[[], int | None] = swap_activity,
         err: Callable[[str], None] = lambda text: print(text, file=sys.stderr)) -> Iterator[None]:
    """Hold the ``kind`` lock for ``what``; check the memory floor once it is held. Raises GuardError."""
    path = lock_path(kind, environ)
    with _held_lock:
        depth = _held.get(kind, 0)
        if depth:
            _held[kind] = depth + 1
    if depth:  # this process holds it already (a command called from another one): nothing more to check
        try:
            yield
        finally:
            with _held_lock:
                _held[kind] -= 1
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o644)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            who = _describe(holder(kind, environ))
            if not wait:
                raise GuardError(f"the {kind.upper()} lock is held by {who}; one {kind.upper()} job at a time") from None
            err(f"NOTE waiting for the {kind.upper()} lock, held by {who} (one {kind.upper()} job at a time)")
            fcntl.flock(fd, fcntl.LOCK_EX)
        problem = memory_problem(memory, swap)
        if problem:
            raise MemoryRefusal(f"{what}: {problem}")
        info = {"pid": os.getpid(), "what": what, "since": _dt.datetime.now().isoformat(timespec="seconds")}
        os.ftruncate(fd, 0)
        os.pwrite(fd, json.dumps(info).encode("utf-8"), 0)
        with _held_lock:
            _held[kind] = 1
        try:
            yield
        finally:
            with _held_lock:
                _held.pop(kind, None)
            os.ftruncate(fd, 0)  # before the unlock: the next holder writes its own line
    finally:
        os.close(fd)  # closing releases the lock


# --- CPU runs, checked at the device -------------------------------------------------------------------------------


def dxg_rdev(device: Path = DXG) -> int | None:
    """The device number of the WSL GPU device, or None where there is none (not WSL)."""
    try:
        st = os.stat(device)
    except OSError:
        return None
    return st.st_rdev if stat.S_ISCHR(st.st_mode) else None


def open_device(pid: int, rdev: int, proc: Path = Path("/proc")) -> list[str]:
    """The fds of ``pid`` that point at the character device ``rdev`` (by number, whatever the path says)."""
    found = []
    try:
        fds = os.listdir(proc / str(pid) / "fd")
    except OSError:
        return []
    for fd in fds:
        try:
            st = os.stat(proc / str(pid) / "fd" / fd)
        except OSError:
            continue
        if stat.S_ISCHR(st.st_mode) and st.st_rdev == rdev:
            found.append(fd)
    return found


def descendants(pid: int, proc: Path = Path("/proc")) -> list[int]:
    """Every process below ``pid`` (children, their children, ...), from the parent field of /proc/*/stat."""
    parents: dict[int, list[int]] = {}
    try:
        entries = os.listdir(proc)
    except OSError:
        return []
    for entry in entries:
        if not entry.isdigit():
            continue
        try:
            text = (proc / entry / "stat").read_text(encoding="utf-8", errors="replace")
            ppid = int(text.rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        parents.setdefault(ppid, []).append(int(entry))
    out, todo = [], [pid]
    while todo:
        for child in parents.get(todo.pop(), []):
            if child not in out:
                out.append(child)
                todo.append(child)
    return out


def gpu_users(pid: int, rdev: int, proc: Path = Path("/proc")) -> list[tuple[int, list[str]]]:
    """``(pid, fds)`` of ``pid`` and its descendants that hold the device open."""
    out = []
    for p in [pid, *descendants(pid, proc)]:
        fds = open_device(p, rdev, proc)
        if fds:
            out.append((p, fds))
    return out


def _stop_run(found: list[tuple[int, list[str]]], what: str) -> None:
    pids = ", ".join(str(p) for p, _ in found)
    print(f"FAIL {what}: a CPU run opened the GPU device {DXG} (pid {pids}); stopped. Something asked about CUDA "
          "despite --device cpu: see docs/spec.md, 'Heavy-job guard'", file=sys.stderr, flush=True)
    for child in descendants(os.getpid()):
        with contextlib.suppress(OSError):
            os.kill(child, signal.SIGTERM)
    os._exit(GUARD_EXIT)


class DeviceWatch(threading.Thread):
    """Look for an open GPU device in this process and its children every ``interval`` seconds."""

    def __init__(self, what: str, rdev: int, *, interval: float = WATCH_INTERVAL_S, proc: Path = Path("/proc"),
                 on_found: Callable[[list[tuple[int, list[str]]], str], None] = _stop_run) -> None:
        super().__init__(name="dxg-watch", daemon=True)
        self.what, self.rdev, self.interval, self.proc, self.on_found = what, rdev, interval, proc, on_found
        self.pid = os.getpid()
        self._stop_event = threading.Event()

    def check(self) -> bool:
        found = gpu_users(self.pid, self.rdev, self.proc)
        if found:
            self.on_found(found, self.what)
        return bool(found)

    def run(self) -> None:
        while not self._stop_event.is_set():
            if self.check():
                return
            self._stop_event.wait(self.interval)

    def stop(self) -> None:
        self._stop_event.set()


@contextlib.contextmanager
def watch_cpu_run(device: str, what: str, rdev: int | None = None) -> Iterator[DeviceWatch | None]:
    """On a CPU run where the GPU device exists, watch it for the whole block; elsewhere do nothing."""
    rdev = dxg_rdev() if rdev is None else rdev
    if device != "cpu" or rdev is None:
        yield None
        return
    watch = DeviceWatch(what, rdev)
    watch.check()  # at once: an import before the block may have opened it already
    watch.start()
    try:
        yield watch
    finally:
        watch.stop()


# The probe the pipeline runs in the TTS venv with CPU_ENV before its CPU voice and subtitles steps: the questions
# libraries ask at import time (torch, thinc under spacy), then the fds of the probe itself.
CPU_PROBE = """
import json, os, stat
seen = {"torch": False}
try:
    import torch
    seen["torch"] = True
    torch.cuda.device_count()
    torch.cuda.is_available()
except Exception as exc:
    seen["error"] = str(exc)[:200]
try:
    import thinc.api  # noqa: F401  (asks torch about CUDA at import)
    seen["thinc"] = True
except Exception:
    pass
try:
    rdev = os.stat("/dev/dxg").st_rdev
except OSError:
    rdev = None
fds = []
if rdev is not None:
    for fd in os.listdir("/proc/self/fd"):
        try:
            st = os.stat("/proc/self/fd/" + fd)
        except OSError:
            continue
        if stat.S_ISCHR(st.st_mode) and st.st_rdev == rdev:
            fds.append(fd)
seen["dxg"] = fds
print(json.dumps(seen))
"""


def cpu_selfcheck(python: Path | str, environ: Mapping[str, str] | None = None, rdev: int | None = None,
                  run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> str | None:
    """Run the probe in ``python`` with the CPU settings; the problem when it opened the GPU device, else None.

    Where there is no GPU device (not WSL) nothing runs. A probe that cannot run is not a refusal: the watchdog of
    the step still stops a run that opens the device."""
    rdev = dxg_rdev() if rdev is None else rdev
    if rdev is None:
        return None
    env = {**(os.environ if environ is None else environ), **CPU_ENV}
    try:
        proc = run([str(python), "-c", CPU_PROBE], env=env, capture_output=True, text=True, timeout=300, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    try:
        seen = json.loads(proc.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    if seen.get("dxg"):
        return (f"the CPU probe in {python} opened {DXG} with {' '.join(f'{k}={v!r}' for k, v in CPU_ENV.items())}; "
                "a CPU run would touch the GPU, so it does not start")
    return None


# --- hide the GPU device from a whole step ----------------------------------------------------------------------


STAND_IN_DEVICE = "/dev/full"  # never /dev/null: see hide_gpu_argv
_HIDE_GPU = (f'mount --bind {STAND_IN_DEVICE} {DXG} || {{ echo "nogpu: cannot hide {DXG}" >&2; exit 97; }}; '
             'exec "$@"')


def hide_gpu_argv(argv: Sequence[str], present: bool | None = None) -> list[str]:
    """``argv`` run in its own mount namespace (``unshare -U -r -m``, no root needed) where ``/dev/dxg`` is
    ``/dev/full``, so no library in the step can reach the GPU. Unchanged where there is no GPU device.

    ``/dev/full`` and not ``/dev/null``: the checks above compare the device number of every open fd with the one of
    ``/dev/dxg``. A process whose stdin is ``/dev/null`` would look like a GPU user; nobody holds ``/dev/full``."""
    present = dxg_rdev() is not None if present is None else present
    if not present:
        return list(argv)
    return ["unshare", "-U", "-r", "-m", "sh", "-c", _HIDE_GPU, "nogpu", *argv]


def gpu_holder(rdev: int | None = None, proc: Path = Path("/proc")) -> int | None:
    """The first process this user can see that holds the real GPU device open, or None."""
    rdev = dxg_rdev() if rdev is None else rdev
    if rdev is None:
        return None
    pids = sorted(int(entry) for entry in os.listdir(proc) if entry.isdigit())
    return next((pid for pid in pids if open_device(pid, rdev, proc)), None)


# --- the clone worker on Windows --------------------------------------------------------------------------------


WORKER_MARK = "chatterbox_worker"  # in the command line of every clone worker, whatever python runs it
POWERSHELL_TIMEOUT_S = 40
WORKER_END_S = 3
_WINDOWS_QUERY = (
    "$o = Get-CimInstance Win32_OperatingSystem; "
    "$r = @(Get-CimInstance Win32_Process -Filter 'Name LIKE ''python%''' | "
    "Select-Object Name,ProcessId,ParentProcessId,WorkingSetSize,CommandLine); "
    "ConvertTo-Json -Compress -Depth 3 -InputObject @{free_kb=$o.FreePhysicalMemory; rows=$r}")


@dataclass(frozen=True)
class WindowsState:
    free_mb: int
    rows: tuple[dict, ...]  # one Win32_Process row per python process


def powershell(script: str) -> str | None:
    """The output of a PowerShell line on the Windows side, or None when it cannot run or fails."""
    try:
        proc = subprocess.run(["powershell.exe", "-NoProfile", "-Command", script], stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=POWERSHELL_TIMEOUT_S, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout.decode("utf-8", errors="replace") if proc.returncode == 0 else None


def windows_state(run: Callable[[str], str | None] = powershell) -> WindowsState | None:
    """Free memory of Windows and its python processes, or None when it cannot be read."""
    try:
        data = json.loads(run(_WINDOWS_QUERY) or "")
        return WindowsState(int(data["free_kb"]) // 1024, tuple(r for r in data["rows"] or () if isinstance(r, dict)))
    except (ValueError, KeyError, TypeError):
        return None


def clone_workers(rows: Iterable[Mapping]) -> list[dict]:
    """The rows that belong to a clone worker, the largest first.

    They are found by command line, never by the exe path: a venv's ``python.exe`` on Windows is a launcher of a few
    MB that starts the real python, which lives elsewhere and holds the model. Both carry the same command line, so
    both are returned and the worker, not its launcher, is the first."""
    found = [dict(r) for r in rows if str(r.get("Name") or "").lower().startswith("python")
             and WORKER_MARK in str(r.get("CommandLine") or "")]
    return sorted(found, key=lambda r: -int(r.get("WorkingSetSize") or 0))


def working_set_mb(rows: Iterable[Mapping]) -> int:
    """The summed working set of ``rows`` in MB."""
    return sum(int(r.get("WorkingSetSize") or 0) for r in rows) // (1024 * 1024)


def new_worker_tag() -> str:
    """A name for the clone workers of one run. The run puts it in their command line (``TAG_ENV`` of
    ``tts/chatterbox_tts.py``), so that it can stop them and never a worker of another run."""
    return f"run-{secrets.token_hex(8)}"


def tagged_worker_ids(tag: str, run: Callable[[str], str | None] = powershell) -> frozenset[int] | None:
    """The ProcessIds of the clone workers on Windows that carry ``tag``, or None when Windows does not answer twice."""
    if not tag:
        raise ValueError("an empty tag would match nothing or everything")
    state = windows_state(run) or windows_state(run)  # a second try: Windows is slow when its memory is short
    if state is None:
        return None
    mark = re.compile(rf"#{re.escape(tag)}(?![\w-])")  # the whole tag, never the start of a longer one
    return frozenset(int(r["ProcessId"]) for r in clone_workers(state.rows) if mark.search(r["CommandLine"]))


@dataclass(frozen=True)
class StoppedWorkers:
    gone: tuple[int, ...] = ()
    left: tuple[int, ...] = ()  # still there, or Windows did not answer after the stop


def stop_clone_workers(tag: str, run: Callable[[str], str | None] = powershell,
                       sleep: Callable[[float], None] = time.sleep) -> StoppedWorkers | None:
    """Stop by ProcessId every clone worker that carries ``tag``, then look which of them are gone. A worker without
    the tag belongs to somebody else. None when Windows cannot be read, so nothing was stopped."""
    ours = tagged_worker_ids(tag, run)
    if ours is None:
        return None
    if not ours:
        return StoppedWorkers()
    run(f"Stop-Process -Id {','.join(map(str, sorted(ours)))} -Force -ErrorAction SilentlyContinue")
    left = ours
    for pause in (0, WORKER_END_S):  # a process with much memory takes a moment to end
        sleep(pause)
        now = tagged_worker_ids(tag, run)
        left = ours if now is None else ours & now
        if not left:
            break
    return StoppedWorkers(tuple(sorted(ours - left)), tuple(sorted(left)))


TERM_EXIT = 128 + signal.SIGTERM


def on_sigterm(signum: int, frame: object) -> None:
    """SIGTERM handler of the CLI: stop the children, then raise SystemExit so every ``finally`` runs (the lock is
    released, the watchdog stops, temporary folders go)."""
    for child in descendants(os.getpid()):
        with contextlib.suppress(OSError):
            os.kill(child, signal.SIGTERM)
    raise SystemExit(TERM_EXIT)


@contextlib.contextmanager
def terminate_cleanly() -> Iterator[None]:
    """Install ``on_sigterm`` for the block (main thread only), then put the old handler back."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    old = signal.signal(signal.SIGTERM, on_sigterm)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, old)


def refusal(exc: GuardError, err: Callable[[str], None] | None = None) -> int:
    """Say why a command was refused; its exit code. A memory refusal also creates ``$MOTION_STUDIO_MEMORY_MARK``: the
    exit code does not survive the pipeline, which ends with 1 whatever step failed."""
    mark = os.environ.get(MEMORY_MARK_ENV, "")
    if mark and isinstance(exc, MemoryRefusal):
        with contextlib.suppress(OSError):
            Path(mark).touch()
    (err or (lambda text: print(text, file=sys.stderr)))(f"FAIL {exc}")
    return GUARD_EXIT


def step_kind(device: str, encoder: str | None = None, environ: Mapping[str, str] | None = None) -> str:
    """The lock of a voice step: the GPU lock on a GPU device or when a clone venv is named (it can be a bridge to
    a GPU worker outside WSL), else the CPU lock."""
    environ = os.environ if environ is None else environ
    if device != "cpu" or environ.get(CLONE_VENV_ENV, "").strip():
        return GPU
    return kind_for(device, encoder or "libx264")

