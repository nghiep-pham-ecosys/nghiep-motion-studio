"""Repair voice lines of the cloned narrator (``motion-studio repair-lines DATE``, issue 159).

The clone sometimes says a word wrong, reads a line twice or leaves dead air. Its seed is fixed, so a deleted line would
only come back the same. This command works between ``render-day --phase voice`` and ``--phase render``:

1. **Make and score** (the default). It copies the original of each line, makes takes of it with other seeds behind the
   memory gate of ``render-day``, hears every take and the original with two speech models, and chooses the best clean
   take. The videos do not change. A line for which no take is better than the original has no choice.
2. **Install** (``--install``). It puts each chosen take under the name of the cached line, so the render run reads it.
   ``--pick LINE=SEED`` installs a take that a person chose by ear.
3. **Undo** (``--undo``). It puts the originals back.

``<work dir>/render-day/DATE/repairs/`` holds the originals, the takes, ``state.json`` (the choice per line),
``verdicts.json`` and ``repairs.txt``. A cached line is only ever replaced by a rename, so it is the old or the new one.
"""

from __future__ import annotations

import array
import contextlib
import difflib
import hashlib
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from . import explainer, guard, linecheck, seeds
from .linecheck import Line
from .narrate import split_lines
from .pipeline import default_tts_python
from .renderday import (BAD_INPUT, BUSY, CHECK_S, FAILED, OK, DayRun, Limits, Machine, Marks, RenderDayError, Step, Video,
                        Window, ROOT, _hangup_stops, clone_problem, clone_setting, find_videos, line_report,
                        one_at_a_time, step_env, _arg)
from .tts.base import TTSAdapter, TTSError, read_wav, write_wav
from .tts.chatterbox_tts import ENGINE

FIRST_SEED = 1235  # the voice step uses 1234, or the scene's voice_seed: Day.seeds leaves that one out
TAKES, MANY_TAKES, MAX_TAKES = 5, 15, 50
SHORT_LINE_WORDS = 7  # a line of up to 7 words often has no clean take in 5
FAILURES_IN_A_ROW = 3  # then the worker is broken, not the line

VOICED_RMS = 150  # of 16-bit samples, about -47 dBFS
FRAME_S = 0.02
LONG_TAIL_S = 1.0  # a longer silence at the end of a take is cut
EDGE_S = 0.5  # sound this far outside the heard words is a mumble or a second copy
LEAD_S = 0.6
WORDS_PER_S = (1.4, 5.0)
SHORT_WORDS_PER_S = 1.0  # the lower limit for fewer than 4 words


class RepairError(RuntimeError):
    """The request does not fit the day; the message says why."""


# --- files -----------------------------------------------------------------------------------------------------------


def place(source: Path, target: Path) -> None:
    """Copy ``source`` over ``target`` with a rename: a stop at any moment leaves the old file or the new one."""
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.repair.tmp")
    try:
        with open(source, "rb") as src, open(tmp, "wb") as dst:
            shutil.copyfileobj(src, dst)
            dst.flush()
            os.fsync(dst.fileno())
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)


def digest(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def write_json(path: Path, data: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


# --- comparing words -------------------------------------------------------------------------------------------------


_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
_SAME = {"okay": "ok", "oh": "zero", "nought": "zero", "vapour": "vapor", "metre": "meter", "metres": "meters",
         "practise": "practice", "practised": "practiced", "practising": "practicing"}


def spell(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + (f" {_ONES[n % 10]}" if n % 10 else "")
    for value, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= value:
            return f"{spell(n // value)} {name}" + (f" {spell(n % value)}" if n % value else "")
    raise AssertionError(n)


def _number(match: re.Match[str]) -> str:
    whole, _, digits = match[0].replace(",", "").partition(".")
    return f" {spell(int(whole))} " + (f"point {' '.join(_ONES[int(d)] for d in digits)} " if digits else "")


def spoken_words(text: str) -> list[str]:
    """``text`` as spoken lower-case words: 14.1 and "fourteen point one" are the same."""
    text = text.lower().replace("’", "'").replace("'", "").replace("%", " percent ").replace("&", " and ")
    text = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", text)
    text = re.sub(r"(?<!\w)[-−](?=\d)", " minus ", text)
    text = re.sub(r"\+(?=\d)", " plus ", text)
    text = re.sub(r"\d[\d,]*(\.\d+)?", _number, text)
    text = re.sub(r"\bhundred and\b", "hundred", " ".join(re.findall(r"[^\W_]+", text)))
    return [_SAME.get(word, word) for word in text.split()]


def spoken(text: str) -> str:
    """The spoken words as one string, so "lock file" = "lockfile" and "A A C" = "AAC"."""
    return "".join(spoken_words(text))


# --- judging one take ------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Heard:
    text: str
    words: tuple[tuple[float, float, float], ...] = ()  # start, end, probability


Hear = Callable[[Path], Heard]


def voiced_span(samples: Sequence[int], rate: int) -> tuple[float, float]:
    """Start and end of the voice in seconds; (0, 0) when there is none."""
    size = max(1, int(FRAME_S * rate))
    loud = [i for i in range(0, len(samples) - size + 1, size)
            if sum(x * x for x in samples[i:i + size]) > VOICED_RMS**2 * size]
    return (loud[0] / rate, (loud[-1] + size) / rate) if loud else (0.0, 0.0)


def judge(text: str, say: str, samples: array.array, rate: int, sure: Heard, fast: Heard) -> dict[str, Any]:
    """The verdict on one reading of ``text`` (the voice was given ``say``). Clean: the sure model heard exactly the
    script and nothing in the audio looks wrong."""
    want, got, second = spoken(text), spoken(sure.text), spoken(fast.text)
    length = len(samples) / rate
    start, end = voiced_span(samples, rate)
    count = len(spoken_words(say))
    pace = count / max(end - start, FRAME_S)
    flags = []
    if len(got) > 1.25 * len(want) + 2 or len(second) > 1.5 * len(want) + 3:
        flags.append("repeat")
    if sure.words and end - sure.words[-1][1] > EDGE_S:
        flags.append(f"sound {end - sure.words[-1][1]:.1f} s after the last word")
    if sure.words and sure.words[0][0] - start > EDGE_S:
        flags.append(f"sound {sure.words[0][0] - start:.1f} s before the first word")
    if start > LEAD_S:
        flags.append(f"lead {start:.1f} s")
    if length - end > LONG_TAIL_S:
        flags.append(f"tail {length - end:.1f} s")
    cut, dead_air = linecheck.cut_tail(samples, rate)
    if cut is None and dead_air:
        flags.append(dead_air)
    if not (SHORT_WORDS_PER_S if count < 4 else WORDS_PER_S[0]) <= pace <= WORDS_PER_S[1]:
        flags.append(f"{pace:.1f} words/s")
    chances = [p for *_, p in sure.words]
    exact = got == want
    return {"clean": exact and not flags, "exact": exact, "second_exact": second == want, "flags": flags,
            "ratio": round(difflib.SequenceMatcher(None, want, got, autojunk=False).ratio(), 3),
            "min_p": round(min(chances, default=0.0), 3), "mean_p": round(sum(chances) / max(1, len(chances)), 3),
            "seconds": round(length, 2), "heard": sure.text, "second_heard": fast.text}


def rank(verdict: Mapping[str, Any]) -> tuple:
    return tuple(verdict[k] for k in ("clean", "exact", "second_exact", "ratio", "min_p", "mean_p"))


def better(take: Mapping[str, Any], original: Mapping[str, Any]) -> bool:
    """Whether ``take`` may replace ``original``: it is clean, and the original has a fault that it has not. A small
    difference in the probabilities is no reason to change a line."""
    return take["clean"] and (not original["clean"] or (take["second_exact"] and not original["second_exact"]))


def state_of(verdict: Mapping[str, Any]) -> str:
    return "clean" if verdict["clean"] else ", ".join([*verdict["flags"], *([] if verdict["exact"] else ["words differ"])])


# --- the two steps behind the gate -----------------------------------------------------------------------------------


def make_takes(plan: Mapping[str, Any], adapter: Callable[[], TTSAdapter], out: Callable[[str], None] = print) -> int:
    """Make the takes of ``plan`` that do not exist yet; the exit code. One failed take is reported and passed over;
    several in a row end the step, and what was made stays."""
    todo = [(item, take) for item in plan["lines"] for take in item["takes"] if not Path(take["path"]).is_file()]
    if not todo:
        return 0
    tts = adapter()
    failed = in_a_row = 0
    try:
        for item, take in todo:
            path = Path(take["path"])
            raw = path.with_name(f".{path.name}.raw.tmp")
            try:
                tts.seed = take["seed"]
                tts.synthesize(item["say"], item["voice"], "en", raw)
                samples, rate = read_wav(raw)
            except TTSError as exc:
                failed, in_a_row = failed + 1, in_a_row + 1
                out(f"WARN {item['name']} seed {take['seed']}: {exc}")
                if in_a_row == FAILURES_IN_A_ROW:
                    out(f"FAIL {in_a_row} takes in a row failed; the voice worker does not work")
                    return 1
                continue
            finally:
                raw.unlink(missing_ok=True)
            in_a_row = 0
            shorter, _ = linecheck.cut_tail(samples, rate, LONG_TAIL_S)
            write_wav(path, samples if shorter is None else shorter, rate)
            out(f"TAKE {item['name']} seed {take['seed']}: {len(samples) / rate:.2f} s")
    finally:
        tts.close()
    out(f"{len(todo) - failed} take(s) made, {failed} failed")
    return 1 if failed == len(todo) else 0


def verdict_key(item: Mapping[str, Any], path: Path) -> str:
    """A verdict belongs to one audio and one script, whatever the file is called."""
    return hashlib.sha256(json.dumps([digest(path), item["text"], item["say"]]).encode()).hexdigest()[:24]


def readings(item: Mapping[str, Any]) -> list[Path]:
    """The original and the takes of a line that exist."""
    return [p for p in (Path(item["original"]), *(Path(t["path"]) for t in item["takes"])) if p.is_file()]


def unscored(plan: Mapping[str, Any], verdicts: Mapping[str, Any]) -> bool:
    return any(verdict_key(item, p) not in verdicts for item in plan["lines"] for p in readings(item))


def score_takes(plan: Mapping[str, Any], store: Path, sure: Callable[[], Hear], fast: Callable[[], Hear],
                out: Callable[[str], None] = print) -> None:
    """Judge what has no verdict in ``store`` yet, saved after every line: a stopped step goes on where it was."""
    verdicts = read_json(store)
    if not unscored(plan, verdicts):
        return
    hear_sure, hear_fast = sure(), fast()
    for item in plan["lines"]:
        for path in readings(item):
            key = verdict_key(item, path)
            if key not in verdicts:
                samples, rate = read_wav(path)
                verdicts[key] = v = judge(item["text"], item["say"], samples, rate, hear_sure(path), hear_fast(path))
                out(f"{item['name']} {path.name}: {state_of(v)} | {item['text']} => {v['heard']} => {v['second_heard']}")
        write_json(store, verdicts)


def hearer(model: str) -> Hear:
    segments = linecheck.recogniser(model, "en", 5, word_timestamps=True)

    def hear(path: Path) -> Heard:
        found = segments(path)
        return Heard(" ".join(s.text.strip() for s in found),
                     tuple((float(w.start), float(w.end), float(w.probability)) for s in found for w in s.words or ()))

    return hear


# --- the lines of the day --------------------------------------------------------------------------------------------


def flagged(report: Path) -> list[str]:
    """The ids of the lines a line check lists to listen to."""
    try:
        text = report.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise RepairError(f"no line check at {report}; run render-day --phase voice first, or name the lines") from None
    return re.findall(r"^LISTEN (\S+)", text, re.M)


def assignment(text: str) -> tuple[str, str]:
    """``LINE=VALUE``."""
    name, sep, value = text.partition("=")
    if not sep or not name.strip():
        raise ValueError(f"{text!r} is not LINE=VALUE")
    return name.strip(), value.strip()


def read_say_file(path: Path) -> list[tuple[str, str]]:
    """One ``LINE = text for the voice`` per line; ``#`` starts a comment line."""
    rows = path.read_text(encoding="utf-8").splitlines()
    return [assignment(row) for row in rows if row.strip() and not row.lstrip().startswith("#")]


class Day:
    """The cloned lines of one date and the repair folder."""

    def __init__(self, folder: Path, root: Path, videos: Sequence[Video]) -> None:
        self.day_folder, self.folder, self.videos = folder, folder / "repairs", [v for v in videos if v.clone]
        self.state: dict[str, dict[str, Any]] = read_json(self.folder / "state.json")
        self.lines: dict[str, Line] = {}
        self.own_seed: dict[str, int] = {}  # of the lines whose scene has a voice_seed
        for v in self.videos:
            try:
                found = linecheck.job_lines(root / v.job, v.lang)
            except FileNotFoundError as exc:
                raise RepairError(f"{v.job} has no voice yet ({exc.filename}); run render-day --phase voice first") from exc
            self.lines.update({f"{v.kind}:{line.id}": line for line in found})
            chosen = {s["id"]: s["voice_seed"] for s in read_json(root / v.job / "scenes.json").get("scenes", [])
                      if "voice_seed" in s}
            self.own_seed.update({f"{v.kind}:{line.id}": chosen[sid] for line in found
                                  if (sid := line.id.rpartition("/")[0]) in chosen})

    def resolve(self, name: str) -> str:
        """``KIND:SCENE/N``, or ``SCENE/N`` when only one video has it. Only a line of the clone can be repaired."""
        full = [n for n in self.lines if name in (n, n.split(":", 1)[1])]
        if not full:
            raise RepairError(f"no line {name!r} in the videos with a cloned narrator; a line is KIND:SCENE/N as in the "
                              "line check, e.g. project:intro/0")
        if len(full) > 1:
            raise RepairError(f"{name!r} is in more than one video: {', '.join(full)}")
        if self.lines[full[0]].engine != ENGINE:
            raise RepairError(f"{full[0]} is read by {self.lines[full[0]].engine}, which reads it the same every time")
        return full[0]

    def listed(self, out: Callable[[str], None]) -> list[str]:
        """The lines the line checks flag."""
        names = []
        for v in self.videos:
            for found in flagged(line_report(self.day_folder, v)):
                try:
                    names.append(self.resolve(f"{v.kind}:{found}"))
                except RepairError as exc:
                    out(f"NOTE left out: {exc}")
        return names

    def original(self, name: str) -> Path:
        return self.folder / "original" / name.split(":")[0] / self.lines[name].path.name

    def take(self, name: str, say: str, seed: int) -> Path:
        words = hashlib.sha256(say.encode()).hexdigest()[:8]
        return self.folder / "takes" / name.split(":")[0] / f"{self.lines[name].path.stem}-{words}-s{seed}.wav"

    def current(self, name: str) -> dict[str, Any] | None:
        """The state of a line, or None when it has none or the line was voiced again under another name since."""
        entry = self.state.get(name)
        return entry if entry and name in self.lines and entry["file"] == self.lines[name].path.name else None

    def save(self) -> None:
        write_json(self.folder / "state.json", self.state)

    def seeds(self, name: str, takes: int) -> list[int]:
        """The seeds to try: from FIRST_SEED up, without the one that made the original."""
        return [s for s in range(FIRST_SEED, FIRST_SEED + takes + 1) if s != self.own_seed.get(name)][:takes]

    def item(self, name: str, takes: int) -> dict[str, Any]:
        line, say = self.lines[name], self.state[name]["say"]
        return {"name": name, "text": line.text, "say": say, "voice": line.voice, "original": str(self.original(name)),
                "takes": [{"seed": s, "path": str(self.take(name, say, s))} for s in self.seeds(name, takes)]}

    def replace(self, name: str, source: Path) -> bool:
        """Put ``source`` under the name of the cached line; False when it is there already. The render of the video is
        forgotten first, so that no stop can leave an old render that counts as done."""
        target = self.lines[name].path
        if digest(source) == digest(target):
            return False
        Marks(self.day_folder / "done").drop(f"render-{name.split(':')[0]}")
        place(source, target)
        return True


# --- the three actions ----------------------------------------------------------------------------------------------


def choose(day: Day, item: Mapping[str, Any], verdicts: Mapping[str, Any]) -> list[str]:
    """Write the choice of one line into the state; its rows of the report."""
    name, entry = item["name"], day.state[item["name"]]
    judged = {str(p): verdicts[verdict_key(item, p)] for p in readings(item)}
    original = judged.pop(item["original"])
    takes = [(t, judged[t["path"]]) for t in item["takes"] if t["path"] in judged]
    best = max(takes, key=lambda pair: rank(pair[1]), default=None)
    entry["settled"] = original["clean"]
    if entry.get("picked"):
        entry["settled"] = True
        head = f"PICKED {name}: seed {entry['seed']}, chosen by ear"
    elif best and better(best[1], original):
        entry.update(seed=best[0]["seed"], sha=digest(best[0]["path"]), settled=True)
        head = f"CHOSEN {name}: seed {entry['seed']} of {len(takes)} take(s)"
    else:
        entry.update(seed=None, sha=None)
        why = "the models hear no fault in it" if original["clean"] else f"it is not clean ({state_of(original)})"
        head = f"KEEP   {name}: no take of {len(takes)} is better than the original; {why}"
    rows = [f"{head} | {item['text']}", _row("original", original, item["original"])]
    return rows + [_row(f"seed {t['seed']}", v, t["path"]) for t, v in takes]


def _row(what: str, v: Mapping[str, Any], path: str) -> str:
    return (f"    {what}: {v['seconds']:.2f} s, p={v['min_p']:.2f}/{v['mean_p']:.2f}, {state_of(v)} => {v['heard']} => "
            f"{v['second_heard']} | {path}")


def first_count(say: str) -> int:
    return MANY_TAKES if len(spoken_words(say)) <= SHORT_LINE_WORDS else TAKES


def repair(day: Day, names: Sequence[str], takes: int | None, run: DayRun, tts_python: str) -> int:
    """Keep the originals, make and score takes, choose. A line without a good take gets MANY_TAKES in a second round,
    unless the caller gave the number."""
    counts = {n: takes or first_count(day.state[n]["say"]) for n in names}
    for name in names:
        if not day.original(name).is_file():  # the first one seen: later the cache may hold a take
            place(day.lines[name].path, day.original(name))
    day.save()
    plan_file, store = day.folder / "plan.json", day.folder / "verdicts.json"

    def cli(interpreter: str, *args: str) -> tuple[tuple[str, ...], ...]:
        return ((interpreter, "-m", "motion_studio", *args),)

    while True:
        plan = {"lines": [day.item(n, counts[n]) for n in names]}
        write_json(plan_file, plan)
        key = guard.new_worker_tag()  # never marked before: what is left to do is seen from the files
        if any(not Path(t["path"]).is_file() for item in plan["lines"] for t in item["takes"]):
            step = Step("repair-takes", "voice", cli(sys.executable, "make-takes", str(plan_file)), key, clone=True)
            if code := run.run([step], Marks(day.folder / "done")):
                return code
        if unscored(plan, read_json(store)):
            step = Step("repair-score", "voice", cli(tts_python, "score-takes", str(plan_file), str(store)), key)
            if code := run.run([step], Marks(day.folder / "done")):
                return code
        verdicts = read_json(store)
        if unscored(plan, verdicts):
            run.say("FAILED repair-score: some takes have no verdict")
            return FAILED
        rows = [choose(day, item, verdicts) for item in plan["lines"]]
        day.save()
        (day.folder / "repairs.txt").write_text("\n".join(r for block in rows for r in block) + "\n", encoding="utf-8")
        more = [] if takes else [n for n in names if not day.state[n]["settled"] and counts[n] < MANY_TAKES]
        if not more:
            break
        run.say(f"MORE takes for {len(more)} line(s) without a clean one")
        counts.update(dict.fromkeys(more, MANY_TAKES))
    for block in rows:
        run.out(block[0])
    chosen = sum(day.state[n]["seed"] is not None for n in names)
    run.out(f"OK   {chosen} of {len(names)} line(s) have a better take; no video line has changed yet")
    run.out(f"NOTE every take with its file: {day.folder / 'repairs.txt'}")
    return OK


def keep_notes(day: Day, ready: Sequence[tuple[str, str, int]]) -> list[str]:
    """For each installed ``(line, text for the voice, seed)``: what to write in the talk so that a rebuild makes the
    take again."""
    rows, kept = [], False
    told: dict[str, tuple[str, dict[str, Any]]] = {}
    for v in day.videos:
        if v.sources:
            told[v.kind] = _arg(v.sources[0]), explainer.spoken_sentences(explainer.load_talk(v.sources[0]))
    scenes: dict[str, dict[str, tuple[str, int]]] = {}  # scene -> its takes, those of an earlier install too
    new = {name: (say, seed) for name, say, seed in ready}
    for name in day.lines:
        entry = day.current(name)
        if name in new:
            take = new[name]
        elif entry and entry.get("seed") is not None and digest(day.lines[name].path) == entry.get("sha"):
            take = entry["say"], entry["seed"]
        else:
            continue
        scenes.setdefault(name.rpartition("/")[0], {})[name] = take
    done = set()
    for name, say, seed in ready:
        text, mark, scene = day.lines[name].text, seeds.mark(seed), name.rpartition("/")[0]
        if scene in done:
            continue
        done.add(scene)
        takes = scenes[scene]
        if len({s for _, s in takes.values()}) > 1 or (
                len(takes) > 1 and any(words != day.lines[n].text for n, (words, _) in takes.items())):
            rows.append(f"NOTE {', '.join(takes)}: no single mark keeps these takes, they are lines of one scene with one "
                        "seed; leave the talk as it is, and after a rebuild that makes the lines again install them again")
            continue
        if say != text:
            rows.append(f"NOTE {name}: {mark} alone does not bring this take back, it was made from other words: {say} | do "
                        "not add it to the talk; after a rebuild that makes the line again, install the take again")
            continue
        kind, _, sid = scene.partition(":")
        path, sentences = told.get(kind, ("the talk file", {}))
        line, number, sentence = sentences.get(sid, (None, 0, text))
        if kind in told and (line is None or text not in split_lines(explainer.plain(sentence))):
            rows.append(f"NOTE {name}: {path} has changed since this line was voiced; no place for {mark} there")
            continue
        where = f"{path}, talk line {line.lineno}" if line else path
        if line and [explainer.plain(s) for s in split_lines(line.text)].count(explainer.plain(sentence)) > 1:
            where += f", sentence {number + 1} of the line"
        old = line.seeds.get(number) if line else None
        if old and old.value == seed:
            rows.append(f"NOTE {name}: {where} has {mark} already")
            continue
        kept = True
        last = line is not None and line.pause and number == len(split_lines(line.text)) - 1
        others = sum(n.rpartition("/")[0] == scene for n in day.lines) - len(takes)
        rows.append(f"NOTE {name}: to keep this take in a rebuild, write in {where}"
                    + (f" (in place of {seeds.mark(old.value)})" if old else "")
                    + (f"; the seed also makes the {others} other line(s) of this scene again" if others else "")
                    + f":\n    {sentence} {mark}" + (f" [pause {line.pause:g}]" if last else ""))
    if kept:
        rows.append("NOTE after such an edit run render-day --phase voice again: it makes these lines once more from their "
                    "seeds, so listen to them")
    return rows


def install(day: Day, names: Sequence[str], picks: Mapping[str, int], dry_run: bool, out: Callable[[str], None]) -> int:
    """Put the chosen takes in place: the named and picked lines, else every line with a choice that was not undone."""
    wanted = list(dict.fromkeys([*names, *picks]))
    if not wanted:
        for name, entry in day.state.items():
            if day.current(name) is None:
                out(f"NOTE {name}: voiced again since its takes were made; left alone")
            elif entry.get("undone"):
                out(f"NOTE {name}: undone before; name it with --lines to install it")
            elif entry.get("seed") is None:
                out(f"KEEP {name}: no better take, nothing to install")
            else:
                wanted.append(name)
    ready = []
    for name in wanted:  # everything is checked before the first file changes
        entry = day.current(name)
        seed = picks.get(name, entry and entry.get("seed"))
        if entry is None or seed is None:
            raise RepairError(f"{name} has no chosen take; make takes first, or choose one with --pick {name}=SEED")
        take = day.take(name, entry["say"], seed)
        if not take.is_file() or not day.original(name).is_file():
            raise RepairError(f"{name}: no take with seed {seed} or no copy of the original in {day.folder}")
        if name not in picks and digest(take) != entry["sha"]:
            raise RepairError(f"{name}: {take} is not the audio that was scored; make takes again")
        ready.append((name, entry, seed, take))
    notes = keep_notes(day, [(name, entry["say"], seed) for name, entry, seed, _ in ready])
    for name, entry, seed, take in ready:
        if dry_run:
            out(f"PLAN install {name}: seed {seed}")
            continue
        changed = day.replace(name, take)
        entry.update(seed=seed, sha=digest(take), picked=name in picks or entry.get("picked", False), undone=False)
        day.save()
        out(f"{'DONE' if changed else 'SKIP'} {name}: seed {seed} {'installed' if changed else 'is in place already'}")
    for note in notes:
        out(note)
    return OK


def undo(day: Day, names: Sequence[str], dry_run: bool, out: Callable[[str], None]) -> int:
    """Put the originals back: the named lines, else every line that holds a take now."""
    for name in names or list(day.state):
        entry = day.current(name)
        original = day.original(name) if entry else None
        if original is None or not original.is_file():
            if names:
                raise RepairError(f"{name} has no copy of an original for the line the video uses now")
            continue
        if dry_run:
            if digest(original) != digest(day.lines[name].path):
                out(f"PLAN undo {name}")
            continue
        changed = day.replace(name, original)
        if changed or names:
            entry["undone"] = True
            day.save()
            out(f"{'DONE' if changed else 'SKIP'} {name}: the original is {'back' if changed else 'in place already'}")
    return OK


def run_repair(date: str, root: Path, *, action: str = "make", names: Sequence[str] = (), say: Iterable[tuple[str, str]] = (),
               picks: Iterable[tuple[str, str]] = (), takes: int | None = None, limits: Limits = Limits(),
               quiet: Sequence[Window] = (), dry_run: bool = False, samples: Path | None = None,
               tts_python: Path | None = None, ref_wav: str | None = None, environ: Mapping[str, str] | None = None,
               machine: Machine | None = None, out: Callable[[str], None] = print,
               err: Callable[[str], None] = lambda text: print(text, file=sys.stderr)) -> int:
    """``make``, ``install`` or ``undo`` for the lines of one date; an exit code of ``render-day``."""
    environ = os.environ if environ is None else environ
    folder = Path(root) / "render-day" / date
    try:
        videos = find_videos(date, samples or ROOT / "samples")
        if not any(v.clone for v in videos):
            out(f"OK   no video of {date} has a cloned narrator; nothing to repair")
            return OK
        lock = contextlib.nullcontext(True) if dry_run else one_at_a_time(folder.parent / "lock")
        with lock as free:  # the lock of render-day: it must not read a line now
            if not free:
                err("FAIL a render-day or repair-lines is running; one at a time")
                return BUSY
            day = Day(folder, Path(root), videos)
            chosen = list(dict.fromkeys(day.resolve(n) for n in names))
            if action == "install":
                seeds = {}
                for name, seed in picks:
                    if not seed.isdigit():
                        raise RepairError(f"--pick {name}={seed}: the seed is a number, see repairs.txt")
                    seeds[day.resolve(name)] = int(seed)
                return install(day, chosen, seeds, dry_run, out)
            if action == "undo":
                return undo(day, chosen, dry_run, out)
            texts = {day.resolve(name): text for name, text in say}
            chosen = chosen or list(dict.fromkeys([*day.listed(out), *texts]))
            if not chosen:
                out("OK   the line checks list no line of the cloned narrator; nothing to repair")
                return OK
            for name in texts:
                if name not in chosen:
                    out(f"NOTE {name}: has a text for the voice but is not among the named lines")
            for name in chosen:
                old = day.current(name) or {"file": day.lines[name].path.name, "say": day.lines[name].text}
                text = texts.get(name, old["say"]) or day.lines[name].text
                if text != old["say"]:  # a choice belongs to the takes of its text
                    old = {"file": old["file"]}
                day.state[name] = {**old, "say": text}
            ref, venv = clone_setting(environ, ref_wav)
            problem = clone_problem(ref, venv)
            if limits.start_wsl < guard.MIN_AVAILABLE_MB:
                problem = f"--start-wsl-mb {limits.start_wsl} is under the {guard.MIN_AVAILABLE_MB} MB the heavy-job guard needs"
            if dry_run:
                for name in chosen:
                    text = day.state[name]["say"]
                    out(f"PLAN {name}: {takes or first_count(text)} take(s) of: {text}")
                out(f"PLAN start after two readings {CHECK_S} s apart with WSL available >= {limits.start_wsl} MB and Windows "
                    f"free >= {limits.start_win} MB; files in {day.folder}")
                if problem:
                    out(f"NOTE a real run would stop here: {problem}")
                return OK
            if problem:
                raise RepairError(problem)
            day.folder.mkdir(parents=True, exist_ok=True)
            run = DayRun(day.folder, step_env(environ, ref, str(venv), guard.new_worker_tag()), limits, quiet,
                         machine or Machine(), out)
            with _hangup_stops():
                code = repair(day, chosen, takes, run, str(tts_python or default_tts_python(environ)))
            if code == OK:
                out(f"NOTE listen to the chosen takes, then: just repair-lines {date} --install")
            return code
    except (RepairError, RenderDayError, TTSError, OSError, EOFError, ValueError, KeyError) as exc:
        err(f"FAIL {exc}")
        return BAD_INPUT
