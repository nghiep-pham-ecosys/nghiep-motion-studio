"""Upload and finish one day's video set with one rerun-safe command (``motion-studio upload-day``, issue 143).

Each day's set went up through a script written for that day: dispatch each staged batch through lab-to-prod's
guarded helper, one at a time, run ``finish-upload`` for each, then ``pending-cleanup``; with a switch for the days
when the scheduled youtube-upload run had already uploaded the batches. This module is that script, for any date:

- The jobs of a date are the job folders in the work dir whose name carries it (``en-2026-12-25-...``) and that hold
  a staging record ``<job>.<lang>.staged.json``, earliest publish time first. A job of the date without one is named
  in a NOTE and left alone.
- A job whose ``upload.json`` already names the staged tag is skipped, so a rerun never dispatches it again. When all
  its recorded uploads are from before the staging, the batch was staged again under the same tag: it is not skipped.
- ``auto`` (the default) asks the workflow runs, read-only, whether the batch is up (:func:`workflow_ran`, the same
  lookup as ``finish-upload``): a complete result means the scheduled run uploaded it, so only ``finish-upload`` runs;
  no live run with a complete result means it is not up yet, so the batch is dispatched first. When gh fails or a
  result cannot be read, the command stops: it never guesses. ``finish-only`` never dispatches; ``dispatch``
  dispatches the jobs not finished yet, also when gh cannot tell, but never one whose upload is known to be complete.
- A dispatch can end red although the batch is up: lab-to-prod's live check of the videos on YouTube failed. So after
  a non-zero dispatch the runs are asked again; with a complete result the day goes on. ``finish-upload`` records the
  check, and the summary at the end names each job whose check failed (exit 3, :data:`LIVE_CHECK_FAILED`).
- The first failure stops the run with its own exit code (:data:`EXIT_CODES`); then ``pending-cleanup`` runs.

Every external command (the dispatch, ``finish-upload``, ``pending-cleanup``) goes through one runner and the upload
check through one probe, so the tests run neither. gh and the dispatch run without ``GH_TOKEN`` or ``GITHUB_TOKEN`` in
their environment, so gh uses its stored login.
"""

from __future__ import annotations

import datetime as _dt
import functools
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import publish, workdir
from .status import job_status

LAB_ENV = "MOTION_STUDIO_LAB_TO_PROD"  # the lab-to-prod checkout the dispatch runs in
MISE_ENV = "MOTION_STUDIO_MISE"  # the mise binary (default ~/.local/bin/mise, else mise on PATH)
CHECKOUT = Path(__file__).resolve().parents[2]
DISPATCH_MODULE = "publish.youtube_dispatch"
DISPATCH_FILE = Path("publish") / "youtube_dispatch.py"
REQUIREMENTS = "tools/requirements.txt"
TOKEN_VARS = ("GH_TOKEN", "GITHUB_TOKEN")
MODES = ("auto", "finish-only", "dispatch")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")

OK, DISPATCH_FAILED, FINISH_FAILED, LIVE_CHECK_FAILED, CHECK_FAILED, BAD_INPUT, CLEANUP_FAILED = range(7)
EXIT_CODES = {
    OK: "every job of the date is uploaded and finished (or was already)",
    DISPATCH_FAILED: "a dispatch was refused, or its run left the upload incomplete",
    FINISH_FAILED: "a finish-upload failed, or left no upload record of the batch",
    LIVE_CHECK_FAILED: "every job is uploaded and finished, but the live check of at least one failed on YouTube",
    CHECK_FAILED: "could not tell whether a batch was uploaded (gh failed or a result cannot be read)",
    BAD_INPUT: "a bad date, no staged job of the date, a bad staging record or no lab-to-prod checkout",
    CLEANUP_FAILED: "pending-cleanup failed",
}

Runner = Callable[[list[str], "Path | None", dict[str, str]], int]


class UploadDayError(RuntimeError):
    """The day's jobs cannot be read; the message says why."""


@dataclass
class DayJob:
    job: str
    folder: Path
    staged: Path
    tag: str
    repo: str
    first_publish: str = ""
    done: bool = False  # upload.json names the staged tag already
    staged_at: str = ""


@dataclass
class DayJobs:
    jobs: list[DayJob] = field(default_factory=list)
    unstaged: list[str] = field(default_factory=list)  # jobs of the date without a staging record of the language


def check_date(day: str) -> str:
    if not DATE_RE.fullmatch(day or ""):
        raise UploadDayError(f"bad date {day!r}; give YYYY-MM-DD, e.g. 2026-12-26")
    try:
        _dt.date.fromisoformat(day)
    except ValueError as exc:
        raise UploadDayError(f"bad date {day!r}: {exc}") from exc
    return day


def carries(name: str, day: str) -> bool:
    """True when the job name holds the date as a whole word (2026-12-25 is not in 2026-12-251)."""
    return re.search(rf"(?<![0-9]){re.escape(day)}(?![0-9])", name) is not None


def _first_publish(manifest: dict) -> str:
    times = []
    for item in manifest.get("items") or []:
        try:
            times.append(_dt.datetime.fromisoformat(str(item.get("publish_at"))).astimezone(_dt.timezone.utc))
        except (TypeError, ValueError, AttributeError):
            continue
    return min(times).isoformat() if times else ""


def _recorded(folder: Path, tag: str, staged_at: str) -> bool:
    """Whether upload.json holds this staging of ``tag``, not only an earlier one under the same tag."""
    if tag not in job_status(folder).finished_tags:
        return False
    files = publish.read_json(folder / workdir.UPLOAD_RECORD)["files"]
    return not publish.before_staging([e.get("uploaded_at") for e in files if isinstance(e, dict)
                                       and e.get("release") == tag], staged_at)


def day_jobs(day: str, root: Path, lang: str = "en") -> DayJobs:
    """The staged jobs of a date in the work dir, earliest publish time first (then by name)."""
    check_date(day)
    out = DayJobs()
    for folder in workdir.jobs(Path(root)):
        if not carries(folder.name, day):
            continue
        staged = folder / f"{folder.name}.{lang}.staged.json"
        if not staged.is_file():
            out.unstaged.append(folder.name)
            continue
        try:
            data = publish.read_staged(staged)
        except publish.PublishError as exc:
            raise UploadDayError(str(exc)) from exc
        tag, staged_at = data["tag"], str(data.get("staged_at") or "")
        out.jobs.append(DayJob(job=folder.name, folder=folder, staged=staged, tag=tag,
                               repo=publish.repo_name(data.get("repo")), first_publish=_first_publish(data["manifest"]),
                               done=_recorded(folder, tag, staged_at), staged_at=staged_at))
    out.jobs.sort(key=lambda j: (j.first_publish or "~", j.job))
    out.unstaged.sort()
    return out


# --- the commands it runs -------------------------------------------------------------------------------------------


def clean_env(base: dict[str, str] | None = None, root: Path | None = None) -> dict[str, str]:
    """The environment of every command it runs: no GH_TOKEN or GITHUB_TOKEN (gh uses its stored login), this package
    first on PYTHONPATH and, when given, the same work dir."""
    env = {k: v for k, v in (os.environ if base is None else base).items() if k not in TOKEN_VARS}
    src = str(CHECKOUT / "src")
    env["PYTHONPATH"] = os.pathsep.join([src, *[p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p and p != src]])
    if root is not None:
        env[workdir.WORK_DIR_ENV] = str(root)
    return env


def lab_to_prod(option: str | None = None) -> Path:
    """The lab-to-prod checkout: the option, else ``$MOTION_STUDIO_LAB_TO_PROD``, else the sibling of this checkout,
    else ``~/projects/nghiep-pham-ecosys/projects/lab-to-prod``."""
    value = option or os.environ.get(LAB_ENV, "").strip()
    if value:
        return Path(value).expanduser()
    sibling = CHECKOUT.parent / "lab-to-prod"
    if (sibling / DISPATCH_FILE).is_file():
        return sibling
    return Path.home() / "projects" / "nghiep-pham-ecosys" / "projects" / "lab-to-prod"


def mise() -> str:
    value = os.environ.get(MISE_ENV, "").strip()
    if value:
        return value
    local = Path.home() / ".local" / "bin" / "mise"
    return str(local) if os.access(local, os.X_OK) else "mise"


def dispatch_cmd(tag: str, mise_bin: str | None = None) -> list[str]:
    """lab-to-prod's guarded helper: refuses while another upload run is busy or past the daily limit, then watches
    the run to its end, so the next dispatch starts only after it."""
    return [mise_bin or mise(), "exec", "--", "uv", "run", "-q", "--with-requirements", REQUIREMENTS,
            "python", "-m", DISPATCH_MODULE, "--tag", tag, "--live", "--go"]


def finish_cmd(staged: Path) -> list[str]:
    return [sys.executable, "-m", "motion_studio", "finish-upload", str(staged)]


def cleanup_cmd() -> list[str]:
    return [sys.executable, "-m", "motion_studio", "pending-cleanup"]


def run_cmd(argv: list[str], cwd: Path | None, env: dict[str, str]) -> int:
    """Run one command with its output on this terminal; its exit code (127 when it cannot start)."""
    try:
        return subprocess.run(argv, cwd=cwd, env=env, check=False).returncode
    except OSError as exc:
        print(f"FAIL cannot run {argv[0]}: {exc}", file=sys.stderr)
        return 127


def workflow_ran(job: DayJob, gh: publish.Gh | None = None) -> bool:
    """Whether a live youtube-upload run left a complete result of the batch (read-only: gh run list, gh run
    download). False only when the runs say it is not up yet; a gh failure raises PublishError."""
    gh = gh or publish.Gh(run=functools.partial(subprocess.run, env=clean_env()))
    try:
        result = publish.fetch_result(gh, job.repo, job.tag, staged_at=job.staged_at)
    except publish.NoUploadYet:
        return False
    return result.get("complete") is True


def _clock() -> str:
    return _dt.datetime.now().strftime("%H:%M:%S")


def _check_summary(jobs: list[DayJob], out: Callable[[str], None]) -> list[str]:
    """Say which jobs' recorded live check did not pass (a job without one is not named); the jobs where it failed."""
    failed = []
    for job in jobs:
        block = publish.recorded_check(job.folder, job.tag)
        status = block.get("status") if block else "passed"
        if status == "failed":
            failed.append(job.job)
            out(f"FAIL {job.job}: uploaded, but its live check on YouTube failed; correct the video there, and after "
                f"the next youtube-upload run: motion-studio finish-upload {job.staged}")
        elif status != "passed":
            out(f"NOTE {job.job}: uploaded, live check {status}; after the next youtube-upload run: motion-studio "
                f"finish-upload {job.staged}")
    return failed


# --- the day --------------------------------------------------------------------------------------------------------


def run_day(day: str, root: Path, mode: str = "auto", dry_run: bool = False, lang: str = "en",
            lab: Path | None = None, runner: Runner = run_cmd, probe: Callable[[DayJob], bool] = workflow_ran,
            out: Callable[[str], None] = print, clock: Callable[[], str] = _clock) -> int:
    """Upload and finish every staged job of ``day``; the exit code of :data:`EXIT_CODES`."""
    if mode not in MODES:
        raise ValueError(f"mode {mode!r} is not one of {MODES}")
    root = Path(root)
    try:
        found = day_jobs(day, root, lang)
    except UploadDayError as exc:
        out(f"FAIL {exc}")
        return BAD_INPUT
    for name in found.unstaged:
        out(f"NOTE {name}: carries {day} but has no {name}.{lang}.staged.json (not staged); left alone")
    if not found.jobs:
        out(f"FAIL no staged job of {day} ({lang}) in {root}")
        return BAD_INPUT
    todo = [j for j in found.jobs if not j.done]
    for job in found.jobs:
        if job.done:
            out(f"SKIP {job.job}: upload.json names {job.tag} already")
    lab = Path(lab) if lab is not None else lab_to_prod()
    if todo and mode != "finish-only" and not (lab / DISPATCH_FILE).is_file():
        out(f"FAIL no {DISPATCH_FILE} in {lab}; pass --lab-to-prod or set ${LAB_ENV}")
        return BAD_INPUT
    env = clean_env(root=root)
    prefix = "PLAN" if dry_run else "=="
    for job in todo:
        if mode == "auto" and dry_run:
            out(f"PLAN {job.job}: check the youtube-upload runs for {job.tag}; finish-upload when it is up, else "
                f"dispatch it first")
            out(f"     dispatch (in {lab}): {' '.join(dispatch_cmd(job.tag))}")
            out(f"     finish: {' '.join(finish_cmd(job.staged))}")
            continue
        if mode == "dispatch" and not dry_run:
            try:
                dispatch = not probe(job)
            except publish.PublishError as exc:
                out(f"NOTE {job.job}: cannot tell whether {job.tag} is uploaded ({exc}); dispatched as asked")
                dispatch = True
            if not dispatch:
                out(f"NOTE {job.job}: {job.tag} has a complete upload already; not dispatched again")
        elif mode == "auto":
            try:
                ran = probe(job)
            except publish.PublishError as exc:
                out(f"FAIL {job.job}: cannot tell whether {job.tag} is uploaded, so nothing was dispatched: {exc}")
                out("     look at the youtube-upload runs, then run again with --finish-only or --dispatch")
                return CHECK_FAILED
            out(f"OK   {job.job}: {job.tag} " + ("is up (a live youtube-upload run has its complete result)" if ran
                                                 else "has no complete upload yet"))
            dispatch = not ran
        else:
            dispatch = mode == "dispatch"
        if dispatch:
            cmd = dispatch_cmd(job.tag)
            out(f"{prefix} {clock()} dispatch {job.job}" + (f" (in {lab}): {' '.join(cmd)}" if dry_run else ""))
            rc = 0 if dry_run else runner(cmd, lab, env)
            if rc != 0:  # refused, failed, or red only because the live check failed: the result tells
                try:
                    up = probe(job)
                except publish.PublishError as exc:
                    out(f"FAIL dispatch of {job.tag} ended with exit {rc} and its result cannot be read, so the jobs "
                        f"after it were not touched: {exc}")
                    return CHECK_FAILED
                if not up:
                    out(f"FAIL dispatch of {job.tag} was refused or its run failed; the jobs after it were not touched "
                        "(a busy upload run refuses a dispatch: run upload-day again after it)")
                    return DISPATCH_FAILED
                out(f"NOTE {job.job}: the dispatch ended with exit {rc}, but {job.tag} is uploaded completely; "
                    "finish-upload shows its live check")
        cmd = finish_cmd(job.staged)
        out(f"{prefix} {clock()} finish-upload {job.job}" + (f": {' '.join(cmd)}" if dry_run else ""))
        if dry_run:
            continue
        if runner(cmd, None, env) not in (0, publish.CHECK_FAILED_EXIT):
            out(f"FAIL finish-upload of {job.job} failed; the jobs after it were not touched")
            return FINISH_FAILED
        if not _recorded(job.folder, job.tag, job.staged_at):
            out(f"FAIL finish-upload of {job.job} ended without an upload record of {job.tag}")
            return FINISH_FAILED
    cmd = cleanup_cmd()
    out(f"{prefix} {clock()} pending-cleanup" + (f": {' '.join(cmd)}" if dry_run else ""))
    if dry_run:
        out(f"OK   dry run: {len(todo)} of {len(found.jobs)} job(s) of {day} to do; nothing was run")
        return OK
    cleaned = runner(cmd, None, env) == 0
    failed = _check_summary(found.jobs, out)
    if not cleaned:
        out("FAIL pending-cleanup failed")
        return CLEANUP_FAILED
    if failed:
        out(f"FAIL {len(found.jobs)} job(s) of {day} uploaded and finished, but the live check failed for {len(failed)}: "
            + ", ".join(failed))
        return LIVE_CHECK_FAILED
    out(f"OK   ALL DONE: {len(found.jobs)} job(s) of {day} uploaded and finished "
        f"({len(found.jobs) - len(todo)} already were)")
    return OK
