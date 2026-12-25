"""Find narration lines that the voice read twice, or whose audio is far too long (issue 138).

A clone voice sometimes reads a short sentence twice in one take, or leaves a
long silence or a mumble after it. Duration, loudness and drift checks do not
see that. Two rules do, per line of ``<name>.<lang>.lines.json``:

- ``read twice``: the words heard during the line hold its text two times.
  They are the words the drift check already recognised, kept per line under
  ``heard`` in ``.drift.json``, so no second model run is needed;
- ``too long``: the audio lasts more than ``MAX_LENGTH_RATIO`` times the
  expected length of the text. It needs no recogniser, so it also catches a
  second copy that the recogniser dropped, and silence.

Thresholds and the lines they were measured on: docs/spec.md, "Quality gate".
"""

from __future__ import annotations

import difflib
import re
from typing import Any, Sequence

from .subtitles import Word, normalise

# Expected length: LEAD_S + CHAR_S per spoken character.
LEAD_S = 0.4
CHAR_S = 0.065
DIGIT_CHARS = 8  # a digit is about a word when spoken: 8192 = "eight thousand one hundred and ninety two"
CAPITAL_CHARS = 3  # a letter of an acronym is spelled out: "ess" for S
SYMBOL_CHARS = 4  # "dot", "slash", "dash" inside a word (package.json)
SPOKEN_SIGNS = "%$€£"  # percent, dollars: about as long as a digit
MAX_LENGTH_RATIO = 2.5  # accepted lines: at most 2.39
MIN_EXCESS_S = 1.5  # and at least this much over: a slow one-word line is not a fault
SAME_TEXT = 0.8  # similarity of a heard copy to the script (one misheard word in a short sentence still counts)
MIN_TWICE_RATIO = 1.3  # two readings take time (real ones: at least 1.94): less means words from a neighbour line


def spoken_chars(text: str) -> int:
    """About how many characters ``text`` has when numbers, acronyms and signs are spelled out."""
    total = 0
    for word in text.split():
        core = re.sub(r"^\W+|\W+$", "", word)
        if not core:
            continue
        acronym = sum(c.isupper() for c in core) > 1
        total += 1 + DIGIT_CHARS * sum(c in SPOKEN_SIGNS for c in word)
        for c in core:
            if c.isdigit():
                total += DIGIT_CHARS
            elif c.isalpha():
                total += CAPITAL_CHARS if acronym and c.isupper() else 1
            elif c not in "'’," + SPOKEN_SIGNS:
                total += SYMBOL_CHARS
    return total


def expected_s(text: str) -> float:
    """The usual length of one reading of ``text``, in seconds."""
    return LEAD_S + CHAR_S * spoken_chars(text)


def heard_by_line(lines: Sequence[dict[str, Any]], words: Sequence[Word]) -> list[str]:
    """The recognised words of each line: a word goes to the line whose span is nearest to its middle."""
    out: list[list[str]] = [[] for _ in lines]
    for word in words if lines else ():
        mid = (float(word.start_s) + float(word.end_s)) / 2
        k = min(range(len(lines)), key=lambda i: max(lines[i]["start_s"] - mid, mid - lines[i]["end_s"], 0.0))
        out[k].append(word.text.strip())
    return [" ".join(row) for row in out]


def _tokens(text: str) -> list[str]:
    return [t for t in map(normalise, text.split()) if t]


def _similar(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def holds_twice(text: str, heard: str) -> bool:
    """Whether ``heard`` holds all of ``text`` two times in a row. Words that ``text`` itself repeats do not count."""
    want, got = "".join(_tokens(text)), _tokens(heard)
    # Compared as one string without spaces, so "lock file" = "lockfile".
    if not want or len("".join(got)) < 2 * SAME_TEXT * len(want):
        return False
    for i in range(1, len(got)):
        if _similar(want, "".join(got[:i])) >= SAME_TEXT:
            if any(_similar(want, "".join(got[i:j])) >= SAME_TEXT for j in range(i + 1, len(got) + 1)):
                return True
    return False


def _lost_to(lines: Sequence[dict[str, Any]], heard: Sequence[str], k: int) -> bool:
    """Whether a neighbour with the same text was heard (nearly) empty: its words were timed into line ``k``. Lessons
    say the same line several times in a row."""
    want = _tokens(lines[k]["text"])
    return any(0 <= n < len(lines) and _tokens(lines[n]["text"]) == want
               and _similar("".join(want), "".join(_tokens(heard[n]))) < 0.5 for n in (k - 1, k + 1))


def bad_reads(lines: Sequence[dict[str, Any]], heard: Sequence[str]) -> list[dict[str, Any]]:
    """The lines to voice again, each with its id (``<scene>/<line in scene>``), the reasons and the numbers."""
    if len(lines) != len(heard):
        raise ValueError(f"{len(heard)} heard line(s) for {len(lines)} narration line(s)")
    out = []
    count: dict[str, int] = {}
    for k, line in enumerate(lines):
        scene = str(line.get("scene", "line"))
        n = count[scene] = count.get(scene, -1) + 1
        text = line["text"]
        length, usual = float(line["end_s"]) - float(line["start_s"]), expected_s(text)
        reasons = []
        if length >= MIN_TWICE_RATIO * usual and holds_twice(text, heard[k]) and not _lost_to(lines, heard, k):
            reasons.append("read twice")
        if length > MAX_LENGTH_RATIO * usual and length - usual >= MIN_EXCESS_S:
            reasons.append("too long")
        if reasons:
            out.append({"id": f"{scene}/{n}", "start_s": line["start_s"], "reasons": reasons,
                        "audio_s": round(length, 2), "expected_s": round(usual, 2), "text": text, "heard": heard[k]})
    return out
