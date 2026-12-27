"""One lab-to-prod post (or one study lesson) and its merged work -> one 8-15 min explainer video (``motion-studio
explainer``).

A *source* is either

* a lab-to-prod **post folder**: ``post.md`` (front matter and the channel sections; the ``## linkedin`` section is
  the blog note), ``image.png``, the scripts next to it and their ``.expected`` output, and the work entries its
  ``work:`` names in the nearest ``work.yaml`` (``content/work.yaml`` in lab-to-prod): what was merged, where, when;
* or a **study lesson**: one Markdown file ``# Lesson YYYY-MM-DD: <title>`` with the sections ``## Concept``,
  ``## Worked example``, ``## Edge cases`` and ``## Quiz`` (numbered questions, each with an ``Answer:`` line).
  Only concepts with self-written examples; never graded course code;
* or **study notes**: one Markdown file with a front matter that names a ``series`` (and ``title``, ``date``, optional
  ``credit``, ``link``, ``licence`` and ``playlist``, ``playlist_title``, ``playlist_description``), next to the code
  and run outputs it explains (``*.txt``, ``*.py``, ``*.expected``, ``*.csv`` in its folder and below), for example a
  unit of the d2l series (``samples/d2l/``). Such a talk names its ``Job:``.

The video is played by Lan (her) and Minh (him), the two original characters of the English lessons, with the same
preset Kokoro voices (never the owner's clone). What they say is a *talk file* (Markdown) written for the day:

.. code-block:: text

    Title: optional, else from the post or lesson
    Job: optional, ends in -explainer

    ## The problem {cafe}
    Lan: A RAG test question, and BM25 ranked the right chunk 14th of 28.
    [code bm25_title.py 52-53 | with_context(): the fix]
    Minh: Two lines of code. **Bold** reaches the screen, not the voice.
    [chart Rank of the right chunk | max 28 | Chunk text only = 14 (14 of 28) | Title first = 4 (4 of 28)]
    [still]
    Lan: Answer before I do. [pause 8]

``## heading`` starts a chapter; ``{place}`` picks the library place of its stills (classroom, cafe, desk,
interview, exam). ``Lan:`` and ``Minh:`` lines are split into sentences, one scene each, and every sentence must
fit one subtitle cue. A ``[...]`` directive sets what the following lines show until the next directive:
``code FILE A-B [hl C-D]`` and ``output FILE A-B [hl C-D]`` (lines of a file next to the source),
``image FILE``, ``chart TITLE | max N | note TEXT | LABEL = VALUE (TEXT) ...``, ``points TITLE | item ...``,
``flow TITLE | a -> b, c -> d`` (full-frame ``card`` scenes); ``card TITLE | line ...`` (a small card beside the
speech bubble) and ``still`` (the bubble alone) keep the ``illustrated`` look. Any panel takes ``| source TEXT``.

``[pause N]`` at the end of a spoken line holds the picture for N seconds of silence after it (over 0, at most
``MAX_PAUSE_S``). It is never spoken and is not part of the line's audio. The still look shows the cue and the
countdown bar; a panel stays as it is.

``[seed N]`` right after a sentence of a ``Host:`` line is the voice seed of that sentence's scene (``voice_seed``), so
a good take survives a rebuild; before a ``[pause N]``. It is never spoken or shown.

A *narrated* talk is read by the owner's cloned voice instead: the header ``Narrator: NAME | STILL`` (a picture next
to the source for the inset, or ``@ID``: the pose set of character ID in ``samples/characters/hosts/poses/``, so the
inset changes pose with each line's intent) and ``Lang: en`` or ``Lang: vi``; every line starts with ``Host:`` and shows a panel. Its
job casts the ``host`` preset, whose narrator is the clone (``clone-en`` for English, ``clone`` for Vietnamese).

Every number in the voice and on a panel (not code or output lines, which are the files themselves) must occur in
the source: the post, its scripts and ``.expected`` files and its work entries, or the lesson file. The builder
refuses a number it cannot find, and writes a draft fact check that lists each number with the file and line it
found it in, unchecked, so the gate stops until a person checks them.
"""

from __future__ import annotations

import ast
import json
import re
import shutil
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from . import cues, seeds, ytcopy
from .characters import CharacterError, load_pose_set, pick_poses, pose_set_dir
from .follow import follow_cards
from .gate import STRICT_FROM, claims as factcheck_claims, narration_hash, strict
from .images import Library, focus_for, is_two_shot, load_library, pick_shots
from .lesson import ENGINES, HER, HIM, NAMES, VOICES, plain, voices_config, write_origin
from .narrate import split_lines
from .tts import SEEDED_ENGINES

GATE_WINDOW = (480.0, 900.0)  # 8-15 minutes
SHORTS = 2
PLACES = ("classroom", "cafe", "desk", "interview", "exam")
ROTATION = ("classroom", "cafe", "desk", "classroom", "cafe", "desk", "classroom")  # places of sections without {place}
HOST = "host"  # the owner's clone, in a narrated talk
SPEAKERS = {"lan": HER, "minh": HIM, "host": HOST}
LANGS = ("en", "vi")
# The owner's clone, as the repository's voices.json names it (a test keeps the two equal), and the male-male preset
# as guest and stand-in (never read: a narrated talk has no guest line, and the run refuses a missing clip).
NARRATOR = {"en": {"engine": "clone-en", "voice": "clone-standard", "ref_env": "MOTION_STUDIO_REF_WAV_EN"},
            "vi": {"engine": "clone", "voice": "clone", "ref_env": "MOTION_STUDIO_REF_WAV"}}
HOST_PRESET = {
    "description": "Narrated explainer: the owner's clone reads every line (no guest line).",
    "guest": {"en": [{"engine": "kokoro", "voice": "am_michael"}], "vi": [{"engine": "vieneu", "voice": "Minh Đức"}]},
    "stand_in": {"en": {"engine": "kokoro", "voice": "bm_george"}, "vi": {"engine": "vieneu", "voice": "Hải Đăng"}},
}
NOTES_FILES = ("*.txt", "*.py", "*.expected", "*.csv")
MAX_CODE_LINES = 16
PAUSE_CUE = "Answer aloud"
MAX_PAUSE_S = 30.0  # a longer silence is a typing slip, not time to think
LESSON_SECTIONS = ("concept", "worked example", "edge cases", "quiz")
BLOG_NOTES = "https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/"
PLAYLISTS = {
    "post": ("lab-to-prod-ai-engineering", "Lab to Prod — AI engineering in practice",
             "The project work behind each Lab to Prod post, explained by Lan and Minh: the problem, the code that "
             "runs, the measured number and its limit."),
    "lesson": ("study-notes-explained", "Study notes explained — cloud, data structures and agents",
               "Study lessons explained by Lan and Minh: the concept, a worked example, the edge cases and a short "
               "quiz."),
}
PANELS = ("code", "output", "image", "chart", "points", "flow")


class ExplainerError(ValueError):
    """The source, the talk file or a number in it is wrong; the message says which line."""


# --- the source ------------------------------------------------------------------------------------------------------


@dataclass
class Source:
    kind: str  # "post", "lesson" or "notes"
    path: Path  # the post folder or the lesson file
    folder: Path  # where the files a talk names live
    title: str
    date: str
    slug: str
    texts: dict[str, str]  # name -> text: everywhere a number may come from
    work: list[dict[str, str]] = field(default_factory=list)
    meta: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)  # issue-123 refusals that only warn before STRICT_FROM

    def refuse(self, message: str) -> None:
        """Raise for a source dated on or after STRICT_FROM; before it, keep the message as a warning."""
        if strict(self.date, self.path.name):
            raise ExplainerError(message)
        note = f"{message} (a refusal from {STRICT_FROM})"
        if note not in self.warnings:
            self.warnings.append(note)

    @property
    def url(self) -> str:
        return f"{BLOG_NOTES}{self.path.name}/" if self.kind == "post" else ""


def front_matter(text: str) -> tuple[dict[str, str], str]:
    """The flat ``key: value`` lines of a ``---`` front matter (nested blocks skipped) and the body after it."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        raise ExplainerError("post.md: the front matter has no closing ---")
    meta = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return meta, text[end + 4:]


def parse_work(text: str) -> dict[str, dict[str, str]]:
    """The ``entries`` of a work ledger, read without a YAML library: ``  - id: ...`` starts an entry, ``    key: value``
    sets a field, and a deeper line continues a folded (``>-``) value."""
    entries: list[dict[str, str]] = []
    key = ""
    inside = False
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            inside = line.startswith("entries:")
            continue
        if not inside:
            continue
        if m := re.match(r"^ {2}- (\w+):\s*(.*)$", line):
            entries.append({})
        elif not (m := re.match(r"^ {4}(\w+):\s*(.*)$", line)):
            if entries and key:
                entries[-1][key] = (entries[-1][key] + " " + line.strip()).strip()
            continue
        if not entries:
            continue
        key, value = m.group(1), m.group(2).strip()
        entries[-1][key] = "" if value in (">-", ">", "|", "|-") else value.strip('"').strip("'")
    return {e["id"]: e for e in entries if "id" in e}


def find_work_ledger(folder: Path) -> Path | None:
    for parent in [folder, *folder.parents]:
        for candidate in (parent / "work.yaml", parent / "content" / "work.yaml"):
            if candidate.is_file():
                return candidate
    return None


def load_post(folder: Path) -> Source:
    post = folder / "post.md"
    try:
        text = post.read_text(encoding="utf-8")
    except OSError as exc:
        raise ExplainerError(f"cannot read {post}: {exc}") from exc
    meta, _ = front_matter(text)
    for key in ("title", "date", "work"):
        if not meta.get(key):
            raise ExplainerError(f"{post}: the front matter has no {key}: (a post without merged work has no explainer)")
    texts = {"post.md": text}
    for pattern in ("*.py", "*.expected"):
        for f in sorted(folder.glob(pattern)):
            texts[f.name] = f.read_text(encoding="utf-8")
    ledger = find_work_ledger(folder)
    if ledger is None:
        raise ExplainerError(f"no work.yaml at or above {folder} (lab-to-prod keeps it in content/work.yaml)")
    known = parse_work(ledger.read_text(encoding="utf-8"))
    ids = [w.strip() for w in meta["work"].strip("[]").split(",") if w.strip()]
    missing = [w for w in ids if w not in known]
    if missing:
        raise ExplainerError(f"post.md names work {', '.join(missing)}, which {ledger} does not list")
    work = [known[w] for w in ids]
    for entry in work:
        texts[f"work.yaml ({entry['id']})"] = "\n".join(f"{k}: {v}" for k, v in entry.items())
    return Source(kind="post", path=folder, folder=folder, title=meta["title"], date=meta["date"], slug=folder.name,
                  texts=texts, work=work, meta=meta)


def lesson_sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1).strip().lower()
            out[current] = ""
        elif current is not None:
            out[current] += line + "\n"
    return out


def quiz_items(text: str) -> list[tuple[str, str]]:
    """``1. Question`` followed by an ``Answer:`` line -> (question, answer) pairs; indented lines continue the question
    or the answer above them."""
    items: list[list[str]] = []
    in_answer = False
    for line in text.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^\s*\d+\.\s+(.*\S)\s*$", line)
        a = re.match(r"^\s*(?:\*\*)?Answer:(?:\*\*)?\s*(.*\S)\s*$", line)
        if a and items:
            items[-1][1], in_answer = a.group(1), True
        elif m and not line.startswith("  "):
            items.append([m.group(1), ""])
            in_answer = False
        elif items and line.startswith(" "):
            items[-1][1 if in_answer else 0] += " " + line.strip()
    for q, a in items:
        if not a:
            raise ExplainerError(f"quiz: the question {q[:50]!r} has no 'Answer:' line")
    return [(q, a) for q, a in items]


def load_lesson_file(path: Path) -> Source:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ExplainerError(f"cannot read {path}: {exc}") from exc
    head = next((ln for ln in text.splitlines() if ln.startswith("# ")), "")
    m = re.match(r"^#\s+Lesson\s+(\d{4}-\d{2}-\d{2})\s*:\s*(.+)$", head)
    if not m:
        raise ExplainerError(f"{path.name}: the first heading must be '# Lesson YYYY-MM-DD: <title>'")
    sections = lesson_sections(text)
    missing = [s for s in LESSON_SECTIONS if not any(k.startswith(s) for k in sections)]
    if missing:
        raise ExplainerError(f"{path.name}: missing section(s) {', '.join('## ' + s.capitalize() for s in missing)}")
    quiz = next(v for k, v in sections.items() if k.startswith("quiz"))
    if not quiz_items(quiz):
        raise ExplainerError(f"{path.name}: the quiz has no numbered questions")
    stem = re.sub(r"[^a-z0-9-]+", "-", path.stem.lower()).strip("-") or "lesson"
    return Source(kind="lesson", path=path, folder=path.parent, title=m.group(2).strip(), date=m.group(1), slug=stem,
                  texts={path.name: text})


def load_notes_file(path: Path, text: str) -> Source:
    """Study notes: the front matter (``series``, ``title``, ``date``) and every code and run output file next to them,
    which are where the numbers come from."""
    meta, _ = front_matter(text)
    for key in ("title", "date"):
        if not meta.get(key):
            raise ExplainerError(f"{path.name}: the front matter has no {key}:")
    texts = {path.name: text}
    for pattern in NOTES_FILES:
        for f in sorted(path.parent.rglob(pattern)):
            texts[f.relative_to(path.parent).as_posix()] = f.read_text(encoding="utf-8")
    stem = re.sub(r"[^a-z0-9-]+", "-", path.stem.lower()).strip("-") or "notes"
    return Source(kind="notes", path=path, folder=path.parent, title=meta["title"], date=meta["date"], slug=stem,
                  texts=texts, meta=meta)


def load_source(path: str | Path) -> Source:
    path = Path(path)
    if path.is_dir():
        return load_post(path)
    if path.suffix == ".md":
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ExplainerError(f"cannot read {path}: {exc}") from exc
        if text.startswith("---") and front_matter(text)[0].get("series"):
            return load_notes_file(path, text)
        return load_lesson_file(path)
    raise ExplainerError(f"{path}: give a lab-to-prod post folder (with post.md) or a lesson .md file")


# --- numbers and where they come from ----------------------------------------------------------------------------------

_DATE = re.compile(r"(?<![\w-])\d{4}-\d{2}-\d{2}(?![\w])")
_NUMBER = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?:st|nd|rd|th|s)?(?![\w])")


def numbers_in(text: str) -> list[str]:
    """The numbers of a text as written (dates whole; ``3,000`` -> ``3000``); digits inside a word (``bm25``, ``k1``,
    ``C03``) are names, not numbers."""
    out = _DATE.findall(text)
    rest = _DATE.sub(" ", text)
    out += [m.group(1).replace(",", "") for m in _NUMBER.finditer(rest)]
    return out


def _key(number: str) -> Any:
    if _DATE.fullmatch(number):
        return number
    try:
        return Decimal(number)
    except InvalidOperation:
        return number


@dataclass(frozen=True)
class Found:
    name: str  # the source file (or work entry)
    line: int
    text: str

    def ref(self) -> str:
        return f"{self.name}:{self.line}"


def number_index(texts: dict[str, str]) -> dict[Any, list[Found]]:
    """Each number of the sources -> every place (file and line) it occurs."""
    index: dict[Any, list[Found]] = {}
    for name, text in texts.items():
        for n, line in enumerate(text.splitlines(), 1):
            for number in dict.fromkeys(numbers_in(line)):
                index.setdefault(_key(number), []).append(Found(name, n, line.strip()))
    return index


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2}


def best_place(number: str, text: str, index: dict[Any, list[Found]]) -> Found | None:
    """Where ``number`` comes from: of the source lines that hold it, the one sharing most words with ``text``
    (the first one on a tie)."""
    places = index.get(_key(number), [])
    words = _words(text)
    return max(places, key=lambda f: len(words & _words(f.text)), default=None)


@dataclass
class Claim:
    text: str  # the sentence or panel text
    where: str  # scene id
    numbers: list[tuple[str, Found | None]]


def source_numbers(text: str, where: str, index: dict[Any, list[Found]]) -> Claim | None:
    found = [(n, best_place(n, text, index)) for n in dict.fromkeys(numbers_in(text))]
    return Claim(plain(text), where, found) if found else None


# --- the talk file -----------------------------------------------------------------------------------------------------


@dataclass
class Line:
    who: str  # her or him
    text: str
    view: tuple[str, str]  # (directive kind, its arguments); ("still", "") by default
    pause: float
    lineno: int
    seeds: dict[int, seeds.Seed] = field(default_factory=dict)  # sentence number in the line -> its [seed N]


@dataclass
class Section:
    heading: str
    place: str
    lines: list[Line]
    short: dict[str, str] | None = None  # a Short: line: the Short that starts at this chapter


@dataclass
class Talk:
    title: str
    job: str
    sections: list[Section]
    lang: str = "en"
    host: str = ""  # a narrated talk: the narrator's name on the inset
    still: str = ""  # and the picture of the inset, next to the source
    copy: dict[str, Any] = field(default_factory=dict)  # the YouTube copy fields of the header (ytcopy)

    @property
    def narrated(self) -> bool:
        return bool(self.host)


_DIRECTIVE = re.compile(r"^\[(\w+)\s*(.*?)\]\s*$")
_SPEAK = re.compile(r"^(Lan|Minh|Host)\s*:\s*(.+)$", re.I)
_PAUSE = re.compile(r"\s*\[\s*pause\s+([0-9]+(?:\.[0-9]+)?)\s*\]$", re.I)
_PAUSE_LIKE = re.compile(r"\[\s*pause", re.I)  # whatever starts like a mark must be one: it is never spoken
_SEED_LAST = re.compile(r"\[\s*pause[^\]]*\]\s*\[seed \d+@(\d+)\]", re.I)


def split_pause(text: str, lineno: int) -> tuple[str, float]:
    """A whole speech without its ``[pause N]`` mark, and N (0.0 without a mark)."""
    text, seconds = text.strip(), 0.0
    if m := _PAUSE.search(text):
        text, seconds = text[:m.start()].rstrip(), float(m.group(1))
        if not 0 < seconds <= MAX_PAUSE_S:
            raise ExplainerError(f"talk line {lineno}: [pause {m.group(1)}] must be over 0 and at most "
                                 f"{MAX_PAUSE_S:g} seconds")
        if not text:
            raise ExplainerError(f"talk line {lineno}: a [pause N] follows spoken words; this line has none")
    if m := _PAUSE_LIKE.search(text):
        raise ExplainerError(f"talk line {lineno}: cannot read the pause mark {text[m.start():][:30]!r}; write one "
                             f"[pause N] at the end of the spoken line, N in seconds (over 0, at most {MAX_PAUSE_S:g})")
    return text, seconds


def _tag_seeds(text: str, lineno: int) -> str:
    try:
        return seeds.tag(text, lineno)
    except seeds.SeedError as exc:
        raise ExplainerError(f"talk {exc}") from exc


def parse_talk(text: str) -> Talk:
    title = job = host = still = ""
    lang = "en"
    sections: list[Section] = []
    view = ("still", "")
    last: Line | None = None
    reader = ytcopy.FieldReader("talk")
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if seeds.has_mark(line) and not line.startswith(("<!--", "# ")) and (
                not sections or line.startswith("## ") or re.match(r"Short\s*:", line) or _DIRECTIVE.match(line)):
            raise ExplainerError(f"talk line {n}: a [seed N] goes right after a sentence of a spoken line, not "
                                 "here, where it would be shown")
        try:
            if not sections and not line.startswith("<!--") and reader.feed(raw, n):
                continue
        except ytcopy.CopyError as exc:
            raise ExplainerError(str(exc)) from exc
        if not line or line.startswith("<!--") or line.startswith("# "):
            last = None if not line else last
            continue
        if not sections and (m := re.match(r"^(Title|Job|Lang|Narrator)\s*:\s*(.+)$", line)):
            key, value = m.group(1), m.group(2).strip()
            if key == "Title":
                title = value
            elif key == "Job":
                job = value
            elif key == "Lang":
                if value not in LANGS:
                    raise ExplainerError(f"talk line {n}: Lang is one of {', '.join(LANGS)}, not {value!r}")
                lang = value
            else:
                parts = [p.strip() for p in value.split("|")]
                if len(parts) != 2 or not all(parts):
                    raise ExplainerError(f"talk line {n}: write 'Narrator: NAME | STILL' (a picture next to the source)")
                host, still = parts
            continue
        if line.startswith("## "):
            m = re.match(r"^##\s+(.+?)\s*(?:\{(\w+)\})?$", line)
            assert m
            place = (m.group(2) or ROTATION[len(sections) % len(ROTATION)]).lower()
            if place not in PLACES:
                raise ExplainerError(f"talk line {n}: unknown place {{{place}}}; use {', '.join(PLACES)}")
            sections.append(Section(m.group(1), place, []))
            view, last = ("still", ""), None
            continue
        if not sections:
            raise ExplainerError(f"talk line {n}: text before the first '## ' section")
        if m := re.match(r"^Short\s*:\s*(.+)$", line):
            try:
                sections[-1].short = ytcopy.parse_short(m.group(1), f"talk line {n}")
            except ytcopy.CopyError as exc:
                raise ExplainerError(str(exc)) from exc
            last = None
            continue
        if m := _DIRECTIVE.match(line):
            kind = m.group(1).lower()
            if kind == "pause":
                raise ExplainerError(f"talk line {n}: [pause N] goes at the end of a spoken line, not on its own line")
            if kind not in (*PANELS, "card", "still"):
                raise ExplainerError(f"talk line {n}: unknown directive [{kind}]")
            view, last = (kind, m.group(2).strip()), None
            continue
        if m := _SPEAK.match(line):
            body = m.group(2).strip()
            if re.search(r"\bTODO\b", body):
                raise ExplainerError(f"talk line {n}: write the TODO line before building")
            last = Line(SPEAKERS[m.group(1).lower()], _tag_seeds(body, n), view, 0.0, n)
            sections[-1].lines.append(last)
            continue
        if last is not None:  # a wrapped line continues the previous speech
            last.text += " " + _tag_seeds(line, n)
            continue
        raise ExplainerError(f"talk line {n}: start with 'Lan:', 'Minh:', '[directive]' or '## section' ({line[:40]!r})")
    for spoken in (ln for s in sections for ln in s.lines):  # after the wrapped lines are joined
        if m := _SEED_LAST.search(spoken.text):
            raise ExplainerError(f"talk line {m.group(1)}: write the [seed N] before the [pause N]")
        spoken.text, spoken.pause = split_pause(spoken.text, spoken.lineno)
        try:
            spoken.text, spoken.seeds = seeds.take(spoken.text)
        except seeds.SeedError as exc:
            raise ExplainerError(f"talk {exc}") from exc
    empty = [s.heading for s in sections if not s.lines]
    if not sections or empty:
        raise ExplainerError(f"the talk needs sections with lines (empty: {', '.join(empty) or 'no sections'})")
    if reader.shorts:
        raise ExplainerError("a talk names a Short inside its section ('Short: title | line | Vietnamese line' "
                             "under the '## ' heading), not in the header")
    try:
        copy = reader.block()
    except ytcopy.CopyError as exc:
        raise ExplainerError(str(exc)) from exc
    talk = Talk(title=title, job=job, sections=sections, lang=lang, host=host, still=still, copy=copy)
    lines = [ln for s in sections for ln in s.lines]
    if talk.narrated:
        if other := next((ln for ln in lines if ln.who != HOST), None):
            raise ExplainerError(f"talk line {other.lineno}: a narrated talk has only 'Host:' lines")
        if bare := next((ln for ln in lines if ln.view[0] not in PANELS), None):
            raise ExplainerError(f"talk line {bare.lineno}: a narrated talk shows a panel on every line; put [code], "
                                 "[output], [chart], [points], [flow] or [image] before it")
    else:
        if host_line := next((ln for ln in lines if ln.who == HOST), None):
            raise ExplainerError(f"talk line {host_line.lineno}: 'Host:' lines need the header 'Narrator: NAME | STILL'")
        if lang != "en":
            raise ExplainerError(f"Lan and Minh speak English only; a {lang} talk is narrated ('Narrator: NAME | STILL')")
    for line in lines:
        engine = NARRATOR[lang]["engine"] if talk.narrated else ENGINES[line.who]
        if line.seeds and engine not in SEEDED_ENGINES:
            seed = next(iter(line.seeds.values()))
            raise ExplainerError(f"talk line {seed.lineno}: {seeds.mark(seed.value)} has no use here: {engine}, the voice "
                                 f"of {NAMES.get(line.who, talk.host)}, takes no seed and reads a line the same every "
                                 "time; only a 'Host:' line can have one")
    return talk


def section_keys(talk: Talk) -> list[str]:
    """The start of the scene ids of each section."""
    keys: list[str] = []
    for section in talk.sections:
        key = _slug(section.heading)
        while key in keys:
            key += "-x"
        keys.append(key)
    return keys


def spoken_sentences(talk: Talk) -> dict[str, tuple[Line, int, str]]:
    """Scene id -> the talk line it comes from, the number of its sentence there and the sentence, as
    :func:`build_scenes` makes them."""
    out = {}
    for key, section in zip(section_keys(talk), talk.sections):
        told = [(line, n, text) for line in section.lines for n, text in enumerate(split_lines(line.text))]
        out.update({f"{key}-{count}": sentence for count, sentence in enumerate(told, 1)})
    return out


def load_talk(path: str | Path) -> Talk:
    try:
        return parse_talk(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise ExplainerError(f"cannot read {path}: {exc}") from exc


# --- panels ----------------------------------------------------------------------------------------------------------


def _range(text: str, what: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)(?:-(\d+))?", text)
    if not m:
        raise ExplainerError(f"{what}: write a line range as A-B, not {text!r}")
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    if b < a:
        raise ExplainerError(f"{what}: the range {text} runs backwards")
    return a, b


def _file(source: Source, name: str, what: str) -> Path:
    path = (source.folder / name).resolve()
    if not path.is_file() or source.folder.resolve() not in path.parents:
        raise ExplainerError(f"{what}: no file {name} next to the source")
    return path


@dataclass
class Panel:
    spec: dict[str, Any]
    media: Path | None = None  # a picture to copy into the job (image panels)
    checked: list[str] = field(default_factory=list)  # panel text whose numbers must come from the source
    claims: list[str] = field(default_factory=list)  # file claims for the fact check (code and output cards)


def panel_for(kind: str, args: str, source: Source, what: str) -> Panel:
    from .visuals.card import chart_overflow, code_overflow

    parts = [p.strip() for p in args.split("|")]
    head, rest = parts[0], [p for p in parts[1:] if p]
    notes_at = [k for k, p in enumerate(rest) if p.lower().startswith("source ")]
    if len(notes_at) > 1 or (notes_at and notes_at[0] != len(rest) - 1):
        source.refuse(f"{what}: only the last part of a panel may be 'source NOTE'; an item that starts with "
                      "'Source' becomes the source caption, so reword it")
    note = next((p[len("source "):].strip() for p in rest if p.lower().startswith("source ")), "")
    rest = [p for p in rest if not p.lower().startswith("source ")]
    if kind in ("code", "output"):
        m = re.fullmatch(r"(\S+)\s+(\d+(?:-\d+)?)(?:\s+hl\s+([\d,\s-]+))?", head)
        if not m:
            raise ExplainerError(f"{what}: write [{kind} FILE A-B] or [{kind} FILE A-B hl C-D | title]")
        path = _file(source, m.group(1), what)
        a, b = _range(m.group(2), what)
        if b - a + 1 > MAX_CODE_LINES:
            raise ExplainerError(f"{what}: {b - a + 1} lines; show at most {MAX_CODE_LINES} per card")
        lines = path.read_text(encoding="utf-8").splitlines()
        if b > len(lines):
            raise ExplainerError(f"{what}: {path.name} has {len(lines)} lines, not {b}")
        highlight = [list(_range(h.strip(), what)) for h in (m.group(3) or "").split(",") if h.strip()]
        if any(h[0] < a or h[1] > b for h in highlight):
            raise ExplainerError(f"{what}: a highlight lies outside lines {a}-{b}")
        title = rest[0] if rest else (path.name if kind == "code" else f"Output of {path.stem}")
        rows = code_overflow(lines[a - 1:b], a, highlight, titled=True, dark=kind == "output")
        if rows is not None:
            source.refuse(f"{what}: lines {a}-{b} of {path.name} wrap into {rows} rows, more than the card holds; "
                          "show fewer or shorter lines (about 10)")
        spec = {"type": kind, "title": title, "lines": lines[a - 1:b], "first_line": a, "highlight": highlight,
                "source": note or f"{path.name}, lines {a}-{b}" if a != b else note or f"{path.name}, line {a}"}
        claim = (f"Code card: {path.name} lines {a}-{b}, shown unchanged" if kind == "code" else
                 f"Output card: {path.name} lines {a}-{b} equal a fresh run of its script")
        return Panel(spec, checked=[title], claims=[f"{claim} - source: {path.name}:{a}"])
    if kind == "image":
        path = _file(source, head, what)
        if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            raise ExplainerError(f"{what}: an image panel shows a PNG or JPEG")
        title = rest[0] if rest else ""
        spec = {"type": "image", "src": f"media/{path.name}", "source": note or path.name}
        if title:
            spec["title"] = title
        return Panel(spec, media=path, checked=[title])
    default_note = note or (source.path.name if source.kind != "post" else "post.md")
    if kind == "chart":
        bars, top, chart_note = [], None, ""
        for p in rest:
            if p.lower().startswith("max "):
                top = float(p[4:].strip())
            elif p.lower().startswith("note "):
                chart_note = p[5:].strip()
            elif m := re.fullmatch(r"(.+?)\s*=\s*(\d+(?:\.\d+)?)(?:\s*\((.+)\))?", p):
                bar = {"label": m.group(1).strip(), "value": float(m.group(2))}
                if m.group(3):
                    bar["text"] = m.group(3).strip()
                bars.append(bar)
            else:
                raise ExplainerError(f"{what}: a chart item is 'label = value (text)', 'max N' or 'note TEXT': {p!r}")
        if not bars:
            raise ExplainerError(f"{what}: a chart needs at least one 'label = value' bar")
        if over := chart_overflow(bars, top):
            source.refuse(f"{what}: the value text of {', '.join(over)} runs past the panel; shorten it (for "
                          "example '(1.2 M)') or show large numbers on a points card")
        spec = {"type": "chart", "title": head, "bars": bars, "source": default_note}
        if top:
            spec["max"] = top
        if chart_note:
            spec["note"] = chart_note
        checked = [head, chart_note, *(f"{b['label']}: {_num(b['value'])} ({b.get('text', '')})" for b in bars),
                   f"{head}: full bar {_num(top)}" if top else ""]
        return Panel(spec, checked=checked)
    if kind == "points":
        if not rest:
            raise ExplainerError(f"{what}: [points TITLE | item | item]")
        return Panel({"type": "points", "title": head, "items": rest, "source": default_note}, checked=[head, *rest])
    if kind == "flow":
        if len(rest) != 1 or "->" not in rest[0]:
            raise ExplainerError(f"{what}: [flow TITLE | a -> b, c -> d]")
        columns = [[box.strip() for box in col.split(",") if box.strip()] for col in rest[0].split("->")]
        for col in columns:
            for left, right in zip(col, col[1:]):
                if re.search(r"\d$", left) and re.match(r"\d{3}(?!\d)", right):
                    source.refuse(f"{what}: '{left},{right}' splits into two boxes (a comma separates flow "
                                  "boxes); write the number without the comma (10000 or 10k)")
        return Panel({"type": "flow", "title": head, "columns": columns, "source": default_note},
                     checked=[head, *(b for col in columns for b in col)])
    raise ExplainerError(f"{what}: unknown panel {kind!r}")


def _num(value: float | None) -> str:
    return "" if value is None else f"{value:g}"


def card_board(args: str) -> dict[str, Any]:
    parts = [p.strip() for p in args.split("|") if p.strip()]
    if not parts:
        raise ExplainerError("[card TITLE | line | line]: the card needs a title")
    return {"title": parts[0], "lines": [{"style": "bullet", "text": p} for p in parts[1:]]}


# --- scenes ----------------------------------------------------------------------------------------------------------


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:24].strip("-") or "part"


def video_title(source: Source, talk: Talk) -> str:
    title = talk.title or (f"Lab to Prod: {source.title}" if source.kind == "post" else source.title)
    return title if len(title) <= 100 else title[:97].rstrip() + "..."


def job_name(source: Source, talk: Talk) -> str:
    if source.kind == "notes":  # a series names its jobs, e.g. en-d2l-u01
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", talk.job) or len(talk.job) > 64:
            raise ExplainerError(f"job {talk.job!r}: a talk on study notes names its Job: in lower-case words and "
                                 "hyphens, at most 64 characters")
        return talk.job
    job = talk.job or (f"en-{source.slug}-explainer" if source.kind == "post" else f"en-{source.date}-{source.slug}-explainer")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*-explainer", job) or len(job) > 64:
        raise ExplainerError(f"job {job!r}: lower-case words and hyphens, at most 64 characters, ending in -explainer")
    return job


def fits_one_cue(sentence: str) -> bool:
    from .subtitles import LANDSCAPE_CHARS, pieces

    return len(pieces(sentence, LANDSCAPE_CHARS)) <= 1


@dataclass
class Built:
    doc: dict[str, Any]
    claims: list[Claim]
    file_claims: list[str]
    media: list[Path]


def build_scenes(source: Source, talk: Talk, library: Library | None, stills: str = "library",
                 seed: str = "") -> Built:
    """The scenes.json of the talk: one scene per sentence, a chapter per section, the illustrated look for plain
    lines and a full-frame card while a panel directive is on. Raises on a number with no source. ``seed`` (the job
    name) orders the stills; an illustrated line gets the camera move of its intent (``cues``)."""
    index = number_index(source.texts)
    claims: list[Claim] = []
    file_claims: list[str] = []
    media: list[Path] = []
    scenes: list[dict[str, Any]] = []
    lines_for_stills: list[tuple[str, str, str]] = []
    panels: dict[tuple[str, str], Panel] = {}
    lang = talk.lang
    pose_set = None
    if talk.narrated and talk.still.startswith("@"):
        try:
            pose_set = load_pose_set(pose_set_dir(talk.still[1:]))
        except CharacterError as exc:
            raise ExplainerError(f"Narrator: {exc}") from exc
    still = _file(source, talk.still, "Narrator") if talk.narrated and pose_set is None else None
    if still is not None:
        if still.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            raise ExplainerError("Narrator: the still is a PNG or JPEG")
        media.append(still)
    too_long: list[str] = []
    for k, (key, section) in enumerate(zip(section_keys(talk), talk.sections)):
        chapter_pending = True
        count = 0
        for line in section.lines:
            what = f"talk line {line.lineno}"
            kind, args = line.view
            panel = board = None
            if kind in PANELS:
                if (kind, args) not in panels:
                    panels[(kind, args)] = panel_for(kind, args, source, what)
                    p = panels[(kind, args)]
                    file_claims += [c for c in p.claims if c not in file_claims]
                    if p.media and p.media not in media:
                        media.append(p.media)
                    for text in p.checked:
                        if text and (c := source_numbers(text, f"{key} panel", index)):
                            claims.append(c)
                panel = panels[(kind, args)]
            elif kind == "card":
                board = card_board(args)
                for item in [board["title"], *(ln["text"] for ln in board["lines"])]:
                    if c := source_numbers(item, f"{key} card", index):
                        claims.append(c)
            for n, sentence in enumerate(split_lines(line.text)):
                if not fits_one_cue(plain(sentence)):
                    too_long.append(f"{what}: {plain(sentence)!r}")
                count += 1
                sid = f"{key}-{count}"
                visual: dict[str, Any] = {"talk": line.who, "part": f"{k + 1} · {section.heading}",
                                          "caption": {"text": " ".join(sentence.split())}}
                if panel is not None:
                    visual["panel"] = panel.spec
                if board:
                    visual["board"] = board
                scene: dict[str, Any] = {"id": sid, "narration": {lang: plain(sentence)}, "duration_s": 1,
                                         "visual": visual}
                if not talk.narrated:  # a narrated scene names no speaker: the job's narrator (the clone) reads it
                    scene = {"id": sid, "speaker": line.who, **{k3: v for k3, v in scene.items() if k3 != "id"}}
                if n in line.seeds:
                    scene["voice_seed"] = line.seeds[n].value
                if chapter_pending:
                    scene["chapter"] = {lang: section.heading}
                    if section.short:
                        scene.update(short_scene_fields(section.short, lang))
                    chapter_pending = False
                if c := source_numbers(sentence, sid, index):
                    claims.append(c)
                scenes.append(scene)
                lines_for_stills.append((key, section.place, line.who))
            if line.pause:
                last = scenes[-1]["visual"]
                last["pause"] = ({"add_s": line.pause} if panel is not None else  # a card only holds
                                 {"scale": 0.0, "add_s": line.pause, "cue": PAUSE_CUE})
    if too_long:
        raise ExplainerError(f"{len(too_long)} sentence(s) too long for one subtitle cue (two rows of 42 characters; "
                             "split them): " + "; ".join(too_long))
    unsourced = [(n, c) for c in claims for n, f in c.numbers if f is None]
    if unsourced:
        rows = "; ".join(f"{n} in {c.where} ({c.text[:50]!r})" for n, c in unsourced[:8])
        raise ExplainerError(f"{len(unsourced)} number(s) with no source in {', '.join(source.texts)}: {rows}")
    if still is not None or pose_set is not None:
        if pose_set is not None:  # the inset changes pose with the intent of each line
            picks = pick_poses([(p, i) for p, i, _ in pose_set],
                               [scene["visual"]["caption"]["text"] for scene in scenes])
            files = {p: f for p, _, f in pose_set}
            pictures = [files[p] for p in picks]
            media += [f for f in dict.fromkeys(pictures) if f not in media]
        else:
            pictures = [still] * len(scenes)
        for scene, picture in zip(scenes, pictures):
            flat = scene["visual"]
            visual = {"kind": "card", "image": f"media/{picture.name}", "focus": [0.5, 0.5], "talk": HIM,
                      "name": talk.host}
            for k2 in ("part", "caption", "pause", "panel"):
                if k2 in flat:
                    visual[k2] = flat[k2]
            scene["visual"] = visual
        follow_cards(scenes, lang)
        doc = {"version": 1, "title": {lang: video_title(source, talk)}, "languages": [lang],
               "output": {"width": 1920, "height": 1080, "fps": 30}, "theme": "light", "scenes": scenes}
        return Built(doc=doc, claims=claims, file_claims=file_claims, media=media)
    assert library is not None
    names = cues.intents([scene["visual"]["caption"]["text"] for scene in scenes])
    shots = pick_shots(lines_for_stills, library, seed, [cues.wants_reaction(n) for n in names])
    entries = [library.shots[shot_id] for shot_id in shots]
    opens = [k == 0 or lines_for_stills[k][0] != lines_for_stills[k - 1][0] for k in range(len(scenes))]
    moves = cues.camera_moves(names, opens, [is_two_shot(e) for e in entries])
    for scene, entry, move in zip(scenes, entries, moves):
        flat = scene["visual"]
        visual = {"kind": "card" if "panel" in flat else "illustrated", "image": f"{stills}/{entry['file']}",
                  "focus": focus_for(entry, flat["talk"]), "talk": flat["talk"], "name": NAMES[flat["talk"]]}
        if visual["kind"] == "illustrated":  # a card keeps its own camera (follow.camera_moves)
            visual["move"] = move
            if move == cues.PAN:
                visual["aim"] = focus_for(entry, HIM if flat["talk"] == HER else HER)
        for k2 in ("part", "label", "caption", "board", "pause", "panel"):
            if k2 in flat:
                visual[k2] = flat[k2]
        scene["visual"] = visual
    follow_cards(scenes, lang)
    voice = lambda who: {"en": {"engine": ENGINES[who], "voice": VOICES[who]}}  # noqa: E731
    doc = {
        "version": 1,
        "title": {"en": video_title(source, talk)},
        "languages": ["en"],
        "output": {"width": 1920, "height": 1080, "fps": 30},
        "theme": "light",
        "speakers": {HER: voice(HER), HIM: voice(HIM)},
        "scenes": scenes,
    }
    return Built(doc=doc, claims=claims, file_claims=file_claims, media=media)


def short_scene_fields(short: dict[str, str], lang: str) -> dict[str, Any]:
    """``short_title``, ``short_line`` and ``short_vi`` of the scene that starts a chapter, from a ``Short:`` line."""
    out: dict[str, Any] = {"short_title": {lang: short["title"]}}
    if short.get("line"):
        out["short_line"] = {lang: short["line"]}
    if short.get("vi"):
        out["short_vi"] = short["vi"]
    return out


# --- the job source folder -------------------------------------------------------------------------------------------


def source_copy(source: Source) -> dict[str, Any]:
    """Copy fields of the source itself: a study lesson's header lines (before its first '## '), or the credit of
    study notes (``credit``, ``licence``, ``link`` of the front matter)."""
    if source.kind == "lesson":
        text = source.texts[source.path.name]
        head = text.split("\n## ", 1)[0].splitlines()
        reader = ytcopy.read_header(head, source.path.name)
        reader.fields.pop("sources", None)  # the Sources:, Slides: and Readings: lines are read whole below
        return reader.block()
    if source.kind == "notes":
        meta = source.meta
        credit = "; ".join(meta[k] for k in ("credit", "licence", "link") if meta.get(k))
        return {"credits": [credit]} if credit else {}
    return {}


def video_copy(source: Source, talk: Talk, talk_path: Path | None = None) -> dict[str, Any]:
    """The ``youtube`` block of scenes.json: the talk's fields over the source's, then the links and sources the
    builder knows (the blog note, the merged work, the samples folder, a study lesson's Sources lines)."""
    links = []
    if source.kind == "post":
        links.append(f"Blog note: {source.url}")
        # a merged-work ref is linked only when its repository is public in the workspace manifest
        visibility = ytcopy.repo_visibility(source.folder)
        refs = [w for w in source.work if w.get("ref", "").startswith("http")
                and visibility.get(w.get("repo", "")) == "public"]
        for entry in refs:
            label = "The merged work" if len(refs) == 1 else f"The merged work ({entry['id']})"
            links.append(f"{label}: {entry['ref']}")
    label = "Lesson notes and fact check" if source.kind == "lesson" else "Script, sources and fact check"
    if talk_path is not None and (here := ytcopy.samples_link(talk_path, label)):
        links.append(here)
    sources: list[str] = []
    if source.kind == "lesson":
        sources = ytcopy.lesson_sources(source.texts[source.path.name])
    elif source.kind == "post":
        sources = [f"{ytcopy._label_from_url(u)}: {u}" for u in re.findall(r"https?://[^\s,\]\"']+",
                                                                           source.meta.get("sources", ""))]
    try:
        return ytcopy.with_defaults(ytcopy.merge(source_copy(source), talk.copy), links=links, sources=sources)
    except ytcopy.CopyError as exc:
        raise ExplainerError(str(exc)) from exc


def notes_playlist(source: Source) -> tuple[str, str, str] | None:
    meta = source.meta
    if not meta.get("playlist"):
        return None
    return meta["playlist"], meta.get("playlist_title") or meta["playlist"], meta.get("playlist_description", "")


def explainer_voices(kind: str, source: Source | None = None, narrated: bool = False) -> dict[str, Any]:
    if narrated:
        doc: dict[str, Any] = {"version": 1, "narrator": json.loads(json.dumps(NARRATOR)),
                               "presets": {HOST: json.loads(json.dumps(HOST_PRESET))}}
    else:
        doc = voices_config()
        doc["presets"]["lesson"]["description"] = ("Explainer: Lan (her) and Minh (him), preset Kokoro voices, never "
                                                   "the clone.")
    playlist = notes_playlist(source) if kind == "notes" and source else PLAYLISTS.get(kind)
    if playlist:
        name, title, description = playlist
        doc["playlists"] = {"presets": {name: {"title": title, "description": description, "privacy": "public"}}}
    return doc


def topic_file(job: str, source: Source, shorts: int = SHORTS, talk: Talk | None = None) -> dict[str, Any]:
    lang = talk.lang if talk else "en"
    narrated = bool(talk and talk.narrated)
    doc: dict[str, Any] = {
        "version": 1,
        "job": job,
        "topic": f"Explainer {source.date}: {source.title}"[:200],
        "scenes": "scenes.json",
        "factcheck": "factcheck.md",
        "languages": [lang],
        "cast": {lang: {"preset": HOST if narrated else "lesson"}},
        "voices": "voices.json",
        "shorts": shorts,
        "short_titles": True,  # each Short comes from a 'Short:' line; the shorts step refuses one without
        "gate": {"min_s": GATE_WINDOW[0], "max_s": GATE_WINDOW[1]},
    }
    playlist = notes_playlist(source) if source.kind == "notes" else PLAYLISTS[source.kind]
    if playlist:
        doc["playlist"] = playlist[0]
    return doc


def draft_factcheck(source: Source, built: Built) -> str:
    """Every number with the file and line it came from, unchecked, so the gate stops until a person checks them."""
    doc = built.doc
    out = [f"# Fact check: {doc['title'][doc['languages'][0]]}", "", "Reviewed-by:", f"Date: {source.date}",
           f"Narration: {narration_hash(doc)[:12]}", "Re-checked:", ""]
    if source.kind == "post":
        out.append(f"Source: the lab-to-prod post {source.path.name} ({source.url}) and its merged work.")
    elif source.kind == "notes":
        out.append(f"Source: the study notes {source.path.name} and the code and run outputs next to them.")
    else:
        out.append(f"Source: the study lesson {source.path.name}.")
    out += ["Check each claim against its source, then tick it. The builder found every number below in the file and",
            "line it names; check that the sentence uses it in the same sense.", ""]
    for entry in source.work:
        out.append(f"- [ ] The work behind the post: {entry['id']} in {entry.get('repo', '?')}, merged "
                   f"{entry.get('merged', '?')}: {entry.get('what', '')} - source: {entry.get('ref', '?')}")
    out += [f"- [ ] {c}" for c in built.file_claims]
    seen: set[tuple[str, str]] = set()
    for claim in built.claims:
        key = (claim.text, ",".join(n for n, _ in claim.numbers))
        if key in seen:
            continue
        seen.add(key)
        refs = ", ".join(f"{n} at {f.ref()}" for n, f in claim.numbers if f)
        out.append(f"- [ ] \"{claim.text}\" ({claim.where}) - source: {refs}")
    return "\n".join(out) + "\n"


_URL = re.compile(r"https?://[^\s)\]>'\"`]+")
SAME_SOURCE = 0.5  # share of links two sources have in common (of all their links) to count as the same source
_PART = re.compile(r"\bpart\s*\d+\b", re.I)


def links_of(text: str) -> set[str]:
    return {u.rstrip(".,;:") for u in _URL.findall(text)}


def earlier_sources(source: Source, title: str = "") -> list[str]:
    """Other sources under the same ``samples/`` folder whose links mostly match this source's: an earlier video of
    the same lecture or article, which a new video would repeat. Empty when the title says "part N"."""
    if _PART.search(title):
        return []
    here = source.path.resolve()
    root = next((p for p in here.parents if p.name == "samples"), None)
    own = set().union(*(links_of(t) for t in source.texts.values())) if source.texts else set()
    if root is None or len(own) < 2:
        return []
    skip = (".talk.md", ".factcheck.md", ".lesson.md")
    found = []
    for path in sorted(root.rglob("*.md")):
        if path.name.endswith(skip) or path.name == "README.md" or path.resolve() == here \
                or path.resolve().parent == source.folder.resolve():
            continue
        try:
            theirs = links_of(path.read_text(encoding="utf-8"))
        except OSError:
            continue
        if len(theirs) >= 2 and len(own & theirs) / len(own | theirs) >= SAME_SOURCE:
            found.append(str(path.relative_to(root.parent)))
    return found


_REF = re.compile(r"^(\S+) at (.+):(\d+)$")


def stale_claims(text: str, source: Source) -> list[str]:
    """Auto claims of a reviewed fact check (``"..." (id) - source: N at FILE:LINE, ...``) whose cited source line no
    longer holds the number: the source changed after the review, so the claims point at old lines."""
    stale = []
    for _, body in factcheck_claims(text):
        if " - source: " not in body:
            continue
        for ref in body.rsplit(" - source: ", 1)[1].split(", "):
            m = _REF.match(ref.strip())
            if not m or m.group(2) not in source.texts:
                continue
            number, name, line = m.group(1), m.group(2), int(m.group(3))
            rows = source.texts[name].splitlines()
            held = {_key(n) for n in numbers_in(rows[line - 1])} if 0 < line <= len(rows) else set()
            if _key(number) not in held:
                stale.append(f"{number} at {name}:{line}")
    return list(dict.fromkeys(stale))


def stills_used(doc: dict[str, Any]) -> list[str]:
    return list(dict.fromkeys(s["visual"]["image"] for s in doc["scenes"]))


@dataclass
class Written:
    folder: Path
    topic: Path
    scenes: Path
    factcheck_ready: bool
    narration: str
    job: str
    count: int
    notes: list[str] = field(default_factory=list)  # warnings of the build (issue-123 checks before STRICT_FROM)


def write_source(source_path: str | Path, talk_path: str | Path, out: Path, library: Path | None = None,
                 shorts: int = SHORTS) -> Written:
    """Write scenes.json, topic.json, voices.json, factcheck.md (the reviewed one next to the talk file when it
    exists, else a draft), script.md, the stills and the panel pictures into ``out``."""
    from .pipeline import script_markdown

    source, talk = load_source(source_path), load_talk(talk_path)
    lib = None if talk.narrated else load_library(library)
    job = job_name(source, talk)
    built = build_scenes(source, talk, lib, seed=job)
    out.mkdir(parents=True, exist_ok=True)
    if lib is not None:
        (out / "library").mkdir(exist_ok=True)
        for rel in stills_used(built.doc):
            shutil.copy2(lib.folder / Path(rel).name, out / "library" / Path(rel).name)
    if built.media:
        (out / "media").mkdir(exist_ok=True)
        for path in built.media:
            shutil.copy2(path, out / "media" / path.name)
    _write_json(out / "scenes.json", ytcopy_doc(built.doc, video_copy(source, talk, Path(talk_path))))
    _write_json(out / "topic.json", topic_file(job, source, shorts, talk))
    _write_json(out / "voices.json", explainer_voices(source.kind, source, talk.narrated))
    (out / "script.md").write_text(script_markdown(built.doc, talk.lang), encoding="utf-8")
    talk_path = Path(talk_path)
    reviewed = talk_path.with_name(talk_path.name.replace(".talk.md", "") + ".factcheck.md")
    if reviewed.is_file():
        stale = stale_claims(reviewed.read_text(encoding="utf-8"), source)
        if stale:
            source.refuse(
                f"{reviewed.name} cites source lines that no longer hold their number ({'; '.join(stale[:6])}): the "
                "source moved since the review. Move the reviewed file aside, build a fresh draft with --build-only, "
                "and merge the hand-checked claims back under the new auto claims")
        shutil.copy2(reviewed, out / "factcheck.md")
    else:
        (out / "factcheck.md").write_text(draft_factcheck(source, built), encoding="utf-8")
    write_origin(out, reviewed)
    return Written(folder=out, topic=out / "topic.json", scenes=out / "scenes.json", factcheck_ready=reviewed.is_file(),
                   narration=narration_hash(built.doc)[:12], job=job, count=len(built.doc["scenes"]),
                   notes=list(source.warnings))


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def ytcopy_doc(doc: dict[str, Any], copy: dict[str, Any]) -> dict[str, Any]:
    """``doc`` with the ``youtube`` block right after its title (left out when there are no fields)."""
    out: dict[str, Any] = {}
    for key, value in doc.items():
        if key != "youtube":
            out[key] = value
        if key == "title" and copy:
            out["youtube"] = copy
    return out


# --- a draft talk --------------------------------------------------------------------------------------------------


def _functions(path: Path) -> list[tuple[str, int, int]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return []
    return [(n.name, n.lineno, n.end_lineno or n.lineno) for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def draft_talk(source: Source) -> str:
    """A starting talk: the sections, the source's own sentences and its code and output cards; every place a person
    must write is a ``TODO`` line, which the builder refuses until it is written."""
    out = [f"Title: {video_title(source, Talk('', '', []))}", "", "## Intro {classroom}",
           "Lan: Hello, and welcome. I'm Lan.", "Minh: And I'm Minh.", ""]
    if source.kind == "post":
        _, body = front_matter(source.texts["post.md"])
        note = body.split("## linkedin", 1)[1].split("\n## ", 1)[0] if "## linkedin" in body else body
        out += ["## The problem {cafe}"]
        if (source.folder / "image.png").is_file():
            out.append("[image image.png]")
        for n, sentence in enumerate(s for s in split_lines(note) if not s.startswith("#")):
            out.append(f"{'Lan' if n % 2 == 0 else 'Minh'}: {sentence}")
        out += ["", "## The code {desk}"]
        for script in sorted(source.folder.glob("*.py")):
            for name, a, b in _functions(script):
                out += [f"[code {script.name} {a}-{min(b, a + MAX_CODE_LINES - 1)} | {name}()]",
                        f"Minh: TODO what {name}() does."]
        out += ["", "## The number {classroom}"]
        for expected in sorted(source.folder.glob("*.expected")):
            n_lines = len(expected.read_text(encoding="utf-8").splitlines())
            out += [f"[output {expected.name} 1-{min(n_lines, MAX_CODE_LINES)}]", "Lan: TODO what the output shows."]
        out += ["", "## The limit {cafe}", "[still]", "Minh: TODO what it does not show.", "",
                "## Recap {classroom}", "Lan: TODO the lesson in one line.", "Minh: See you in the next one."]
    else:
        sections = lesson_sections(source.texts[source.path.name])
        for title in LESSON_SECTIONS[:3]:
            out += [f"## {title.capitalize()}", f"Lan: TODO teach the {title}.", ""]
        out += ["## Quiz {exam}", "[still]"]
        quiz = next(v for k, v in sections.items() if k.startswith("quiz"))
        for n, (q, a) in enumerate(quiz_items(quiz), 1):
            out += [f"Lan: Question {n}. {q} [pause 8]", f"Minh: {a}"]
        out += ["", "## Recap {classroom}", "Lan: TODO the lesson in one line.", "Minh: See you in the next one."]
    return "\n".join(out) + "\n"


# --- after the render: the description -------------------------------------------------------------------------------


def description_intro(source: Source, lang: str = "en", narrated: bool = False) -> str:
    """The top text of a description. It has no AI text (decided 2026-12-11 and 2026-12-23; ``docs/voices.md``)."""
    lines = []
    if source.kind == "notes":
        meta = source.meta
        lines.append(meta.get("summary") or source.title)
        lines += [meta[k] for k in ("credit", "link", "licence") if meta.get(k)]
    links = []
    if source.kind == "post":  # a narrated video keeps them too (they were lost when it returned early)
        links.append(f"Post: {source.url}")
        for entry in source.work:
            if entry.get("ref", "").startswith("http"):
                links.append(f"The work ({entry['id']}, merged {entry.get('merged', '?')}): {entry['ref']}")
    if narrated:
        return "\n\n".join((lines or [source.title]) + links)
    if source.kind == "post":
        lines.append(f"The project work behind the Lab to Prod post \"{source.title}\", explained by two characters, "
                     f"{NAMES[HER]} and {NAMES[HIM]}: the problem, the code that runs, the measured number and its limit.")
        lines += links
    else:
        lines.append(f"A study lesson explained by two characters, {NAMES[HER]} and {NAMES[HIM]}: {source.title}. "
                     "The concept, a worked example, the edge cases and a short quiz; answer aloud in the pauses.")
    return "\n\n".join(lines)


def write_description(source: Source, job: Path, name: str) -> tuple[Path, Path]:
    """After a render: ``<name>.<lang>.description.txt``, a preview of the description stage-upload builds from the
    ``youtube`` block of the job's scenes.json (the channel template), and ``<name>.<lang>.intro.txt``, the older
    generic top text (only for ``stage-upload --description-file``)."""
    from .publish import chapters, video_description

    doc = json.loads((job / "scenes.json").read_text(encoding="utf-8"))
    lang = doc["languages"][0]
    narrated = all("speaker" not in s for s in doc["scenes"])
    video = job / f"{name}.{lang}.mp4"
    timeline = json.loads(video.with_suffix(".timeline.json").read_text(encoding="utf-8"))
    marks = chapters(doc, timeline, lang, doc["title"][lang])
    text = description_intro(source, lang, narrated)
    intro = job / f"{name}.{lang}.intro.txt"
    intro.write_text(text + "\n", encoding="utf-8")
    desc = job / f"{name}.{lang}.description.txt"
    desc.write_text(video_description(doc, lang, marks) + "\n", encoding="utf-8")
    return intro, desc
