"""The ``[seed N]`` mark of the talk and lesson files (issue 163): it keeps a good take of a spoken line in the script.

``[seed 1237]`` stands right after a spoken sentence, and the scene that says the sentence gets ``"voice_seed": 1237``
(``narrate``). The mark is never part of the text: :func:`tag` reads the marks of one source line and notes its number,
:func:`take` removes them from the joined text and tells which sentence each belongs to. Whatever starts like a mark
and is none is refused, so a typing slip is never spoken.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .narrate import split_lines

MAX_SEED = 2**32 - 1  # as in scenes.schema.json
_MARK = re.compile(r"\[\s*seed\s+([0-9]+)\s*\]", re.I)
_LIKE = re.compile(r"\[\s*seed(?![a-z])", re.I)
_TAGGED = re.compile(r"\[seed ([0-9]+)@([0-9]+)\]")


class SeedError(ValueError):
    """A mark that cannot be read or stands in the wrong place; the message starts with ``line N:``."""


@dataclass(frozen=True)
class Seed:
    value: int
    lineno: int  # of the mark in the source file


def mark(value: int) -> str:
    return f"[seed {value}]"


def has_mark(text: str) -> bool:
    """Whether ``text`` holds a mark, or something that starts like one."""
    return bool(_LIKE.search(text))


def tag(line: str, lineno: int) -> str:
    """``line`` with its line number in every mark, for :func:`take`."""
    def numbered(m: re.Match[str]) -> str:
        if int(m[1]) > MAX_SEED:
            raise SeedError(f"line {lineno}: {m[0]} is over {MAX_SEED}")
        return f"[seed {int(m[1])}@{lineno}]"

    if m := _LIKE.search(_MARK.sub("", line)):
        rest = _MARK.sub("", line)[m.start():][:30]
        raise SeedError(f"line {lineno}: cannot read the seed mark {rest!r}; write [seed N] after a spoken sentence, "
                        f"N from 0 to {MAX_SEED}")
    return _MARK.sub(numbered, line)


def tagged(text: str) -> list[Seed]:
    return [Seed(int(value), int(lineno)) for value, lineno in _TAGGED.findall(text)]


def untagged(text: str) -> str:
    """``text`` without its marks."""
    return " ".join(part for part in map(str.strip, _TAGGED.split(text)[::3]) if part)


def take(text: str) -> tuple[str, dict[int, Seed]]:
    """``text`` without its marks, and the seed of each marked sentence by its number in ``split_lines``."""
    pieces = _TAGGED.split(text)  # text, seed, line, text, seed, line, ..., text
    if len(pieces) == 1:
        return text, {}
    clean, found, before = untagged(text), {}, []
    whole = split_lines(clean)
    for k, seed in enumerate(tagged(text)):
        own = split_lines(pieces[3 * k])
        before += own
        rest = split_lines(untagged("".join(f"{p} " for p in pieces[3 * k + 3::3])))
        if not own or before + rest != whole:
            raise SeedError(f"line {seed.lineno}: {mark(seed.value)} goes right after a whole spoken sentence, one mark "
                            "for each")
        found[len(before) - 1] = seed
    return clean, found
