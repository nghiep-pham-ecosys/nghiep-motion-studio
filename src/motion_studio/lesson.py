"""One daily English lesson -> one long video, an audio file and Shorts (``motion-studio lesson``).

A lesson file (Markdown, public-safe, copied from the study book) holds five
sections, each a ``### (a)`` ... ``### (e)`` heading. (d) and (e) go together: a
lesson without both is a short lesson (no IELTS parts, 8 chapters, 9-15 minutes):

* (a) words: a table ``| word | Vietnamese meaning | example |``;
* (b) a script in a blockquote, marked with ``/`` (short pause), ``//`` (long
  pause) and ``**bold**`` (stress), plus notes such as the hard sounds;
* (c) a model interview answer: the question (``*"..."*``), the frame
  (``**step → step → ...**``), the answer as ``**Label:** text`` paragraphs and
  the follow-up question with a hint after ``→``;
* (d) IELTS Speaking: the band 7 notes, an optional ``**Sample:** line`` (what the
  examiner says about the sample), Part 1 and Part 3 as ``**Q: ...**``
  followed by the answer, the Part 2 cue card (an italic paragraph) and its
  answer, and the useful phrases (``a · b · c``);
* (e) IELTS Writing Task 2: the prompt (bold), the essay paragraphs, and the
  "why band 7" bullets ``- **Label:** note``.

Optional, all in the header except the last: ``Title: ...`` is the video title as written (without it the title is
"English for engineers: <topic>"); ``Open:`` with ``- Lan: ...`` and ``- Minh: ...`` lines under it plays those lines
first, before anyone says who they are; ``**Scene:** line`` in (c) replaces
"Now a job interview. I ask, and Minh answers." when the question is not a job interview.

A ``[seed N]`` right after a sentence that a character says is its voice seed (``_take_seeds``): every scene in which
that character says exactly this sentence at normal speed gets it as ``voice_seed``. Both characters have preset voices
today, which take no seed, so ``build_scenes`` refuses the mark until ``ENGINES`` names an engine that draws from one.

``build_scenes`` turns it into one scenes.json of ten parts, played by two
original characters (``samples/characters``): Lan (her: teacher, interviewer,
examiner; Kokoro ``af_heart``) and Minh (him: learner, candidate; Kokoro
``am_michael``). Both are preset Kokoro voices, never the owner's clone. Slow lines
use the same voice at speed 0.8 (``af_heart@0.8``). Repeat silences come from
the ``pause`` of each dialogue visual: ``scale`` x the line's length +
``add_s``.

Two looks: ``flat`` (the SVG characters and rooms of ``samples/characters``,
the ``dialogue`` visual) and ``illustrated`` (anime stills of the same two
characters from the library that ``motion-studio images-library`` draws on
the local GPU: chibi figures, with clean anime mixed in for whole parts; the
``illustrated`` visual: a slow camera move and a big speech bubble).
``illustrate`` picks a still per line (``images.pick_shots``, in an order
seeded by the job name) in the place of the part (``PLACES``); every still
shows the one who speaks, and a question or a hand-over shows both. The
camera move of each line comes from its intent (``cues``).

``write_source`` writes the scenes, a topic file, a voices config, the fact
check and the character files (or the stills used) into a folder; ``run`` hands that topic to the
``video`` pipeline (voice, visuals, render, subtitles, gate, Shorts) and then
writes the audio-only file (m4a with chapters), the description with chapter
timestamps and a bilingual SRT where a Vietnamese line exists.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from .gate import ORIGIN_NAME, STRICT_FROM, narration_hash, strict
from . import cues, seeds, ytcopy
from .images import Library, focus_for, is_two_shot, load_library, pick_shots
from .narrate import split_lines
from .render import aac_args
from .tts import SEEDED_ENGINES

HER, HIM = "her", "him"
VOICES = {HER: "af_heart", HIM: "am_michael"}
ENGINES = {HER: "kokoro", HIM: "kokoro"}
STAND_IN = "bm_george"  # required by the voices schema; never read: the narrator needs no reference clip
SLOW = 0.8
NAMES = {HER: "Lan", HIM: "Minh"}
LOOKS = ("flat", "illustrated")
# The library place of each part in the illustrated look (the flat look keeps the scenery of PARTS).
PLACES = {"intro": "classroom", "words": "classroom", "listen": "cafe", "shadowing": "cafe", "listen-again": "cafe",
          "answer": "interview", "follow-up": "interview", "speaking": "exam", "writing": "desk", "recap": "classroom"}
# The audio-only file is sent as a file, where the limit is 30 MiB: mono speech AAC, sized from the duration.
AUDIO_CAP_BYTES = 28 * 1024 * 1024
AUDIO_MAX_KBPS = 96  # more adds size, not clarity, to mono speech
AUDIO_MIN_KBPS = 48  # below this ffmpeg's AAC encoder starts to blur speech
AUDIO_SPARE = 0.05  # share of the cap kept free: the encoder only averages the bitrate it is asked for
AUDIO_CONTAINER_KBPS = 3.0  # sample tables of the m4a (about 47 AAC frames a second) and the chapters
# The mean of both sides keeps the level (``-ac 1`` adds 3 dB). The limiter holds isolated peaks at -4 dBFS, because an
# encode at these bitrates raises the true peak of speech by about 3 dB (measured on synthetic speech). The source must
# be stereo, as every render is: a mono one would come out 6 dB too quiet.
AUDIO_FILTER = "pan=mono|c0=0.5*c0+0.5*c1,alimiter=limit=0.630957:attack=1:release=50:level=disabled:latency=1"
SAMPLE_LINE = "This is a band 7 sample."  # a lesson can say it more carefully: ``**Sample:** ...`` in section (d)
MAX_TITLE = 100  # characters, YouTube's limit
GATE_WINDOW = (1200.0, 1800.0)  # 20-30 minutes
SHORT_GATE_WINDOW = (540.0, 900.0)  # 9-15 minutes: a lesson without (d) and (e), aimed at 10-12
IELTS_PARTS = ("speaking", "writing")
CHARACTER_FILES = ("her.svg", "him.svg", "classroom.svg", "interview.svg", "exam.svg", "desk.svg")
PARTS = (  # (key, chapter, scenery)
    ("intro", "Intro", "classroom"),
    ("words", "Words", "classroom"),
    ("listen", "Listen", "desk"),
    ("shadowing", "Shadowing", "desk"),
    ("listen-again", "Listen again", "desk"),
    ("answer", "Model answer", "interview"),
    ("follow-up", "Follow-up", "interview"),
    ("speaking", "IELTS Speaking (band 7)", "exam"),
    ("writing", "IELTS Writing (band 7)", "desk"),
    ("recap", "Recap", "classroom"),
)
# Pause after a line: scale x its length + add_s. "/" is shorter than "//"; repeat lines always get a pause.
PAUSES: dict[str, dict[str, Any]] = {
    "word": {"scale": 1.0, "add_s": 1.2, "cue": "Your turn"},
    "example": {"scale": 1.0, "add_s": 0.8, "cue": "Your turn"},
    "/": {"scale": 1.0, "add_s": 0.5, "cue": "Your turn"},
    "//": {"scale": 1.2, "add_s": 1.2, "cue": "Your turn"},
    "sentence": {"scale": 1.0, "add_s": 0.7, "cue": "Your turn"},
    "phrase": {"scale": 1.0, "add_s": 0.8, "cue": "Your turn"},
    "answer": {"scale": 0.0, "add_s": 20.0, "cue": "Answer aloud"},
    "prepare": {"scale": 0.0, "add_s": 60.0, "cue": "Prepare: 1 minute"},
    "read": {"scale": 0.0, "add_s": 3.0},
    "hints": {"scale": 0.0, "add_s": 8.0},
}
NUMBERS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
           "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty")


class LessonError(ValueError):
    """The lesson file is missing a part or a part cannot be read; the message says which."""


# --- the lesson file ---------------------------------------------------------------------------------------------------


@dataclass
class Word:
    term: str
    gloss: str
    example: str


@dataclass
class Phrase:
    text: str  # with **bold** marks
    mark: str  # "/" short pause, "//" long pause


@dataclass
class QA:
    question: str
    answer: str


@dataclass
class Lesson:
    date: str
    title: str
    source: str  # the post the lesson comes from ("" when the header names none)
    words: list[Word]
    script: list[list[Phrase]]  # paragraphs of phrases
    script_notes: list[tuple[str, str]]  # (label, text), e.g. the hard sounds
    question: str
    frame: list[str]  # the answer's frame in Vietnamese, one item per step
    answer: list[tuple[str, str]]  # (label, paragraph)
    follow_up: str
    hint: str  # Vietnamese hint after the arrow
    speaking_notes: str = ""  # (d) and (e) are optional together: empty in a short lesson
    part1: list[QA] = field(default_factory=list)
    cue_card: str = ""
    part2: list[str] = field(default_factory=list)
    part3: list[QA] = field(default_factory=list)
    phrases: list[str] = field(default_factory=list)
    prompt: str = ""
    essay: list[str] = field(default_factory=list)
    essay_notes: list[tuple[str, str]] = field(default_factory=list)
    video_title: str = ""  # the video title as written (``Title: ...`` in the header)
    opening: list[tuple[str, str]] = field(default_factory=list)  # (her/him, line) played first (``Open:``)
    scene_line: str = ""  # introduces a question that is not a job interview (``**Scene:** ...`` in (c))
    sample_line: str = SAMPLE_LINE  # what the examiner says about the sample (``**Sample:** ...`` in (d))
    follow_up_answer: str = ""  # optional English hint answer (``→ answer: "..."``)
    translations: dict[str, str] = field(default_factory=dict)  # English sentence -> Vietnamese line
    copy: dict[str, Any] = field(default_factory=dict)  # the YouTube copy fields of the header (ytcopy)
    shorts: dict[str, dict[str, str]] = field(default_factory=dict)  # part key -> its Short (``Short words: ...``)
    seeds: dict[tuple[str, str], seeds.Seed] = field(default_factory=dict)  # (her/him, plain sentence) -> its [seed N]

    @property
    def has_ielts(self) -> bool:
        """True when the lesson has the IELTS sections (d) and (e)."""
        return bool(self.part1 or self.essay)

    def script_text(self) -> list[str]:
        """The script's paragraphs as plain text with ``**bold**`` kept and the pause marks removed."""
        return [" ".join(p.text for p in para) for para in self.script]


def plain(text: str) -> str:
    """Text for the voice and the subtitles: no ``**`` marks, single spaces."""
    return " ".join(text.replace("**", "").split())


def _sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^###\s*\(([a-e])\)", line)
        if m:
            current = m.group(1)
            out[current] = ""
            continue
        if current:
            out[current] += line + "\n"
    return out


def _blockquote_paragraphs(text: str) -> list[str]:
    """Paragraphs of the blockquotes in ``text`` (a blank ``>`` line or a non-quote line ends one)."""
    paras, current = [], []
    for line in text.splitlines():
        if line.lstrip().startswith(">"):
            body = line.lstrip()[1:].strip()
            if body:
                current.append(body)
                continue
        if current:
            paras.append(" ".join(current))
            current = []
    if current:
        paras.append(" ".join(current))
    return paras


def _blockquote_lines(text: str) -> list[str]:
    return [line.lstrip()[1:].strip() for line in text.splitlines()
            if line.lstrip().startswith(">") and line.lstrip()[1:].strip()]


def parse_words(text: str) -> list[Word]:
    words = []
    rows = [line for line in text.splitlines() if line.strip().startswith("|")]
    for row in rows[1:]:  # the first row is the header
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        if len(cells) != 3 or not all(cells):
            raise LessonError(f"words table: a row needs 3 cells (word, meaning, example): {row.strip()}")
        words.append(Word(*cells))
    if not words:
        raise LessonError("words table: no rows under the header")
    return words


_MARK = re.compile(r"\s+(//|/)(?=\s|$)")


def parse_phrases(paragraph: str) -> list[Phrase]:
    """``A / B // C`` -> phrases with the mark that follows each; the last one ends with ``//``."""
    pieces = _MARK.split(" " + paragraph.strip())
    out = []
    for k in range(0, len(pieces), 2):
        text = pieces[k].strip()
        mark = pieces[k + 1] if k + 1 < len(pieces) else "//"
        if text:
            out.append(Phrase(text, mark))
        elif out and k + 1 < len(pieces):
            out[-1].mark = mark
    return out


def _labelled(line: str) -> tuple[str, str] | None:
    m = re.match(r"^\s*(?:[-*]\s+)?\*\*([^*]+?):?\*\*:?\s*(.*)$", line)
    return (m.group(1).strip().rstrip(":"), m.group(2).strip()) if m else None


def _quoted(text: str) -> str:
    m = re.search(r"\*\"(.+?)\"\*", text) or re.search(r"\"(.+?)\"", text)
    return m.group(1).strip() if m else ""


def _qa(lines: list[str]) -> list[QA]:
    out: list[QA] = []
    for line in lines:
        m = re.match(r"^\*\*Q:\s*(.+?)\*\*\s*(.*)$", line)
        if m:
            out.append(QA(m.group(1).strip(), m.group(2).strip()))
        elif out:
            out[-1].answer = (out[-1].answer + " " + line).strip()
    for qa in out:
        if not qa.answer:
            raise LessonError(f"IELTS speaking: the question {qa.question!r} has no answer")
    return out


def _parse_ielts(d: str, e: str) -> dict[str, Any]:
    """Sections (d) IELTS Speaking and (e) IELTS Writing as Lesson fields."""
    # (d)
    blocks = re.split(r"^\*\*Part\s+([123])\*\*.*$", d, flags=re.M)
    sample_line, notes = SAMPLE_LINE, []
    for ln in blocks[0].splitlines():
        lab = _labelled(ln)
        if lab and lab[0] == "Sample" and lab[1]:
            sample_line = lab[1]
        elif ln.strip() and not ln.lstrip().startswith(">"):
            notes.append(ln.strip())
    speaking_notes = " ".join(notes)
    parts = {blocks[k]: blocks[k + 1] for k in range(1, len(blocks) - 1, 2)}
    if set(parts) != {"1", "2", "3"}:
        raise LessonError("IELTS speaking (d): needs **Part 1**, **Part 2** and **Part 3**")
    part1 = _qa(_blockquote_lines(parts["1"]))
    cue = next((ln.strip() for ln in parts["2"].splitlines()
                if ln.strip().startswith("*") and not ln.strip().startswith("**")), "")
    cue_card = cue.strip("*").strip()
    if not cue_card:
        raise LessonError("IELTS speaking (d): Part 2 needs the cue card as an italic paragraph")
    part2 = _blockquote_paragraphs(parts["2"])
    p3_text = parts["3"]
    part3 = _qa(_blockquote_lines(p3_text))
    phrases = []
    for line in p3_text.splitlines():
        lab = _labelled(line)
        if lab and "·" in lab[1]:
            phrases = [x.strip().rstrip(".") for x in lab[1].split("·") if x.strip()]
    if not (part1 and part2 and part3):
        raise LessonError("IELTS speaking (d): every part needs questions and answers")

    # (e)
    pm = None
    for line in e.splitlines():
        if not line.lstrip().startswith(">") and (pm := re.search(r"\*\*([^*]{20,})\*\*", line)):
            break
    if not pm:
        raise LessonError("IELTS writing (e): no prompt in **bold**")
    prompt = pm.group(1).strip()
    essay = _blockquote_paragraphs(e)
    essay_notes = []
    for line in e.splitlines():
        if re.match(r"^\s*[-*]\s+", line):
            lab = _labelled(line)
            essay_notes.append(lab if lab else ("", re.sub(r"^\s*[-*]\s+", "", line).strip()))
    if not essay:
        raise LessonError("IELTS writing (e): no essay paragraphs")
    return {"speaking_notes": speaking_notes, "part1": part1, "cue_card": cue_card, "part2": part2, "part3": part3,
            "phrases": phrases, "prompt": prompt, "essay": essay, "essay_notes": essay_notes, "sample_line": sample_line}


def _take_seeds(lesson: Lesson, marks: list[seeds.Seed]) -> None:
    """Move the ``[seed N]`` marks of the spoken fields into ``lesson.seeds``. A field that is one scene takes a mark at
    its end only. A mark that is left over stands in text that is shown, or said by both characters: refused."""
    left = list(marks)  # a list: one source line can hold the same mark twice

    def clean(who: str, text: str, one_scene: bool = False) -> str:
        text, found = seeds.take(text)
        parts = split_lines(text)
        for n, seed in found.items():
            if one_scene and n != len(parts) - 1:
                raise LessonError(f"lesson line {seed.lineno}: {seeds.mark(seed.value)} goes at the end here: these "
                                  "sentences are one scene, with one seed")
            key = (who, plain(text if one_scene else parts[n]))
            other = lesson.seeds.setdefault(key, seed)
            if other.value != seed.value:
                raise LessonError(f"lesson line {seed.lineno}: {seeds.mark(seed.value)}, but line {other.lineno} gives the "
                                  f"same sentence of {NAMES[who]} {seeds.mark(other.value)}")
            left.remove(seed)
        return text

    try:
        for word in lesson.words:
            word.example = clean(HER, word.example, True)
        for k, para in enumerate(lesson.script):
            clean(HIM, " ".join(p.text for p in para))  # a sentence can span phrases
            for phrase in para:
                phrase.text = seeds.untagged(phrase.text)
            lesson.script[k] = [p for p in para if p.text]
        lesson.opening = [(who, clean(who, line, True)) for who, line in lesson.opening]
        for name in ("scene_line", "question", "follow_up"):
            setattr(lesson, name, clean(HER, getattr(lesson, name), True))
        lesson.answer = [(label, clean(HIM, para)) for label, para in lesson.answer]
        lesson.follow_up_answer = clean(HIM, lesson.follow_up_answer)
        for qa in (*lesson.part1, *lesson.part3):
            qa.question, qa.answer = clean(HER, qa.question, True), clean(HIM, qa.answer)
        lesson.cue_card, lesson.prompt = clean(HER, lesson.cue_card), clean(HER, lesson.prompt)
        lesson.part2 = [clean(HIM, para) for para in lesson.part2]
        lesson.essay = [clean(HIM, para) for para in lesson.essay]
    except seeds.SeedError as exc:
        raise LessonError(f"lesson {exc}") from exc
    if left:
        raise LessonError(f"lesson line {left[0].lineno}: {seeds.mark(left[0].value)} stands where no single voice line can take "
                          "it; it goes right after a sentence of an 'Open:' line, a word's example, the script, a "
                          "question (inside its quotes), an answer, the cue card or the essay")


def parse_lesson(text: str, translations: dict[str, str] | None = None) -> Lesson:
    lines = text.splitlines()
    try:
        lines = [ln if ln.startswith("<!--") else seeds.tag(ln, n) for n, ln in enumerate(lines, 1)]
    except seeds.SeedError as exc:
        raise LessonError(f"lesson {exc}") from exc
    marks = [seed for ln in lines for seed in seeds.tagged(ln)]
    if marks:
        text = "\n".join(lines)
    head = next((ln for ln in lines if ln.startswith("# ")), "")
    m = re.match(r"^#\s+Lesson\s+(\d{4}-\d{2}-\d{2})\s*:?\s*(.*)$", head)
    if not m:
        raise LessonError("the first heading must be '# Lesson YYYY-MM-DD: <title>'")
    date, title = m.group(1), m.group(2).strip()
    source = _quoted(title) if "post" in title.lower() else ""
    sec = _sections(text)
    copy, shorts = lesson_copy(lines)
    own_title, opening = lesson_opening(lines)
    missing = [k for k in "abc" if k not in sec]
    if missing:
        raise LessonError(f"missing section(s) {', '.join(f'(' + k + ')' for k in missing)}")
    if ("d" in sec) != ("e" in sec):
        raise LessonError("write both IELTS sections (d) and (e), or neither for a short lesson")
    bad = [k for k in IELTS_PARTS if k in shorts and "d" not in sec]
    if bad:
        raise LessonError(f"Short {', '.join(bad)}: a short lesson has no IELTS part")

    words = parse_words(sec["a"])

    script = [parse_phrases(p) for p in _blockquote_paragraphs(sec["b"])]
    script = [p for p in script if p]
    if not script:
        raise LessonError("script (b): no blockquote")
    script_notes = []
    for line in sec["b"].splitlines():
        if line.lstrip().startswith(">"):
            continue
        lab = _labelled(line)
        if lab and lab[1]:
            script_notes.append(lab)

    c = sec["c"]
    question_line = next((ln for ln in c.splitlines() if "*\"" in ln and "follow" not in ln.lower()), "")
    question = _quoted(question_line)
    if not question:
        raise LessonError("model answer (c): no question in *\"...\"*")
    fm = re.search(r"\*\*([^*]*→[^*]*)\*\*", c)
    frame = [x.strip() for x in fm.group(1).split("→")] if fm else []
    scene_line = next((lab[1] for lab in map(_labelled, c.splitlines()) if lab and lab[0] == "Scene"), "")
    if len(re.findall(r"\*\*\s*scene\s*:?\s*\*\*", c, re.I)) != bool(scene_line):
        raise LessonError("(c): write '**Scene:** line' once, outside the quote, with text after it")
    answer = []
    for para in _blockquote_paragraphs(c):
        lab = _labelled(para)
        if not lab:
            raise LessonError(f"model answer (c): a paragraph must start with **Label:** ({para[:40]!r})")
        answer.append(lab)
    if not answer:
        raise LessonError("model answer (c): no answer paragraphs")
    follow_line = next((ln for ln in c.splitlines() if "follow-up" in ln.lower() or "follow up" in ln.lower()), "")
    follow_up = _quoted(follow_line)
    if not follow_up:
        raise LessonError("model answer (c): no follow-up question in *\"...\"*")
    after = follow_line.split("→", 1)[1].strip() if "→" in follow_line else ""
    am = re.search(r"answer:\s*\"(.+?)\"", after)
    follow_up_answer = am.group(1).strip() if am else ""
    hint = re.sub(r"^(gợi ý|hint)\s*:\s*", "", re.sub(r"answer:\s*\".+?\"\s*;?", "", after), flags=re.I).strip()

    ielts = _parse_ielts(sec["d"], sec["e"]) if "d" in sec else {}
    lesson = Lesson(date=date, title=title, source=source, words=words, script=script, script_notes=script_notes,
                    question=question, frame=frame, answer=answer, follow_up=follow_up, hint=hint,
                    video_title=own_title, opening=opening, scene_line=scene_line,
                    follow_up_answer=follow_up_answer, translations=dict(translations or {}),
                    copy=copy, shorts=shorts, **ielts)
    if marks:
        _take_seeds(lesson, marks)
    return lesson


def lesson_opening(lines: list[str]) -> tuple[str, list[tuple[str, str]]]:
    """The optional ``Title:`` and ``Open:`` of the header: the video title, and the lines played before the intro."""
    who = {name: key for key, name in NAMES.items()}
    title, opening, reading, seen = "", [], False, False
    for line in lines:
        if re.match(r"^###\s*\(", line):
            break
        if m := re.match(r"^(title|open)\s*:\s*(.*)$", line, re.I):
            key, value = m.group(1), m.group(2).strip()
            if key not in ("Title", "Open"):
                raise LessonError(f"write 'Title:' or 'Open:' with a capital letter ({line.strip()!r})")
            if key == "Title":
                if title or not value:
                    raise LessonError("Title: write it once, with text after it")
                title, reading = " ".join(value.split()), False
                if len(title) > MAX_TITLE:
                    raise LessonError(f"Title: at most {MAX_TITLE} characters (got {len(title)})")
            else:
                if seen or value:
                    raise LessonError("Open: write it once, with the lines under it")
                reading = seen = True
            continue
        m = re.match(r"^\s*-\s+(\w+):\s*(.+)$", line)
        if m and m.group(1) in who and not reading:
            raise LessonError(f"a spoken line outside 'Open:' ({line.strip()!r})")
        if not reading or not line.strip():
            continue
        if m and m.group(1) in who:
            opening.append((who[m.group(1)], m.group(2).strip()))
        elif opening and re.match(r"^([A-Z]\w*( [\w-]+)?:|<!--|Listening )", line):
            reading = False  # the next field of the header
        else:
            raise LessonError(f"Open: write '- {NAMES[HER]}: line' or '- {NAMES[HIM]}: line' ({line.strip()!r})")
    if seen and not opening:
        raise LessonError("Open: no lines under it")
    return title, opening


def lesson_copy(lines: list[str]) -> tuple[dict[str, Any], dict[str, dict[str, str]]]:
    """The copy fields and the Shorts of the header (the lines before ``### (a)``)."""
    head = []
    for line in lines:
        if re.match(r"^###\s*\(", line):
            break
        head.append(line)
    try:
        reader = ytcopy.read_header(head, "lesson header")
        copy = reader.block()
    except ytcopy.CopyError as exc:
        raise LessonError(str(exc)) from exc
    keys = [key for key, _, _ in PARTS]
    bad = [str(k) for k in reader.shorts if k not in keys]
    if bad:
        raise LessonError(f"Short {', '.join(bad)}: name the part the Short starts in ('Short words: title | line | "
                          f"Vietnamese line'), one of {', '.join(keys)}")
    return copy, {str(k): v for k, v in reader.shorts.items()}


def read_translations(path: Path) -> dict[str, str]:
    """Optional ``<lesson>.vi.tsv``: ``English sentence<TAB>Vietnamese line`` per row (``#`` starts a comment)."""
    out = {}
    if not path.is_file():
        return out
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        en, sep, vi = line.partition("\t")
        if not sep or not en.strip() or not vi.strip():
            raise LessonError(f"{path.name}:{n}: write 'English<TAB>Vietnamese'")
        out[plain(en)] = vi.strip()
    return out


def load_lesson(path: str | Path) -> Lesson:
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise LessonError(f"cannot read {path}: {exc}") from exc
    return parse_lesson(text, read_translations(path.with_name(path.name.replace(".lesson.md", "") + ".vi.tsv")))


# --- scenes ------------------------------------------------------------------------------------------------------------


def sentences(text: str) -> list[str]:
    """Sentences of a paragraph, ``**bold**`` marks kept."""
    return split_lines(text)


def number(n: int) -> str:
    return NUMBERS[n] if 0 <= n < len(NUMBERS) else str(n)


def _ordinal(n: int) -> str:
    return ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")[n - 1] if 1 <= n <= 10 \
        else str(n)


def _bold_part(paragraph: str, part: str) -> str:
    """``paragraph`` with ``part`` (a sentence or phrase in it) in bold and its own bold marks dropped."""
    flat, target = plain(paragraph), plain(part)
    i = flat.find(target)
    if i < 0:
        return flat
    return f"{flat[:i]}**{target}**{flat[i + len(target):]}"


def lesson_parts(lesson: Lesson) -> tuple[tuple[str, str, str], ...]:
    """The parts the lesson plays: all of PARTS, or PARTS without the IELTS parts for a short lesson."""
    return PARTS if lesson.has_ielts else tuple(p for p in PARTS if p[0] not in IELTS_PARTS)


def gate_window(lesson: Lesson) -> tuple[float, float]:
    return GATE_WINDOW if lesson.has_ielts else SHORT_GATE_WINDOW


class Builder:
    """Collects scenes part by part; every scene is one line of one character."""

    def __init__(self, lesson: Lesson, characters: str = "characters") -> None:
        self.lesson = lesson
        self.plan = lesson_parts(lesson)
        self.characters = characters
        self.scenes: list[dict[str, Any]] = []
        self.parts: list[str] = []  # the part key of each scene
        self.part_index = 0
        self.part_key = ""
        self.counter: dict[str, int] = {}
        self._chapter_pending = ""

    def part(self, key: str) -> None:
        self.part_index = next(k for k, p in enumerate(self.plan) if p[0] == key)
        self.part_key = key
        self._chapter_pending = self.plan[self.part_index][1]

    def say(self, who: str, text: str, *, slow: bool = False, board: dict[str, Any] | None = None,
            sub: str | None = None, pause: str | None = None, tag: str = "line") -> dict[str, Any]:
        key, chapter, scenery = self.plan[self.part_index]
        n = self.counter.get(f"{key}-{tag}", 0) + 1
        self.counter[f"{key}-{tag}"] = n
        caption: dict[str, str] = {"text": " ".join(text.split())}
        vi = sub or self.lesson.translations.get(plain(text))
        if vi:
            caption["sub"] = vi
        visual: dict[str, Any] = {
            "kind": "dialogue",
            "scenery": f"{self.characters}/{scenery}.svg",
            "cast": {HER: f"{self.characters}/her.svg", HIM: f"{self.characters}/him.svg"},
            "talk": who,
            "part": f"{self.part_index + 1} · {chapter}",
            "caption": caption,
        }
        if board:
            visual["board"] = board
        if pause:
            visual["pause"] = dict(PAUSES[pause])
        scene: dict[str, Any] = {
            "id": f"{key}-{tag}-{n}",
            "speaker": f"{who}-slow" if slow else who,
            "narration": {"en": plain(text)},
            "duration_s": 1,  # a floor only: the narration (and the pause) set the real length
            "visual": visual,
        }
        if self._chapter_pending:
            scene["chapter"] = {"en": self._chapter_pending}
            self._chapter_pending = ""
        if not slow and (seed := self.lesson.seeds.get((who, plain(text)))):
            scene["voice_seed"] = seed.value
        self.scenes.append(scene)
        self.parts.append(key)
        return scene


def _board(title: str, *lines: tuple[str, str]) -> dict[str, Any]:
    return {"title": title, "lines": [{"style": style, "text": text} for style, text in lines if text]}


def _word_card(lesson: Lesson, i: int, highlight_example: bool = False) -> dict[str, Any]:
    w = lesson.words[i]
    example = f"**{w.example}**" if highlight_example else w.example
    return _board(f"Word {i + 1} of {len(lesson.words)}", ("big", w.term), ("vi", w.gloss), ("body", example))


def _paragraph_board(title: str, paragraph: str, current: str) -> dict[str, Any]:
    return _board(title, ("body", _bold_part(paragraph, current)))


def _full_intro(b: Builder, n_words: int, outline: dict[str, Any]) -> None:
    lesson = b.lesson
    b.say(HER, f"Hello, and welcome to English for engineers. I'm {NAMES[HER]}.", board=outline)
    b.say(HIM, f"And I'm {NAMES[HIM]}. I'm learning with you.", board=outline)
    if lesson.source:
        b.say(HER, f"Today's lesson comes from the post: {lesson.source}.", board=outline)
    else:
        b.say(HER, f"Today's topic: {plain(lesson.title)}.", board=outline)
    b.say(HER, f"You will learn {number(n_words)} words, shadow a short story, and practise an interview answer.",
          board=outline)
    if lesson.has_ielts:
        b.say(HIM, "Then we do IELTS speaking and writing, with band 7 samples.", board=outline)
    b.say(HER, "Let's start.", board=outline)


def _short_intro(b: Builder, n_words: int, outline: dict[str, Any]) -> None:
    """After an ``Open:``: no welcome."""
    b.say(HER, f"Let's practise that. I'm {NAMES[HER]}, and this is {NAMES[HIM]}.", board=outline)
    b.say(HER, f"You get {number(n_words)} words, a short story to shadow, and an answer to practise.", board=outline)
    if b.lesson.has_ielts:
        b.say(HIM, "After that, the same topic in IELTS speaking and writing.", board=outline)


def _ielts_parts(b: Builder, lesson: Lesson, his_name: str) -> None:
    """Parts 8 and 9 of a full lesson: IELTS Speaking (she examines, he answers) and IELTS Writing."""
    # 8. IELTS Speaking: she is the examiner, he the candidate
    b.part("speaking")
    b.say(HER, f"Now IELTS Speaking. I am the examiner, and {his_name} is the candidate. "
               + lesson.sample_line, board=_board("IELTS Speaking · band 7", ("vi", lesson.speaking_notes)))
    b.say(HER, "Let's begin with Part 1.", board=_board("Part 1", *(("bullet", qa.question) for qa in lesson.part1)))
    for qa in lesson.part1:
        board = _board("Part 1", ("body", f"“{qa.question}”"))
        b.say(HER, qa.question, board=board, tag="question")
        for s in sentences(qa.answer):
            b.say(HIM, s, board=_paragraph_board(f"Part 1 · {plain(qa.question)}", qa.answer, s), tag="answer")
    cue_board = _board("Part 2 · cue card", ("body", lesson.cue_card))
    b.say(HER, "Now Part 2. Here is your cue card.", board=cue_board)
    for s in sentences(lesson.cue_card):
        b.say(HER, s, board=cue_board, tag="cue")
    b.say(HER, "You have one minute to prepare. You can make notes.", board=cue_board, pause="prepare")
    b.say(HER, "Please start speaking now.", board=cue_board)
    for k, para in enumerate(lesson.part2):
        for s in sentences(para):
            b.say(HIM, s, board=_paragraph_board(f"Part 2 · paragraph {k + 1} of {len(lesson.part2)}", para, s),
                  tag="answer")
    b.say(HER, "Thank you. Now Part 3.", board=_board("Part 3", *(("bullet", qa.question) for qa in lesson.part3)))
    for qa in lesson.part3:
        b.say(HER, qa.question, board=_board("Part 3", ("body", f"“{qa.question}”")), tag="question")
        for s in sentences(qa.answer):
            b.say(HIM, s, board=_paragraph_board(f"Part 3 · {plain(qa.question)}", qa.answer, s), tag="answer")
    if lesson.phrases:
        b.say(HER, "Useful phrases from these answers. Repeat after me.",
              board=_board("Useful phrases", *(("bullet", p) for p in lesson.phrases)))
        for p in lesson.phrases:
            b.say(HER, p, pause="phrase", tag="phrase",
                  board=_board("Useful phrases", *(("bullet", f"**{q}**" if q == p else q) for q in lesson.phrases)))
    b.say(HER, f"Now repeat the Part 2 answer after {his_name}, sentence by sentence.", board=cue_board)
    for k, para in enumerate(lesson.part2):
        for s in sentences(para):
            b.say(HIM, s, pause="sentence", tag="repeat",
                  board=_paragraph_board(f"Repeat Part 2 · paragraph {k + 1} of {len(lesson.part2)}", para, s))

    # 9. IELTS Writing: he reads the essay, she explains the band 7 notes
    b.part("writing")
    prompt_board = _board("IELTS Writing Task 2", ("body", lesson.prompt))
    b.say(HER, "Now IELTS Writing, Task 2. Here is the question.", board=prompt_board)
    for s in sentences(lesson.prompt):
        b.say(HER, s, board=prompt_board, tag="prompt")
    b.say(HIM, "Here is my essay, paragraph by paragraph.", board=prompt_board)
    for k, para in enumerate(lesson.essay):
        for s in sentences(para):
            b.say(HIM, s, board=_paragraph_board(f"Essay · paragraph {k + 1} of {len(lesson.essay)}", para, s),
                  tag="essay")
    b.say(HER, "Why is this a band 7 essay? Here are the notes.",
          board=_board("Why band 7", *(("bullet", label or text[:60]) for label, text in lesson.essay_notes)))
    for n, (label, text) in enumerate(lesson.essay_notes, 1):
        line = f"{label}." if label else "One more tip."
        b.say(HER, line, pause="read", tag="note",
              board=_board(f"Why band 7 · {n} of {len(lesson.essay_notes)}", ("big", label), ("vi", text)))


def build_scenes(lesson: Lesson, characters: str = "characters", look: str = "flat",
                 library: Library | None = None, stills: str = "library", seed: str = "") -> dict[str, Any]:
    """The scenes.json of the whole lesson: ten parts (eight in a short lesson), two characters, one line per scene.

    ``look="illustrated"`` swaps each scene's flat ``dialogue`` visual for an
    ``illustrated`` one with a still of ``library`` (referenced under ``stills/``).
    """
    if look not in LOOKS:
        raise LessonError(f"unknown look {look!r}: use {' or '.join(LOOKS)}")
    if look == "illustrated" and library is None:
        raise LessonError("the illustrated look needs the image library")
    for (who, line), mark in lesson.seeds.items():
        if ENGINES[who] not in SEEDED_ENGINES:
            raise LessonError(f"lesson line {mark.lineno}: {seeds.mark(mark.value)} has no use here ({line!r}): "
                              f"{ENGINES[who]}, the voice of {NAMES[who]}, takes no seed and reads a line the same every time")
    b = Builder(lesson, characters)
    n_words = len(lesson.words)
    his_name = NAMES[HIM]
    outline = _board("Today", *(("bullet", f"{k + 1}. {p[1]}") for k, p in enumerate(b.plan)))

    # 1. Intro
    b.part("intro")
    for who, line in lesson.opening:
        b.say(who, line, tag="open")
    if lesson.opening:
        _short_intro(b, n_words, outline)
    else:
        _full_intro(b, n_words, outline)

    # 2. Words: she teaches, he repeats
    b.part("words")
    b.say(HER, f"Part one: {number(n_words)} words. Listen, then repeat after {his_name}.",
          board=_board("Words", *(("bullet", w.term) for w in lesson.words[:8]),
                       ("small", "..." if n_words > 8 else "")))
    for i, w in enumerate(lesson.words):
        term = w.term.rstrip(".")
        b.say(HER, f"{term}.", board=_word_card(lesson, i), sub=w.gloss, tag="word")
        b.say(HIM, f"{term}.", board=_word_card(lesson, i), sub=w.gloss, pause="word", tag="repeat")
        b.say(HER, w.example, board=_word_card(lesson, i, True), tag="example")
        b.say(HIM, w.example, slow=True, board=_word_card(lesson, i, True), pause="example", tag="slow")

    # 3. Listen: he reads his story at normal speed
    paragraphs = lesson.script_text()
    b.part("listen")
    b.say(HER, f"Now listen to {his_name}'s story. Just listen, there are no pauses.",
          board=_board("Listen", *(("dim", plain(p)) for p in paragraphs[:3])))
    for k, para in enumerate(paragraphs):
        for s in sentences(para):
            b.say(HIM, s, board=_paragraph_board(f"Story, paragraph {k + 1} of {len(paragraphs)}", para, s),
                  tag="sentence")

    # 4. Shadowing: he reads slowly phrase by phrase, she gives the cue in the pauses
    b.part("shadowing")
    notes = [("bullet", f"**{label}:** {text}") for label, text in lesson.script_notes]
    b.say(HER, "Now shadow the story. Repeat each phrase in the pause: short pauses inside a sentence, "
               "longer ones after it.", board=_board("Shadowing", *notes) if notes else None)
    for k, para in enumerate(lesson.script):
        whole = " ".join(p.text for p in para)
        for phrase in para:
            b.say(HIM, phrase.text, slow=True, pause=phrase.mark,
                  board=_paragraph_board(f"Shadowing, paragraph {k + 1} of {len(lesson.script)}", whole, phrase.text),
                  tag="phrase")

    # 5. Listen again
    b.part("listen-again")
    b.say(HER, "Listen once more, at normal speed.")
    for k, para in enumerate(paragraphs):
        for s in sentences(para):
            b.say(HIM, s, board=_paragraph_board(f"Story, paragraph {k + 1} of {len(paragraphs)}", para, s),
                  tag="sentence")

    # 6. Model answer: she interviews, he answers
    b.part("answer")
    labels = [label for label, _ in lesson.answer]
    frame_vi = lesson.frame if len(lesson.frame) == len(labels) else [""] * len(labels)
    b.say(HER, lesson.scene_line or f"Now a job interview. I ask, and {his_name} answers.",
          board=_board("The situation" if lesson.scene_line else "Interview",
                       ("body", f"Frame: {' → '.join(labels)}"), ("vi", " → ".join(lesson.frame))))
    question_board = _board("The question" if lesson.scene_line else "Interview question",
                            ("body", f"“{lesson.question}”"))
    b.say(HER, lesson.question, board=question_board, tag="question")
    for label, para in lesson.answer:
        for s in sentences(para):
            b.say(HIM, s, board=_paragraph_board(f"Model answer · {label}", para, s), tag="answer")
    b.say(HER, f"Let's look at the frame of this answer. It has {number(len(labels))} steps.",
          board=_board("The frame", *(("bullet", f"**{lab}** {vi}".strip()) for lab, vi in zip(labels, frame_vi))))
    for n, ((label, para), vi) in enumerate(zip(lesson.answer, frame_vi), 1):
        b.say(HER, f"Step {_ordinal(n)}: {label}.", sub=vi or None, pause="read", tag="step",
              board=_board(f"Step {n} of {len(labels)}", ("big", label), ("vi", vi), ("dim", para)))
    b.say(HER, f"Now repeat the answer after {his_name}, sentence by sentence.", board=question_board)
    for label, para in lesson.answer:
        for s in sentences(para):
            b.say(HIM, s, pause="sentence", board=_paragraph_board(f"Repeat · {label}", para, s), tag="repeat")

    # 7. Follow-up
    b.part("follow-up")
    follow_board = _board("Follow-up question", ("body", f"“{lesson.follow_up}”"))
    b.say(HER, lesson.follow_up, board=follow_board, pause="answer", tag="question")
    hints = [h.strip() for h in re.split(r"[;；]", lesson.hint) if h.strip()]
    hint_board = _board("Hints", ("body", f"“{lesson.follow_up}”"), *(("bullet", h) for h in hints))
    if lesson.follow_up_answer:
        for s in sentences(lesson.follow_up_answer):
            b.say(HIM, s, board=hint_board, tag="answer")
    else:
        b.say(HIM, "These are the points I would make.", board=hint_board, pause="hints", tag="answer")

    if lesson.has_ielts:
        _ielts_parts(b, lesson, his_name)

    # 10. Recap: she says each word, he repeats
    b.part("recap")
    b.say(HER, f"Let's recap the {number(n_words)} words.")
    for i, w in enumerate(lesson.words):
        term = w.term.rstrip(".")
        b.say(HER, f"{term}.", board=_word_card(lesson, i), sub=w.gloss, tag="word")
        b.say(HIM, f"{term}.", board=_word_card(lesson, i), sub=w.gloss, tag="repeat")
    b.say(HER, "That's all for today. See you in the next lesson.")
    b.say(HIM, "Bye, and keep practising.")

    if look == "illustrated":
        illustrate(b.scenes, b.parts, library, stills, seed)
    voice = lambda who, slow: {"en": {"engine": ENGINES[who], "voice": VOICES[who] + (f"@{SLOW:g}" if slow else "")}}  # noqa: E731
    return {
        "version": 1,
        "title": {"en": video_title(lesson)},
        "languages": ["en"],
        "output": {"width": 1920, "height": 1080, "fps": 30},
        "theme": "light",
        "speakers": {HER: voice(HER, False), HIM: voice(HIM, False),
                     f"{HER}-slow": voice(HER, True), f"{HIM}-slow": voice(HIM, True)},
        "scenes": b.scenes,
    }


def illustrate(scenes: list[dict[str, Any]], parts: list[str], library: Library, stills: str = "library",
               seed: str = "") -> None:
    """Turn each flat ``dialogue`` visual into an ``illustrated`` one (in place): the library still of the line's place
    and speaker, the camera's focus on the speaker's face, the speaker's name; text and pause
    stay. ``focus_for`` refuses a still that does not show the speaker.

    The still order is seeded by ``seed`` (the job name); a question or a hand-over ("repeat after Minh") shows a
    two-shot, and the camera move comes from the line's intent (``cues``): a pan ends on the listener (``aim``)."""
    lines = [(part, PLACES[part], scene["visual"]["talk"]) for scene, part in zip(scenes, parts)]
    names = cues.intents([scene["narration"]["en"] for scene in scenes])
    shots = pick_shots(lines, library, seed, [cues.wants_reaction(n) for n in names])
    entries = [library.shots[shot_id] for shot_id in shots]
    opens = [k == 0 or parts[k] != parts[k - 1] for k in range(len(parts))]
    moves = cues.camera_moves(names, opens, [is_two_shot(e) for e in entries])
    for scene, entry, move in zip(scenes, entries, moves):
        flat = scene["visual"]
        talk = flat["talk"]
        visual: dict[str, Any] = {"kind": "illustrated", "image": f"{stills}/{entry['file']}",
                                  "focus": focus_for(entry, talk), "talk": talk, "move": move,
                                  "name": NAMES[talk]}
        if move == cues.PAN:
            visual["aim"] = focus_for(entry, HIM if talk == HER else HER)
        for key in ("part", "label", "caption", "board", "pause"):
            if key in flat:
                visual[key] = flat[key]
        scene["visual"] = visual


def stills_used(doc: dict[str, Any]) -> list[str]:
    """The library files the scenes of ``doc`` show (relative to their folder, e.g. ``library/cafe-him-1.jpg``)."""
    return list(dict.fromkeys(s["visual"]["image"] for s in doc["scenes"] if s["visual"]["kind"] == "illustrated"))


def video_title(lesson: Lesson) -> str:
    if lesson.video_title:
        return lesson.video_title
    topic = lesson.source or plain(lesson.title)
    title = f"English for engineers: {topic}"
    return title if len(title) <= 100 else title[:97].rstrip() + "..."


def job_name(path: Path, lesson: Lesson, look: str = "flat") -> str:
    """The job of a lesson; the illustrated look gets its own job (``-chibi``), so the renders can sit side by side."""
    stem = path.name.replace(".lesson.md", "").replace(".md", "")
    slug = re.sub(r"[^a-z0-9-]+", "-", stem.lower()).strip("-") or "lesson"
    suffix = "-chibi" if look == "illustrated" else ""
    return f"en-{lesson.date}-{slug}"[:64 - len(suffix)].rstrip("-") + suffix


# --- the job source folder -------------------------------------------------------------------------------------------


def voices_config() -> dict[str, Any]:
    """Both characters are preset voices: the narrator needs no reference clip, so no stand-in is ever read."""
    return {
        "version": 1,
        "narrator": {"en": {"engine": "kokoro", "voice": VOICES[HER]}},
        "presets": {"lesson": {
            "description": "English lesson: Lan (her) and Minh (him), preset Kokoro voices, never the clone.",
            "guest": {"en": [{"engine": "kokoro", "voice": VOICES[HIM]}]},
            "stand_in": {"en": {"engine": "kokoro", "voice": STAND_IN}},
        }},
    }


def topic_file(job: str, lesson: Lesson, shorts: int = 3) -> dict[str, Any]:
    return {
        "version": 1,
        "job": job,
        "topic": f"English lesson {lesson.date}: {plain(lesson.title)}"[:200],
        "scenes": "scenes.json",
        "factcheck": "factcheck.md",
        "languages": ["en"],
        "cast": {"en": {"preset": "lesson"}},
        "voices": "voices.json",
        "shorts": shorts,
        "gate": {"min_s": gate_window(lesson)[0], "max_s": gate_window(lesson)[1]},
    }


def draft_factcheck(lesson: Lesson, doc: dict[str, Any]) -> str:
    """A fact check to fill in: every claim unchecked, so the gate stops until a person checks them."""
    out = [f"# Fact check: {doc['title']['en']}", "", "Reviewed-by:", f"Date: {lesson.date}",
           f"Narration: {narration_hash(doc)[:12]}", "Re-checked:", "",
           "Check each claim, add a source (a dictionary or ielts.org link) and tick it.", ""]
    out += [f"- [ ] {w.term} means: {w.gloss}" for w in lesson.words]
    if lesson.has_ielts:
        out += ["- [ ] IELTS Speaking Part 2: one minute to prepare, then one to two minutes of speaking",
                "- [ ] IELTS Writing Task 2: at least 250 words in about 40 minutes"]
    return "\n".join(out) + "\n"


def find_characters(start: Path) -> Path | None:
    for folder in [start, *start.parents]:
        candidate = folder / "characters"
        if all((candidate / name).is_file() for name in CHARACTER_FILES):
            return candidate
    return None


@dataclass
class Source:
    folder: Path
    topic: Path
    scenes: Path
    factcheck_ready: bool
    narration: str  # the 12-character narration hash the fact check must name
    notes: list[str] = field(default_factory=list)  # build checks that passed with a warning (WARN/NOTE lines)


# Before the voice step (lessons: long lines fail the subtitle drift gate; a long script renders over the window).
# A spoken line longer than MAX_LINE_CHARS is refused: lessons with 121-199-character lines failed the drift gate,
# lessons with lines up to 112 passed it. One cue holds about 84 characters, so aim at about 80; the builder's own
# lines go up to 86, so the warning starts above SOFT_LINE_CHARS.
MAX_LINE_CHARS = 120
SOFT_LINE_CHARS = 90
# Planned length from the words, fitted on 18 rendered lessons (2026-11-26 to 2026-12-21; within -3.5 % / +5.4 %):
# seconds per word (slow lines x 1.25, repeat pauses add their share of the line), per scene, plus each pause's add_s.
SECONDS_PER_WORD = 0.381
SECONDS_PER_SCENE = 1.19
SLOW_FACTOR = 1.25
LENGTH_MARGIN = 0.05  # outside the gate window by more than this share: refused at build time


def estimate_seconds(doc: dict[str, Any], lang: str = "en") -> float:
    from .pipeline import count_words

    total = 0.0
    for scene in doc["scenes"]:
        words = count_words(scene["narration"][lang]) * (SLOW_FACTOR if scene.get("speaker", "").endswith("-slow")
                                                         else 1.0)
        pause = scene.get("visual", {}).get("pause") or {}
        total += SECONDS_PER_WORD * words * (1 + float(pause.get("scale", 0))) + SECONDS_PER_SCENE
        total += float(pause.get("add_s", 0))
    return total


def lint(doc: dict[str, Any], window: tuple[float, float], lang: str = "en") -> tuple[list[str], list[str]]:
    """``(errors, warnings)`` of a built lesson before any voice is made: line lengths and the planned length."""
    errors, warnings = [], []
    lines = [(s["id"], line) for s in doc["scenes"] for line in split_lines(s["narration"][lang])]
    hard = [f"{sid}: {len(line)} characters ({line[:50]!r}...)" for sid, line in lines if len(line) > MAX_LINE_CHARS]
    soft = [(sid, line) for sid, line in lines if SOFT_LINE_CHARS < len(line) <= MAX_LINE_CHARS]
    if hard:
        errors.append(f"{len(hard)} spoken line(s) over {MAX_LINE_CHARS} characters fail the subtitle drift check; "
                      "split them into short sentences: " + "; ".join(hard[:5]))
    if soft:
        sid, line = soft[0]
        warnings.append(f"{len(soft)} spoken line(s) over {SOFT_LINE_CHARS} characters, e.g. {sid} ({len(line)}); "
                        "one short sentence per cue (about 80 characters) keeps the drift check green")
    seconds = estimate_seconds(doc, lang)
    lo, hi = window
    where = f"about {seconds:.0f} s from the words, gate window {lo:g}-{hi:g} s"
    if seconds > hi * (1 + LENGTH_MARGIN):
        errors.append(f"the lesson would run {where}: shorten it (aim at about 190 words of script) before the voice step")
    elif seconds < lo * (1 - LENGTH_MARGIN):  # a warning: the planned-length check stops it before the render
        warnings.append(f"the lesson would run {where}: lengthen it before the voice step")
    elif not lo <= seconds <= hi:
        warnings.append(f"the lesson may run outside the window ({where}); the planned-length check after the voice "
                        "step decides")
    else:
        warnings.append(f"NOTE planned length {where}")
    return errors, warnings


def build_checks(doc: dict[str, Any], window: tuple[float, float], date: str) -> list[str]:
    """``lint`` at build time: its errors refuse a lesson dated on or after STRICT_FROM; an earlier one (already
    reviewed) gets them as warnings. Returns the warnings and notes to print."""
    errors, notes = lint(doc, window)
    if errors and strict(date):
        raise LessonError("; ".join(errors))
    return [f"{e} (a refusal from {STRICT_FROM})" for e in errors] + notes


def write_source(lesson_path: Path, out: Path, characters: Path | None = None, shorts: int = 3, look: str = "flat",
                 library: Path | None = None) -> Source:
    """Write scenes.json, topic.json, voices.json, factcheck.md and the character files (flat look) or the library
    stills the scenes show (illustrated look) into ``out``."""
    lesson_path = Path(lesson_path)
    lesson = load_lesson(lesson_path)
    out.mkdir(parents=True, exist_ok=True)
    if look == "illustrated":
        lib = load_library(library)
        doc = build_scenes(lesson, look=look, library=lib, seed=job_name(lesson_path, lesson, look))
        (out / "library").mkdir(exist_ok=True)
        for rel in stills_used(doc):
            name = Path(rel).name
            shutil.copy2(lib.folder / name, out / "library" / name)
    else:
        characters = characters or find_characters(lesson_path.resolve().parent)
        if characters is None:
            raise LessonError(f"no characters folder with {', '.join(CHARACTER_FILES)} next to {lesson_path} "
                              "or above it; pass --characters")
        (out / "characters").mkdir(exist_ok=True)
        for name in CHARACTER_FILES:
            shutil.copy2(characters / name, out / "characters" / name)
        doc = build_scenes(lesson, look=look)
    job = job_name(lesson_path, lesson, look)
    notes = build_checks(doc, gate_window(lesson), lesson.date)
    _write_json(out / "scenes.json", with_copy(doc, lesson, lesson_path))
    _write_json(out / "topic.json", topic_file(job, lesson, shorts))
    _write_json(out / "voices.json", voices_config())
    reviewed = lesson_path.with_name(lesson_path.name.replace(".lesson.md", "") + ".factcheck.md")
    if reviewed.is_file():
        shutil.copy2(reviewed, out / "factcheck.md")
    else:
        (out / "factcheck.md").write_text(draft_factcheck(lesson, doc), encoding="utf-8")
    write_origin(out, reviewed)
    return Source(folder=out, topic=out / "topic.json", scenes=out / "scenes.json",
                  factcheck_ready=reviewed.is_file(), narration=narration_hash(doc)[:12], notes=notes)


def write_origin(out: Path, reviewed: Path) -> Path:
    """Record where the reviewed fact check of this build lives, so a failing gate can name it."""
    path = out / ORIGIN_NAME
    _write_json(path, {"reviewed": str(Path(reviewed).resolve())})
    return path


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def with_copy(doc: dict[str, Any], lesson: Lesson, lesson_path: Path | None = None) -> dict[str, Any]:
    """The scenes doc with the ``youtube`` block (the header fields and the samples folder link) after its title and
    the Short fields on the scene that starts each part named by a ``Short <part>:`` line."""
    from .explainer import short_scene_fields, ytcopy_doc

    link = ytcopy.samples_link(lesson_path, "Lesson notes and fact check") if lesson_path else None
    copy = ytcopy.with_defaults(lesson.copy, links=[link] if link else [])
    chapter_of = {key: name for key, name, _ in PARTS}
    for key, short in lesson.shorts.items():
        scene = next(s for s in doc["scenes"] if (s.get("chapter") or {}).get("en") == chapter_of[key])
        scene.update(short_scene_fields(short, "en"))
    return ytcopy_doc(doc, copy)


# --- after the render: description, audio file, bilingual subtitles -------------------------------------------------


def description_intro(lesson: Lesson, illustrated: bool = False) -> str:
    n = len(lesson.words)
    lines = [
        f"A {'full' if lesson.has_ielts else 'short'} English lesson for engineers, played as a conversation between "
        f"two {'illustrated' if illustrated else 'animated'} characters, {NAMES[HER]} and {NAMES[HIM]}: {n} words with "
        "Vietnamese meanings, a short story to listen to and shadow, "
        + ("a model interview answer, and IELTS band 7 samples for speaking and writing." if lesson.has_ielts
           else "and a model interview answer.") + " Repeat in the pauses.",
    ]
    if lesson.source:
        lines.append(f"Material: the post \"{lesson.source}\".")
    lines.append("An audio-only version of this lesson is made for listening without a screen.")
    return "\n\n".join(lines)


def chapter_marks(doc: dict[str, Any], timeline: dict[str, Any]) -> list[tuple[int, str]]:
    from .publish import chapters

    return chapters(doc, timeline, "en", doc["title"]["en"])


def is_illustrated(doc: dict[str, Any]) -> bool:
    return any(s["visual"]["kind"] == "illustrated" for s in doc["scenes"])


def description(lesson: Lesson, doc: dict[str, Any], timeline: dict[str, Any]) -> str:
    """A preview of the description stage-upload builds (the channel template) from the ``youtube`` block."""
    from .publish import video_description

    return video_description(doc, "en", chapter_marks(doc, timeline))


def ffmetadata(title: str, marks: list[tuple[int, str]], duration_s: float, comment: str) -> str:
    """An FFMETADATA1 file with one chapter per part (for the audio-only file)."""
    esc = lambda s: re.sub(r"([=;#\\\n])", r"\\\1", s)  # noqa: E731
    out = [";FFMETADATA1", f"title={esc(title)}", f"comment={esc(comment)}"]
    ends = [t for t, _ in marks[1:]] + [duration_s]
    for (start, name), end in zip(marks, ends):
        out += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(math.floor(end * 1000))}",
                f"title={esc(name)}"]
    return "\n".join(out) + "\n"


def audio_bytes(duration_s: float, kbps: int) -> int:
    """The expected size of the audio-only file, container included."""
    return math.ceil(duration_s * (kbps + AUDIO_CONTAINER_KBPS) * 1000 / 8)


def audio_kbps(duration_s: float) -> int:
    """The bitrate that keeps ``duration_s`` of speech under the cap, at most ``AUDIO_MAX_KBPS``; refuses a duration
    that would need less than ``AUDIO_MIN_KBPS``."""
    if not (math.isfinite(duration_s) and duration_s > 0):
        raise LessonError(f"the audio-only file needs a positive duration, got {duration_s}")
    budget = AUDIO_CAP_BYTES * (1 - AUDIO_SPARE) * 8 / 1000
    kbps = math.floor(budget / duration_s - AUDIO_CONTAINER_KBPS)
    if kbps < AUDIO_MIN_KBPS:
        longest = budget / (AUDIO_MIN_KBPS + AUDIO_CONTAINER_KBPS) / 60
        raise LessonError(f"{duration_s / 60:.0f} min of audio needs {max(kbps, 0)} kbps to stay under "
                          f"{AUDIO_CAP_BYTES / 2**20:.0f} MiB, below the {AUDIO_MIN_KBPS} kbps that clear speech needs; "
                          f"split the lesson into parts of at most {math.floor(longest)} min")
    return min(kbps, AUDIO_MAX_KBPS)


def audio_cmd(video: Path, meta: Path, out: Path, kbps: int) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-i", str(video), "-i", str(meta),
            "-map", "0:a:0", "-map_metadata", "1", "-map_chapters", "1", "-vn",
            "-af", AUDIO_FILTER, *aac_args(f"{kbps}k", channels=1), str(out)]


def write_audio(video: Path, meta: Path, out: Path, duration_s: float,
                run: Callable[[list[str]], None] | None = None) -> Path:
    """Encode the audio-only file; ``out`` exists afterwards only when it is under the cap."""
    out.unlink(missing_ok=True)  # a refusal must not leave the file of an earlier run
    kbps = audio_kbps(duration_s)
    part = out.with_name(f".part-{out.name}")
    try:
        (run or _run)(audio_cmd(video, meta, part, kbps))
        size = part.stat().st_size
        if size >= AUDIO_CAP_BYTES:
            raise LessonError(f"{out.name} came out at {size / 2**20:.1f} MiB at {kbps} kbps, over the "
                              f"{AUDIO_CAP_BYTES / 2**20:.0f} MiB cap for a file to send; it was not kept")
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)
    return out


def bilingual_srt(srt_text: str, doc: dict[str, Any], timeline: dict[str, Any]) -> tuple[str, int]:
    """The SRT with the scene's Vietnamese line under each cue that has one; returns (text, cues with a VI line)."""
    from .subtitles import parse_srt, to_srt, Cue

    subs = {s["id"]: s["visual"].get("caption", {}).get("sub") for s in doc["scenes"]}
    spans = [(t["start_s"], t["start_s"] + t["duration_s"], t["id"]) for t in timeline["scenes"]]
    cues, added, last = [], 0, None
    for cue in parse_srt(srt_text):
        sid = next((i for a, b, i in spans if a <= cue.start_s < b), None)
        vi = subs.get(sid) if sid else None
        if vi and sid != last:
            cues.append(Cue(cue.start_s, cue.end_s, f"{cue.text}\n{vi}"))
            added += 1
        else:
            cues.append(cue)
        last = sid if vi else last
    return to_srt(cues), added


@dataclass
class Extras:
    audio: Path
    description: Path
    intro: Path
    bilingual: Path | None


def write_extras(lesson: Lesson, job: Path, name: str, run: Callable[[list[str]], None] | None = None) -> Extras:
    """After a passing run: the m4a (chapters, voice comment), the description and the bilingual SRT."""
    video = job / f"{name}.en.mp4"
    doc = json.loads((job / "scenes.json").read_text(encoding="utf-8"))
    timeline = json.loads(video.with_suffix(".timeline.json").read_text(encoding="utf-8"))
    marks = chapter_marks(doc, timeline)
    intro = job / f"{name}.en.intro.txt"
    intro.write_text(description_intro(lesson, is_illustrated(doc)) + "\n", encoding="utf-8")
    desc = job / f"{name}.en.description.txt"
    desc.write_text(description(lesson, doc, timeline) + "\n", encoding="utf-8")
    bilingual = None
    srt = video.with_suffix(".srt")
    if srt.is_file():
        text, added = bilingual_srt(srt.read_text(encoding="utf-8"), doc, timeline)
        if added:
            bilingual = job / f"{name}.en-vi.srt"
            bilingual.write_text(text, encoding="utf-8")
    # The audio comes last: when its size is refused, every text file is already there.
    meta = job / f".{name}.ffmetadata"
    meta.write_text(ffmetadata(doc["title"]["en"], marks, float(timeline["duration_s"]),
                               f"Voices: Kokoro {VOICES[HER]} and {VOICES[HIM]}"), encoding="utf-8")
    audio = job / f"{name}.en.m4a"
    try:
        write_audio(video, meta, audio, float(timeline["duration_s"]), run)
    finally:
        meta.unlink(missing_ok=True)
    return Extras(audio=audio, description=desc, intro=intro, bilingual=bilingual)


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise LessonError(f"{' '.join(cmd[:3])} ... failed: {proc.stderr.strip()[-400:]}")
