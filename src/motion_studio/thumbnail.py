"""Custom thumbnails for the long videos (``motion-studio thumbnail``, issue 109).

One call draws one 1280x720 picture: two short lines in very large type and one character cut out of the pose
library. The picture is one SVG, rasterised by ffmpeg's librsvg decoder on the CPU; no model, no browser, no new
dependency. Four styles differ in composition, colours and type, so videos in a row do not look like one template.

- **Type.** The ink of each line is measured with ffmpeg (``bbox`` filter) in the font that will draw it, then scaled
  to its box; a long line is condensed, never below ``SQUEEZE``. A line over ``MAX_CHARS`` characters, or one that
  would end up smaller than ``MIN_SIZE`` (unreadable when YouTube shows the picture 168 px wide), is refused.
- **Corner.** YouTube prints the video's length in the bottom right corner, so no style puts text or the character in
  ``CORNER``.
- **Character.** ``samples/characters/hosts/cutouts.json`` holds an outline per picture; the sticker edge is that
  outline with a stroke. Only a character whose ``places`` include ``thumbnail`` is accepted.

``script_lines`` reads the two lines from the comment in a talk or lesson file (``--from``):
``<!-- Thumbnail: "line 1" / "line 2" -->``.

``check_image`` is the gate ``stage-upload --thumbnail`` uses: PNG or JPEG by content, 1280x720, under 2 MB.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import struct
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from .characters import HOSTS, CharacterError, load_pose_set, load_registry, pick_pose
from .cues import intent
from .theme import LIGHT

W, H = 1280, 720
SMALL_W = 168  # the width of a thumbnail in YouTube's list of suggested videos
MAX_BYTES = 2_000_000  # thumbnails.set takes 50 MiB, but 2 MiB in a single-part upload and for some categories
MAX_CHARS = 22  # a line
MIN_SIZE = 84  # font size in px at 1280: 11 px at 168, the smallest that still reads
SQUEEZE = 0.78  # a long line is condensed to this share of its width at most
CORNER = (1040, 600, W, H)  # x0, y0, x1, y1: YouTube prints the video's length here
SUFFIXES = (".png", ".jpg", ".jpeg")
SCRIPTS = (".talk.md", ".lesson.md")
COMMENT = '<!-- Thumbnail: "line 1" / "line 2" -->'  # the two lines, as a script holds them
COMMENT_START_RE = re.compile(r"\s*<!--\s*thumbnail\b", re.IGNORECASE)
COMMENT_RE = re.compile(r'\s*<!--\s*Thumbnail:\s*"([^"]*)"\s*/\s*"([^"]*)"\s*-->\s*')
CUTOUTS = HOSTS / "cutouts.json"
STILL = "still"  # the pose name of a character's source picture
MEASURE = 100  # font size the ink is measured at
PITCH = 98  # distance of two rows at that size
BREAK_GAIN = 1.15
STUB = 0.35  # the shorter of two rows has at least this share of the longer one's characters

Box = tuple[float, float, float, float]  # x0, y0, x1, y1


class ThumbnailError(ValueError):
    """The text, the character or the file is refused; the message says why."""


@dataclass(frozen=True)
class Style:
    """One composition. ``plain`` and ``accent`` are the colours of a line, on ``ground`` (line 1, line 2)."""

    name: str
    font: str
    line1: Box
    line2: Box
    host: Box  # the character's box: its picture fills the height; what is wider runs off the outer side
    side: str  # the side of the frame the character stands on: left or right
    ground: tuple[str, str]
    plain: tuple[str, str]
    accent: tuple[str, str]
    behind: str  # SVG below the character
    front: str = ""  # SVG between the character and the text
    clip: str = ""  # SVG shape that bounds the character (else the frame)
    pull: bool = False  # line 1 stands on the lower edge of its box and line 2 hangs from the upper edge of its own


STYLES: dict[str, Style] = {s.name: s for s in (
    # dark, the character on the left in a glow
    Style("night", LIGHT.font, line1=(535, 40, 1245, 325), line2=(535, 370, 1245, 588), host=(-30, -12, 515, 720),
          side="left", ground=("#0b1026", "#0b1026"), plain=("#ffffff", "#ffffff"), accent=("#ffc53d", "#ffc53d"),
          pull=True,
          behind='<defs><radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="230" cy="380" r="500">'
                 '<stop offset="0" stop-color="#2f7bff"/><stop offset="0.55" stop-color="#1b2f8a"/>'
                 '<stop offset="1" stop-color="#0b1026"/></radialGradient></defs>'
                 '<rect width="1280" height="720" fill="#0b1026"/><rect width="1280" height="720" fill="url(#glow)"/>'),
    # yellow poster, the character bursts out of a disc on the right, line 2 on a black slab
    Style("poster", LIGHT.font, line1=(50, 50, 700, 375), line2=(50, 462, 985, 628), host=(715, -12, 1290, 560),
          side="right", ground=("#ffd23f", "#111111"), plain=("#111111", "#ffffff"), accent=("#a30018", "#ffd23f"),
          behind='<rect width="1280" height="720" fill="#ffd23f"/><circle cx="990" cy="300" r="262" fill="#e8442a"/>'
                 '<circle cx="990" cy="300" r="262" fill="none" stroke="#111111" stroke-width="12"/>',
          front='<path d="M0 430H1030L1010 660H0Z" fill="#111111"/>',
          clip='<path d="M700 0H1252V300A262 262 0 0 1 728 300L700 200Z"/>'),
    # mint wall, the character stands behind an indigo desk that carries line 2
    Style("desk", LIGHT.font, line1=(50, 55, 735, 425), line2=(50, 525, 1015, 680), host=(740, -12, 1290, 500),
          side="right", ground=("#bff0e0", "#1b1464"), plain=("#1b1464", "#ffffff"), accent=("#b80039", "#ffe45e"),
          behind='<rect width="1280" height="720" fill="#bff0e0"/><path d="M860 0H1280V500H740Z" fill="#35c9a5"/>',
          front='<rect y="488" width="1280" height="232" fill="#1b1464"/>'
                '<rect y="476" width="1280" height="14" fill="#ffe45e"/>'),
    # orange, monospaced type in a dark window, the character leans in front of it
    Style("window", LIGHT.mono, line1=(525, 118, 1212, 340), line2=(525, 368, 1212, 562), host=(-60, -12, 505, 720),
          side="left", ground=("#15202b", "#15202b"), plain=("#ffffff", "#ffffff"), accent=("#7dffb0", "#7dffb0"),
          pull=True, behind='<rect width="1280" height="720" fill="#ff7a3d"/>'
                 '<rect x="212" y="52" width="1040" height="546" rx="26" fill="#7a2c08"/>'
                 '<rect x="200" y="36" width="1040" height="550" rx="26" fill="#15202b"/>'
                 '<path d="M200 96V62A26 26 0 0 1 226 36H1214A26 26 0 0 1 1240 62V96Z" fill="#33475b"/>'
                 '<rect x="1090" y="56" width="22" height="22" rx="4" fill="#ff7a3d"/>'
                 '<rect x="1134" y="56" width="22" height="22" rx="4" fill="#ffffff"/>'
                 '<rect x="1178" y="56" width="22" height="22" rx="4" fill="#7dffb0"/>'),
)}


# --- the character --------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Cutout:
    """A character's picture and its outline."""

    character: str
    pose: str
    picture: Path
    size: tuple[int, int]
    box: Box
    face_x: float  # the middle of the face, as a share of the picture's width
    path: str

    def outside(self) -> str:
        """The image side the figure belongs on: away from the face when that is off-centre, else the side where the
        figure runs off its picture (a straight cut belongs at the edge of the frame); '' when neither decides."""
        if abs(self.face_x - 0.5) > 0.15:
            return "right" if self.face_x < 0.5 else "left"
        cut = {"left": 0, "right": 0}
        for ring in self.path.split("Z"):
            points = [tuple(map(int, p)) for p in re.findall(r"(\d+),(\d+)", ring)]
            for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
                if max(x0, x1) <= 1:
                    cut["left"] += abs(y1 - y0)
                elif min(x0, x1) >= self.size[0] - 2:
                    cut["right"] += abs(y1 - y0)
        return "" if cut["left"] == cut["right"] else max(cut, key=cut.__getitem__)


def poses(character: str) -> list[tuple[str, tuple[str, ...], Path]]:
    """``(pose, intents, picture)`` of a character: its pose set, else its source picture as ``still``."""
    registry = load_registry()
    if character not in registry:
        raise ThumbnailError(f"unknown character {character!r} (known: {', '.join(registry)})")
    char = registry[character]
    if "thumbnail" not in char.places:
        raise ThumbnailError(f"character {character} may not appear in a thumbnail (places in characters.json)")
    folder = HOSTS / "poses" / character
    return load_pose_set(folder) if folder.is_dir() else [(STILL, (), char.path())]


def cutout(character: str, pose: str | None = None, text: str = "") -> Cutout:
    """The character in ``pose``; by default the pose that serves the intent of ``text`` (as in the videos)."""
    have = poses(character)
    names = [p for p, _, _ in have]
    if pose is None:
        pose = pick_pose([(p, i) for p, i, _ in have], intent(text)) if len(have) > 1 else names[0]
    if pose not in names:
        raise ThumbnailError(f"character {character} has no pose {pose!r} (has: {', '.join(names)})")
    picture = have[names.index(pose)][2]
    try:
        entry = json.loads(CUTOUTS.read_text(encoding="utf-8"))["cutouts"][character][pose]
    except (OSError, ValueError, KeyError) as exc:
        raise ThumbnailError(f"no outline of {character}/{pose} in {CUTOUTS.name}") from exc
    if hashlib.sha256(picture.read_bytes()).hexdigest() != entry["sha256"]:
        raise ThumbnailError(f"{picture.name} changed after its outline was traced: trace it again ({CUTOUTS.name})")
    return Cutout(character, pose, picture, tuple(entry["size"]), tuple(entry["box"]), entry["face_x"],
                  entry["path"])


def place(cut: Cutout, style: Style) -> tuple[float, float, float, bool]:
    """``(scale, x, y, flip)`` of the picture: its box fills the height of the style's box. A figure that runs off its
    picture, or whose face is off-centre, is mirrored when the wrong side would face the text; what is wider than the box runs off the outer side."""
    x0, y0, x1, y1 = style.host
    bx0, by0, bx1, by1 = cut.box
    scale = (y1 - y0) / (by1 - by0)
    outside = cut.outside()
    flip = outside not in ("", style.side)
    if flip:
        bx0, bx1 = cut.size[0] - bx1, cut.size[0] - bx0
    wide = scale * (bx1 - bx0) > x1 - x0
    if not outside and not wide:
        x = (x0 + x1) / 2 - scale * (bx0 + bx1) / 2
    elif (style.side == "left") != wide:
        x = x0 - scale * bx0
    else:
        x = x1 - scale * bx1
    return scale, x, y1 - scale * by1, flip


def _figure(cut: Cutout, style: Style) -> str:
    scale, x, y, flip = place(cut, style)
    w, h = cut.size
    mime = "image/png" if cut.picture.suffix.lower() == ".png" else "image/jpeg"
    data = base64.b64encode(cut.picture.read_bytes()).decode("ascii")
    mirror = f" translate({w} 0) scale(-1 1)" if flip else ""
    bound = ' clip-path="url(#bound)"' if style.clip else ""
    clip = f'<clipPath id="bound">{style.clip}</clipPath>' if style.clip else ""
    return (f'<defs>{clip}<clipPath id="cut"><path clip-rule="evenodd" d="{cut.path}"/></clipPath></defs>'
            f'<g{bound}><g transform="translate({x:.2f} {y:.2f}) scale({scale:.5f}){mirror}">'
            f'<path d="{cut.path}" fill="#ffffff" fill-rule="evenodd" stroke="#ffffff" stroke-width="{20 / scale:.2f}" '
            f'stroke-linejoin="round"/><g clip-path="url(#cut)"><image width="{w}" height="{h}" '
            f'xlink:href="data:{mime};base64,{data}"/></g></g></g>')


# --- the text -------------------------------------------------------------------------------------------------------


def clean_line(text: str, what: str) -> str:
    text = " ".join(str(text).split())
    if not text:
        raise ThumbnailError(f"{what} is empty")
    if len(text) > MAX_CHARS:
        raise ThumbnailError(f"{what} {text!r} has {len(text)} characters; at most {MAX_CHARS} read at thumbnail size")
    if not text.isprintable():
        raise ThumbnailError(f"{what} has a control character")
    return text


def script_lines(path: str | Path) -> tuple[str, str]:
    """The two lines in the ``COMMENT`` of a talk or lesson file; a missing, malformed or too long one is refused."""
    path = Path(path)
    if not path.name.endswith(SCRIPTS):
        raise ThumbnailError(f"{path}: the lines come from a {' or '.join(SCRIPTS)} file")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ThumbnailError(f"{path} is not UTF-8 text") from exc
    found = [(n, line) for n, line in enumerate(text.splitlines(), 1) if COMMENT_START_RE.match(line)]
    if not found:
        raise ThumbnailError(f"{path} has no thumbnail comment: add {COMMENT}, or give --line1 and --line2")
    if len(found) > 1:
        raise ThumbnailError(f"{path} has {len(found)} thumbnail comments (lines {', '.join(str(n) for n, _ in found)}); "
                             "keep one")
    number, line = found[0]
    m = COMMENT_RE.fullmatch(line)
    if not m:
        raise ThumbnailError(f"{path}:{number}: malformed thumbnail comment {line.strip()!r}; write {COMMENT} on one "
                             "line, with no other double quotes")
    where = f"{path}:{number}: thumbnail line"
    return clean_line(m[1], f"{where} 1"), clean_line(m[2], f"{where} 2")


def _svg(body: str, width: int = W, height: int = H) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}">{body}</svg>')


def _glyphs(text: str, font: str, colour: str, transform: str) -> str:
    """The line at font size ``MEASURE``, bold plus a stroke in its own colour (heavier than the font's bold)."""
    return (f'<text transform="{transform}" font-family={quoteattr(font)} font-weight="bold" font-size="{MEASURE}" '
            f'fill="{colour}" stroke="{colour}" stroke-width="3" stroke-linejoin="round" '
            f'xml:space="preserve">{escape(text)}</text>')


def _ffmpeg(svg: str, args: list[str], ffmpeg: str) -> str:
    with tempfile.TemporaryDirectory(prefix="motion-studio-thumb-") as tmp:
        src = Path(tmp) / "thumb.svg"
        src.write_text(svg, encoding="utf-8")
        cmd = [ffmpeg, "-hide_banner", "-nostdin", "-y", "-i", str(src), *args]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise ThumbnailError(f"ffmpeg failed: {exc}") from exc
    if proc.returncode != 0:
        raise ThumbnailError("ffmpeg failed: " + "\n".join(proc.stderr.strip().splitlines()[-4:]))
    return proc.stderr


def ink(text: str, font: str, ffmpeg: str = "ffmpeg") -> Box:
    """The inked area of a line at font size ``MEASURE``, relative to the start of its baseline."""
    ox, oy, w, h = 100, 200, 100 + MEASURE * (len(text) + 3), 300
    svg = _svg(f'<rect width="{w}" height="{h}" fill="#000000"/>'
               + _glyphs(text, font, "#ffffff", f"translate({ox} {oy})"), w, h)
    log = _ffmpeg(svg, ["-vf", "format=gray,bbox=min_val=60", "-frames:v", "1", "-f", "null", "-"], ffmpeg)
    m = re.search(r"x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)", log)
    if not m:
        raise ThumbnailError(f"{text!r} draws nothing in {font}")
    x1, x2, y1, y2 = (int(v) for v in m.groups())
    return x1 - ox, y1 - oy, x2 + 1 - ox, y2 + 1 - oy


def fit(area: Box, box: Box) -> tuple[float, float]:
    """``(x scale, y scale)`` that put ``area`` into ``box``: as high as it goes, condensed to ``SQUEEZE`` at most."""
    w, h = area[2] - area[0], area[3] - area[1]
    sy = min((box[3] - box[1]) / h, (box[2] - box[0]) / (w * SQUEEZE))
    return min(sy, (box[2] - box[0]) / w), sy


def _rows(text: str) -> list[list[str]]:
    """The line as one row, and every way to break it into two at a space that leaves no stub such as "It"."""
    words = text.split(" ")
    pairs = [[" ".join(words[:n]), " ".join(words[n:])] for n in range(1, len(words))]
    return [[text]] + [p for p in pairs if min(map(len, p)) >= STUB * max(map(len, p))]


def lay_out(text: str, what: str, box: Box, style: Style, ffmpeg: str = "ffmpeg") -> tuple[list[str], Box, float, float]:
    """``(rows, ink of the rows, x scale, y scale)`` of a line in its box. It breaks into two rows when that makes the
    type at least ``BREAK_GAIN`` times as large."""
    best = None
    for rows in _rows(text):
        areas = [ink(row, style.font, ffmpeg) for row in rows]
        area = (min(a[0] for a in areas), areas[0][1], max(a[2] for a in areas), areas[-1][3] + PITCH * (len(rows) - 1))
        sx, sy = fit(area, box)
        if best is None or sy > best[3] * (BREAK_GAIN if len(best[0]) == 1 else 1):
            best = rows, area, sx, sy
    if best[3] * MEASURE < MIN_SIZE:
        raise ThumbnailError(f"{what} {text!r} does not fit the {style.name} style: it would be {best[3] * MEASURE:.0f} "
                             f"px high type, under {MIN_SIZE} px it is not readable at {SMALL_W} px; shorten it")
    return best


def _line(text: str, n: int, colour: str, style: Style, ffmpeg: str) -> str:
    box = (style.line1, style.line2)[n]
    rows, area, sx, sy = lay_out(text, f"line {n + 1}", box, style, ffmpeg)
    x = box[0] - sx * area[0]
    y = (box[1] + box[3]) / 2 - sy * (area[1] + area[3]) / 2
    if style.pull:
        y = box[3] - sy * area[3] if n == 0 else box[1] - sy * area[1]
    return "".join(_glyphs(row, style.font, colour, f"translate({x:.2f} {y + sy * PITCH * k:.2f}) scale({sx:.4f} {sy:.4f})")
                   for k, row in enumerate(rows))


# --- the picture ----------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Thumbnail:
    path: Path
    style: str
    character: str
    pose: str
    bytes: int


def default_style(line1: str, line2: str) -> str:
    """A style that depends only on the text: the same video gets the same look again."""
    names = list(STYLES)
    return names[hashlib.sha256(f"{line1}\n{line2}".encode("utf-8")).digest()[0] % len(names)]


def build_svg(line1: str, line2: str, style: Style, cut: Cutout, accent: int = 1, ffmpeg: str = "ffmpeg") -> str:
    if accent not in (1, 2):
        raise ThumbnailError("the accent is line 1 or line 2")
    colours = [(style.accent if accent == n + 1 else style.plain)[n] for n in (0, 1)]
    return _svg(style.behind + _figure(cut, style) + style.front
                + _line(line1, 0, colours[0], style, ffmpeg)
                + _line(line2, 1, colours[1], style, ffmpeg))


def draw(line1: str, line2: str, out: str | Path, *, accent: int = 1, host: str = "host", pose: str | None = None,
         style: str | None = None, ffmpeg: str = "ffmpeg") -> Thumbnail:
    """Draw one thumbnail to ``out`` (.png, .jpg or .jpeg); refuse what would not read. Nothing is left on a refusal."""
    out = Path(out)
    if out.suffix.lower() not in SUFFIXES:
        raise ThumbnailError(f"{out.name}: write a {', '.join(SUFFIXES)} file")
    line1, line2 = clean_line(line1, "line 1"), clean_line(line2, "line 2")
    name = style or default_style(line1, line2)
    if name not in STYLES:
        raise ThumbnailError(f"unknown style {name!r} (known: {', '.join(STYLES)})")
    try:
        cut = cutout(host, pose, f"{line1} {line2}")
    except CharacterError as exc:
        raise ThumbnailError(str(exc)) from exc
    svg = build_svg(line1, line2, STYLES[name], cut, accent, ffmpeg)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(f".{out.stem}.{os.getpid()}{out.suffix}")
    args = ["-vf", "format=rgb24", "-compression_level", "9", "-pred", "mixed"] if out.suffix.lower() == ".png" else \
           ["-vf", "format=yuvj444p", "-q:v", "2"]
    try:
        _ffmpeg(svg, [*args, "-frames:v", "1", "-update", "1", str(tmp)], ffmpeg)
        check_image(tmp)
        os.replace(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
    return Thumbnail(out, name, cut.character, cut.pose, out.stat().st_size)


# --- the check stage-upload uses ------------------------------------------------------------------------------------


def image_info(path: Path) -> tuple[str, int, int]:
    """``(png|jpeg, width, height)`` read from the file's own header."""
    data = Path(path).read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR" and len(data) >= 24:
        return "png", *struct.unpack(">II", data[16:24])
    if data[:3] == b"\xff\xd8\xff":
        pos = 2
        while pos + 9 <= len(data) and data[pos] == 0xFF:
            marker = data[pos + 1]
            if marker == 0xFF:  # fill byte
                pos += 1
                continue
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):  # a start of frame
                height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
                return "jpeg", width, height
            pos += 2 + struct.unpack(">H", data[pos + 2:pos + 4])[0]
    raise ThumbnailError(f"{Path(path).name} is not a PNG or JPEG picture")


def check_image(path: str | Path) -> tuple[str, int, int]:
    """Refuse a file YouTube would refuse or that is not a thumbnail: type (by content), size, dimensions."""
    path = Path(path)
    if not path.is_file():
        raise ThumbnailError(f"{path} is missing")
    if path.suffix.lower() not in SUFFIXES:
        raise ThumbnailError(f"{path.name}: a thumbnail is a {', '.join(SUFFIXES)} file")
    size = path.stat().st_size
    if size >= MAX_BYTES:
        raise ThumbnailError(f"{path.name} is {size:,} bytes; a thumbnail is under {MAX_BYTES:,} (a .jpg is smaller)")
    kind, width, height = image_info(path)
    if (kind == "png") != (path.suffix.lower() == ".png"):
        raise ThumbnailError(f"{path.name} holds a {kind.upper()} picture: give it the right ending")
    if (width, height) != (W, H):
        raise ThumbnailError(f"{path.name} is {width}x{height}; a thumbnail is {W}x{H}")
    return kind, width, height
