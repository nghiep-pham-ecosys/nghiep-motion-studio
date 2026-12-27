"""Hand a finished video to YouTube as a private, scheduled draft (issue 12).

The upload itself runs in GitHub Actions in lab-to-prod (workflow ``youtube-upload.yml``), where the YouTube
secrets live. This module does the two local halves (docs/spec.md, "Upload to YouTube"):

``stage`` (``motion-studio stage-upload``)
    Refuses unless the video's ``.gate.json`` passed, with the default limits and newer than the video. Builds the
    metadata (title, description, tags, language, publish time, ``synthetic_media: false``), then puts the mp4, its
    SRT and ``manifest.json`` (plus the Shorts, if asked) on a DRAFT release of lab-to-prod.
    The description follows the channel template (docs/youtube-description-template.md, :mod:`.ytcopy`): the
    ``youtube`` block of scenes.json (the topic file's block wins field by field) gives the hook, the bullets, the
    Vietnamese block, links, sources and credits; the chapters come from the timeline and the ``chapter`` fields; the
    voice credit from the cast. A Short gets the Short layout and its title from the ``short_title`` of the scene it
    starts in. Without the hook, the Vietnamese block or the Links/Sources block (or a Short without its title or
    Vietnamese line) staging is refused unless ``allow_thin_description``. ``--description-file`` text replaces the
    built long description (the chapters follow it). No AI label anywhere: no "made with AI" paragraph
    (decided 2026-12-11) and YouTube's AI-use setting off (:data:`SYNTHETIC_MEDIA`, decided 2026-12-23). Draft
    releases and their assets are visible only to people with push access. Writes ``<job>/<job>.<lang>.staged.json`` with the release tag and the manifest.
    Every item (the video and its Shorts) carries the same ``playlist`` block ``{title, description, privacy}``:
    ``--playlist <title>``, else the topic file's ``playlist`` preset (``--topic``), else the preset of the
    video's language in voices.json (``playlists.by_language``). lab-to-prod finds that playlist by title or
    creates it, then adds the video.
    ``--thumbnail`` (a 1280x720 PNG or JPEG under 2 MB, see :mod:`.thumbnail`) goes up as an asset too, named in the
    ``thumbnail`` field of the long video's item; lab-to-prod sets it after the upload. A Short gets none. A long
    video without one is refused, unless ``--no-thumbnail`` says that YouTube may pick a frame (issue 167).
    Before anything goes up, the day's uploads are counted with the rule of lab-to-prod's
    ``publish/youtube_dispatch.py`` (:func:`daily_count`): videos uploaded on the current Pacific day (the
    ``result.json`` of the day's youtube-upload runs and the ``youtube`` records of ``published.json`` on the
    ``publish-state`` branch, each video once), plus the batches staged in the work dir without an upload record,
    plus this batch. Past ``DAILY_UPLOADS`` (10) staging is refused with the reset time (midnight Pacific);
    ``--no-daily-count`` skips the count for a batch that goes up after the reset (the staging record says
    ``"daily_count": false``, so later counts leave it out). Waiting batches count only when staged on the same
    Pacific day. When ``gh run list`` fails, staging is refused (fail closed).

``finish`` (``motion-studio finish-upload``)
    Reads ``result.json`` of the batch from the newest live workflow run that has it (a tag run's artifact
    ``youtube-upload-<tag>``, or ``<tag>/result.json`` in a queue run's ``youtube-upload-queue``; from a red run only
    when it is complete, since a failed live check or another batch can turn a run red), or from ``--run`` or a file;
    writes ``<job>/upload.json`` in the format of "Work dir and disk" (merged with an earlier record of the job), with
    lab-to-prod's ``live_check`` block of the batch when the result has one, then runs ``clean --after-upload`` once
    every finished video of the job is uploaded, whatever the live check says.

Every ``gh`` call goes through :class:`Gh`, so tests use a fake. Nothing here calls YouTube, runs a workflow or
publishes a release.
"""

from __future__ import annotations

import datetime as _dt
import json
import math
import os
import re
import shlex
import subprocess
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Callable

from . import thumbnail as thumbs, workdir, ytcopy
from .characters import HOSTS
from .gate import ORIGIN_NAME, Limits, gate_command, recorded_window, sidecar
from .schema import load
from .shorts import chapter_starts

REPO_ENV = "MOTION_STUDIO_RELEASE_REPO"
GH_ENV = "MOTION_STUDIO_GH"
DEFAULT_REPO = "nghiep-pham-ecosys/lab-to-prod"
WORKFLOW = "youtube-upload.yml"
LIVE_TITLE = "youtube upload live"  # run titles: "<LIVE_TITLE> <tag>" for one batch, "<LIVE_TITLE> queue" for the queue
QUEUE = "queue"
ARTIFACT = "youtube-upload"  # artifacts: "youtube-upload-<tag>" (result.json), "youtube-upload-queue" (<tag>/result.json)
MAX_QUEUE_RUNS = 30  # queue runs to look into, newest first: one a day, artifacts are kept 30 days
MANIFEST = "manifest.json"
RESULT = "result.json"
LIVE_CHECK = "live_check"  # lab-to-prod's block in result.json; in upload.json the same blocks by batch tag
CHECK_FAILED_EXIT = 3  # finish-upload: the upload is recorded, but the live check failed on YouTube
STATE_BRANCH = "publish-state"  # lab-to-prod keeps published.json (post Shorts uploaded by publish.yml) there
DAILY_UPLOADS = 10  # uploads per Pacific day, as lab-to-prod's publish/youtube_dispatch.py (DAILY_UPLOADS)
VERSION = 1
# A result is from before a staging only when its uploads are older than ``staged_at`` by more than this: the two times
# come from two machines. A real upload is later (stage-upload takes the time before the files go to the draft).
CLOCK_SKEW = _dt.timedelta(minutes=15)
# YouTube's "AI use" (altered or synthetic content) setting of every item. Off (decided 2026-12-23, docs/voices.md):
# YouTube Help answer 14328491 needs no disclosure for one's own cloned voice or non-realistic animation. A video
# with AI-generated music would need it; no pipeline here makes music.
SYNTHETIC_MEDIA = False
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
VIDEO_ID_RE = re.compile(r"[A-Za-z0-9_-]{6,64}")
GATE_CHECKS = ("duration", "loudness", "black-frames", "subtitle-drift", "static-stretch", "camera-moves",
               "still-repeats", "fact-check")
MAX_ASSET_BYTES = 2 * 2**30  # GitHub release assets: under 2 GiB each
MAX_TITLE = 100  # characters
MAX_DESCRIPTION = 5000  # bytes
MAX_TAGS = 500  # characters, counting quotes around tags with spaces and the commas
MIN_CHAPTERS = 3  # YouTube shows chapters only with 3 or more, the first at 0:00, each at least 10 s
MIN_CHAPTER_S = 10
MAX_PLAYLIST_TITLE = 150  # characters (lab-to-prod checks the same limits)
MAX_PLAYLIST_DESCRIPTION = 5000  # bytes
PLAYLIST_PRIVACY = ("public", "unlisted", "private")
REPO_VOICES = Path(__file__).resolve().parents[2] / "voices.json"  # the checkout's voices.json, when there is one


class PublishError(RuntimeError):
    """Staging or finishing was refused; the message says why. Nothing was half-done on the remote side."""


class NoUploadYet(PublishError):
    """``fetch_result`` read the workflow runs and none has a complete result of the batch: it is not uploaded yet.
    Any other ``PublishError`` of ``fetch_result`` (gh failed, an artifact cannot be read) says nothing either way."""


# --- gh -------------------------------------------------------------------------------------------------------------


@dataclass
class Gh:
    """Runs ``gh`` (``$MOTION_STUDIO_GH`` names another binary). ``run`` is swapped for a fake in tests."""

    binary: str | None = None
    run: Callable[..., subprocess.CompletedProcess] = subprocess.run
    calls: list[list[str]] = field(default_factory=list)

    def __call__(self, args: list[str], check: bool = True) -> subprocess.CompletedProcess:
        cmd = [self.binary or os.environ.get(GH_ENV) or "gh", *args]
        self.calls.append(cmd)
        try:
            proc = self.run(cmd, capture_output=True, text=True, check=False, timeout=6 * 3600)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise PublishError(f"gh {args[0]} {args[1] if len(args) > 1 else ''} failed: {exc}") from exc
        if check and proc.returncode != 0:
            tail = "\n".join((proc.stderr or "").strip().splitlines()[-6:])
            raise PublishError(f"gh {' '.join(args[:2])} failed (exit {proc.returncode}): {tail}")
        return proc


def repo_name(repo: str | None = None) -> str:
    name = repo or os.environ.get(REPO_ENV, "").strip() or DEFAULT_REPO
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
        raise PublishError(f"repository {name!r} must look like owner/name")
    return name


# --- checks ---------------------------------------------------------------------------------------------------------


def parse_time(text: str, what: str = "publish time") -> _dt.datetime:
    try:
        when = _dt.datetime.fromisoformat(text)
    except (TypeError, ValueError) as exc:
        raise PublishError(f"{what} {text!r} is not an ISO 8601 time such as 2026-12-01T19:00:00+07:00") from exc
    if when.tzinfo is None:
        raise PublishError(f"{what} {text!r} needs a UTC offset, such as +07:00")
    return when


def topic_window(topic: Path | None) -> tuple[float, float] | None:
    """The duration window of a topic file's ``gate`` block (a lesson: 1200-1800 s), or None."""
    if topic is None:
        return None
    try:
        gate = json.loads(Path(topic).read_text(encoding="utf-8")).get("gate") or {}
    except (OSError, ValueError, AttributeError) as exc:
        raise PublishError(f"cannot read the topic file {topic}: {exc}") from exc
    if "min_s" not in gate and "max_s" not in gate:
        return None
    base = Limits()
    return float(gate.get("min_s", base.min_duration_s)), float(gate.get("max_s", base.max_duration_s))


def check_gate(video: Path, allow_limits: bool = False,
               window: tuple[float, float] | None = None, scenes: Path | None = None) -> dict[str, Any]:
    """The video's ``.gate.json`` must exist, be newer than the video, name it, and pass every check (fail closed).
    ``window`` is the duration window of the video's topic file: only those two limits may differ from the defaults.
    A refusal ends with the gate command to run (``scenes``: the scenes.json it names, default the job's own)."""
    report = sidecar(video, ".gate.json")
    command = gate_command(video, scenes, window)
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PublishError(f"no readable gate report {report.name} ({exc}); run the gate first: {command}") from exc
    problems = []
    if not isinstance(data, dict):
        raise PublishError(f"{report.name} is not a gate report; run the gate again: {command}")
    if Path(str(data.get("video", ""))).name != video.name:
        problems.append(f"it is the report of {data.get('video')!r}, not {video.name}")
    if report.stat().st_mtime < video.stat().st_mtime:
        problems.append("it is older than the video")
    checks = data.get("checks") if isinstance(data.get("checks"), list) else []
    passed = {c.get("name") for c in checks if isinstance(c, dict) and c.get("ok") is True}
    failed = [c.get("name") for c in checks if not (isinstance(c, dict) and c.get("ok") is True)]
    if data.get("ok") is not True or failed:
        problems.append(f"the gate failed ({', '.join(map(str, failed)) or 'ok is not true'})")
    missing = [name for name in GATE_CHECKS if name not in passed]
    if missing:
        problems.append(f"checks missing from the report: {', '.join(missing)}")
    expected = Limits() if window is None else Limits(min_duration_s=window[0], max_duration_s=window[1])
    if not allow_limits and data.get("limits") != asdict(expected):
        problems.append("the gate ran with changed limits; run it with the defaults "
                        "(--allow-gate-limits is for a test upload only)")
        if window is None and recorded_window(video.parent) not in (None, (expected.min_duration_s, expected.max_duration_s)):
            problems.append("the job's topic file sets its own gate window: pass it with --topic")
    if problems:
        raise PublishError(f"{video.name}: refused, nothing staged: {report.name}: " + "; ".join(problems)
                           + f"; fix the cause, then run the gate again: {command}")
    return data


def timestamp(seconds: float) -> str:
    """``75.4`` -> ``1:15``; ``3725`` -> ``1:02:05`` (YouTube chapter format)."""
    total = int(math.floor(seconds))
    h, rest = divmod(total, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def chapters(scenes_doc: dict[str, Any], timeline: dict[str, Any], lang: str, title: str) -> list[tuple[int, str]]:
    """Chapter starts in whole seconds, checked against YouTube's rules (raise PublishError when they fail)."""
    marks = [(int(math.floor(t)), name) for t, name in chapter_starts(scenes_doc, timeline, lang)]
    if not marks or marks[0][0] > 0:
        marks.insert(0, (0, title))  # YouTube needs the first chapter at 0:00
    duration = float(timeline["duration_s"])
    problems = []
    if len(marks) < MIN_CHAPTERS:
        problems.append(f"{len(marks)} chapter(s); YouTube shows chapters only from {MIN_CHAPTERS}")
    ends = [t for t, _ in marks[1:]] + [duration]
    for (start, name), end in zip(marks, ends):
        if end - start < MIN_CHAPTER_S:
            problems.append(f"chapter {name!r} at {timestamp(start)} is shorter than {MIN_CHAPTER_S} s")
    if problems:
        raise PublishError("chapters do not meet YouTube's rules: " + "; ".join(problems)
                           + " (set `chapter` on fewer, longer stretches of scenes in scenes.json)")
    return marks


def describe(text: str, marks: list[tuple[int, str]] | None, lang_title: str | None = None) -> str:
    text = text.strip()
    parts = [text]
    if lang_title:
        parts.append(f"From the video \"{lang_title}\".")
    if marks:
        parts.append("Chapters\n" + "\n".join(f"{timestamp(t)} {name}" for t, name in marks))
    return "\n\n".join(p for p in parts if p)


def youtube_block(scenes_doc: dict[str, Any], topic: Path | None = None) -> dict[str, Any]:
    """The ``youtube`` block of the scenes file, with the topic file's block over it field by field."""
    over = None
    if topic is not None:
        try:
            over = json.loads(Path(topic).read_text(encoding="utf-8")).get("youtube")
        except (OSError, ValueError, AttributeError) as exc:
            raise PublishError(f"cannot read the topic file {topic}: {exc}") from exc
    try:
        return ytcopy.clean(ytcopy.merge(scenes_doc.get("youtube"), over if isinstance(over, dict) else None))
    except ytcopy.CopyError as exc:
        raise PublishError(str(exc)) from exc


def video_description(doc: dict[str, Any], lang: str, marks: list[tuple[int, str]] | None,
                      playlist: str | None = None, copy: dict[str, Any] | None = None) -> str:
    """The long description in the template layout: the ``youtube`` block (``copy``, default: the scenes file's),
    the chapters, the voice credit of the voices that read the scenes, and the playlist line."""
    copy = youtube_block(doc) if copy is None else copy
    return ytcopy.long_description(copy, marks, doc["title"][lang].strip(), playlist,
                                   ytcopy.voice_credit(ytcopy.voices_used(doc, lang)))


def full_video_id(job: Path, video: Path) -> str | None:
    """The long video's YouTube id from ``<job>/upload.json``, when it was uploaded before its Shorts."""
    record = job / workdir.UPLOAD_RECORD
    if not record.is_file():
        return None
    data = read_json(record)
    for entry in data.get("files") or []:
        if isinstance(entry, dict) and entry.get("path") == video.name \
                and VIDEO_ID_RE.fullmatch(str(entry.get("remote_id", ""))):
            return str(entry["remote_id"])
    return None


def first_sentence(srt: Path) -> str:
    """The clip's subtitle cues joined up to the first sentence end (one cue is often only a few words)."""
    from .subtitles import parse_srt

    return ytcopy.first_sentence(c.text for c in parse_srt(srt.read_text(encoding="utf-8")))


def check_text(title: str, description: str, tags: list[str], what: str) -> None:
    problems = []
    if not title.strip() or len(title) > MAX_TITLE or re.search(r"[<>]", title):
        problems.append(f"title must be 1-{MAX_TITLE} characters without < or > (got {len(title)})")
    if len(description.encode("utf-8")) > MAX_DESCRIPTION or re.search(r"[<>]", description):
        problems.append(f"description must be at most {MAX_DESCRIPTION} bytes without < or >")
    length = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)
    if length > MAX_TAGS or any(not t.strip() or re.search(r"[<>,]", t) for t in tags):
        problems.append(f"tags must be words or phrases without < > or commas, {MAX_TAGS} characters in all")
    if problems:
        raise PublishError(f"{what}: " + "; ".join(problems))


def playlist_block(title: str, description: str = "", privacy: str = "public") -> dict[str, str]:
    """The manifest's ``playlist`` block, checked: ``{"title", "description", "privacy"}``."""
    problems = []
    if not isinstance(title, str) or not title.strip() or title != title.strip() or len(title) > MAX_PLAYLIST_TITLE \
            or re.search(r"[<>]", title):
        problems.append(f"title must be 1-{MAX_PLAYLIST_TITLE} characters without < or > or outer spaces")
    if not isinstance(description, str) or len(description.encode("utf-8")) > MAX_PLAYLIST_DESCRIPTION \
            or re.search(r"[<>]", description):
        problems.append(f"description must be at most {MAX_PLAYLIST_DESCRIPTION} bytes without < or >")
    if privacy not in PLAYLIST_PRIVACY:
        problems.append(f"privacy must be one of {', '.join(PLAYLIST_PRIVACY)}")
    if problems:
        raise PublishError(f"playlist {title!r}: " + "; ".join(problems))
    return {"title": title, "description": description, "privacy": privacy}


def _voices(path: Path | None) -> dict[str, Any] | None:
    from .pipeline import PipelineError, load_voices

    if path is None:
        return None
    try:
        return load_voices(path)
    except PipelineError as exc:
        raise PublishError(str(exc)) from exc


def _preset(voices: dict[str, Any] | None, name: str, where: str) -> dict[str, str]:
    presets = ((voices or {}).get("playlists") or {}).get("presets") or {}
    if name not in presets:
        raise PublishError(f"{where} names the playlist preset {name!r}, but the voices config has "
                           f"{', '.join(sorted(presets)) or 'no playlist presets'}")
    p = presets[name]
    return playlist_block(p["title"], p.get("description", ""), p.get("privacy", "public"))


def choose_playlist(lang: str, job: str, scenes_file: Path, title: str | None = None,
                    topic: Path | None = None) -> tuple[dict[str, str] | None, str]:
    """``(playlist block or None, where it came from)``. Order: ``title`` (``--playlist``), the topic file's
    ``playlist`` preset, the language's preset in the voices config. The voices config is the topic file's (its
    ``voices``, else the nearest voices.json), or else the nearest voices.json above the scenes file, or else the
    checkout's."""
    from .pipeline import PipelineError, _read_json, find_voices_config

    voices_path: Path | None = None
    choice = None
    if topic is not None:
        topic = Path(topic).resolve()
        try:
            doc = _read_json(topic, "topic.schema.json", "topic file")
        except PipelineError as exc:
            raise PublishError(str(exc)) from exc
        if doc["job"] != job:
            raise PublishError(f"{topic.name} is the topic file of job {doc['job']!r}, not {job!r}")
        voices_path = topic.parent / doc["voices"] if "voices" in doc else find_voices_config(topic.parent)
        choice = doc.get("playlist")
    if voices_path is None:
        voices_path = find_voices_config(Path(scenes_file).resolve().parent) \
            or (REPO_VOICES if REPO_VOICES.is_file() else None)
    if title is not None:
        title = title.strip()
        voices = _voices(voices_path) if voices_path else None
        for p in (((voices or {}).get("playlists") or {}).get("presets") or {}).values():
            if p["title"] == title:  # a preset's title: keep its description and privacy
                return playlist_block(title, p.get("description", ""), p.get("privacy", "public")), "--playlist"
        return playlist_block(title), "--playlist"
    voices = _voices(voices_path)
    if choice:
        return _preset(voices, choice, topic.name), f"preset {choice} of {topic.name}"
    name = (((voices or {}).get("playlists") or {}).get("by_language") or {}).get(lang)
    if name:
        return _preset(voices, name, f"playlists.by_language.{lang}"), f"default for {lang} ({name})"
    where = f"in {voices_path}" if voices_path else "(no voices.json found)"
    return None, f"no playlist for {lang} {where}"


def _asset(path: Path) -> Path:
    if not path.is_file():
        raise PublishError(f"{path} is missing")
    if not NAME_RE.fullmatch(path.name):
        raise PublishError(f"{path.name}: asset names must be letters, digits, '.', '_' or '-'")
    if path.stat().st_size >= MAX_ASSET_BYTES:
        raise PublishError(f"{path.name} is 2 GiB or more; a release asset must be smaller")
    return path


# --- stage ----------------------------------------------------------------------------------------------------------


@dataclass
class Staged:
    tag: str
    repo: str
    record: Path
    manifest: dict[str, Any]
    files: list[Path]
    count: DailyCount | None = None  # the day's uploads, when they were counted


def video_parts(video: Path) -> tuple[str, str]:
    """``<job>/<job>.<lang>.mp4`` -> ``(job, lang)``; anything else is refused."""
    m = re.fullmatch(r"(.+)\.([a-z]{2})\.mp4", video.name)
    if not m or video.name.endswith(".burned.mp4"):
        raise PublishError(f"{video.name}: pass the clean <job>.<lang>.mp4 (captions go up from the .srt)")
    job, lang = m.groups()
    if video.resolve().parent.name != job or not workdir.is_job(video.resolve().parent):
        raise PublishError(f"{video} is not in its job folder <work dir>/{job}/ (render without -o)")
    if not NAME_RE.fullmatch(job):
        raise PublishError(f"job name {job!r} must be letters, digits, '.', '_' or '-'")
    return job, lang


def short_items(job: Path, stem: str, lang: str, title: str, tags: list[str], when: _dt.datetime,
                every_days: float, doc: dict[str, Any] | None = None, timeline: dict[str, Any] | None = None,
                playlist: str | None = None, video_id: str | None = None,
                thin: list[str] | None = None,
                notes: list[str] | None = None) -> tuple[list[dict[str, Any]], list[Path]]:
    """One manifest item per clip of the Shorts report, in the Short layout. What a clip lacks (its title, its
    Vietnamese line) is added to ``thin``, what fell back to a default to ``notes``. A Short is never titled by a
    chapter name such as "Intro" or "Recap": the start of its first scene's narration stands in."""
    notes = notes if notes is not None else []
    report = job / workdir.SHORTS_DIR / f"{stem}.{lang}.shorts.json"
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PublishError(f"no readable Shorts report {report.name}: run `motion-studio shorts` first ({exc})") from exc
    clips = data.get("clips") or []
    if not clips or data.get("found") != data.get("wanted") or not all(c.get("loudness_ok") is True for c in clips):
        raise PublishError(f"{report.name}: the Shorts cut did not pass (fewer clips than wanted, or loudness off)")
    items, files = [], []
    for n, clip in enumerate(clips, 1):
        rel = str(clip.get("path", ""))
        mp4 = _asset(job / rel)
        srt = _asset(mp4.with_suffix(".srt"))
        if mp4.stat().st_mtime < (job / f"{stem}.{lang}.mp4").stat().st_mtime:
            raise PublishError(f"{rel} is older than the video: cut the Shorts again")
        own = ytcopy.short_fields(doc or {}, timeline, lang, clip)
        here, _ = ytcopy.clip_scenes(doc or {}, timeline, lang, clip)
        spoken = str(((here or {}).get("narration") or {}).get(lang, "")).strip()
        head = (own.get("title") or clip.get("chapter") or "").strip()
        if not head or ytcopy.is_generic(head):
            head = ytcopy.first_words(spoken) if spoken and not ytcopy.is_generic(spoken) else title
        short_title = f"{head[: MAX_TITLE - len(' #Shorts')]} #Shorts"
        if len(short_title) > ytcopy.MAX_SHORT_TITLE:
            notes.append(f"Short {rel}: the title {short_title!r} is {len(short_title)} characters; the template "
                         f"keeps it to {ytcopy.MAX_SHORT_TITLE}")
        if thin is not None:
            lacks = [what for what, ok in (("a title (Short: title | ...)", own.get("title")),
                                           ("a Vietnamese line (Short: ... | ... | line)", own.get("vi"))) if not ok]
            if lacks:
                thin.append(f"Short {rel}: {' and '.join(lacks)}")
        line = own.get("line")
        if not line:
            line = spoken or first_sentence(srt) or head
            notes.append(f"Short {rel}: no short_line; the description's first line is "
                         f"{'its first scene' if spoken else 'its first subtitle sentence'}: {line!r}")
        desc = ytcopy.short_description(line, title, video_id, playlist, own.get("vi"))
        check_text(short_title, desc, tags, rel)
        items.append({"key": mp4.name[: -len(".mp4")], "kind": "short", "path": rel, "video": mp4.name,
                      "captions": srt.name, "title": short_title, "description": desc, "tags": tags,
                      "language": lang, "publish_at": (when + _dt.timedelta(days=every_days * n)).isoformat(),
                      "synthetic_media": SYNTHETIC_MEDIA})
        files += [mp4, srt]
    return items, files


def video_script(job: Path) -> Path | None:
    """The talk or lesson file of a job: the sibling of its reviewed fact check (``factcheck.origin.json``), else the
    same file in this checkout's samples (the build's worktree may be gone)."""
    try:
        reviewed = Path(json.loads((job / ORIGIN_NAME).read_text(encoding="utf-8"))["reviewed"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    stem = reviewed.name.removesuffix(".factcheck.md")
    for folder in (reviewed.parent, HOSTS.parents[1] / reviewed.parent.name):
        for suffix in thumbs.SCRIPTS:
            if (folder / (stem + suffix)).is_file():
                return folder / (stem + suffix)
    return None


def no_thumbnail_message(video: Path) -> str:
    """Why a long video without a thumbnail is refused, with the command that draws one."""
    picture = video.resolve().with_name(video.name[: -len(".mp4")] + ".thumb.png")
    refused = f"refused, nothing staged: {video.name} has no thumbnail, so YouTube would pick a frame. "
    optout = " (--no-thumbnail stages it without one on purpose)"
    if picture.is_file():
        return f"{refused}Look at the one in the job folder and pass --thumbnail {shlex.quote(str(picture))}{optout}"
    script = video_script(picture.parent)
    source = shlex.quote(str(script)) if script else "SCRIPT.talk.md"
    return (f"{refused}Draw it, look at it, and stage again with --thumbnail {shlex.quote(str(picture))}{optout}:\n"
            f"     motion-studio thumbnail --from {source} --out {shlex.quote(str(picture))}")


def build(video: Path, scenes_file: Path, publish_at: str, text: str | None = None, tags: list[str] | None = None,
          shorts: bool = False, shorts_every_days: float = 1.0, allow_gate_limits: bool = False,
          now: _dt.datetime | None = None, playlist: str | None = None,
          topic: Path | None = None, allow_thin_description: bool = False, video_id: str | None = None,
          notes: list[str] | None = None, thumbnail: Path | None = None,
          no_thumbnail: bool = False) -> tuple[str, dict[str, Any], list[Path]]:
    """Check everything and build ``(tag, manifest, files)``; touches nothing outside this machine.
    ``playlist`` is a playlist title (``--playlist``), ``topic`` the video's topic file (see :func:`choose_playlist`).
    ``text`` (``--description-file``) replaces the built long description. A description that lacks a required part
    is refused unless ``allow_thin_description``; ``notes`` collects what fell back to a default. ``video_id`` is the
    long video's YouTube id for the Shorts' "Full video" line (default: ``<job>/upload.json``, else the title only).
    ``thumbnail`` is the long video's picture; without one it is refused unless ``no_thumbnail``."""
    video = Path(video)
    job_name, lang = video_parts(video)
    job = video.resolve().parent
    when = parse_time(publish_at)
    now = now or _dt.datetime.now(_dt.timezone.utc)
    if when <= now:
        raise PublishError(f"publish time {publish_at} is in the past")
    if video_id is not None and not VIDEO_ID_RE.fullmatch(video_id):
        raise PublishError(f"--video-id {video_id!r} is not a YouTube video id")
    check_gate(video, allow_gate_limits, topic_window(topic), scenes_file)
    scenes = load(scenes_file)
    if lang not in scenes.languages:
        raise PublishError(f"{scenes_file} has no {lang} narration")
    try:
        timeline = json.loads(sidecar(video, ".timeline.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PublishError(f"cannot read the render's timeline: {exc}") from exc
    title = scenes.doc["title"][lang].strip()
    tags = [t.strip() for t in (tags or []) if t.strip()]
    try:
        marks = chapters(scenes.doc, timeline, lang, title)
    except KeyError as exc:
        raise PublishError(f"the timeline does not match scenes.json: {exc}") from exc
    block_pl, _ = choose_playlist(lang, job_name, scenes_file, playlist, topic)
    playlist_title = block_pl["title"] if block_pl else None
    thin: list[str] = []
    notes = notes if notes is not None else []
    if text is not None:
        desc = describe(text, marks)
    else:
        copy = youtube_block(scenes.doc, topic)
        thin += [f"{video.name}: {what}" for what in ytcopy.missing(copy)]
        notes += [f"{video.name}: {what}" for what in ytcopy.thin_notes(copy)]
        desc = video_description(scenes.doc, lang, marks, playlist_title, copy)
    check_text(title, desc, tags, video.name)
    srt = _asset(sidecar(video, ".srt"))
    items = [{"key": f"{job_name}.{lang}", "kind": "video", "path": video.name, "video": video.name,
              "captions": srt.name, "title": title, "description": desc, "tags": tags, "language": lang,
              "publish_at": when.isoformat(), "synthetic_media": SYNTHETIC_MEDIA}]
    files = [_asset(job / video.name), srt]
    if thumbnail is not None:
        try:
            thumbs.check_image(thumbnail)
        except (thumbs.ThumbnailError, OSError) as exc:
            raise PublishError(f"thumbnail refused, nothing staged: {exc}") from exc
        files.append(_asset(Path(thumbnail)))
        items[0]["thumbnail"] = Path(thumbnail).name
    elif not no_thumbnail:
        raise PublishError(no_thumbnail_message(video))
    if shorts:
        more, more_files = short_items(job, job_name, lang, title, tags, when, shorts_every_days, scenes.doc,
                                       timeline, playlist_title, video_id or full_video_id(job, video), thin, notes)
        items += more
        files += more_files
    if thin:
        if not allow_thin_description:
            shorts_only = all(what.startswith("Short ") for what in thin)
            fix = ("Name each Short under the '## ' heading of its chapter in the talk file ('Short: title | one "
                   "sentence | Vietnamese line'; in an English lesson 'Short <part>: ...' in the header)"
                   if shorts_only else
                   "Add the fields to the talk or lesson file (Hook:, SummaryVI:, Links:, Sources:, Short:)")
            other = "" if text is not None or shorts_only else ", give --description-file"
            raise PublishError("refused, nothing staged: the description lacks " + "; ".join(thin)
                               + f". {fix} and build again (docs/youtube-description-template.md){other}, or pass "
                               "--allow-thin-description")
        notes += [f"thin description accepted: {what}" for what in thin]
    if block_pl:
        for item in items:  # the Shorts go to the same playlist as their video
            item["playlist"] = dict(block_pl)
    tag = f"yt-{job_name}-{lang}"
    return tag, {"version": VERSION, "tag": tag, "job": job_name, "items": items}, files


def _release(gh: Gh, tag: str, repo: str) -> dict[str, Any] | None:
    proc = gh(["release", "view", tag, "--repo", repo, "--json", "isDraft,assets"], check=False)
    if proc.returncode != 0:
        if "not found" in (proc.stderr or "").lower():
            return None
        raise PublishError(f"gh release view {tag} failed (exit {proc.returncode}): {(proc.stderr or '').strip()[-300:]}")
    try:
        return json.loads(proc.stdout)
    except ValueError as exc:
        raise PublishError(f"gh release view {tag} gave no JSON") from exc


# --- the day's upload count -----------------------------------------------------------------------------------------
# The channel takes about ten uploads a day; the day starts at midnight Pacific time. lab-to-prod's
# publish/youtube_dispatch.py refuses a dispatch past that limit; stage-upload counts with the same rule first, so a
# batch that cannot go up today is staged with tomorrow's times instead of missing its slot.


def pacific_tz() -> _dt.tzinfo:
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo("America/Los_Angeles")
    except Exception:  # noqa: BLE001 - no tz database: standard time is close enough for a count
        return _dt.timezone(_dt.timedelta(hours=-8))


def pacific_day(when: _dt.datetime) -> _dt.date:
    """The day YouTube counts uploads in: it resets at midnight Pacific time."""
    return when.astimezone(pacific_tz()).date()


def next_reset(now: _dt.datetime) -> _dt.datetime:
    """The next midnight Pacific time after ``now`` (an aware time), in UTC."""
    tz = pacific_tz()
    day = now.astimezone(tz).date() + _dt.timedelta(days=1)
    return _dt.datetime.combine(day, _dt.time(0), tzinfo=tz).astimezone(_dt.timezone.utc)


def _aware(value: Any) -> _dt.datetime | None:
    try:
        when = _dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return when if when.tzinfo else None


def uploaded_ids(results: list[dict[str, Any]], day: _dt.date) -> set[str]:
    """Ids of videos uploaded on a Pacific day, from result.json documents (as youtube_dispatch counts them)."""
    seen = set()
    for res in results:
        items = res.get("items") if isinstance(res, dict) else None
        for item in (items or {}).values() if isinstance(items, dict) else ():
            if not isinstance(item, dict) or not item.get("video_id"):
                continue
            when = _aware(item.get("uploaded_at"))
            if when and pacific_day(when) == day:
                seen.add(str(item["video_id"]))
    return seen


def state_ids(state: dict[str, Any], day: _dt.date) -> set[str]:
    """Ids of videos that lab-to-prod's published.json records as uploaded on a Pacific day (post Shorts)."""
    seen = set()
    for key, channels in state.items():
        rec = channels.get("youtube") if isinstance(channels, dict) else None
        if not isinstance(rec, dict):
            continue
        when = _aware(rec.get("at"))
        if when and pacific_day(when) == day:
            seen.add(str(rec.get("id") or rec.get("url") or f"post:{key}"))
    return seen


def waiting_batches(root: Path, skip: set[str], day: _dt.date) -> dict[str, int]:
    """Batches staged in the work dir on the Pacific ``day`` that have no upload record yet: tag -> items. Left out:
    tags in ``skip`` (the batch being staged, and batches that a result of today already shows as uploaded), batches
    staged on another day (an old unfinished batch is not today's upload), and batches staged with
    ``--no-daily-count`` (they go up after the reset)."""
    out: dict[str, int] = {}
    for folder in workdir.jobs(root):
        finished = set()
        try:
            record = json.loads((folder / workdir.UPLOAD_RECORD).read_text(encoding="utf-8"))
            finished = {str(e.get("release")) for e in record.get("files") or [] if isinstance(e, dict)}
        except (OSError, ValueError, AttributeError):
            pass
        for path in sorted(folder.glob("*.staged.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                tag, items = data["tag"], data["manifest"]["items"]
            except (OSError, ValueError, KeyError, TypeError):
                continue
            when = _aware(data.get("staged_at"))
            if not isinstance(tag, str) or tag in skip or tag in finished or not isinstance(items, list) \
                    or data.get("daily_count") is False or when is None or pacific_day(when) != day:
                continue
            out[tag] = len([i for i in items if isinstance(i, dict)])
    return out


@dataclass
class DailyCount:
    """Uploads of one Pacific day: done (on YouTube), waiting (staged here, not uploaded yet) and this batch."""

    day: _dt.date
    done: int
    waiting: dict[str, int]
    batch: int
    limit: int
    reset: _dt.datetime  # the next midnight Pacific, UTC
    notes: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return self.done + sum(self.waiting.values()) + self.batch

    @property
    def over(self) -> bool:
        return self.total > self.limit

    def reset_text(self, tz: _dt.tzinfo | None = None, now: _dt.datetime | None = None) -> str:
        local = self.reset.astimezone(tz) if tz else self.reset
        text = f"midnight Pacific time ({local.isoformat(timespec='minutes')})"
        if now is not None:
            mins = max(0, int((self.reset - now).total_seconds() // 60))
            text = text[:-1] + f", in {mins // 60} h {mins % 60:02d} min)"
        return text

    def line(self, tz: _dt.tzinfo | None = None, now: _dt.datetime | None = None) -> str:
        wait = sum(self.waiting.values())
        low = " (it may be low: see the NOTE lines)" if self.notes else ""
        return (f"uploads on {self.day} (Pacific): {self.done} done + {wait} staged and waiting + {self.batch} in "
                f"this batch = {self.total} of {self.limit}{low}; the count resets at {self.reset_text(tz, now)}")


NO_ARTIFACTS = ("no valid artifacts", "no artifact")  # what gh says for a run without (the named) artifacts


def _results_since(gh: Gh, repo: str, since: _dt.date, notes: list[str]) -> list[dict[str, Any]]:
    """result.json of every youtube-upload run created on or after ``since`` (UTC), from their artifacts. A run
    whose artifacts cannot be downloaded for another reason than having none adds a line to ``notes``."""
    proc = gh(["run", "list", "--repo", repo, "--workflow", WORKFLOW, "--limit", "50", "--created",
               f">={since.isoformat()}", "--json", "databaseId,status,createdAt"])
    try:
        runs = json.loads(proc.stdout or "[]")
    except ValueError as exc:
        raise PublishError("gh run list gave no JSON") from exc
    out = []
    for run in runs if isinstance(runs, list) else []:
        rid = str(run.get("databaseId", "")) if isinstance(run, dict) else ""
        created = _aware(run.get("createdAt")) if isinstance(run, dict) else None
        if not rid.isdigit() or (created and created.date() < since):
            continue
        with tempfile.TemporaryDirectory(prefix="motion-studio-count-") as tmp:
            got = gh(["run", "download", rid, "--repo", repo, "--dir", tmp], check=False)
            if got.returncode != 0:
                err = (got.stderr or "").strip()
                if not any(text in err.lower() for text in NO_ARTIFACTS):  # else: a dry run, nothing uploaded
                    last = err.splitlines()[-1] if err else f"exit {got.returncode}"
                    notes.append(f"cannot download the artifacts of youtube-upload run {rid} ({last}): its uploads "
                                 "are not counted")
                continue
            for path in sorted(Path(tmp).rglob(RESULT)):
                try:
                    doc = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if isinstance(doc, dict):
                    out.append(doc)
    return out


def _state(gh: Gh, repo: str) -> dict[str, Any] | None:
    """published.json on lab-to-prod's state branch; None when it cannot be read."""
    proc = gh(["api", "-H", "Accept: application/vnd.github.raw+json",
               f"repos/{repo}/contents/published.json?ref={STATE_BRANCH}"], check=False)
    if proc.returncode != 0:
        return None
    try:
        data = json.loads(proc.stdout or "{}")
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def daily_count(gh: Gh, repo: str, manifest: dict[str, Any], now: _dt.datetime | None = None,
                limit: int = DAILY_UPLOADS, root: Path | None = None) -> DailyCount:
    """Count the uploads of the current Pacific day the way lab-to-prod's youtube_dispatch.py does (result.json of
    the day's youtube-upload runs plus the ``youtube`` records of published.json, each video once), plus the batches
    staged in the work dir that are not uploaded yet, plus this batch. Read-only: only ``gh run list``, ``gh run
    download`` and ``gh api``."""
    now = now or _dt.datetime.now(_dt.timezone.utc)
    day = pacific_day(now)
    notes: list[str] = []
    try:  # created dates are UTC; Pacific is 7-8 h behind, so the runs of the day before are read too
        results = _results_since(gh, repo, day - _dt.timedelta(days=1), notes)
    except PublishError as exc:
        raise PublishError(f"refused, nothing staged: cannot count today's uploads ({exc}). Run it again when gh "
                           "works, or pass --no-daily-count when this batch goes up after the reset at midnight "
                           "Pacific time (lab-to-prod's publish.youtube_dispatch counts again before the upload)") \
            from exc
    state = _state(gh, repo)
    if state is None:
        notes.append(f"cannot read published.json on {STATE_BRANCH} of {repo}: post Shorts uploaded today are not "
                     "counted")
    done = len(uploaded_ids(results, day) | state_ids(state or {}, day))
    seen = {str(r.get("tag")) for r in results if r.get("tag")}
    root = Path(root) if root is not None else workdir.work_dir()
    waiting = waiting_batches(root, seen | {str(manifest.get("tag"))}, day)
    batch = len([i for i in manifest.get("items") or [] if isinstance(i, dict)])
    return DailyCount(day, done, waiting, batch, limit, next_reset(now), notes)


def over_limit_message(count: DailyCount, tz: _dt.tzinfo | None = None, now: _dt.datetime | None = None) -> str:
    wait = ""
    if count.waiting:
        wait = (" Staged and waiting: " + ", ".join(f"{t} ({n})" for t, n in sorted(count.waiting.items()))
                + " (run finish-upload on any that went up already).")
    return (f"refused, nothing staged: {count.line(tz, now)}, over the channel's {count.limit} uploads a day.{wait} "
            "Stage after the reset, or pass --no-daily-count when this batch goes up after the reset (lab-to-prod's "
            "publish.youtube_dispatch counts again before the upload)")


def stage(video: Path, scenes_file: Path, publish_at: str, gh: Gh | None = None, repo: str | None = None,
          text: str | None = None, tags: list[str] | None = None, shorts: bool = False, shorts_every_days: float = 1.0,
          allow_gate_limits: bool = False, now: _dt.datetime | None = None, playlist: str | None = None,
          topic: Path | None = None, allow_thin_description: bool = False, video_id: str | None = None,
          notes: list[str] | None = None, thumbnail: Path | None = None, count: bool = True,
          daily_limit: int = DAILY_UPLOADS, no_thumbnail: bool = False) -> Staged:
    """Build the manifest, count the day's uploads (``count``; refused past ``daily_limit``), then put the batch on a
    draft release; write ``<job>.<lang>.staged.json`` on success."""
    gh = gh or Gh()
    repo = repo_name(repo)
    tag, manifest, files = build(video, scenes_file, publish_at, text, tags, shorts, shorts_every_days,
                                 allow_gate_limits, now, playlist, topic, allow_thin_description, video_id, notes,
                                 thumbnail, no_thumbnail)
    job = Path(video).resolve().parent
    counted = None
    at = now or _dt.datetime.now(_dt.timezone.utc)
    if count:
        counted = daily_count(gh, repo, manifest, at, daily_limit, root=job.parent)
        if notes is not None:
            notes.extend(counted.notes)
        if counted.over:
            raise PublishError(over_limit_message(counted, parse_time(publish_at).tzinfo, at))
    with workdir.active_job(job):  # the cap or a cleanup must not delete the files while they go up
        release = _release(gh, tag, repo)
        if release is None:
            gh(["release", "create", tag, "--repo", repo, "--draft", "--title", f"youtube {tag} (draft, not public)",
                "--notes", "Staged by motion-studio for the youtube-upload workflow. A draft: not public. "
                           "Deleted after the upload."])
            release = _release(gh, tag, repo)
        if not release or release.get("isDraft") is not True:
            raise PublishError(f"release {tag} in {repo} is not a draft; refusing to put videos on it")
        names = {a.get("name") for a in release.get("assets") or [] if isinstance(a, dict)}
        if RESULT in names:
            raise PublishError(f"release {tag} holds {RESULT}: an upload of it has started. Run the workflow again "
                               "to finish it, or delete the draft to start over")
        with tempfile.TemporaryDirectory(dir=job, prefix=".stage-") as tmp:
            mf = Path(tmp) / MANIFEST
            mf.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            gh(["release", "upload", tag, *map(str, files), "--repo", repo, "--clobber"])
            gh(["release", "upload", tag, str(mf), "--repo", repo, "--clobber"])  # last: the batch is whole now
    stem = Path(video).name[: -len(".mp4")]
    record = job / f"{stem}.staged.json"
    data = {"version": VERSION, "status": "staged", "repo": repo, "tag": tag, "workflow": WORKFLOW,
            "staged_at": at.astimezone(_dt.timezone.utc).isoformat(timespec="seconds"), "daily_count": count,
            "manifest": manifest}
    _write_json(record, data)
    return Staged(tag, repo, record, manifest, files, counted)


# --- finish ---------------------------------------------------------------------------------------------------------


def _write_json(path: Path, data: dict[str, Any]) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def read_staged(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PublishError(f"cannot read {path}: {exc}") from exc
    manifest = data.get("manifest") if isinstance(data, dict) else None
    if not isinstance(manifest, dict) or data.get("version") != VERSION or not isinstance(data.get("tag"), str) \
            or manifest.get("tag") != data["tag"] or not isinstance(manifest.get("items"), list):
        raise PublishError(f"{path} is not a staging record of motion-studio")
    if manifest.get("job") != Path(path).resolve().parent.name:
        raise PublishError(f"{path} belongs to job {manifest.get('job')!r}, not the folder it is in")
    return data


def _has_none(error: str) -> bool:
    """True when gh says the run has no such artifact; False for any other failure (network, sign-in)."""
    return any(text in error.lower() for text in NO_ARTIFACTS)


def _download(gh: Gh, repo: str, run_id: str, artifact: str, into: Path) -> str | None:
    """Download one artifact of a run into ``into``; the error text when gh cannot (for example no such artifact)."""
    into.mkdir(parents=True, exist_ok=True)
    proc = gh(["run", "download", str(run_id), "--repo", repo, "--name", artifact, "--dir", str(into)], check=False)
    if proc.returncode == 0:
        return None
    lines = (proc.stderr or "").strip().splitlines()
    return lines[-1] if lines else f"exit {proc.returncode}"


def before_staging(times: list[Any], staged_at: Any) -> bool:
    """True when every upload time is older than ``staged_at`` (less :data:`CLOCK_SKEW`): the videos are from an
    earlier staging under the same tag. False when a time is missing or has no offset, since nobody can tell then."""
    staged, whens = _aware(staged_at), [_aware(t) for t in times]
    return staged is not None and bool(whens) and all(w is not None and w < staged - CLOCK_SKEW for w in whens)


def _is_old(result: dict[str, Any], staged_at: Any) -> bool:
    items = result.get("items")
    return isinstance(items, dict) and before_staging(
        [i.get("uploaded_at") if isinstance(i, dict) else None for i in items.values()], staged_at)


def fetch_result(gh: Gh, repo: str, tag: str, run_id: str | None = None, staged_at: Any = None) -> dict[str, Any]:
    """``result.json`` of ``tag`` from the newest live run of the workflow that has it.

    A tag run (``youtube upload live <tag>``) has ``result.json`` in its artifact ``youtube-upload-<tag>``. A green
    one counts. One that did not end green counts only when its result is ``complete``: a failed live check turns a
    run red although every item is up. Without an artifact, or incomplete, the search goes on.

    A queue run (``youtube upload live queue``) counts whatever its conclusion, because another batch can turn it red:
    its artifact ``youtube-upload-queue`` holds ``<tag>/result.json`` for every batch, and the one of ``tag`` is taken
    only when it is there and ``complete``. Runs are tried newest first, so a newer tag run wins over an older queue
    run and the other way round.

    A result whose uploads are all from before ``staged_at`` (the staging record's time, see :func:`before_staging`)
    belongs to an earlier staging under the same tag: it is noted and ignored.

    When gh cannot download an artifact for another reason than having none, this raises: the caller must not take
    "cannot tell" for "not uploaded" (:class:`NoUploadYet`) and dispatch the batch again.

    ``run_id`` names the run: its tag artifact, else the queue artifact's ``<tag>/result.json``.
    """
    if not NAME_RE.fullmatch(tag):
        raise PublishError(f"bad tag {tag!r}")
    with tempfile.TemporaryDirectory(prefix="motion-studio-result-") as tmp:
        if run_id is not None:
            result = _result_of_run(gh, repo, tag, str(run_id), Path(tmp))
            if _is_old(result, staged_at):
                raise PublishError(f"run {run_id} uploaded {tag} before it was staged at {staged_at}: its videos are "
                                   "from an earlier staging; nothing recorded")
            return result
        proc = gh(["run", "list", "--repo", repo, "--workflow", WORKFLOW, "--limit", "100",
                   "--json", "databaseId,displayTitle,status,conclusion"])
        try:
            runs = json.loads(proc.stdout)
        except ValueError as exc:
            raise PublishError("gh run list gave no JSON") from exc
        if not isinstance(runs, list):
            raise PublishError("gh run list gave no list of runs")
        title, queue = f"{LIVE_TITLE} {tag}", f"{LIVE_TITLE} {QUEUE}"
        done = [r for r in runs if isinstance(r, dict) and r.get("status") == "completed"
                and r.get("displayTitle") in (title, queue) and str(r.get("databaseId", "")).isdigit()]
        done.sort(key=lambda r: int(r["databaseId"]), reverse=True)  # newest first
        notes: list[str] = []
        queue_tried = 0
        for run in done:
            rid = str(run["databaseId"])
            if run["displayTitle"] == title:
                green, ended = run.get("conclusion") == "success", f"tag run {rid} ended {run.get('conclusion')}"
                error = _download(gh, repo, rid, f"{ARTIFACT}-{tag}", Path(tmp) / rid)
                path = Path(tmp) / rid / RESULT
                if green and error is not None:
                    raise PublishError(f"run {rid} uploaded {tag} but its artifact cannot be read: {error}")
                if error is not None and not _has_none(error):
                    raise PublishError(f"{ended} and its artifact cannot be downloaded: {error}")
                if not green and (error is not None or not path.is_file()):
                    notes.append(f"{ended} without a result")
                    continue
                result = read_json(path)
                if _is_old(result, staged_at):
                    notes.append(f"tag run {rid} is from before the staging")
                    continue
                if green or result.get("complete") is True:
                    return result
                notes.append(f"{ended} and left {tag} incomplete")
                continue
            if queue_tried >= MAX_QUEUE_RUNS:
                continue
            queue_tried += 1
            error = _download(gh, repo, rid, f"{ARTIFACT}-{QUEUE}", Path(tmp) / rid)
            if error is not None:
                if not _has_none(error):
                    raise PublishError(f"the artifact of queue run {rid} cannot be downloaded: {error}")
                notes.append(f"queue run {rid} has no {ARTIFACT}-{QUEUE}")
                continue
            path = Path(tmp) / rid / tag / RESULT
            if not path.is_file():
                notes.append(f"queue run {rid} has no result for {tag}")
                continue
            result = read_json(path)
            if _is_old(result, staged_at):
                notes.append(f"queue run {rid} is from before the staging")
                continue
            if result.get("complete") is True:
                return result
            notes.append(f"queue run {rid} left {tag} incomplete")
        state = "; ".join(notes[:4]) if notes else "no finished live run"
        raise NoUploadYet(f"no successful upload of {tag} yet ({state}); run the workflow with live=true")


def _result_of_run(gh: Gh, repo: str, tag: str, run_id: str, tmp: Path) -> dict[str, Any]:
    """``--run``: the run's ``youtube-upload-<tag>``, else ``<tag>/result.json`` of its ``youtube-upload-queue``."""
    own = _download(gh, repo, run_id, f"{ARTIFACT}-{tag}", tmp / "tag")
    if own is None:
        return read_json(tmp / "tag" / RESULT)
    queued = _download(gh, repo, run_id, f"{ARTIFACT}-{QUEUE}", tmp / QUEUE)
    if queued is not None:
        raise PublishError(f"run {run_id} has neither {ARTIFACT}-{tag} ({own}) nor {ARTIFACT}-{QUEUE} ({queued})")
    path = tmp / QUEUE / tag / RESULT
    if not path.is_file():
        raise PublishError(f"run {run_id} is a queue run without a result for {tag}")
    return read_json(path)


def read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PublishError(f"cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise PublishError(f"{path} is not a JSON object")
    return data


def uploaded_files(staged: dict[str, Any], result: dict[str, Any]) -> list[dict[str, Any]]:
    """Check the workflow's result against the staged manifest; one upload-record entry per item."""
    manifest = staged["manifest"]
    if result.get("tag") != staged["tag"] or result.get("job") != manifest["job"]:
        raise PublishError(f"the result is for {result.get('tag')!r} of job {result.get('job')!r}, "
                           f"not {staged['tag']!r} of {manifest['job']!r}")
    if result.get("complete") is not True:
        raise PublishError(f"the upload of {staged['tag']} is not complete; run the workflow again")
    got = result.get("items") if isinstance(result.get("items"), dict) else {}
    out, problems = [], []
    for item in manifest["items"]:
        entry = got.get(item["key"])
        vid = entry.get("video_id") if isinstance(entry, dict) else None
        if not isinstance(vid, str) or not VIDEO_ID_RE.fullmatch(vid):
            problems.append(f"{item['key']} has no video id")
            continue
        if entry.get("path") != item["path"]:
            problems.append(f"{item['key']} came back for {entry.get('path')!r}, staged as {item['path']!r}")
            continue
        rel = PurePosixPath(item["path"])
        if rel.is_absolute() or ".." in rel.parts:
            problems.append(f"{item['key']}: bad path {item['path']!r}")
            continue
        out.append({"path": item["path"], "remote_id": vid, "platform": "youtube", "url": entry.get("url"),
                    "publish_at": entry.get("publish_at"), "captions": entry.get("captions"), "release": staged["tag"],
                    "uploaded_at": entry.get("uploaded_at")})
    if problems:
        raise PublishError("the result does not match the staged batch: " + "; ".join(problems))
    return out


def write_record(job: Path, files: list[dict[str, Any]], tag: str | None = None,
                 live_check: dict[str, Any] | None = None) -> Path:
    """Write ``<job>/upload.json`` (version 1, status uploaded), keeping the entries of earlier uploads of the job.
    ``live_check`` goes under ``live_check.<tag>``, so the batches of one job stay apart. What an earlier run recorded
    for the same videos stays when there is no new block, and a ``failed`` one also when the new block is only
    ``not_checked``: that says nothing about the correction."""
    record = job / workdir.UPLOAD_RECORD
    data: dict[str, Any] = {"version": workdir.UPLOAD_RECORD_VERSION, "status": "uploaded", "job": job.name, "files": []}
    if record.exists():
        old = read_json(record)
        if old.get("version") != workdir.UPLOAD_RECORD_VERSION or old.get("job") != job.name \
                or not isinstance(old.get("files"), list):
            raise PublishError(f"{record} exists but is not an upload record of {job.name}; nothing written")
        data = {**old, "status": "uploaded"}
    by_path = {e["path"]: e for e in data["files"] if isinstance(e, dict) and isinstance(e.get("path"), str)}
    for entry in files:
        by_path[entry["path"]] = entry
    data["files"] = sorted(by_path.values(), key=lambda e: e["path"])
    if tag:
        checks = dict(data[LIVE_CHECK]) if isinstance(data.get(LIVE_CHECK), dict) else {}
        last = checks.pop(tag, None)
        if not _same_videos(last, files):
            last = None
        if live_check is None or (live_check.get("status") == "not_checked" and last and last.get("status") == "failed"):
            live_check = last
        if live_check is not None:
            checks[tag] = live_check
        if checks or LIVE_CHECK in data:
            data[LIVE_CHECK] = checks
    _write_json(record, data)
    return record


def _same_videos(block: Any, files: list[dict[str, Any]]) -> bool:
    """False for a live check of other videos than ``files``: the batch was staged and uploaded again."""
    if not isinstance(block, dict):
        return False
    items = block.get("items") if isinstance(block.get("items"), dict) else {}
    ids = {i.get("video_id") for i in items.values() if isinstance(i, dict)}
    return ids <= {f.get("remote_id") for f in files}


def recorded_check(job: Path, tag: str) -> dict[str, Any] | None:
    """The live check of batch ``tag`` in ``<job>/upload.json``; None when there is none."""
    try:
        checks = read_json(Path(job) / workdir.UPLOAD_RECORD).get(LIVE_CHECK)
    except PublishError:
        return None
    block = checks.get(tag) if isinstance(checks, dict) else None
    return block if isinstance(block, dict) else None


def _texts(value: Any) -> list[str]:
    return [" ".join(str(v).split()) for v in value] if isinstance(value, list) else []


def check_lines(staged: dict[str, Any], block: dict[str, Any] | None) -> list[str]:
    """What the live check of a batch says: one line for the batch, then one for each item with a problem or a
    warning, or that is not checked to the end."""
    tag = staged["tag"]
    if block is None:
        return [f"NOTE live check of {tag}: none in the result (not checked against YouTube)"]
    status = str(block.get("status"))
    items = {str(k): v for k, v in block["items"].items() if isinstance(v, dict)} \
        if isinstance(block.get("items"), dict) else {}
    mark = {"passed": "OK  ", "failed": "FAIL"}.get(status, "NOTE")
    error = f": {' '.join(str(block['error']).split())}" if block.get("error") else ""
    out = [f"{mark} live check of {tag}: {status}{error} ({len(items)} item(s), {block.get('checked_at') or 'no time'})"]
    for key, item in sorted(items.items()):
        problems, warnings = _texts(item.get("problems")), _texts(item.get("warnings"))
        if item.get("status") != "passed" or problems or warnings:
            out.append(f"     {key} ({item.get('video_id')}) {item.get('status')}: "
                       + ("; ".join(problems + [f"warning: {w}" for w in warnings]) or "no details"))
    if status == "failed":
        repo = repo_name(staged.get("repo"))
        out.append("     the videos are up: correct them on YouTube, do not stage the batch again; after the next "
                   "youtube-upload run has checked it, run finish-upload again")
        out.append(f"     the draft release normally still has the files (video, SRT, thumbnail): gh release download "
                   f"{tag} --repo {repo}; when it is gone, no run checks again: see \"Draft gone\" in docs/spec.md")
    return out


@dataclass
class Finished:
    record: Path
    files: list[dict[str, Any]]
    cleaned: workdir.CleanResult | None = None
    waiting: list[str] = field(default_factory=list)  # finished videos of the job not uploaded yet
    note: str | None = None
    check: dict[str, Any] | None = None  # the batch's live_check block in the record
    check_lines: list[str] = field(default_factory=list)

    @property
    def check_failed(self) -> bool:
        return self.check is not None and self.check.get("status") == "failed"


def finish(staged_path: Path, gh: Gh | None = None, result_file: Path | None = None, run_id: str | None = None,
           clean: bool = True, root: Path | None = None, copy_to: str | None = None) -> Finished:
    gh = gh or Gh()
    staged_path = Path(staged_path)
    staged = read_staged(staged_path)
    result = read_json(result_file) if result_file else \
        fetch_result(gh, repo_name(staged.get("repo")), staged["tag"], run_id, staged.get("staged_at"))
    files = uploaded_files(staged, result)
    job = staged_path.resolve().parent
    block = result.get(LIVE_CHECK)
    record = write_record(job, files, staged["tag"], block if isinstance(block, dict) else None)
    out = Finished(record, files, check=recorded_check(job, staged["tag"]))
    out.check_lines = check_lines(staged, out.check)
    if out.check_failed and isinstance(block, dict) and block.get("status") == "not_checked":
        why = " ".join(str(block.get("error") or "no reason given").split())
        out.check_lines.append(f"NOTE the newest run did not check {staged['tag']} ({why}): the failed check above is "
                               "from an earlier run and stays recorded")
    if not clean:
        out.note = "cleanup skipped (--no-clean)"
        return out
    root = Path(root) if root is not None else workdir.work_dir()
    if job.parent != root.resolve():
        out.note = f"{job} is not in the work dir {root}; nothing deleted"
        return out
    named = {e["path"] for e in read_json(record)["files"] if isinstance(e, dict)}
    out.waiting = [rel for rel in workdir.final_videos(job) if rel not in named and workdir._twin(rel) not in named]
    if out.waiting:
        out.note = "videos kept until they are uploaded too: " + ", ".join(out.waiting)
        return out
    if not workdir.final_videos(job):  # the size cap stripped the job before, or an earlier finish-upload cleaned it
        out.note = "no finished video is left in the job; nothing to clean"
        return out
    try:
        out.cleaned = workdir.clean_after_upload(record, root, copy_to=copy_to)
    except workdir.WorkDirError as exc:  # the upload and its check are recorded: do not lose what the check said
        raise PublishError("\n".join([str(exc), *out.check_lines])) from exc
    return out
