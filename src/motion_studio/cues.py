"""What a spoken line does, by rules (no model): its intent, and the camera move of an illustrated still.

``intent`` gives one of ``INTENTS`` for a sentence, the first rule that matches in this order:

* ``greeting``: opens or closes the talk ("Hello", "Welcome", "Thank you", "Bye", "See you");
* ``question``: asks something (a question mark in the line);
* ``turn``: hands the floor to the other person ("repeat after Minh", "your turn", "I ask, and Minh answers",
  "please start speaking");
* ``number``: says a number (digits, a percent, or a number word such as "three" or "twice");
* ``contrast``: weighs one thing against another ("but", "however", "instead", "although", "rather than");
* ``list``: walks through items ("first", "then", "finally", "step", or three or more parts split by commas);
* ``agree``: agrees or confirms ("Yes", "Right", "Exactly", "I agree", "That's right");
* ``explain``: anything else.

The video builders use it twice. ``pick_shots`` shows a two-shot for a line that wants a reaction (``question`` and
``turn``), and ``camera_moves`` gives every illustrated still one of ``MOVES``. A character pose library can key its
poses on the same intents.
"""

from __future__ import annotations

import re
from typing import Sequence

INTENTS = ("question", "number", "contrast", "greeting", "list", "explain", "agree", "turn")
REACTIONS = frozenset({"question", "turn"})  # lines that show the listener too

# The camera of an illustrated still: ease-out push-in to the speaker, ease-out pull-out from the speaker, a pan
# from the speaker to the listener (a two-shot only), and a hold then a short punch-in to the speaker.
PUSH_IN, PULL_OUT, PAN, PUNCH_IN = "push-in", "pull-out", "pan", "punch-in"
MOVES = (PUSH_IN, PULL_OUT, PAN, PUNCH_IN)

_NUMBER_WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                 "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred "
                 "thousand million billion percent half twice double triple").split()
_GREETING = re.compile(r"^(hello|hi|hey|welcome|good (morning|afternoon|evening)|thank you|thanks|bye|goodbye|"
                       r"see you)\b|\b(see you|goodbye)\b", re.I)
_TURN = re.compile(r"\b(repeat (it |them |this |the [\w ]+ )?after|your turn|over to you|now you|you try|"
                   r"start speaking|i ask, and \w+ answers|\w+ is the candidate)\b", re.I)
_NUMBER = re.compile(r"\d|\b(" + "|".join(_NUMBER_WORDS) + r")\b", re.I)
_CONTRAST = re.compile(r"\b(but|however|instead|although|though|whereas|unlike|rather than|on the other hand|"
                       r"even so|yet)\b", re.I)
_LIST = re.compile(r"\b(first|firstly|second|secondly|third|thirdly|finally|then|step|lastly)\b", re.I)
_AGREE = re.compile(r"^(yes|yeah|right|exactly|sure|okay|ok|great|good|nice|correct|true|of course|absolutely|"
                    r"agreed|that's right|that is right)\b|\bi agree\b", re.I)


def intent(text: str) -> str:
    """The intent of one sentence (see the module text): one of ``INTENTS``."""
    line = " ".join(text.replace("**", "").split())
    if _GREETING.search(line):
        return "greeting"
    if "?" in line:
        return "question"
    if _TURN.search(line):
        return "turn"
    if _NUMBER.search(line):
        return "number"
    if _CONTRAST.search(line):
        return "contrast"
    if _LIST.search(line) or len([p for p in re.split(r"[,;]", line) if p.strip()]) >= 3:
        return "list"
    if _AGREE.search(line):
        return "agree"
    return "explain"


def intents(texts: Sequence[str]) -> list[str]:
    return [intent(t) for t in texts]


def wants_reaction(name: str) -> bool:
    """True for a line that should show the listener as well (a two-shot): a question or a hand-over."""
    return name in REACTIONS


def camera_moves(names: Sequence[str], opens: Sequence[bool], two_shots: Sequence[bool]) -> list[str]:
    """The camera move of each illustrated line from its intent, whether it opens a part and whether its still is a
    two-shot.

    A part opens wide (pull-out); a question or a hand-over pans to the listener on a two-shot; a number or a
    yes holds, then punches in; a contrast or a greeting pulls out. The other lines (explain, list, a reaction on a
    solo still, and a punch-in or pull-out that would repeat the line before) take turns: push-in, pull-out, then a
    pan on a two-shot or a punch-in on a solo still, skipping the move of the line before. So a long run of plain
    lines, or of numbers, never keeps one move.
    """
    out: list[str] = []
    plain = 0
    previous = None
    for name, first, two in zip(names, opens, two_shots):
        move = None
        if first:
            move = PULL_OUT
        elif name in REACTIONS and two:
            move = PAN
        elif name in ("number", "agree") and previous != PUNCH_IN:
            move = PUNCH_IN
        elif name in ("contrast", "greeting") and previous != PULL_OUT:
            move = PULL_OUT
        fixed = first or (name in REACTIONS and two)  # these keep their move even after the same one
        while move is None or (move == previous and not fixed):
            move = (PUSH_IN, PULL_OUT, PAN if two else PUNCH_IN)[plain % 3]
            plain += 1
        out.append(move)
        previous = move
    return out
