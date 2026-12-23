"""Where a job stands, read from its own files (``motion-studio status``), and the jobs still waiting for their
cleanup after an upload (``motion-studio pending-cleanup``).

A morning report read a video's state from a pull request body written days before; the job folder already said
more. So the status comes from the files the steps write: the run report ``<job>.video.json``, the gate reports
``<job>.<lang>.gate.json``, ``factcheck.md`` (unticked ``- [ ]`` claims, reviewer, re-check stamp), the staging
records ``*.staged.json``, the upload record ``upload.json`` and the videos still on disk. A rendered video that is
not uploaded and has no gate record, or one older than the video, is flagged: a run with ``--from shorts`` skips the
gate step, and only stage-upload noticed it, days later (issue 134).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import workdir
from .gate import FACTCHECK_NAME, claims, gate_command, record_state

REPORT_SUFFIX = ".video.json"


def _json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _field(text: str, key: str) -> str:
    m = re.search(rf"^{key}:[ \t]*(.*)$", text, re.M | re.I)
    return m.group(1).strip() if m else ""


@dataclass
class JobStatus:
    job: str
    folder: Path
    run: dict[str, Any] = field(default_factory=dict)  # ok, failed_step, last_step, finished
    gates: dict[str, dict[str, Any]] = field(default_factory=dict)  # lang -> ok, failed, stale, draft
    gate_todo: dict[str, tuple[str, str]] = field(default_factory=dict)  # lang -> state, gate command; not uploaded
    factcheck: dict[str, Any] = field(default_factory=dict)  # checked, unchecked, reviewer, rechecked, path
    staged: list[str] = field(default_factory=list)  # staged tags
    uploaded: dict[str, str] = field(default_factory=dict)  # path -> remote id
    finished_tags: set[str] = field(default_factory=set)
    cleaned: bool = False
    videos: list[str] = field(default_factory=list)  # finished videos still on disk
    size: int = 0

    @property
    def unfinished_tags(self) -> list[str]:
        return [t for t in self.staged if t not in self.finished_tags]

    @property
    def needs_cleanup(self) -> bool:
        """Uploaded (a record with files), but the videos are still on disk."""
        return bool(self.uploaded) and bool(self.videos)

    def stage(self) -> str:
        """One word for where the job is."""
        if self.uploaded and not self.videos:
            return "uploaded+cleaned"
        if self.uploaded:
            return "uploaded"
        if self.staged:
            return "staged"
        if self.gates and not self.gate_todo and all(g.get("ok") for g in self.gates.values()):
            return "gated"
        if self.run and not self.run.get("ok"):
            return f"stopped at {self.run.get('failed_step') or '?'}"
        if self.run or self.gate_todo:
            return "rendered"
        return "built"

    def flags(self) -> str:
        """What the one-line view adds: videos without a gate record, or with one older than the video."""
        out = ""
        for state, text in (("missing", "NO GATE RECORD"), ("stale", "GATE OLDER THAN THE VIDEO")):
            langs = [lang for lang, (found, _) in sorted(self.gate_todo.items()) if found == state]
            if langs:
                out += f", {text} ({', '.join(langs)})"
        return out

    def lines(self) -> list[str]:
        out = [f"{self.job}: {self.stage()}{self.flags()} ({self.folder})"]
        if self.run:
            state = "ok" if self.run.get("ok") else f"FAILED at {self.run.get('failed_step')}"
            out.append(f"  run: {state}, last step {self.run.get('last_step') or '-'}, finished "
                       f"{self.run.get('finished') or '-'}")
        for lang, g in sorted(self.gates.items()):
            if g.get("ok"):
                verdict = "PASS"
            elif g.get("draft"):
                verdict = f"DRAFT (failed: {', '.join(g['failed'])})"
            else:
                verdict = f"FAIL ({', '.join(g['failed'])})"
            out.append(f"  gate {lang}: {verdict}" + ("; older than the video" if g.get("stale") else ""))
        for lang, (state, command) in sorted(self.gate_todo.items()):
            out.append(f"  gate {lang}: {'MISSING; ' if state == 'missing' else ''}run: {command}")
        fc = self.factcheck
        if fc:
            if not fc.get("exists"):
                out.append(f"  fact check: none in the job ({fc['path']})")
            else:
                out.append(f"  fact check: {fc['checked']} checked, {fc['unchecked']} unchecked, reviewed by "
                           f"{fc['reviewer'] or '-'}, re-checked {fc['rechecked'] or '-'}")
        for tag in self.staged:
            out.append(f"  staged: {tag}" + (" (uploaded)" if tag in self.finished_tags else
                                             " (not finished: run finish-upload after the upload run)"))
        if self.uploaded:
            out.append(f"  uploaded: {len(self.uploaded)} file(s)" + ("; cleaned" if self.cleaned else ""))
        if self.videos:
            out.append(f"  on disk: {len(self.videos)} video(s), {workdir.human(self.size)}")
        return out


def job_status(folder: Path) -> JobStatus:
    folder = Path(folder)
    st = JobStatus(job=folder.name, folder=folder)
    report = _json(folder / f"{folder.name}{REPORT_SUFFIX}")
    if report:
        steps = report.get("steps") if isinstance(report.get("steps"), list) else []
        last = steps[-1] if steps and isinstance(steps[-1], dict) else {}
        st.run = {"ok": bool(report.get("ok")), "failed_step": report.get("failed_step"),
                  "last_step": " ".join(str(x) for x in (last.get("step"), last.get("lang")) if x),
                  "finished": report.get("finished") or ""}
    for gate in sorted(folder.glob("*.gate.json")):
        data = _json(gate)
        if data is None:
            continue
        lang = str(data.get("lang") or gate.name.split(".")[-3])
        checks = data.get("checks") if isinstance(data.get("checks"), list) else []
        failed = [str(c.get("name")) for c in checks if isinstance(c, dict) and c.get("ok") is not True]
        video = folder / Path(str(data.get("video", ""))).name
        stale = video.is_file() and video.stat().st_mtime > gate.stat().st_mtime
        st.gates[lang] = {"ok": data.get("ok") is True, "failed": failed, "stale": stale,
                          "draft": bool(data.get("draft_factcheck"))}
    fc_path = folder / FACTCHECK_NAME
    if fc_path.is_file():
        text = fc_path.read_text(encoding="utf-8")
        found = claims(text)
        st.factcheck = {"exists": True, "path": str(fc_path), "checked": sum(1 for b, _ in found if b.lower() == "x"),
                        "unchecked": sum(1 for b, _ in found if b == " "), "reviewer": _field(text, "Reviewed-by"),
                        "rechecked": _field(text, "Re-checked")}
    elif report:
        st.factcheck = {"exists": False, "path": str(fc_path)}
    for staged in sorted(folder.glob("*.staged.json")):
        data = _json(staged)
        if data and isinstance(data.get("tag"), str):
            st.staged.append(data["tag"])
    record = _json(folder / workdir.UPLOAD_RECORD)
    if record and isinstance(record.get("files"), list):
        for entry in record["files"]:
            if isinstance(entry, dict) and isinstance(entry.get("path"), str) and entry.get("remote_id"):
                st.uploaded[entry["path"]] = str(entry["remote_id"])
                if entry.get("release"):
                    st.finished_tags.add(str(entry["release"]))
        st.cleaned = bool(record.get("cleaned"))
    st.videos = workdir.final_videos(folder) if folder.is_dir() else []
    for name in st.videos:
        m = re.fullmatch(rf"{re.escape(folder.name)}\.([a-z]{{2}})\.mp4", name)  # not a burned copy, not a Short
        if not m or name in st.uploaded or workdir._twin(name) in st.uploaded:
            continue
        state = record_state(folder / name)
        if state != "ok":
            st.gate_todo[m.group(1)] = (state, gate_command(folder / name))
    st.size = sum((folder / v).stat().st_size for v in st.videos if (folder / v).is_file())
    return st


def find_job(name: str, root: Path) -> Path:
    """A job by name in the work dir, or a job folder given by path."""
    path = Path(name).expanduser()
    if path.is_dir():
        return path
    candidate = root / name
    if candidate.is_dir():
        return candidate
    raise FileNotFoundError(f"no job {name!r} in {root} (and no such folder)")


@dataclass
class Pending:
    job: str
    action: str  # "clean" or "finish"
    line: str


def pending_cleanup(root: Path) -> list[Pending]:
    """Jobs whose upload is recorded but whose videos are still on disk, and staged batches with no upload record."""
    out = []
    for folder in workdir.jobs(root):
        st = job_status(folder)
        if st.needs_cleanup:
            record = folder / workdir.UPLOAD_RECORD
            missing = [v for v in st.videos if v not in st.uploaded and workdir._twin(v) not in st.uploaded]
            if missing:
                out.append(Pending(st.job, "wait", f"WAIT  {st.job}: uploaded {len(st.uploaded)} file(s), but "
                                   f"{len(missing)} video(s) are not uploaded yet ({', '.join(missing[:3])})"))
            else:
                out.append(Pending(st.job, "clean", f"CLEAN {st.job}: {len(st.videos)} video(s), "
                                   f"{workdir.human(st.size)} still on disk; run: motion-studio clean --after-upload "
                                   f"{record}"))
        for tag in st.unfinished_tags:
            staged = next((p for p in sorted(folder.glob("*.staged.json"))
                           if (_json(p) or {}).get("tag") == tag), folder)
            out.append(Pending(st.job, "finish", f"STAGED {st.job}: {tag} has no upload record; once its upload run "
                               f"is done: motion-studio finish-upload {staged}"))
    return out
