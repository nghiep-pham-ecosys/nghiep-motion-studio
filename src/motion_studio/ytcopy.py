"""The YouTube copy of a video: the fields its description and Short titles come from, and the two layouts of the
channel template (``docs/youtube-description-template.md``).

A lesson file, a talk file or a study lesson carries the fields as header lines (before its first section)::

    Hook: one or two sentences, first person, with a number from the video.
    Bullets:
    - one thing the video shows
    - another one
    SummaryVI: two to four Vietnamese sentences, the same numbers.
    Links:
    - Blog note: https://...
    Sources:
    - How AWS WAF works: https://...
    Credits:
    - Based on ..., licensed CC BY-SA 4.0 (https://...).

``Bullets``, ``Links``, ``Sources`` and ``Credits`` take ``- item`` lines under them (or ``a | b`` on the same line);
``Hook`` and ``SummaryVI`` may wrap onto the next lines, up to a blank line. A Short is named by
``Short: title | one sentence | Vietnamese line`` (the last two are optional): inside a talk section for the Short
that starts at that chapter, or ``Short <part>: ...`` in the header of an English lesson (``Short words: ...``).

The builders store the fields as the ``youtube`` block of scenes.json, and the Short fields as ``short_title``,
``short_line`` and ``short_vi`` on the scene that starts the chapter. ``stage-upload`` builds the description from
them (:func:`long_description`, :func:`short_description`) and refuses a description that lacks the hook, the
Vietnamese block or the Links/Sources block (:func:`missing`) unless told to accept it. There is no "made with AI"
paragraph: the disclosure is YouTube's altered or synthetic content setting (decided 2026-12-11).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable

KEYS = {"Hook": "hook", "Bullets": "bullets", "SummaryVI": "summary_vi", "Links": "links", "Sources": "sources",
        "Credits": "credits"}
LISTS = ("bullets", "links", "sources", "credits")
ORDER = ("hook", "bullets", "summary_vi", "links", "sources", "credits")
VOICE_MODELS = {  # the open models behind the voices (docs/voices.md)
    "kokoro": "Kokoro-82M (Apache-2.0)",
    "clone-en": "Chatterbox (MIT), cloned from my own voice",
    "vieneu": "VieNeu-TTS (Apache-2.0)",
    "clone": "VieNeu-TTS (Apache-2.0), cloned from my own voice",
}
SAMPLES_URL = "https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/tree/main/samples/"
VIDEO_URL = "https://youtu.be/"
MAX_BULLETS = 5  # fallback bullets taken from the chapter names
LIMITS = {"bullets": 8, "links": 12, "sources": 12, "credits": 6}  # items per list (the scenes and topic schemas)
MAX_TEXT = 1200  # characters per field or item
_KEY = re.compile(r"^(Hook|Bullets|SummaryVI|Links|Sources|Credits)\s*:\s*(.*)$")
_SHORT = re.compile(r"^Short(?:\s+([a-z0-9][a-z0-9-]*))?\s*:\s*(.+)$")
_OTHER = re.compile(r"^[A-Z][A-Za-z]*\s*:(\s|$)")
_URL = re.compile(r"https?://[^\s,;)·]+")
_LABEL = re.compile(r"^(Sources?|Slides|Readings?)\s*:\s*(.*)$")


class CopyError(ValueError):
    """A copy field is written wrong; the message names the line."""


def parse_short(value: str, where: str) -> dict[str, str]:
    """``title | one sentence | Vietnamese line`` -> ``{"title", "line"?, "vi"?}``."""
    parts = [p.strip() for p in value.split("|")]
    if not parts[0] or len(parts) > 3:
        raise CopyError(f"{where}: write 'Short: title | one sentence | Vietnamese line' (the last two optional)")
    out = {"title": re.sub(r"\s*#Shorts\s*$", "", parts[0], flags=re.I)}
    for key, value in zip(("line", "vi"), parts[1:]):
        if value:
            out[key] = value
    return out


class FieldReader:
    """Reads the copy fields from header lines, one line at a time. ``feed`` returns False for a line that is not
    one of them (the caller handles it)."""

    def __init__(self, where: str = "header") -> None:
        self.where = where
        self.fields: dict[str, Any] = {}
        self.shorts: dict[str | None, dict[str, str]] = {}  # part key (None in a talk section) -> short fields
        self.current: str | None = None

    def feed(self, raw: str, lineno: int = 0) -> bool:
        line = raw.strip()
        where = f"{self.where} line {lineno}" if lineno else self.where
        if not line:
            self.current = None
            return False
        if m := _KEY.match(line):
            key, value = KEYS[m.group(1)], m.group(2).strip()
            if key in LISTS:
                self.fields[key] = [x.strip() for x in value.split("|") if x.strip()] if value else []
            else:
                self.fields[key] = value
            self.current = key
            return True
        if m := _SHORT.match(line):
            self.shorts[m.group(1)] = parse_short(m.group(2), where)
            self.current = None
            return True
        if _OTHER.match(line) or line.startswith(("#", "[", "<!--", "|", ">")):  # another key, a heading ...
            self.current = None
            return False
        if self.current in LISTS and re.match(r"^[-*]\s+\S", line):
            self.fields[self.current].append(re.sub(r"^[-*]\s+", "", line).strip())
            return True
        if self.current in ("hook", "summary_vi"):
            self.fields[self.current] = (self.fields[self.current] + " " + line).strip()
            return True
        return False

    def block(self) -> dict[str, Any]:
        return clean(self.fields, self.where)


def clean(fields: dict[str, Any], where: str = "copy") -> dict[str, Any]:
    """The non-empty fields in template order; every Links and Sources line must carry a URL."""
    out: dict[str, Any] = {}
    for key in ORDER:
        value = fields.get(key)
        if isinstance(value, list):
            value = [" ".join(v.split()) for v in value if v and v.strip()]
        elif isinstance(value, str):
            value = " ".join(value.split())
        if not value:
            continue
        if key in ("links", "sources"):
            bad = [v for v in value if not _URL.search(v)]
            if bad:
                raise CopyError(f"{where}: {key.capitalize()} lines are 'Label: URL'; no URL in {bad[0]!r}")
        if key in LIMITS and len(value) > LIMITS[key]:
            raise CopyError(f"{where}: at most {LIMITS[key]} {key} lines (got {len(value)})")
        if any(len(v) > MAX_TEXT for v in (value if isinstance(value, list) else [value])):
            raise CopyError(f"{where}: {key} has a line over {MAX_TEXT} characters")
        out[key] = value
    return out


def read_header(lines: Iterable[str], where: str) -> FieldReader:
    """Feed every line to a :class:`FieldReader` (lines that are not copy fields are skipped)."""
    reader = FieldReader(where)
    for n, line in enumerate(lines, 1):
        reader.feed(line, n)
    return reader


def merge(*blocks: dict[str, Any] | None) -> dict[str, Any]:
    """Later blocks win, field by field."""
    out: dict[str, Any] = {}
    for block in blocks:
        out.update({k: v for k, v in (block or {}).items() if v})
    return {k: out[k] for k in ORDER if k in out}


def with_defaults(block: dict[str, Any], links: Iterable[str] = (), sources: Iterable[str] = (),
                  credits: Iterable[str] = ()) -> dict[str, Any]:
    """Add the links the builder knows (after the written ones, skipping a URL already there); sources and credits
    only when none are written."""
    out = dict(block)
    have = {u for line in out.get("links", []) for u in _URL.findall(line)}
    extra = [line for line in links if not set(_URL.findall(line)) & have]
    if extra:
        out["links"] = [*out.get("links", []), *extra][:LIMITS["links"]]
    if not out.get("sources") and (sources := list(dict.fromkeys(sources))):
        out["sources"] = sources[:LIMITS["sources"]]
    if not out.get("credits") and (credits := [c for c in credits if c]):
        out["credits"] = credits
    return merge(out)


def samples_link(path: Path, label: str) -> str | None:
    """``Label: <repo>/tree/main/samples/<folder>`` for a file inside a ``samples`` folder, else None."""
    folder = Path(path).resolve().parent
    parts = folder.parts
    if "samples" not in parts:
        return None
    i = len(parts) - 1 - parts[::-1].index("samples")
    rel = "/".join(parts[i + 1:])
    return f"{label}: {SAMPLES_URL}{rel}" if rel else None


REPOS_ENV = "MOTION_STUDIO_REPOS"  # a repos.yaml to read instead of the workspace's
_REPO_LINE = re.compile(r"name:\s*([^\s,}]+).*?visibility:\s*([a-z]+)")


def repo_visibility(*starts: Path) -> dict[str, str]:
    """``{repo name: visibility}`` from the workspace manifest: ``$MOTION_STUDIO_REPOS``, else the first
    ``repos.yaml`` above one of ``starts`` (and above this checkout), with its private overlay
    ``private/ops/repos.private.yaml`` over it when present. Empty when none is found: then no repo counts as public."""
    import os

    found: list[Path] = []
    if os.environ.get(REPOS_ENV):
        found.append(Path(os.environ[REPOS_ENV]))
    else:
        for start in [*starts, Path(__file__).resolve()]:
            folder = Path(start).resolve()
            root = next((f for f in [folder, *folder.parents] if (f / "repos.yaml").is_file()), None)
            if root is not None:
                found += [root / "repos.yaml", root / "private" / "ops" / "repos.private.yaml"]
                break
    out: dict[str, str] = {}
    for path in found:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for m in _REPO_LINE.finditer(text):
            out[m.group(1).strip("'\"")] = m.group(2)
    return out


def _label_from_url(url: str) -> str:
    tail = [p for p in url.split("?")[0].rstrip("/").split("/") if p][-1]
    name = re.sub(r"\.(html?|pdf|md)$", "", tail)
    return re.sub(r"[-_]+", " ", name).strip().capitalize() or url


def lesson_sources(text: str) -> list[str]:
    """``Label: URL`` lines from the ``Sources:``, ``Slides:`` and ``Readings:`` paragraphs of a study lesson (the
    text before each URL is its label; a URL alone is labelled from its file name)."""
    out: list[str] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = _LABEL.match(lines[i].strip())
        if not m:
            i += 1
            continue
        kind = m.group(1).lower()
        block = [m.group(2)]
        i += 1
        while i < len(lines):  # the paragraph, and a list right under an empty "Sources:"
            line = lines[i].strip()
            if not line:
                list_next = i + 1 < len(lines) and lines[i + 1].lstrip().startswith("-")
                if any(_URL.search(b) for b in block) or not list_next:
                    break
                i += 1
                continue
            if line.startswith("#") or _LABEL.match(line):
                break
            block.append(line)
            i += 1
        out += _labelled_urls(" ".join(block), kind)
    return list(dict.fromkeys(out))


def _labelled_urls(text: str, kind: str) -> list[str]:
    out, start = [], 0
    for m in _URL.finditer(text):
        url = m.group(0).rstrip(".")
        label = text[start:m.start()]
        label = re.split(r"[·;]|\s-\s(?=[A-Z])", label)[-1]
        label = re.sub(r"^[\s,.\-*]*(and\s+)?", "", label).strip(" ,:-(")
        label = re.sub(r"\s+(and|at|see)$", "", label).strip(" ,:-(")
        if not label or label.lower().startswith("http") or len(label) > 120 or label.count("(") != label.count(")"):
            label = "Slides" if kind == "slides" else _label_from_url(url)
        out.append(f"{label}: {url}")
        start = m.end()
    return out


# --- voices --------------------------------------------------------------------------------------------------------


def voices_used(doc: dict[str, Any], lang: str) -> list[tuple[str, str]]:
    """``(engine, voice)`` of every voice that reads a scene of ``lang``, in order of first use."""
    speakers = doc.get("speakers") or {}
    mix = doc.get("voice_mix") or {}
    out: list[tuple[str, str]] = []

    def add(ref: dict[str, Any] | None) -> None:
        if isinstance(ref, dict) and ref.get("engine"):
            pair = (str(ref["engine"]), str(ref.get("voice", "")).split("@")[0])
            if pair not in out:
                out.append(pair)

    for scene in doc.get("scenes", []):
        if not str((scene.get("narration") or {}).get(lang, "")).strip():
            continue
        if lang in (scene.get("voice") or {}):
            add(scene["voice"][lang])
        elif scene.get("speaker"):
            add((speakers.get(scene["speaker"]) or {}).get(lang))
        elif mix.get("policy") == "narrator" and mix.get("narrator"):
            add((speakers.get(mix["narrator"]) or {}).get(lang))
        elif mix.get("policy") == "alternate-chapters":
            for name in mix.get("speakers", []):
                add((speakers.get(name) or {}).get(lang))
    return out


def model_name(engine: str, voice: str = "") -> str:
    """The credit name of one voice: a clone (engine ``clone-en`` or ``clone``, or a voice named ``clone...``) says
    "cloned from my own voice"."""
    name = VOICE_MODELS.get(engine, engine)
    if voice.startswith("clone") and "cloned" not in name:
        name += ", cloned from my own voice"
    return name


def voice_credit(voices: list[tuple[str, str]]) -> str | None:
    """The ``Voice model`` credit line of the voices a video uses, or None when there are none."""
    names = list(dict.fromkeys(model_name(e, v) for e, v in voices))
    if not names:
        return None
    if len(names) == 1:
        many = len({v for _, v in voices})
        who = " for both characters" if many == 2 else (" for every character" if many > 2 else "")
        return f"Voice model: {names[0]}{who}."
    return f"Voice models: {'; '.join(names)}."


# --- layouts -------------------------------------------------------------------------------------------------------


def _timestamp(seconds: float) -> str:
    total = int(seconds)
    h, rest = divmod(total, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def missing(block: dict[str, Any]) -> list[str]:
    """The required parts a long description lacks (stage-upload refuses it unless told to accept it)."""
    out = []
    if not block.get("hook"):
        out.append("the hook (Hook:)")
    if not block.get("summary_vi"):
        out.append("the Vietnamese block (SummaryVI:)")
    if not block.get("links") and not block.get("sources"):
        out.append("the Links or Sources block (Links:, Sources:)")
    return out


def thin_notes(block: dict[str, Any]) -> list[str]:
    """Optional parts that fell back to a default (a note, never a refusal)."""
    return ["no Bullets: the 'In this video' lines are the chapter names"] if not block.get("bullets") else []


def fallback_bullets(marks: list[tuple[int, str]] | None) -> list[str]:
    names = [name for _, name in marks or []]
    inner = names[1:-1] if len(names) > 3 else names
    return list(dict.fromkeys(inner))[:MAX_BULLETS]


def long_description(block: dict[str, Any], marks: list[tuple[int, str]] | None, title: str,
                     playlist: str | None = None, credit: str | None = None) -> str:
    """The long-video layout: hook, In this video, Tiếng Việt, Chapters, Links, Sources, Credits, Playlist.
    ``credit`` (the voice line) is added unless a credit line already starts with "Voice model"."""
    parts = [block.get("hook") or title]
    bullets = block.get("bullets") or fallback_bullets(marks)
    if bullets:
        parts.append("In this video\n" + "\n".join(f"- {b}" for b in bullets))
    if block.get("summary_vi"):
        parts.append("Tiếng Việt\n" + block["summary_vi"])
    if marks:
        parts.append("Chapters\n" + "\n".join(f"{_timestamp(t)} {name}" for t, name in marks))
    for key, head in (("links", "Links"), ("sources", "Sources")):
        if block.get(key):
            parts.append(head + "\n" + "\n".join(f"- {line}" for line in block[key]))
    credits = list(block.get("credits") or [])
    if credit and not any(c.lower().startswith("voice model") for c in credits):
        credits.append(credit)
    if credits:
        parts.append("Credits\n" + "\n".join(f"- {c}" for c in credits))
    if playlist:
        parts.append(f"Playlist: {playlist}")
    return "\n\n".join(parts)


def short_description(line: str, full_title: str, full_id: str | None = None, playlist: str | None = None,
                      vi: str | None = None) -> str:
    """The Short layout: one sentence, the full video, the playlist and one Vietnamese line."""
    rows = [" ".join(line.split())]
    rows.append(f"Full video: {full_title} {VIDEO_URL}{full_id}" if full_id else f"Full video: {full_title}")
    if playlist:
        rows.append(f"Playlist: {playlist}")
    if vi:
        rows.append(f"Tiếng Việt: {vi}")
    return "\n".join(r for r in rows if r)


def short_fields(doc: dict[str, Any], timeline: dict[str, Any] | None, lang: str, clip: dict[str, Any],
                 reach_s: float = 0.5) -> dict[str, str]:
    """``{"title"?, "line"?, "vi"?}`` of a Shorts clip: the short fields of the scene the clip starts in, else of the
    scene that starts its chapter. Without a ``start_s`` in the report, the clip's ``chapter`` name finds that scene."""
    scenes = doc.get("scenes", [])

    def fields(scene: dict[str, Any] | None) -> dict[str, str]:
        if not scene or lang not in (scene.get("short_title") or {}):
            return {}
        out = {"title": scene["short_title"][lang]}
        if lang in (scene.get("short_line") or {}):
            out["line"] = scene["short_line"][lang]
        if scene.get("short_vi"):
            out["vi"] = scene["short_vi"]
        return out

    here, chapter_scene = clip_scenes(doc, timeline, lang, clip, reach_s)
    return fields(here) or fields(chapter_scene)


def clip_scenes(doc: dict[str, Any], timeline: dict[str, Any] | None, lang: str, clip: dict[str, Any],
                reach_s: float = 0.5) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """``(the scene a clip starts in, the scene that starts its chapter)``; from ``start_s`` and the timeline, else
    (an older report) the first scene of the chapter the report names, for both."""
    scenes = doc.get("scenes", [])
    start = clip.get("start_s")
    if timeline and isinstance(start, (int, float)) and len(timeline.get("scenes", [])) == len(scenes):
        here = chapter_scene = None
        for scene, timing in zip(scenes, timeline["scenes"]):
            if float(timing["start_s"]) > float(start) + reach_s:
                break
            here = scene
            if lang in (scene.get("chapter") or {}):
                chapter_scene = scene
        return here, chapter_scene
    name = clip.get("chapter")
    scene = next((s for s in scenes if (s.get("chapter") or {}).get(lang) == name), None) if name else None
    return scene, scene


GENERIC_TITLES = ("intro", "introduction", "recap", "outro", "summary", "welcome")
MAX_SHORT_TITLE = 70  # characters, with " #Shorts" (the template)


def is_generic(title: str) -> bool:
    """A chapter name that says nothing about a clip ("Intro", "Recap" ...): never a Short's title."""
    return title.strip().strip(".:!").lower() in GENERIC_TITLES


def first_words(text: str, limit: int = 60) -> str:
    """``text`` cut at a word boundary to at most ``limit`` characters, without a trailing stop."""
    text = " ".join(text.split()).rstrip(".!?…")
    if len(text) <= limit:
        return text
    cut = text[:limit + 1].rsplit(" ", 1)[0].rstrip(",;:")
    return cut or text[:limit]


def first_sentence(pieces: Iterable[str]) -> str:
    """Subtitle pieces joined up to the first sentence end (a cue is often only a few words)."""
    out: list[str] = []
    for piece in pieces:
        out.append(" ".join(piece.split()))
        if re.search(r"[.!?…][\"'”’)\]]*$", out[-1]):
            break
    return " ".join(p for p in out if p)
