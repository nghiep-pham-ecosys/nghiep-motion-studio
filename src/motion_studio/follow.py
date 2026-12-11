"""Cards that follow the spoken line (issue 73): rules, no model.

A card panel stays on screen for every sentence until the next panel directive. These rules give each of those
scenes its own state, from the words the sentence shares with the panel:

* ``points``: ``active`` is the item being spoken (highlighted); later items are dimmed. An item is matched by the
  content words it shares with the sentence, each weighted by how rare it is among the panel's items (a word in
  every item says nothing). A sentence that matches no item keeps the item before it (the speaker is still on it);
  before the first match the panel shows every item alike.
* ``chart``: ``shown`` lists the bars named so far (a bar is named by a word of its label or its value); the others
  are empty tracks. ``active`` is the bar named by the sentence. A chart whose bars are never named shows them all.
* ``code`` and ``output``: ``highlight`` follows the identifiers and numbers of the sentence ("line 27" names a line
  directly). A sentence with no clear match keeps the lines before it; the first such sentence keeps the card's
  own ``hl``.

The card also gets a ``camera``: a slow push-in, pull-out or pan over the panel's content that runs across all the
scenes of one panel (each scene carries its share of the move, by the length of its sentence) and changes direction
from one panel to the next.

``static_stretches`` measures what the rules are for: runs of consecutive scenes whose frame differs only in the
subtitle and has no camera move.
"""

from __future__ import annotations

import json
import math
import re
from typing import Any, Iterable, Sequence

STOP = frozenset("""
a about after again all also am an and any are as at be because been before being both but by can could did do does
doing done each even every few for from had has have having he her here hers him his how i if in into is it its itself
just let lets me more most much my no nor not now of off on once one only or other our ours out over own same she so
some such than that the their theirs them then there these they this those through to too under until up very was we
were what when where which while who whom why will with would yes you your yours s t ll ve re d m don doesn didn isn
say says said let's here's that's it's there's what's
""".split())
NUMBER_WORDS = {w: str(n) for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty".split())}
_PY_KEYWORDS = frozenset(
    "def return for in if else elif import from as with while class not and or is none true false lambda yield try "
    "except raise pass continue break global nonlocal assert del async await self".split())
_WORD = re.compile(r"\d+(?:\.\d+)?|[a-z][a-z0-9]*")
_IDENT = re.compile(r"\d+(?:\.\d+)?|[A-Za-z_][A-Za-z0-9_]*")
_LINE_REF = re.compile(r"\blines?\s+(\d+)(?:\s*(?:-|to|and|through)\s*(\d+))?", re.IGNORECASE)
MIN_SCORE = math.log(2) - 1e-9  # one shared word that sits in at most about half of the items
MAX_CODE_LIT = 3  # more tied lines than this is no clear match
MOVES = ("in", "right", "out", "left")  # the camera of the 1st, 2nd, ... card panel
PUSH_MIN, PUSH_MAX, PUSH_PER_S = 0.025, 0.05, 0.001  # push-in / pull-out: zoom grows with the panel's time
PAN_ZOOM = 0.04  # a pan crosses the content at this zoom
CHARS_PER_S = 15.0  # spoken characters per second, to share a panel's move between its scenes


# --- words ----------------------------------------------------------------------------------------------------------


def _stem(word: str) -> str:
    if word[0].isdigit():
        return word
    for end, keep in (("ies", "y"), ("s", "")):  # plurals only: "examples" -> "example", "scored" stays
        if word.endswith(end) and len(word) - len(end) >= 3 and not word.endswith(("ss", "us", "is")):
            return word[: len(word) - len(end)] + keep
    return word


def words(text: str) -> list[str]:
    """Content words of a sentence or an item: lower case, ``**`` and punctuation dropped, ``%`` read as percent,
    number words as digits, a light stem, stop words out."""
    text = text.replace("**", " ").replace("%", " percent ").replace("τ", "tau ").lower()
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)  # 14,000 -> 14000
    out = []
    for w in _WORD.findall(text):
        w = NUMBER_WORDS.get(w, w)
        if w in STOP:
            continue
        out.append(_stem(w))
    return out


def _weights(items: Sequence[Iterable[str]]) -> list[dict[str, float]]:
    """Per item: each of its words with the weight log((N + 1) / df); a word in every item (N >= 2) weighs 0."""
    sets = [set(i) for i in items]
    n = len(sets)
    df: dict[str, int] = {}
    for s in sets:
        for w in s:
            df[w] = df.get(w, 0) + 1
    return [{w: (0.0 if n >= 2 and df[w] == n else math.log((n + 1) / df[w])) for w in s} for s in sets]


def scores(sentence: str, items: Sequence[str]) -> list[float]:
    """How strongly the sentence names each item (0 when it shares no telling word)."""
    said = set(words(sentence))
    return [sum(v for w, v in weight.items() if w in said) for weight in _weights([words(i) for i in items])]


def best_item(sentence: str, items: Sequence[str], current: int | None = None) -> int | None:
    """The item the sentence names, or None (no word that sits in at most half the items). Ties go to ``current``,
    then the item after it, then the first one."""
    s = scores(sentence, items)
    top = max(s, default=0.0)
    if top < MIN_SCORE:
        return None
    tied = [k for k, v in enumerate(s) if v >= top - 1e-9]
    for keep in (current, None if current is None else current + 1):
        if keep in tied:
            return keep
    return tied[0]


# --- panel states ---------------------------------------------------------------------------------------------------


def points_states(items: Sequence[str], sentences: Sequence[str]) -> list[dict[str, Any]]:
    """``{"active": k}`` per sentence ({} until the first match); a sentence with no match keeps the last item."""
    out: list[dict[str, Any]] = []
    current: int | None = None
    for sentence in sentences:
        found = best_item(sentence, items, current)
        if found is not None:
            current = found
        out.append({} if current is None else {"active": current})
    return out


def _bar_text(bar: dict[str, Any]) -> str:
    return f"{bar['label']} {bar.get('text', '')} {float(bar['value']):g}"


def chart_states(bars: Sequence[dict[str, Any]], sentences: Sequence[str]) -> list[dict[str, Any]]:
    """``{"shown": [...], "active": k}`` per sentence; bars appear when named. {} everywhere if none is ever named."""
    texts = [_bar_text(b) for b in bars]
    shown: set[int] = set()
    current: int | None = None
    out: list[dict[str, Any]] = []
    for sentence in sentences:
        s = scores(sentence, texts)
        named = [k for k, v in enumerate(s) if v >= MIN_SCORE]
        if named:
            shown.update(named)
            top = max(s)
            current = next(k for k in named if s[k] >= top - 1e-9)
        out.append({"shown": sorted(shown), **({"active": current} if current is not None else {})})
    if not shown:
        return [{} for _ in sentences]
    return out


def _idents(text: str) -> list[str]:
    return [t.lower() for t in _IDENT.findall(text)]


def code_lines(lines: Sequence[str], first_line: int, sentence: str) -> list[int]:
    """The code lines a sentence is about: a "line N" reference inside the window, else the lines that share its
    rarest identifiers and numbers (at most ``MAX_CODE_LIT`` tied lines); [] when nothing is clear."""
    last = first_line + len(lines) - 1
    for m in _LINE_REF.finditer(sentence):
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if first_line <= a <= b <= last:
            return list(range(a, b + 1))
    said = {t for t in _idents(sentence.replace("**", " ").replace("`", " "))
            if (t[0].isdigit() or len(t) >= 2) and t not in STOP and t not in _PY_KEYWORDS}
    said |= {NUMBER_WORDS[w] for w in re.findall(r"[a-z]+", sentence.lower()) if w in NUMBER_WORDS}
    if not said:
        return []
    per_line = [set(_idents(line)) for line in lines]
    n = len(lines)
    df: dict[str, int] = {}
    for s in per_line:
        for t in s:
            df[t] = df.get(t, 0) + 1
    score = []
    for s in per_line:
        total = 0.0
        for t in s & said:
            if n >= 4 and df[t] > n / 2:
                continue  # a name on most lines points at none of them
            total += math.log((n + 1) / df[t])
        score.append(total)
    top = max(score, default=0.0)
    if top <= 0:
        return []
    lit = [first_line + k for k, v in enumerate(score) if v >= top - 1e-9]
    return lit if len(lit) <= MAX_CODE_LIT else []


def ranges(numbers: Sequence[int]) -> list[list[int]]:
    """[4, 5, 7] -> [[4, 5], [7, 7]]."""
    out: list[list[int]] = []
    for n in sorted(set(numbers)):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return out


def code_states(panel: dict[str, Any], sentences: Sequence[str]) -> list[dict[str, Any]]:
    """``{"highlight": ranges}`` per sentence: the lines it names, else the lines before it, else the card's hl."""
    lines, first = panel.get("lines", []), int(panel.get("first_line", 1))
    current = [list(r) for r in panel.get("highlight", [])]
    out = []
    for sentence in sentences:
        found = code_lines(lines, first, sentence)
        if found:
            current = ranges(found)
        out.append({"highlight": [list(r) for r in current]})
    return out


def panel_states(panel: dict[str, Any], sentences: Sequence[str]) -> list[dict[str, Any]]:
    """The per-scene fields of one panel shown for ``sentences`` (merged into a copy of the panel)."""
    kind = panel.get("type")
    if kind == "points":
        return points_states(panel.get("items", []), sentences)
    if kind == "chart":
        return chart_states(panel.get("bars", []), sentences)
    if kind in ("code", "output"):
        return code_states(panel, sentences)
    return [{} for _ in sentences]


# --- camera ---------------------------------------------------------------------------------------------------------


def camera_moves(sentences: Sequence[str], run: int) -> list[dict[str, Any]]:
    """The camera of each scene of the ``run``-th card panel: one move across the panel's scenes, shared by the
    length of each sentence (``from``/``to``: progress through the move, 0..1)."""
    move = MOVES[run % len(MOVES)]
    sizes = [max(1, len(s)) for s in sentences]
    total = float(sum(sizes))
    est_s = total / CHARS_PER_S + 0.5 * len(sentences)
    amount = PAN_ZOOM if move in ("left", "right") else min(PUSH_MAX, PUSH_MIN + PUSH_PER_S * est_s)
    out, done = [], 0
    for size in sizes:
        start, done = done, done + size
        out.append({"move": move, "amount": round(amount, 4), "from": round(start / total, 4),
                    "to": round(done / total, 4)})
    return out


def follow_cards(scenes: list[dict[str, Any]], lang: str) -> None:
    """Give every card scene its own panel state and camera, in place. A run is consecutive card scenes that show
    the same panel; its sentences are the scenes' narration in ``lang``."""
    runs: list[list[dict[str, Any]]] = []
    previous = None
    for scene in scenes:
        visual = scene["visual"]
        panel = visual.get("panel") if visual.get("kind") == "card" else None
        key = None if panel is None else json.dumps(panel, sort_keys=True)
        if key is None:
            previous = None
            continue
        if key != previous:
            runs.append([])
        runs[-1].append(scene)
        previous = key
    for r, run in enumerate(runs):
        sentences = [s.get("narration", {}).get(lang, "") or s["visual"].get("caption", {}).get("text", "")
                     for s in run]
        base = run[0]["visual"]["panel"]
        for scene, state, camera in zip(run, panel_states(base, sentences), camera_moves(sentences, r)):
            scene["visual"]["panel"] = {**base, **state}
            scene["visual"]["camera"] = camera


# --- measuring ------------------------------------------------------------------------------------------------------


MOVING_KINDS = frozenset({"illustrated", "dialogue", "video", "manim", "diagram", "code", "terminal"})


def moves(visual: dict[str, Any]) -> bool:
    """True when the scene's picture moves: an illustrated still (its camera always runs), a clip (a video, a
    dialogue or a generated Manim or terminal clip), an image with a ``motion``, or a card with a camera that runs."""
    kind = visual.get("kind")
    if kind in MOVING_KINDS:
        return True
    if kind == "image":
        return visual.get("motion", "none") != "none"
    cam = visual.get("camera")
    return bool(cam and cam.get("amount", 0) > 0 and (cam.get("move") in ("left", "right")
                                                       or cam.get("to", 0) != cam.get("from", 0)))


def frame_key(visual: dict[str, Any]) -> str:
    """What the frame shows apart from the subtitle and the camera."""
    return json.dumps({k: v for k, v in visual.items() if k not in ("caption", "camera")}, sort_keys=True)


def static_stretches(scenes: Sequence[dict[str, Any]], durations: Sequence[float],
                     count_camera: bool = True) -> list[tuple[float, list[str]]]:
    """Runs of consecutive scenes whose frame is the same apart from the subtitle and that have no camera move
    (``count_camera=False``: ignore the camera), longest first, as ``(seconds, scene ids)``."""
    runs: list[tuple[float, list[str]]] = []
    key, seconds, ids = None, 0.0, []
    for scene, dur in zip(scenes, durations):
        visual = scene["visual"]
        if count_camera and moves(visual):
            if ids:
                runs.append((seconds, ids))
            key, seconds, ids = None, 0.0, []
            continue
        k = frame_key(visual)
        if k != key and ids:
            runs.append((seconds, ids))
            seconds, ids = 0.0, []
        key = k
        seconds += float(dur)
        ids.append(scene["id"])
    if ids:
        runs.append((seconds, ids))
    return sorted(runs, key=lambda r: -r[0])
