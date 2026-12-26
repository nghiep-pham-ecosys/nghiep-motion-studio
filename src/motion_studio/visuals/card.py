"""The ``card`` visual: a full-frame panel (code, program output, a chart, points, a flow or a picture) with the
speaker's still as an inset, the spoken line under it and optional chips.

The explainer video (``motion-studio explainer``) shows what Lan and Minh talk about on this card: the code that
runs, the output it printed, the measured number as a bar chart, a list of points, a small flow of boxes and
arrows, or the post's own image. The panel carries its content (code lines are copied into the visual, never
read at build time), so the clip's cache key covers it. ``source`` names where the content comes from (a file
and its lines), shown under the speaker's name.

Layout (1920 x 1080 units): the panel on the left, the speaker's still (a square crop around ``focus``, the face)
at the top right with the name chip under it, the caption across the bottom, the part chip at the top left and
the optional ``label`` / ``badge`` chips at the top right, as in the ``illustrated`` kind (the builders set none).

How the clip is made (ffmpeg only): the panel, chips and caption are one SVG on a transparent canvas, rasterised
once and laid over the shadow layer (the page background and the soft drop shadows of the panel, the inset frame and
the caption box); the still is cropped and laid over it; an ``image`` panel's picture is fitted into the panel. The
shadowed boxes sit at fixed places, so the shadow layer is drawn once per theme, size and layout and cached beside
the clips (issue 79: a blur filter per scene cost about ten times the rest of the SVG). The clip lasts narration +
0.5 s (the ``dialogue`` timing) and stretches its scene.

The panel follows the spoken line (issue 73, rules in ``follow.py``): ``active`` highlights a point (later points
dim) or frames a bar, ``shown`` lists the bars named so far and the code ``highlight`` is set per scene. A
``camera`` moves over the panel's content only (title, chips, still and caption stay put): the content is drawn a
second time at twice its size with a margin of the zoom and ``zoompan`` pushes in, pulls out or pans across it.
With narration, the still is a little closer on loud syllables (``zoompan`` on the loudness, smoothed).
"""

from __future__ import annotations

import dataclasses
import math
import re
import threading
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from ..theme import Theme
from . import dialogue as D
from .base import Adapter, BuildRequest, VisualError, run_tool, which
from .illustrated import speech_seconds

KIND = "card"
BASE_W, BASE_H = D.BASE_W, D.BASE_H
PANEL = (60, 110, 1360, 690)  # x, y, w, h
INSET = (1460, 110, 400)  # x, y, side of the speaker's still
INSET_CROP = 0.62  # share of the still's height the inset shows (around the face)
CAPTION = (60, 830, 1800, 210)
CAPTION_SIZE = 46
TITLE_SIZE = 34
PANEL_PAD = 40
MONO_EM = 0.602  # advance of DejaVu Sans Mono per font size
CODE_SIZES = (30, 28, 26, 24, 22)  # tried in order until the rows fit
MAX_CODE_ROWS = 18  # rows at the smallest size; a longer window is refused by the builder
PANEL_TYPES = ("code", "output", "chart", "points", "flow", "image")
VALUE_W = 150  # room right of the longest bar for its value text (it stays inside the moving content box)
DIM = 0.32  # opacity of the points not spoken yet and of the chart labels not named yet
MOVE_INSET = (16, 16)  # the moving content sits this far inside the panel's sides and bottom (clear of its border)
INSET_BREATH = 0.02  # the speaker's still is at most 2 % closer at the loudest syllables
BREATH_SMOOTH_S = 0.25  # the loudness is averaged over this window
BREATH_KNOTS_PER_S = 6  # the breath follows the loudness at this rate
SHADOW_DIR = "card-shadows"  # beside the clips: one shadow layer per theme, size and layout
# The drop shadow of feDropShadow (dy 6, blur 10, slate-900 at 18 %) without the shape itself: the per-scene SVG draws
# the shapes, the cached layer only their shadows.
_SHADOW_FILTER = ('<defs><filter id="shadow" x="-10%" y="-10%" width="120%" height="140%">'
                  '<feGaussianBlur in="SourceAlpha" stdDeviation="10"/><feOffset dy="6" result="drop"/>'
                  '<feFlood flood-color="#0f172a" flood-opacity="0.18"/><feComposite in2="drop" operator="in"/>'
                  '</filter></defs>')
_shadow_locks: dict[str, threading.Lock] = {}
_shadow_locks_guard = threading.Lock()
_KEYWORDS = frozenset(
    "def return for in if else elif import from as with while class not and or is None True False lambda yield try "
    "except raise pass continue break global nonlocal assert del async await".split())
_BUILTINS = frozenset("len sum set sorted range print enumerate next max min list dict str int float tuple zip map "
                      "any all abs round open isinstance super".split())
_TOKEN = re.compile(r"(?P<comment>#.*$)"
                    r"|(?P<string>[rRbBfFuU]{0,2}(?:\"(?:[^\"\\]|\\.)*\"?|'(?:[^'\\]|\\.)*'?))"
                    r"|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>[A-Za-z_][A-Za-z0-9_]*)|(?P<other>.)")


# --- code -----------------------------------------------------------------------------------------------------------


def _style(spec: str) -> tuple[str, bool, bool]:
    """``"bold #7c3aed"`` -> (colour, bold, italic)."""
    parts = spec.split()
    return parts[-1], "bold" in parts, "italic" in parts


def code_spans(line: str, theme: Theme) -> list[tuple[str, str, bool, bool]]:
    """One line of Python-like code as ``(text, colour, bold, italic)`` spans (a small highlighter, no Pygments)."""
    code = theme.code
    out: list[tuple[str, str, bool, bool]] = []
    after_def = False
    for m in _TOKEN.finditer(line):
        kind, text = m.lastgroup, m.group(0)
        key = "Text"
        if kind == "comment":
            key = "Comment"
        elif kind == "string":
            key = "String"
        elif kind == "number":
            key = "Number"
        elif kind == "word":
            if text in _KEYWORDS:
                key = "Keyword.Constant" if text in ("None", "True", "False") else "Keyword"
            elif after_def:
                key = "Name.Function"
            elif text in _BUILTINS:
                key = "Name.Builtin"
        elif text in "=+-*/<>%":
            key = "Operator"
        elif text in "()[]{}:,.":
            key = "Punctuation"
        colour, bold, italic = _style(code.get(key, code["Text"]))
        if out and out[-1][1:] == (colour, bold, italic):
            out[-1] = (out[-1][0] + text, colour, bold, italic)
        else:
            out.append((text, colour, bold, italic))
        if kind == "word":
            after_def = text in ("def", "class")
    return out


def wrap_spans(spans: list[tuple[str, str, bool, bool]], width: int) -> list[list[tuple[str, str, bool, bool]]]:
    """Cut a line's spans into rows of at most ``width`` characters, at a space when there is one (continuation rows
    keep the line's indent + 4)."""
    text = "".join(s[0] for s in spans)
    if len(text) <= width:
        return [spans]
    indent = len(text) - len(text.lstrip(" ")) + 4
    cuts, start, room = [], 0, width
    while len(text) - start > room:
        end = start + room
        space = text.rfind(" ", start + 1, end + 1)
        end = space + 1 if space > start + room // 3 else end
        cuts.append((start, end))
        start, room = end, max(8, width - indent)
    cuts.append((start, len(text)))
    rows: list[list[tuple[str, str, bool, bool]]] = []
    for k, (a, b) in enumerate(cuts):
        row: list[tuple[str, str, bool, bool]] = []
        pos = 0
        for chunk, *style in spans:
            lo, hi = max(a, pos), min(b, pos + len(chunk))
            if lo < hi:
                row.append((chunk[lo - pos:hi - pos], *style))
            pos += len(chunk)
        if k and row:
            row.insert(0, (" " * indent, *row[0][1:]))
        rows.append(row)
    return rows


def code_rows(lines: list[str], first_line: int, highlight: list[list[int]], inner_w: float, inner_h: float,
              theme: Theme, dark: bool = False) -> tuple[float, list[tuple[int | None, bool, list[tuple[str, str, bool, bool]]]]]:
    """The font size and the rows ``(line number or None, highlighted, spans)`` of a code or output panel."""
    tries = _code_tries(lines, first_line, highlight, inner_w, inner_h, theme, dark)
    best = next((t for t in tries if t[2] and t[3]), None) or next((t for t in tries if t[2]), None) or tries[-1]
    return best[0], best[1]


def code_overflow(lines: list[str], first_line: int = 1, highlight: list[list[int]] | None = None,
                  titled: bool = True, dark: bool = False, theme: Theme | None = None) -> int | None:
    """None when the wrapped rows of a code or output panel fit at some size, else how many rows there are at the
    smallest size (the builder refuses such a card: long lines, URLs above all, wrap into more rows than fit)."""
    from ..theme import get_theme

    _, _, w, h = panel_inner({"title": "x"} if titled else {})
    tries = _code_tries(lines, first_line, highlight or [], w - 2 * PANEL_PAD, h - 40, theme or get_theme("light"),
                        dark)
    return None if any(t[2] for t in tries) else len(tries[-1][1])


def _code_tries(lines: list[str], first_line: int, highlight: list[list[int]], inner_w: float, inner_h: float,
                theme: Theme, dark: bool) -> list[tuple[float, list, bool, bool]]:
    lit = {n for a, b in highlight for n in range(a, b + 1)}
    tries = []
    for size in CODE_SIZES:
        gutter = 0.0 if dark else size * MONO_EM * 4.5
        width = max(20, int((inner_w - gutter) / (size * MONO_EM)))
        rows = []
        for k, line in enumerate(lines):
            number = first_line + k
            spans = [(line, theme.surface, False, False)] if dark else code_spans(line, theme)
            for j, row in enumerate(wrap_spans(spans, width) if line else [[]]):
                rows.append((number if j == 0 else None, number in lit, row))
        fits = len(rows) * size * 1.42 <= inner_h
        tries.append((float(size), rows, fits, len(rows) == len(lines)))
    return tries


def _code_svg(panel: dict[str, Any], box: D_Box, theme: Theme, dark: bool) -> str:
    x, y, w, h = box
    size, rows = code_rows(panel.get("lines", []), int(panel.get("first_line", 1)), panel.get("highlight", []),
                           w - 2 * PANEL_PAD, h - 40, theme, dark)
    gutter = 0.0 if dark else size * MONO_EM * 4.5
    out = []
    step = size * 1.42
    top = y + 20
    for k, (number, lit, spans) in enumerate(rows):
        base = top + k * step
        if lit:
            colour = theme.accent
            out.append(f'<rect x="{x + 12:.1f}" y="{base:.1f}" width="{w - 24:.1f}" height="{step:.1f}" rx="6" '
                       f'fill="{colour}" fill-opacity="{0.38 if dark else 0.14}"/>')
        baseline = base + step * 0.74
        if number is not None and not dark:
            out.append(f'<text x="{x + PANEL_PAD + gutter - size * MONO_EM * 1.2:.1f}" y="{baseline:.1f}" '
                       f'text-anchor="end" font-family="{theme.mono}" font-size="{size:.1f}" fill="{theme.muted}">'
                       f'{number}</text>')
        tspans = []
        for text, colour, bold, italic in spans:
            attrs = (' font-weight="bold"' if bold else "") + (' font-style="italic"' if italic else "")
            tspans.append(f'<tspan fill="{colour}"{attrs}>{escape(text)}</tspan>')
        if tspans:
            out.append(f'<text x="{x + PANEL_PAD + gutter:.1f}" y="{baseline:.1f}" font-family="{theme.mono}" '
                       f'font-size="{size:.1f}" xml:space="preserve">{"".join(tspans)}</text>')
    return "".join(out)


# --- chart, points, flow --------------------------------------------------------------------------------------------

D_Box = tuple[float, float, float, float]


def chart_layout(bars: list[dict[str, Any]], scale_max: float | None, width: float) -> list[tuple[str, float, str]]:
    """``(label, bar length, value text)`` per bar; the longest bar (or ``scale_max``) fills ``width``."""
    top = float(scale_max) if scale_max else max((float(b["value"]) for b in bars), default=1.0)
    top = top if top > 0 else 1.0
    return [(b["label"], max(0.0, float(b["value"])) / top * width, b.get("text") or value_text(b["value"]))
            for b in bars]


VALUE_SIZE = 42  # font size of a bar's value text
VALUE_CHAR_EM = 0.6  # average advance of a digit or letter of the bold value text, per font size
CHART_LABEL_W = 430.0


def value_text(value: Any) -> str:
    """A bar value as text: ``0.86``, ``120``; from a million up with separators (``:g`` would write ``1e+06``)."""
    v = float(value)
    if abs(v) >= 1e6:
        return f"{v:,.0f}" if v.is_integer() else f"{v:,.2f}"
    return f"{v:g}"


def chart_overflow(bars: list[dict[str, Any]], scale_max: float | None = None, titled: bool = True) -> list[str]:
    """``label (text)`` of each bar whose value text runs past the panel (a full bar has VALUE_W of room)."""
    _, _, w, _ = panel_inner({"title": "x"} if titled else {})
    area_w = w - 2 * PANEL_PAD - CHART_LABEL_W - VALUE_W
    out = []
    for label, length, text in chart_layout(bars, scale_max, area_w):
        room = area_w - max(6.0, length) + VALUE_W - 18
        if len(text) * VALUE_SIZE * VALUE_CHAR_EM > room:
            out.append(f"{label} ({text})")
    return out


def _chart_svg(panel: dict[str, Any], box: D_Box, theme: Theme) -> str:
    x, y, w, h = box
    bars = panel.get("bars", [])
    label_w = CHART_LABEL_W
    area_x = x + PANEL_PAD + label_w
    area_w = w - 2 * PANEL_PAD - label_w - VALUE_W
    note_h = 60 if panel.get("note") else 0
    slot = (h - 40 - note_h) / max(1, len(bars))
    bar_h = min(96.0, slot * 0.55)
    out = []
    if panel.get("max"):
        tx = area_x + area_w
        out.append(f'<line x1="{tx:.1f}" y1="{y + 20:.1f}" x2="{tx:.1f}" y2="{y + h - 20 - note_h:.1f}" '
                   f'stroke="{theme.border}" stroke-width="3" stroke-dasharray="10 8"/>')
        out.append(f'<text x="{tx - 10:.1f}" y="{y + 44:.1f}" text-anchor="end" font-family="{theme.font}" font-size="26" '
                   f'fill="{theme.muted}">{escape(_num(panel["max"]))}</text>')
    shown = set(panel["shown"]) if "shown" in panel else None
    active = panel.get("active")
    for k, (label, length, text) in enumerate(chart_layout(bars, panel.get("max"), area_w)):
        cy = y + 20 + slot * k + slot / 2
        colour = theme.palette[k % len(theme.palette)]
        visible = shown is None or k in shown
        size = 36.0
        lines = D.wrap_rich(D.rich(label), size, label_w - 30)
        dim = "" if visible else f' opacity="{DIM}"'
        for j, line in enumerate(lines[:2]):
            ly = cy + size * 0.36 + (j - (min(2, len(lines)) - 1) / 2) * size * 1.2
            out.append(f'<text x="{x + PANEL_PAD:.1f}" y="{ly:.1f}" font-family="{theme.font}" font-size="{size}" '
                       f'fill="{theme.text}"{dim}>{escape(" ".join("".join(t for t, _ in wd) for wd in line))}</text>')
        if not visible:  # not named yet: an empty track where the bar will grow
            out.append(f'<rect x="{area_x:.1f}" y="{cy - bar_h / 2:.1f}" width="{area_w:.1f}" height="{bar_h:.1f}" '
                       f'rx="10" fill="{theme.border}" fill-opacity="0.35"/>')
            continue
        if active == k and shown is not None:  # the bar being spoken about
            out.append(f'<rect x="{area_x - 8:.1f}" y="{cy - bar_h / 2 - 8:.1f}" width="{max(6.0, length) + 16:.1f}" '
                       f'height="{bar_h + 16:.1f}" rx="16" fill="none" stroke="{theme.accent}" stroke-width="5"/>')
        out.append(f'<rect x="{area_x:.1f}" y="{cy - bar_h / 2:.1f}" width="{max(6.0, length):.1f}" height="{bar_h:.1f}" '
                   f'rx="10" fill="{colour}"/>')
        out.append(f'<text x="{area_x + max(6.0, length) + 18:.1f}" y="{cy + 15:.1f}" font-family="{theme.font}" '
                   f'font-size="42" font-weight="bold" fill="{theme.text}">{escape(text)}</text>')
    if panel.get("note"):
        out.append(f'<text x="{x + PANEL_PAD:.1f}" y="{y + h - 30:.1f}" font-family="{theme.font}" font-size="30" '
                   f'font-style="italic" fill="{theme.muted}">{escape(panel["note"])}</text>')
    return "".join(out)


def _num(value: Any) -> str:
    return value_text(value)


def _points_svg(panel: dict[str, Any], box: D_Box, theme: Theme) -> str:
    x, y, w, h = box
    width, height = w - 2 * PANEL_PAD, h - 50
    items = panel.get("items", [])
    scale = 1.0
    while True:
        blocks = []
        for n, text in enumerate(items):
            size = 44 * scale
            blocks.append(D.Block(lines=D.wrap_rich(D.rich(text), size, width - size * 0.9), size=size,
                                  color=theme.text, bold_color=theme.accent, gap=0.0 if n == 0 else 26 * scale,
                                  indent=size * 0.9, bullet=True))
        if D._height(blocks) <= height or scale <= 0.5:
            break
        scale *= 0.93
    active = panel.get("active")
    if active is None:
        return D._blocks_svg(blocks, x + PANEL_PAD, y + 24, theme.font)
    out, top = [], y + 24
    for n, block in enumerate(blocks):
        top += block.gap
        tall = len(block.lines) * block.size * 1.34
        if n == active:  # the item being spoken: a tinted band and an accent bar on its left
            out.append(f'<rect x="{x + 14:.1f}" y="{top - block.size * 0.12:.1f}" width="{w - 28:.1f}" '
                       f'height="{tall + block.size * 0.12:.1f}" rx="14" fill="{theme.accent}" fill-opacity="0.12"/>'
                       f'<rect x="{x + 14:.1f}" y="{top - block.size * 0.12:.1f}" width="8" '
                       f'height="{tall + block.size * 0.12:.1f}" rx="4" fill="{theme.accent}"/>')
        svg = D._blocks_svg([dataclasses.replace(block, gap=0.0)], x + PANEL_PAD, top, theme.font)
        out.append(f'<g opacity="{DIM}">{svg}</g>' if n > active else svg)
        top += tall
    return "".join(out)


def flow_boxes(columns: list[list[str]], box: D_Box) -> list[list[tuple[float, float, float, float]]]:
    """The box of every node: columns spread across the panel, nodes of a column stacked and centred."""
    x, y, w, h = box
    n = max(1, len(columns))
    gap = 90.0
    col_w = (w - 2 * PANEL_PAD - gap * (n - 1)) / n
    out = []
    for c, nodes in enumerate(columns):
        cx = x + PANEL_PAD + c * (col_w + gap)
        node_h = min(150.0, (h - 60 - 40 * (len(nodes) - 1)) / max(1, len(nodes)))
        total = len(nodes) * node_h + 40 * (len(nodes) - 1)
        top = y + (h - total) / 2
        out.append([(cx, top + k * (node_h + 40), col_w, node_h) for k in range(len(nodes))])
    return out


def _flow_svg(panel: dict[str, Any], box: D_Box, theme: Theme) -> str:
    columns = panel.get("columns", [])
    boxes = flow_boxes(columns, box)
    out = ['<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{theme.muted}"/></marker></defs>']
    for c in range(len(boxes) - 1):
        for (ax, ay, aw, ah) in boxes[c]:
            for (bx, by, bw, bh) in boxes[c + 1]:
                out.append(f'<line x1="{ax + aw:.1f}" y1="{ay + ah / 2:.1f}" x2="{bx - 6:.1f}" y2="{by + bh / 2:.1f}" '
                           f'stroke="{theme.muted}" stroke-width="4" marker-end="url(#arrow)"/>')
    for c, (nodes, rects) in enumerate(zip(columns, boxes)):
        colour = theme.palette[c % len(theme.palette)]
        for text, (bx, by, bw, bh) in zip(nodes, rects):
            out.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="20" fill="{colour}" '
                       f'fill-opacity="0.14" stroke="{colour}" stroke-width="4"/>')
            size = 36.0
            bold = [tuple((s, True) for s, _ in wd) for wd in D.rich(text)]
            lines = D.wrap_rich(bold, size, bw - 30)
            while (len(lines) * size * 1.25 > bh - 16 or any(D._width(wd, size) > bw - 30 for ln in lines for wd in ln)) \
                    and size > 20:
                size -= 2
                lines = D.wrap_rich(bold, size, bw - 30)
            total = len(lines) * size * 1.25
            for j, line in enumerate(lines):
                ty = by + (bh - total) / 2 + size * (1.0 + 1.25 * j)
                words = " ".join("".join(t for t, _ in wd) for wd in line)
                out.append(f'<text x="{bx + bw / 2:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="{theme.font}" '
                           f'font-size="{size:.1f}" font-weight="bold" fill="{theme.text}">{escape(words)}</text>')
    return "".join(out)


# --- the whole frame ------------------------------------------------------------------------------------------------


def panel_inner(panel: dict[str, Any]) -> D_Box:
    """The panel's content box, under its title."""
    x, y, w, h = PANEL
    top = 92 if panel.get("title") else 10
    return (x, y + top, w, h - top)


def _content(panel: dict[str, Any], theme: Theme) -> str:
    """The panel's content (code, chart, points or flow; an image panel's picture is laid in by ffmpeg)."""
    kind = panel["type"]
    inner = panel_inner(panel)
    if kind in ("code", "output"):
        return _code_svg(panel, inner, theme, kind == "output")
    if kind == "chart":
        return _chart_svg(panel, inner, theme)
    if kind == "points":
        return _points_svg(panel, inner, theme)
    if kind == "flow":
        return _flow_svg(panel, inner, theme)
    return ""


def content_svg(visual: dict[str, Any], theme: Theme, width: int, height: int, view: D_Box) -> str:
    """Only the panel's content on the panel's fill, the frame box ``view`` drawn at ``width`` x ``height`` (what the
    camera moves over)."""
    panel = visual["panel"]
    vx, vy, vw, vh = view
    fill = theme.text if panel["type"] == "output" else theme.surface
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="{vx:.2f} {vy:.2f} {vw:.2f} {vh:.2f}" preserveAspectRatio="none">'
            f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{vw:.2f}" height="{vh:.2f}" fill="{fill}"/>'
            f'{_content(panel, theme)}</svg>')


def shadow_boxes(visual: dict[str, Any]) -> list[tuple[float, float, float, float, float, float]]:
    """``(x, y, w, h, corner radius, stroke width)`` of every box with a drop shadow: the panel, the inset frame and,
    when the scene has one, the caption box."""
    x, y, w, h = PANEL
    ix, iy, side = INSET
    boxes = [(x, y, w, h, 28, 3), (ix - 8, iy - 8, side + 16, side + 16, 26, 0)]
    if visual.get("caption"):
        boxes.append((*CAPTION, 28, 3))
    return boxes


def shadow_svg(visual: dict[str, Any], theme: Theme, width: int, height: int) -> str:
    """The page background and the drop shadows of the boxes, without the boxes (drawn once, see ``shadow_layer``)."""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {BASE_W} {BASE_H}">', _SHADOW_FILTER,
             f'<rect width="{BASE_W}" height="{BASE_H}" fill="{theme.background}"/>']
    for bx, by, bw, bh, rx, stroke in shadow_boxes(visual):
        line = f' stroke="#000000" stroke-width="{stroke}"' if stroke else ""
        parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{rx}" fill="#000000"{line} '
                     f'filter="url(#shadow)"/>')
    parts.append("</svg>")
    return "".join(parts)


def shadow_layer(visual: dict[str, Any], theme: Theme, width: int, height: int, cache: Path, work: Path) -> Path:
    """The cached PNG of ``shadow_svg``: rasterised once per theme, size and layout (one thread draws it while the
    others wait), shared by every card scene."""
    svg = shadow_svg(visual, theme, width, height)
    out = cache / f"shadow-{D._digest(svg)}.png"
    with _shadow_locks_guard:
        lock = _shadow_locks.setdefault(str(out), threading.Lock())
    with lock:
        return D._rasterise(svg, out, work)


def frame_svg(visual: dict[str, Any], theme: Theme, width: int, height: int) -> str:
    """Panel, inset frame, name, source note, caption and chips of one card scene, on a transparent canvas (laid over
    the shadow layer of ``shadow_svg``)."""
    panel = visual["panel"]
    kind = panel["type"]
    dark = kind == "output"
    x, y, w, h = PANEL
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {BASE_W} {BASE_H}">']
    fill = theme.text if dark else theme.surface
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="28" fill="{fill}" stroke="{theme.border}" '
                 f'stroke-width="3"/>')
    if panel.get("title"):
        size = min(TITLE_SIZE, (w - 2 * PANEL_PAD) / max(1e-6, D._width(((panel["title"], True),), 1.0)))
        parts.append(f'<text x="{x + PANEL_PAD}" y="{y + 58}" font-family="{theme.font}" font-size="{size:.1f}" '
                     f'font-weight="bold" fill="{theme.surface if dark else theme.accent}">{escape(panel["title"])}</text>')
        parts.append(f'<rect x="{x + PANEL_PAD}" y="{y + 78}" width="{w - 2 * PANEL_PAD}" height="3" '
                     f'fill="{theme.muted if dark else theme.border}"/>')
    parts.append(_content(panel, theme))
    ix, iy, side = INSET
    parts.append(f'<rect x="{ix - 8}" y="{iy - 8}" width="{side + 16}" height="{side + 16}" rx="26" '
                 f'fill="{theme.accent}"/>')
    talk_y = iy + side + 30
    if visual.get("name"):
        svg, cw = D.chip_svg(0, 0, visual["name"], theme, theme.accent, "#ffffff")
        parts.append(f'<g transform="translate({ix + (side - cw) / 2:.1f},{talk_y})">{svg}</g>')
    if panel.get("source"):
        blocks = [D.Block(lines=D.wrap_rich(D.rich(panel["source"]), 26, side), size=26, color=theme.muted,
                          bold_color=theme.muted, italic=True)]
        parts.append(D._blocks_svg(blocks, ix, talk_y + 80, theme.font))
    if visual.get("part"):
        parts.append(D.chip_svg(40, 28, visual["part"], theme, theme.text, theme.background)[0])
    right = BASE_W - 40
    for key, chip_fill, colour in (("label", theme.accent, "#ffffff"), ("badge", theme.text, theme.background)):
        if visual.get(key):
            svg, cw = D.chip_svg(right, 36, visual[key], theme, chip_fill, colour, right=True, small=True,
                                 fill_opacity=0.92)
            parts.append(svg)
            right -= cw + 10
    caption = visual.get("caption")
    if caption:
        cx, cy, cw, ch = CAPTION
        parts.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="28" fill="{theme.surface}" '
                     f'stroke="{theme.border}" stroke-width="3"/>')
        items = [("caption", caption["text"])] + ([("caption-sub", caption["sub"])] if caption.get("sub") else [])
        scale = 1.0
        while True:
            blocks = [D.Block(lines=D.wrap_rich(D.rich(text), (CAPTION_SIZE if s == "caption" else 34) * scale, cw - 96),
                              size=(CAPTION_SIZE if s == "caption" else 34) * scale,
                              color=theme.text if s == "caption" else D._vi_colour(theme), bold_color=theme.accent,
                              italic=s != "caption", gap=0.0 if s == "caption" else 12 * scale) for s, text in items]
            if D._height(blocks) <= ch - 50 or scale <= 0.5:
                break
            scale *= 0.92
        top = cy + 18 + max(0.0, (ch - 40 - D._height(blocks)) / 2)
        parts.append(D._blocks_svg(blocks, cx + 48, top, theme.font))
    parts.append("</svg>")
    return "".join(parts)


def move_box(panel: dict[str, Any]) -> D_Box:
    """The part of the panel the camera moves over: its content, under the title and clear of the border."""
    x, y, w, h = panel_inner(panel)
    sx, sb = MOVE_INSET
    return (x + sx, y, w - 2 * sx, h - sb)


def move_view(box: D_Box, amount: float) -> D_Box:
    """The frame area drawn into the moving box: the box grown by ``amount`` around its centre, so the content is a
    little smaller at zoom 1 and exactly its own size at the closest zoom (1 + amount): no edge is ever cut."""
    x, y, w, h = box
    return (x - w * amount / 2, y - h * amount / 2, w * (1 + amount), h * (1 + amount))


def _smoothstep(p: str) -> str:
    return f"({p}*{p}*(3-2*{p}))"


def camera_zoompan(camera: dict[str, Any], frames: int, fps: int, w: int, h: int, moving: int | None = None) -> str:
    """zoompan over the content box drawn at twice its size: the scene's share (``from`` -> ``to``) of the panel's
    move, eased over the whole move, so the cuts between the panel's scenes do not jump. With ``moving`` below
    ``frames`` the share is done after that many frames and the picture then stays still (a marked pause)."""
    held = moving is not None and moving < frames
    last = max((moving if held else frames) - 1, 1)
    on = f"min(on,{last})" if held else "on"
    f0, f1 = float(camera.get("from", 0.0)), float(camera.get("to", 1.0))
    amount = max(0.0, float(camera.get("amount", 0.0)))
    e = _smoothstep(f"({f0:.4f}+{f1 - f0:.4f}*{on}/{last})")
    move = camera.get("move", "in")
    centre_x, centre_y = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    if move == "in":
        z, x = f"1+{amount:.4f}*{e}", centre_x
    elif move == "out":
        z, x = f"1+{amount:.4f}*(1-{e})", centre_x
    elif move == "right":
        z, x = f"{1 + amount:.4f}", f"(iw-iw/zoom)*(0.15+0.7*{e})"
    elif move == "left":
        z, x = f"{1 + amount:.4f}", f"(iw-iw/zoom)*(0.85-0.7*{e})"
    else:
        raise VisualError(f"unknown camera move {move!r}")
    esc = lambda t: t.replace(",", "\\,")  # noqa: E731
    return f"zoompan=z='{esc(z)}':x='{esc(x)}':y='{esc(centre_y)}':d={frames}:s={w}x{h}:fps={fps}"


def breath(env: list[float], frames: int, fps: int) -> list[tuple[int, float]]:
    """``(frame, level 0..1)`` knots of the speaker's loudness, smoothed and scaled to the clip's loud level (the
    95th percentile of its voiced frames); silent after the narration."""
    voiced = sorted(e for e in env if e >= D.SILENT_RMS)
    if not voiced:
        return [(0, 0.0)]
    loud = voiced[min(len(voiced) - 1, int(0.95 * len(voiced)))]
    half = max(1, round(BREATH_SMOOTH_S * fps / 2))
    step = max(1, round(fps / BREATH_KNOTS_PER_S))
    knots = []
    for f in range(0, max(1, frames), step):
        window = env[max(0, f - half):f + half + 1]
        level = sum(window) / len(window) / loud if window else 0.0
        knots.append((f, round(min(1.0, level), 2)))
    return knots


def breath_expr(knots: list[tuple[int, float]]) -> str:
    """The knots as one ffmpeg expression of the output frame ``on``: piecewise linear, a sum of clipped ramps."""
    out = [f"{knots[0][1]:g}"]
    for (f0, v0), (f1, v1) in zip(knots, knots[1:]):
        if v1 != v0:
            out.append(f"{v1 - v0:+.2f}*clip((on-{f0})/{f1 - f0}\\,0\\,1)")
    return "".join(out)


def inset_filter(focus: tuple[float, float], side_px: int) -> str:
    """Crop a square around ``focus`` (the face) from the still and scale it to the inset, kept inside the picture."""
    fx, fy = (min(1.0, max(0.0, float(v))) for v in focus)
    crop = f"ih*{INSET_CROP}"
    cx = f"max(0\\,min(iw-{crop}\\,{fx:.4f}*iw-{crop}/2))"
    cy = f"max(0\\,min(ih-{crop}\\,{fy:.4f}*ih-{crop}/2))"
    return f"crop=w={crop}:h={crop}:x={cx}:y={cy},scale={side_px}:{side_px}:flags=lanczos,setsar=1"


class CardAdapter(Adapter):
    kind = KIND
    # 2: a lone * in points and captions is drawn (the multiplication operator); 3: the panel follows the line
    # (active point, chart reveal, per-scene code highlight), the camera moves over the panel, the still breathes;
    # 4: the drop shadows come from a cached layer (issue 79)
    version = "4"
    paced = False  # narration + tail, like the dialogue kinds
    reads_run = True

    def missing(self) -> str | None:
        if not (which("ffmpeg") and which("ffprobe")):
            return "ffmpeg and ffprobe must be on PATH"
        return None

    def inputs(self, req: BuildRequest) -> list[Path]:
        files = [(req.base_dir / req.visual["image"]).resolve()]
        if req.visual["panel"].get("src"):
            files.append((req.base_dir / req.visual["panel"]["src"]).resolve())
        return files + ([Path(req.audio)] if req.audio is not None else [])

    def build(self, req: BuildRequest, out: Path, work: Path) -> None:
        visual, fps, w, h = req.visual, req.fps, req.width, req.height
        still = (req.base_dir / visual["image"]).resolve()
        if not still.is_file():
            raise VisualError(f"scene {req.scene_id!r}: the still {visual['image']} is missing")
        panel = visual["panel"]
        if panel.get("type") not in PANEL_TYPES:
            raise VisualError(f"scene {req.scene_id!r}: unknown panel type {panel.get('type')!r}")
        speech_s = speech_seconds(Path(req.audio), fps) if req.audio is not None else 0.0
        length = D.clip_seconds(visual, speech_s, req.target_s)
        frames = max(1, math.ceil(length * fps - 1e-6))
        # the camera moves as if the line had no pause, then the card holds
        moving = max(1, math.ceil(D.clip_seconds({}, speech_s, req.target_s) * fps - 1e-6))
        talk = visual.get("talk", "her")
        focus = tuple(visual.get("focus", (0.35 if talk == "her" else 0.65, 0.4)))
        shadows = shadow_layer(visual, req.theme, w, h, work.parent / SHADOW_DIR, work)
        frame = D._rasterise(frame_svg(visual, req.theme, w, h), work / "frame.png", work)
        sx, sy = w / BASE_W, h / BASE_H
        ix, iy, side = INSET
        side_px = max(2, round(side * sx))
        camera = visual.get("camera")
        picture = None
        if panel["type"] == "image":
            picture = (req.base_dir / panel["src"]).resolve()
            if not picture.is_file():
                raise VisualError(f"scene {req.scene_id!r}: the panel picture {panel['src']} is missing")
        # Every picture is read once and held with the loop filter; the frame is laid over its shadow layer once,
        # before the loop, then put together in yuv420p (the panel, the still and the picture are opaque), which
        # keeps a moving card about as cheap as a still one.
        hold = f"loop=loop=-1:size=1,fps={fps}"
        cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-i", str(shadows), "-i", str(frame),
               "-i", str(still)]
        graph = [f"[0][1]overlay=format=rgb,format=yuv420p,{hold}[bg]"]
        # the speaker's still, a little closer on the loud syllables
        knots = breath(D.envelope(Path(req.audio), fps), frames, fps) if req.audio is not None else [(0, 0.0)]
        if any(v for _, v in knots):
            z = f"1+{INSET_BREATH}*({breath_expr(knots)})"
            graph.append(f"[2]{inset_filter(focus, 2 * side_px)},format=yuv420p,zoompan=z='{z}':x='(iw-iw/zoom)/2':"
                         f"y='(ih-ih/zoom)/2':d={frames}:s={side_px}x{side_px}:fps={fps}[in]")
        else:
            graph.append(f"[2]{inset_filter(focus, side_px)},format=yuv420p,{hold}[in]")
        bx, by, bw, bh = panel_inner(panel)
        pw, ph = max(2, round((bw - 2 * PANEL_PAD) * sx)), max(2, round((bh - 30) * sy))
        ox, oy = round((bx + PANEL_PAD) * sx), round(by * sy)
        if camera:
            # the panel's content drawn at twice the size, the picture laid in, then moved (zoompan) and put back
            mx, my, mw, mh = move_box(panel)
            rw, rh = 2 * max(1, round(mw * sx / 2)), 2 * max(1, round(mh * sy / 2))
            vx, vy, vw, vh = move_view((mx, my, mw, mh), max(0.0, float(camera.get("amount", 0.0))))
            region = D._rasterise(content_svg(visual, req.theme, 2 * rw, 2 * rh, (vx, vy, vw, vh)),
                                  work / "content.png", work)
            cmd += ["-i", str(region)]
            last = "3"
            if picture is not None:
                k = 2 * rw / vw  # content pixels per frame unit
                qw, qh = max(2, round((bw - 2 * PANEL_PAD) * k)), max(2, round((bh - 30) * k))
                px, py = round((bx + PANEL_PAD - vx) * k), round((by - vy) * k)
                cmd += ["-i", str(picture)]
                graph += [f"[4]scale={qw}:{qh}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1,"
                          f"format=rgba[pic]",
                          f"[3][pic]overlay=x='{px}+({qw}-w)/2':y='{py}+({qh}-h)/2':format=auto[cp]"]
                last = "cp"
            graph += [f"[{last}]setsar=1,format=yuv420p,{camera_zoompan(camera, frames, fps, rw, rh, moving)}[mv]",
                      f"[bg][mv]overlay=x={round(mx * sx)}:y={round(my * sy)}:format=yuv420[b1]"]
        elif picture is not None:
            cmd += ["-i", str(picture)]
            graph += [f"[3]scale={pw}:{ph}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1,format=yuva420p,"
                      f"{hold}[pic]",
                      f"[bg][pic]overlay=x='{ox}+({pw}-w)/2':y='{oy}+({ph}-h)/2':format=yuv420[b1]"]
        else:
            graph.append("[bg]null[b1]")
        graph.append(f"[b1][in]overlay=x={round(ix * sx)}:y={round(iy * sy)}:format=yuv420[v]")
        cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-frames:v", str(frames), "-r", str(fps), "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)]
        run_tool(cmd, cwd=work, what=f"the card clip of scene {req.scene_id!r}")
