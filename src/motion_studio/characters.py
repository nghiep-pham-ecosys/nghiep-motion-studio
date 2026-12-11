"""The character registry: the owner's own chibi characters as video hosts, and the plan of their pose library.

``samples/characters/hosts/characters.json`` lists each character: name, role, the clean source image (third-party
marks removed, under 2 MB), the face box (x, y, w, h as shares of the image), the drawing style, the voice and the
places it may appear. ``samples/characters/hosts/poses.json`` is the pose plan: 8-12 poses per character, each with
the sentence intents it serves (the cue names of ``cues.py``) and the prompt and IP-Adapter settings the images worker
uses to draw it from the clean source (issue 83, phase B: GPU).

``load_registry`` and ``load_poses`` check both files and stop with a message that says what is wrong.
``expand_poses`` turns the plan into one ``PoseJob`` per still, in a fixed order with a parameter hash, the way
``images.expand`` does for the lesson library. ``pick_pose`` chooses the pose for one intent; ``pick_poses`` gives
every spoken line its pose from ``cues.intent`` of the line.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Sequence

from .cues import INTENTS, intent  # the intent of a spoken line: question, number, contrast, greeting, list, ...

HOSTS = Path(__file__).resolve().parents[2] / "samples" / "characters" / "hosts"
REGISTRY = HOSTS / "characters.json"
POSES = HOSTS / "poses.json"
POSE_SETS = HOSTS / "poses"  # one folder per character: the chosen stills and set.json
SET_MANIFEST = "set.json"
SET_TYPES = (".png", ".jpg", ".jpeg")

ROLES = ("narrator", "opener", "kid")
STYLES = ("anime-2d", "figure-3d")
PLACES = ("explainer-inset", "lesson", "shorts", "opener", "thumbnail")
VOICES = ("", "narrator")  # "narrator": the owner's clone of voices.json (en and vi); "": no voice yet
SOURCE_TYPES = (".png", ".webp", ".jpg", ".jpeg")
MAX_BYTES = 2_000_000  # CI fails on tracked files over 2 MB
POSES_PER_CHARACTER = (8, 12)
SAFE_NEGATIVE = ("nsfw", "nude", "logo", "watermark", "text")  # every pose keeps these in its negative prompt
ID = re.compile(r"^[a-z][a-z0-9-]*$")


class CharacterError(ValueError):
    """The registry or the pose plan is wrong; the message says what."""


@dataclass(frozen=True)
class Character:
    id: str
    name: str
    role: str
    source: str  # file name next to characters.json
    face: tuple[float, float, float, float]  # x, y, w, h as shares of the source image
    style: str
    voice: str
    places: tuple[str, ...]
    adult: bool
    note: str = ""

    @property
    def face_centre(self) -> tuple[float, float]:
        x, y, w, h = self.face
        return round(x + w / 2, 4), round(y + h / 2, 4)

    def path(self, folder: Path = HOSTS) -> Path:
        return folder / self.source


def _need(doc: dict[str, Any], key: str, where: str) -> Any:
    if key not in doc:
        raise CharacterError(f"{where}: missing {key!r}")
    return doc[key]


def _read(path: Path) -> dict[str, Any]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CharacterError(f"cannot read {path}: {exc}") from exc


def parse_character(cid: str, d: dict[str, Any]) -> Character:
    where = f"character {cid}"
    if not ID.match(cid):
        raise CharacterError(f"{where}: an id is lower-case letters, digits and hyphens")
    name = str(_need(d, "name", where)).strip()
    if not name:
        raise CharacterError(f"{where}: the name is empty")
    role = _need(d, "role", where)
    if role not in ROLES:
        raise CharacterError(f"{where}: role {role!r} is not one of {', '.join(ROLES)}")
    style = _need(d, "style", where)
    if style not in STYLES:
        raise CharacterError(f"{where}: style {style!r} is not one of {', '.join(STYLES)}")
    source = str(_need(d, "source", where))
    if Path(source).name != source or Path(source).suffix.lower() not in SOURCE_TYPES:
        raise CharacterError(f"{where}: the source is a file name next to the registry ({', '.join(SOURCE_TYPES)})")
    face = _need(d, "face", where)
    if not (isinstance(face, list) and len(face) == 4 and all(isinstance(v, (int, float)) for v in face)):
        raise CharacterError(f"{where}: face is [x, y, w, h] as shares of the image")
    x, y, w, h = (float(v) for v in face)
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 and 0 < h <= 1 and x + w <= 1 and y + h <= 1):
        raise CharacterError(f"{where}: the face box {face} is not inside the image")
    voice = d.get("voice", "")
    if voice not in VOICES:
        raise CharacterError(f"{where}: voice {voice!r} is not one of {VOICES}")
    if role in ("narrator", "opener") and not voice:
        raise CharacterError(f"{where}: a {role} speaks, so it needs a voice")
    places = tuple(_need(d, "places", where))
    if not places:
        raise CharacterError(f"{where}: no places")
    bad = [p for p in places if p not in PLACES]
    if bad:
        raise CharacterError(f"{where}: unknown places {', '.join(bad)} (known: {', '.join(PLACES)})")
    if "explainer-inset" in places and not voice:
        raise CharacterError(f"{where}: the explainer inset shows the narrator, so it needs a voice")
    adult = _need(d, "adult", where)
    if not isinstance(adult, bool):
        raise CharacterError(f"{where}: adult is true or false")
    if role == "kid" and adult:
        raise CharacterError(f"{where}: a kid is not an adult")
    return Character(id=cid, name=name, role=role, source=source, face=(x, y, w, h), style=style, voice=voice,
                     places=places, adult=adult, note=str(d.get("note", "")))


def load_registry(path: str | Path = REGISTRY, *, check_files: bool = True) -> dict[str, Character]:
    """The characters by id; with ``check_files`` each source must exist and be under 2 MB."""
    path = Path(path)
    doc = _read(path)
    if doc.get("version") != 1:
        raise CharacterError(f"{path.name}: version must be 1")
    raw = _need(doc, "characters", path.name)
    if not isinstance(raw, dict) or not raw:
        raise CharacterError(f"{path.name}: characters is a non-empty object")
    chars = {cid: parse_character(cid, d) for cid, d in raw.items()}
    sources = [c.source for c in chars.values()]
    if len(set(sources)) != len(sources):
        raise CharacterError(f"{path.name}: two characters share a source file")
    if check_files:
        for c in chars.values():
            f = c.path(path.parent)
            if not f.is_file():
                raise CharacterError(f"character {c.id}: no source file {f.name}")
            if f.stat().st_size >= MAX_BYTES:
                raise CharacterError(f"character {c.id}: {f.name} is {f.stat().st_size} bytes (limit {MAX_BYTES})")
    return chars


# --- the pose plan -------------------------------------------------------------------------------------------------


@dataclass
class PoseJob:
    """One still of the pose library: a character in one pose, drawn from its clean source with an IP-Adapter."""

    id: str  # <character>-<pose>
    character: str
    pose: str
    intents: tuple[str, ...]
    model: str  # key of plan["models"]
    prompt: str
    negative: str
    seed: int
    width: int
    height: int
    reference: str  # the clean source image (file name next to the registry)
    ip_adapter: dict[str, Any] = field(default_factory=dict)  # weights file and scale
    params_hash: str = ""

    def file(self) -> str:
        return f"{self.id}.png"


def _fill(template: str, **values: str) -> str:
    text = template.format(**values)
    return ", ".join(p.strip() for p in text.split(",") if p.strip())


def _neg(*parts: str) -> str:
    return ", ".join(p.strip().strip(",") for p in parts if p and p.strip())


def load_poses(path: str | Path = POSES, registry: dict[str, Character] | None = None) -> dict[str, Any]:
    """The pose plan, checked against the registry: every character has 8-12 poses, each with known intents."""
    path = Path(path)
    plan = _read(path)
    if registry is None:
        registry = load_registry(check_files=False)
    for key in ("version", "models", "ip_adapters", "generate", "styles", "poses", "characters"):
        _need(plan, key, path.name)
    if plan["version"] != 1:
        raise CharacterError(f"{path.name}: version must be 1")
    for name, model in plan["models"].items():
        for key in ("repo", "revision", "license", "url"):
            if not model.get(key):
                raise CharacterError(f"{path.name}: model {name} has no {key!r}")
    for name, ada in plan["ip_adapters"].items():
        for key in ("repo", "revision", "weights", "image_encoder", "license", "url"):
            if not ada.get(key):
                raise CharacterError(f"{path.name}: IP-Adapter {name} has no {key!r}")
    for name, st in plan["styles"].items():
        if name not in STYLES:
            raise CharacterError(f"{path.name}: style {name!r} is not one of {', '.join(STYLES)}")
        if st.get("model") not in plan["models"]:
            raise CharacterError(f"{path.name}: style {name} names the model {st.get('model')!r}, which is not "
                                 "under models")
        if st.get("ip_adapter") not in plan["ip_adapters"]:
            raise CharacterError(f"{path.name}: style {name} names the IP-Adapter {st.get('ip_adapter')!r}, which "
                                 "is not under ip_adapters")
        scale = st.get("ip_scale")
        if not isinstance(scale, (int, float)) or not 0 < scale <= 1:
            raise CharacterError(f"{path.name}: style {name}: ip_scale is a number in (0, 1]")
        for key in ("figure", "quality", "negative"):
            _need(st, key, f"style {name}")
    for pose, d in plan["poses"].items():
        if not ID.match(pose):
            raise CharacterError(f"{path.name}: pose {pose!r}: lower-case letters, digits and hyphens")
        if not d.get("words"):
            raise CharacterError(f"{path.name}: pose {pose} has no words")
        intents = d.get("intents") or []
        bad = [i for i in intents if i not in INTENTS]
        if not intents or bad:
            raise CharacterError(f"{path.name}: pose {pose}: intents must be some of {', '.join(INTENTS)}"
                                 + (f" (unknown: {', '.join(bad)})" if bad else ""))
    if set(plan["characters"]) != set(registry):
        missing = sorted(set(registry) - set(plan["characters"]))
        extra = sorted(set(plan["characters"]) - set(registry))
        raise CharacterError(f"{path.name}: the characters must match the registry"
                             + (f"; missing {', '.join(missing)}" if missing else "")
                             + (f"; not in the registry {', '.join(extra)}" if extra else ""))
    lo, hi = POSES_PER_CHARACTER
    for cid, d in plan["characters"].items():
        char = registry[cid]
        where = f"{path.name}: {cid}"
        for key in ("tags", "negative", "seed", "poses"):
            _need(d, key, where)
        poses = d["poses"]
        if not lo <= len(poses) <= hi:
            raise CharacterError(f"{where}: {len(poses)} poses (want {lo}-{hi})")
        if len(set(poses)) != len(poses):
            raise CharacterError(f"{where}: a pose is listed twice")
        unknown = [p for p in poses if p not in plan["poses"]]
        if unknown:
            raise CharacterError(f"{where}: unknown poses {', '.join(unknown)}")
        covered = {i for p in poses for i in plan["poses"][p]["intents"]}
        if covered != set(INTENTS):
            raise CharacterError(f"{where}: no pose for the intents {', '.join(sorted(set(INTENTS) - covered))}")
        if char.style not in plan["styles"]:
            raise CharacterError(f"{where}: no style {char.style} in the plan")
        ref_file = d.get("reference", char.source)
        if ref_file not in {c.source for c in registry.values()}:
            raise CharacterError(f"{where}: the reference {ref_file!r} is not a source of the registry")
        if d.get("ip_adapter", plan["styles"][char.style]["ip_adapter"]) not in plan["ip_adapters"]:
            raise CharacterError(f"{where}: names the IP-Adapter {d.get('ip_adapter')!r}, which is not under "
                                 "ip_adapters")
        ref = d.get("reference_box", [0, 0, 1, 1])
        if not (len(ref) == 4 and 0 <= ref[0] < ref[2] <= 1 and 0 <= ref[1] < ref[3] <= 1):
            raise CharacterError(f"{where}: reference_box is [x0, y0, x1, y1] as shares, inside the image")
    return plan


def expand_poses(plan: dict[str, Any], registry: dict[str, Character]) -> list[PoseJob]:
    """One job per (character, pose), in the plan's order, each with a hash of what decides its pixels."""
    jobs: list[PoseJob] = []
    seeds = plan.get("seeds", {})
    gen = json.dumps(plan["generate"], sort_keys=True)
    for c, (cid, d) in enumerate(plan["characters"].items()):
        char = registry[cid]
        st = plan["styles"][char.style]
        ada_key = d.get("ip_adapter", st["ip_adapter"])  # a character may use another adapter (e.g. a face one)
        ada = plan["ip_adapters"][ada_key]
        size = d.get("size", st.get("size", [1024, 1024]))
        for p, pose in enumerate(d["poses"]):
            words = d.get("pose_words", {}).get(pose, plan["poses"][pose]["words"])
            jid = f"{cid}-{pose}"
            negative = _neg(st["negative"], d["negative"], "" if char.adult else plan.get("kid_negative", ""))
            missing = [t for t in SAFE_NEGATIVE if t not in negative]
            if missing:
                raise CharacterError(f"{jid}: the negative prompt must keep {', '.join(missing)}")
            if char.adult and not all(t in negative for t in plan.get("adult_negative", "").split(", ") if t):
                raise CharacterError(f"{jid}: an adult's negative prompt must keep the adult-only tags")
            job = PoseJob(id=jid, character=cid, pose=pose, intents=tuple(plan["poses"][pose]["intents"]),
                          model=st["model"],
                          prompt=_fill(st["figure"], tags=d["tags"], pose=words, quality=st["quality"]),
                          negative=negative,
                          seed=int(seeds.get(jid, int(d["seed"]) + p)),
                          width=int(size[0]), height=int(size[1]),
                          reference=d.get("reference", char.source),  # e.g. a face of the same person in another look
                          ip_adapter={"name": ada_key, "weights": ada["weights"],
                                      "scale": float(d.get("ip_scale", st["ip_scale"])),
                                      "reference_box": list(d.get("reference_box", [0, 0, 1, 1]))})
            revision = plan["models"][job.model]["revision"]
            blob = json.dumps([job.prompt, job.negative, job.seed, job.width, job.height, job.reference,
                               job.ip_adapter, revision, ada.get("revision", ""), gen], sort_keys=True)
            job.params_hash = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]
            jobs.append(job)
    ids = [j.id for j in jobs]
    if len(set(ids)) != len(ids):
        raise CharacterError("two pose stills share an id")
    return jobs


def pick_pose(poses: Sequence[tuple[str, Iterable[str]]], intent: str, previous: str = "", turn: int = 0) -> str:
    """The pose for a line of ``intent`` from ``(pose, intents)`` pairs: the poses that serve the intent take turns
    (``turn`` counts the lines of that intent so far) and a pose never follows itself; an intent no pose serves
    falls back to the ``explain`` poses, then to any pose."""
    if not poses:
        raise CharacterError("no poses to choose from")
    if intent not in INTENTS:
        raise CharacterError(f"unknown intent {intent!r} (known: {', '.join(INTENTS)})")
    pairs = [(p, set(i)) for p, i in poses]
    pool = [p for p, i in pairs if intent in i] or [p for p, i in pairs if "explain" in i] or [p for p, _ in pairs]
    order = pool[turn % len(pool):] + pool[:turn % len(pool)]
    fresh = [p for p in order if p != previous]
    if fresh:
        return fresh[0]
    others = [p for p, _ in pairs if p != previous]
    return others[0] if others else order[0]


def pick_poses(poses: Sequence[tuple[str, Iterable[str]]], texts: Sequence[str]) -> list[str]:
    """The pose of each spoken line: its intent by ``cues.intent``, then ``pick_pose`` (the poses of an intent take
    turns, and a pose never follows itself)."""
    poses = [(p, tuple(i)) for p, i in poses]
    turns: dict[str, int] = {}
    out: list[str] = []
    previous = ""
    for text in texts:
        kind = intent(text)
        previous = pick_pose(poses, kind, previous, turns.get(kind, 0))
        turns[kind] = turns.get(kind, 0) + 1
        out.append(previous)
    return out


def poses_of(plan: dict[str, Any], character: str) -> list[tuple[str, tuple[str, ...]]]:
    """``(pose, intents)`` of one character in the plan, in its order."""
    return [(p, tuple(plan["poses"][p]["intents"])) for p in plan["characters"][character]["poses"]]


def pose_set_dir(character: str) -> Path:
    if not ID.match(character):
        raise CharacterError(f"{character!r} is not a character id")
    return POSE_SETS / character


def load_pose_set(folder: str | Path) -> list[tuple[str, tuple[str, ...], Path]]:
    """``(pose, intents, picture)`` of a character's chosen stills, from ``set.json`` in ``folder``."""
    folder = Path(folder)
    doc = _read(folder / SET_MANIFEST)
    if doc.get("version") != 1 or not doc.get("stills"):
        raise CharacterError(f"{folder / SET_MANIFEST}: version 1 with a list of stills")
    out = []
    for e in doc["stills"]:
        name, pose, intents = str(e.get("file", "")), e.get("pose", ""), tuple(e.get("intents") or ())
        path = folder / name
        if Path(name).name != name or path.suffix.lower() not in SET_TYPES or not path.is_file():
            raise CharacterError(f"{folder.name}: no still {name!r} (a PNG or JPEG file in the set's folder)")
        bad = [i for i in intents if i not in INTENTS]
        if not pose or not intents or bad:
            raise CharacterError(f"{folder.name}: still {name} needs a pose and known intents")
        out.append((pose, intents, path))
    if len({p for p, _, _ in out}) != len(out):
        raise CharacterError(f"{folder.name}: a pose is listed twice")
    return out
