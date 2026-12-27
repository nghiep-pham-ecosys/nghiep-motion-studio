"""repair-lines: takes, scores, install, undo and the worker tag.

A fake voice engine, fake speech models and the fake machine of test_render_day: no model, no PowerShell, no real cache.
One test starts the real worker process with a fake backend to see the run's tag in its command line.
"""

import array
import io
import json
import os
import re
import shutil
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from guardskip import below_floor  # noqa: E402

from motion_studio import cli, explainer, guard, renderday, repairs, workdir  # noqa: E402
from motion_studio.renderday import Marks, Step, Video  # noqa: E402
from motion_studio.repairs import Heard  # noqa: E402
from motion_studio.tts.base import TTSError, read_wav, write_wav  # noqa: E402
from motion_studio.tts.chatterbox_tts import TAG_ENV, ChatterboxTTS, _load_backend  # noqa: E402
from motion_studio.tts.mock import MockTTS  # noqa: E402
from test_render_day import FakeMachine, FakePowerShell, row  # noqa: E402

DAY = "2026-12-31"
RATE = 1000
GOOD = "We measured the peak of every file again."  # 8 words: 5 takes first
SHORT = "Not the wave."
PRESET = "A line of the preset voice."


def sound(*parts):
    return array.array("h", [v for p in parts for v in [1000 if p > 0 else 0] * int(abs(p) * RATE)])


class FakeVoice(MockTTS):
    """Three seconds of sound; ``broken`` seeds fail, ``tail`` seconds of silence follow."""

    engine = "clone-en"

    def __init__(self, broken=(), tail=0.0):
        super().__init__()
        self.broken, self.tail, self.seed, self.said, self.closed = broken, tail, None, [], False

    def generate(self, text, voice, lang):
        self.said.append((self.seed, text, voice))
        if self.broken == "all" or self.seed in self.broken:
            raise TTSError("the worker stopped")
        return array.array("h", [1000 + self.seed % 100] * 3 * RATE + [0] * int(self.tail * RATE)), RATE

    def close(self):
        self.closed = True


class Machine(FakeMachine):
    """Runs the two steps in process. ``clean``: the seeds that both models hear right."""

    def __init__(self, voice=None, clean=(), original="wrong words", **more):
        super().__init__(**more)
        self.voice, self.clean, self.original, self.texts, self.tags, self.heard = (
            voice or FakeVoice(), clean, original, {}, [], [])

    def hear(self, path):
        self.heard.append(path.name)
        seed = re.search(r"-s(\d+)\.wav$", path.name)
        text = next(t for stem, t in self.texts.items() if path.name.startswith(stem))
        good = int(seed[1]) in self.clean if seed else self.original == "clean"
        return Heard(text if good else "something else", ((0.0, 3.0, 0.9),))

    def start(self, step, env, log):
        self.tags.append(env[TAG_ENV])
        command = step.commands[0]
        plan = repairs.read_json(Path(command[4]))
        self.texts.update({Path(i["original"]).stem: i["text"] for i in plan["lines"]})
        code = 0
        if step.name not in self.runs:
            if step.name == "repair-takes":
                code = repairs.make_takes(plan, lambda: self.voice, lambda _: None)
            else:
                repairs.score_takes(plan, Path(command[5]), lambda: self.hear, lambda: self.hear, lambda _: None)
            self.runs[step.name] = [(code, 5)]
            running = super().start(step, env, log)
            del self.runs[step.name]
            return running
        return super().start(step, env, log)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "render-day" / DAY
        self.videos = [Video("project", "en-day-b-explainer", (), clone=True), Video("lesson", "en-day-a-chibi", ())]
        patch = mock.patch.object(repairs, "find_videos", lambda *_: self.videos)
        patch.start()
        self.addCleanup(patch.stop)
        self.lines = self.job("en-day-b-explainer", [("s1", "clone-en", [GOOD, SHORT]), ("s2", "kokoro", [PRESET])])
        self.report("LISTEN s1/0 [clone-en] 3.00 s (words differ) | a => b => c", "ok     s1/1 [clone-en]")
        for name in ("render-project", "render-lesson"):
            Marks(self.folder / "done").add(Step(name, "render", ()))
        ref, python = self.root / "ref.wav", self.root / "bridge" / "bin" / "python"
        python.parent.mkdir(parents=True)
        ref.touch()
        python.touch()
        self.environ = {"MOTION_STUDIO_REF_WAV_EN": str(ref), guard.CLONE_VENV_ENV: str(self.root / "bridge")}

    def job(self, name, scenes):
        paths, timing = {}, []
        for sid, engine, texts in scenes:
            rows = []
            for n, text in enumerate(texts):
                rel = f"audio/tts/lines/{sid}-{n:03d}-k.en.wav"
                paths[f"{sid}/{n}"] = self.root / name / rel
                write_wav(self.root / name / rel, sound(2.5), RATE)
                rows.append({"index": n, "text": text, "file": rel})
            timing.append({"id": sid, "engine": engine, "voice": "tone-220", "lines": rows})
        (self.root / name / "audio/tts/timing.en.json").write_text(json.dumps({"scenes": timing}))
        return paths

    def report(self, *rows, kind="project"):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / f"line-check-{kind}.txt").write_text("\n".join(["job: 1 of 3", *rows]) + "\n")

    def go(self, action="make", machine=None, **more):
        out, err = [], []
        self.machine = machine or Machine(clean=(1237,))
        code = repairs.run_repair(DAY, self.root, action=action, machine=self.machine, environ=self.environ, out=out.append,
                                  err=err.append, tts_python=Path("tts-py"), **more)
        self.out, self.err = "\n".join(out), "\n".join(err)
        return code

    def bytes(self):
        return {k: p.read_bytes() for k, p in self.lines.items()}

    def marks(self):
        return sorted(p.name for p in (self.folder / "done").iterdir())

    def snapshot(self):
        return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}


class Make(Base):
    def test_takes_of_the_listed_line_and_no_change_to_the_video(self):
        before = self.bytes()
        self.assertEqual(self.go(), renderday.OK, self.err)
        self.assertEqual([s for s, *_ in self.machine.started], ["repair-takes", "repair-score"])
        self.assertEqual(self.machine.voice.said, [(s, GOOD, "tone-220") for s in range(1235, 1240)])
        self.assertTrue(self.machine.voice.closed)
        self.assertIn("CHOSEN project:s1/0: seed 1237 of 5", self.out)
        self.assertEqual(self.bytes(), before)
        self.assertEqual((self.folder / "repairs/original/project/s1-000-k.en.wav").read_bytes(), before["s1/0"])
        self.assertIn("render-project", self.marks())
        self.assertIn("original: 2.50 s", (self.folder / "repairs/repairs.txt").read_text())

    def test_the_scene_s_own_seed_is_not_tried_again(self):
        scenes = self.root / "en-day-b-explainer" / "scenes.json"
        for own, seeds in ((1236, [1235, 1237, 1238, 1239, 1240]), (7, list(range(1235, 1240)))):
            scenes.write_text(json.dumps({"scenes": [{"id": "s1", "voice_seed": own}, {"id": "s2"}]}))
            shutil.rmtree(self.folder / "repairs", ignore_errors=True)
            self.assertEqual(self.go(), renderday.OK, self.err)
            self.assertEqual([s for s, *_ in self.machine.voice.said], seeds)

    def test_a_second_run_makes_and_hears_nothing_new(self):
        self.go()
        self.assertEqual(self.go(), renderday.OK)
        self.assertEqual((self.machine.started, self.machine.heard), ([], []))
        self.assertIn("CHOSEN project:s1/0: seed 1237", self.out)

    def test_no_better_take_after_a_second_round(self):
        before = self.bytes()
        self.assertEqual(self.go(machine=Machine(clean=())), renderday.OK)
        self.assertEqual(len(self.machine.voice.said), 15)
        self.assertIn("KEEP   project:s1/0: no take of 15 is better", self.out)
        self.assertEqual(self.go("install"), renderday.OK)
        self.assertIn("KEEP project:s1/0", self.out)
        self.assertEqual(self.bytes(), before)

    def test_a_clean_original_is_kept(self):
        self.go(machine=Machine(clean=(1235, 1236), original="clean"))
        self.assertEqual(len(self.machine.voice.said), 5)  # more takes would not help
        self.assertIn("the models hear no fault in it", self.out)

    def test_named_lines_short_lines_and_a_given_count(self):
        self.go(names=["project:s1/1"])
        self.assertEqual(len(self.machine.voice.said), 15)
        self.go(names=["s1/0"], takes=2, machine=Machine(clean=()))
        self.assertEqual(len(self.machine.voice.said), 2)

    def test_the_text_for_the_voice_is_kept(self):
        self.go(say=[("s1/0", "We measured it, again.")], takes=1)
        self.assertEqual(self.machine.voice.said, [(1235, "We measured it, again.", "tone-220")])
        self.go(takes=2)
        self.assertEqual([t for _, t, _ in self.machine.voice.said], ["We measured it, again."])
        self.go(say=[("s1/0", "")], takes=1)
        self.assertEqual([t for _, t, _ in self.machine.voice.said], [GOOD])

    def test_one_failed_take_is_passed_over(self):
        self.assertEqual(self.go(machine=Machine(FakeVoice(broken=(1235,)), clean=(1237,))), renderday.OK)
        self.assertIn("seed 1237 of 4", self.out)
        self.assertEqual(list((self.folder / "repairs/takes").rglob("*.tmp")), [])

    def test_a_dead_worker_ends_the_run_and_a_rerun_goes_on(self):
        before = self.bytes()
        self.assertEqual(self.go(machine=Machine(FakeVoice(broken=range(1236, 1300)))), renderday.FAILED)
        self.assertEqual(len(self.machine.voice.said), 4)  # one good, three failures in a row
        self.assertTrue(self.machine.voice.closed)
        self.assertEqual(self.bytes(), before)
        self.assertEqual(self.go("install"), renderday.OK)
        self.assertEqual(self.bytes(), before)
        self.assertEqual(self.go(), renderday.OK)
        self.assertEqual([s for s, *_ in self.machine.voice.said], [1236, 1237, 1238, 1239])

    def test_a_worker_that_does_not_start(self):
        def no_worker():
            raise TTSError("the bridge is broken")

        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()) as err, \
                mock.patch.dict(os.environ, {guard.LOCK_DIR_ENV: tmp}), \
                mock.patch.object(guard, "memory_problem", return_value=None), \
                mock.patch("motion_studio.tts.chatterbox_tts.ChatterboxTTS", side_effect=lambda *a, **k: no_worker()):
            plan = Path(tmp) / "plan.json"
            plan.write_text(json.dumps({"lines": [{"takes": [{"seed": 1, "path": f"{tmp}/a.wav"}]}]}))
            self.assertEqual(cli.main(["make-takes", str(plan)]), 1)
        self.assertIn("FAIL the bridge is broken", err.getvalue())

    def test_memory_stops_the_step_and_only_this_run_s_worker(self):
        low = (6000, 600, 3000)
        m = Machine(clean=(1237,), memory=[(6000, 4000, 0)] * 2 + [low, low, (6000, 4000, 0)],
                    runs={"repair-takes": [(0, 9999), (1, 5)]})
        self.assertEqual(self.go(machine=m), renderday.FAILED)
        self.assertEqual(m.workers_stopped, [m.tags[0]])
        self.assertRegex(m.tags[0], "^run-[0-9a-f]{16}$")
        self.assertEqual(len(set(m.tags)), 1)

    def test_a_long_tail_of_a_take_is_cut(self):
        self.go(machine=Machine(FakeVoice(tail=2.0), clean=(1235,)), takes=1)
        take = next((self.folder / "repairs/takes").rglob("*.wav"))
        self.assertEqual(len(read_wav(take)[0]), 3350)

    def test_bad_requests_change_nothing(self):
        before = self.snapshot()
        for more, text in (({"names": ["s9/0"]}, "no line 's9/0'"), ({"names": ["s2/0"]}, "read by kokoro"),
                           ({"say": [("s9/0", "x")]}, "no line")):
            self.assertEqual(self.go(**more), renderday.BAD_INPUT)
            self.assertIn(text, self.err)
        self.environ = {}
        self.assertEqual(self.go(), renderday.BAD_INPUT)
        self.assertEqual({k: v for k, v in self.snapshot().items() if k.name != "lock"}, before)

    def test_the_same_line_id_in_two_videos(self):
        self.videos.append(Video("specialty", "en-day-c-explainer", (), clone=True))
        self.job("en-day-c-explainer", [("s1", "clone-en", [GOOD])])
        self.report("LISTEN s1/0 [clone-en]", kind="specialty")
        self.assertEqual(self.go(names=["s1/0"]), renderday.BAD_INPUT)
        self.assertIn("more than one video", self.err)
        self.assertEqual(self.go(), renderday.OK)
        self.assertEqual(len(self.machine.voice.said), 10)

    def test_listed_lines_that_cannot_be_repaired(self):
        self.report("LISTEN s2/0 [kokoro] 1 s (too long)", "LISTEN old/0 [clone-en] 1 s")
        self.assertEqual(self.go(), renderday.OK)
        self.assertEqual(self.out.count("NOTE left out"), 2)
        self.assertEqual(self.machine.started, [])

    def test_no_line_check_yet(self):
        (self.folder / "line-check-project.txt").unlink()
        self.assertEqual(self.go(), renderday.BAD_INPUT)
        self.assertIn("run render-day --phase voice first", self.err)

    def test_dry_run_changes_nothing(self):
        before = self.snapshot()
        self.assertEqual(self.go(dry_run=True), renderday.OK)
        self.assertIn(f"PLAN project:s1/0: 5 take(s) of: {GOOD}", self.out)
        self.assertEqual((self.snapshot(), self.machine.started), (before, []))

    def test_not_while_a_render_day_runs(self):
        with renderday.one_at_a_time(self.root / "render-day" / "lock"):
            for action in ("make", "install", "undo"):
                self.assertEqual(self.go(action), renderday.BUSY)


class InstallAndUndo(Base):
    def setUp(self):
        super().setUp()
        self.before = self.bytes()
        self.assertEqual(self.go(), renderday.OK, self.err)

    def take(self, seed):
        return next((self.folder / "repairs/takes").rglob(f"*-s{seed}.wav")).read_bytes()

    def test_install_and_undo(self):
        self.assertEqual(self.go("install", dry_run=True), renderday.OK)
        self.assertEqual(self.bytes(), self.before)
        self.assertEqual(self.go("install"), renderday.OK)
        self.assertEqual(self.bytes(), {**self.before, "s1/0": self.take(1237)})
        self.assertEqual(self.marks(), ["render-lesson"])  # only this video renders again
        self.assertEqual(self.machine.started, [])  # no gate, no model
        self.assertEqual(self.go("install"), renderday.OK)
        self.assertIn("SKIP project:s1/0: seed 1237 is in place already", self.out)
        self.assertEqual(self.go("undo"), renderday.OK)
        self.assertEqual(self.bytes(), self.before)
        self.assertEqual(self.go("undo"), renderday.OK)
        self.assertEqual(self.bytes(), self.before)

    def with_talk(self, *lines):
        """The day again with a talk file; its two sentences are the scenes the-peak-1 and the-peak-2."""
        talk = self.root / "day.talk.md"
        talk.write_text("\n".join(["Job: en-day-b-explainer", "Narrator: Host | host.png", "", "## The peak",
                                   "[points Peak | every file]", *lines]) + "\n")
        self.videos[0] = Video("project", "en-day-b-explainer", (), clone=True, sources=(talk,))
        self.lines = self.job("en-day-b-explainer", [("the-peak-1", "clone-en", [GOOD]), ("the-peak-2", "clone-en", [SHORT])])
        self.report("LISTEN the-peak-1/0 [clone-en]", "LISTEN the-peak-2/0 [clone-en]")
        return talk

    def test_an_install_prints_the_mark_that_keeps_the_take(self):
        marked = GOOD.replace("peak", "**peak**")
        talk = self.with_talk(f"Host: {marked}", f"  {SHORT} [seed 99] [pause 2.5]")
        self.assertEqual(self.go(), renderday.OK, self.err)
        self.assertEqual(self.go("install", names=["the-peak-1/0", "the-peak-2/0"]), renderday.OK, self.err)
        self.assertIn(f"NOTE project:the-peak-1/0: to keep this take in a rebuild, write in {talk}, talk line 6:\n"
                      f"    {marked} [seed 1237]\n", self.out)
        self.assertIn(f"talk line 6 (in place of [seed 99]):\n    {SHORT} [seed 1237] [pause 2.5]\n", self.out)
        self.assertIn("render-day --phase voice again", self.out)
        # the printed text, put in the talk, gives both scenes the seed
        talk = self.with_talk(f"Host: {marked} [seed 1237]", f"  {SHORT} [seed 1237]")
        told = explainer.spoken_sentences(explainer.load_talk(talk))
        self.assertEqual([line.seeds[n].value for line, n, _ in told.values()], [1237, 1237])
        self.go("install")
        self.assertEqual(self.out.count("has [seed 1237] already"), 2)
        self.with_talk("Host: Other words now.")
        self.go("install")
        self.assertEqual(self.out.count("has changed since this line was voiced"), 2)

    def test_a_take_of_other_words_is_not_kept_by_a_seed(self):
        self.with_talk(f"Host: {GOOD} {SHORT}")
        self.go(names=["the-peak-1/0"], say=[("the-peak-1/0", "We measured the peek of every file.")])
        self.assertEqual(self.go("install", names=["the-peak-1/0"]), renderday.OK, self.err)
        self.assertIn("[seed 1237] alone does not bring this take back, it was made from other words: We measured the peek of every file.",
                      self.out)
        self.assertNotIn("to keep this take", self.out)

    def test_the_note_says_which_of_two_equal_sentences(self):
        talk = self.with_talk(f"Host: {SHORT} {GOOD} **{SHORT[:-1]}**.")
        self.lines = self.job("en-day-b-explainer", [(f"the-peak-{n}", "clone-en", [text])
                                                     for n, text in enumerate((SHORT, GOOD, SHORT), 1)])
        self.assertEqual(self.go(names=["the-peak-2/0", "the-peak-3/0"]), renderday.OK, self.err)
        self.go("install", names=["the-peak-2/0", "the-peak-3/0"])
        self.assertIn(f"the-peak-2/0: to keep this take in a rebuild, write in {talk}, talk line 6:\n", self.out)
        self.assertIn(f"the-peak-3/0: to keep this take in a rebuild, write in {talk}, talk line 6, sentence 3 of the "
                      f"line:\n    **{SHORT[:-1]}**. [seed 1237]", self.out)

    def test_two_takes_of_one_scene_get_one_note(self):
        self.go(names=["s1/0", "s1/1"], machine=Machine(clean=(1235, 1237)))
        one = "NOTE project:s1/0, project:s1/1: no single mark keeps these takes"
        for names, picks in ((["s1/0", "s1/1"], [("s1/0", "1237"), ("s1/1", "1235")]), (["s1/1"], [])):
            with self.subTest(names=names):  # the second time one take is there from the earlier install
                self.assertEqual(self.go("install", names=names, picks=picks), renderday.OK, self.err)
                self.assertEqual(self.out.count(one), 1)
                self.assertNotIn("[seed", self.out)
        self.go("install", picks=[("s1/0", "1235")])  # the same seed: one mark keeps both
        self.assertEqual(self.out.count("[seed 1235]"), 1)
        self.assertNotIn("no single mark", self.out)
        self.assertNotIn("other line(s)", self.out)

    def test_the_note_counts_the_other_lines_of_the_scene(self):
        self.go("install")
        self.assertIn(f"write in the talk file; the seed also makes the 1 other line(s) of this scene again:\n    {GOOD} "
                      "[seed 1237]", self.out)

    def test_an_undone_line_comes_back_only_by_name(self):
        self.go("install")
        self.go("undo")
        self.go("install")
        self.assertIn("undone before", self.out)
        self.assertEqual(self.bytes(), self.before)
        self.go("install", names=["s1/0"])
        self.assertEqual(self.bytes()["s1/0"], self.take(1237))

    def test_making_takes_after_an_install_keeps_the_first_original(self):
        self.go("install")
        self.go(takes=8, machine=Machine(clean=(1237, 1241)))
        self.assertEqual((self.folder / "repairs/original/project/s1-000-k.en.wav").read_bytes(), self.before["s1/0"])
        self.go("undo")
        self.assertEqual(self.bytes(), self.before)

    def test_a_take_chosen_by_ear_stays_chosen(self):
        self.assertEqual(self.go("install", picks=[("s1/0", "1235")]), renderday.OK)
        self.assertEqual(self.bytes()["s1/0"], self.take(1235))
        self.go()
        self.assertIn("PICKED project:s1/0: seed 1235", self.out)
        self.go("install")
        self.assertEqual(self.bytes()["s1/0"], self.take(1235))

    def test_a_bad_pick_changes_nothing(self):
        for picks in ([("s1/0", "9999")], [("s1/0", "x")], [("s1/1", "1235")], [("s1/0", "1235"), ("s1/1", "1235")]):
            self.assertEqual(self.go("install", picks=picks), renderday.BAD_INPUT, picks)
            self.assertEqual(self.bytes(), self.before)

    def test_an_interrupted_install_leaves_the_old_line(self):
        for broken in ("os.replace", "os.fsync", "shutil.copyfileobj"):
            with mock.patch(f"motion_studio.repairs.{broken}", side_effect=KeyboardInterrupt), \
                    self.assertRaises(KeyboardInterrupt):
                self.go("install")
            self.assertEqual(self.bytes(), self.before)
            self.assertEqual([p.name for p in self.lines["s1/0"].parent.iterdir() if p.suffix == ".tmp"], [])
        self.go("install")
        self.assertEqual(self.bytes()["s1/0"], self.take(1237))

    def test_a_stop_right_after_the_copy_is_repaired_by_a_rerun(self):
        with mock.patch.object(repairs.Day, "save", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.go("install")
        self.assertEqual(self.go("install"), renderday.OK)
        self.assertEqual(self.bytes()["s1/0"], self.take(1237))
        self.go("undo")
        self.assertEqual(self.bytes(), self.before)

    def test_a_changed_take_or_a_line_voiced_again_is_refused(self):
        path = next((self.folder / "repairs/takes").rglob("*-s1237.wav"))
        write_wav(path, sound(1), RATE)
        self.assertEqual(self.go("install"), renderday.BAD_INPUT)
        self.assertIn("not the audio that was scored", self.err)
        timing = self.root / "en-day-b-explainer/audio/tts/timing.en.json"
        self.lines["s1/0"].rename(self.lines["s1/0"].with_name("s1-000-new.en.wav"))
        timing.write_text(timing.read_text().replace("s1-000-k", "s1-000-new"))
        self.assertEqual(self.go("install"), renderday.OK)
        self.assertIn("voiced again since", self.out)
        self.assertEqual(self.go("undo", names=["s1/0"]), renderday.BAD_INPUT)


class Judge(unittest.TestCase):
    def judge(self, heard=GOOD, second=GOOD, parts=(3,), words=((0.0, 3.0, 0.9),), text=GOOD, say=None):
        return repairs.judge(text, say or text, sound(*parts), RATE, Heard(heard, words), Heard(second))

    def test_clean(self):
        v = self.judge()
        self.assertEqual((v["clean"], v["flags"], v["min_p"]), (True, [], 0.9))

    def test_faults(self):
        cases = {
            "repeat": self.judge(f"{GOOD} {GOOD}"), "after the last word": self.judge(parts=(3, -0.3, 0.5)),
            "before the first word": self.judge(words=((1.0, 3.0, 0.9),)), "lead": self.judge(parts=(-0.8, 3)),
            "tail": self.judge(parts=(3, -1.5)), "dead air": self.judge(parts=(3, -3, 0.5)), "words/s": self.judge(parts=(9,)),
            "words differ": self.judge("We measured a peak.")}
        for text, v in cases.items():
            self.assertFalse(v["clean"], text)
            self.assertIn(text, repairs.state_of(v))
        self.assertFalse(self.judge("", "", parts=(-3,), words=())["clean"])

    def test_numbers_and_acronyms_compare_as_words(self):
        for a, b in (("It is 8,192.", "it is eight thousand one hundred and ninety two"), ("-14.1 LUFS", "minus fourteen point one LUFS"),
                     ("An AAC lock file", "An A A C lockfile"), ("50% in 2026", "fifty percent in two thousand twenty six"),
                     ("The 3rd, 0.05", "the three, zero point zero five"), ("$1,000,000", "one million")):
            self.assertEqual(repairs.spoken(a), repairs.spoken(b))
        self.assertNotEqual(repairs.spoken("minus 14"), repairs.spoken("14"))

    def test_better(self):
        clean, half, bad = self.judge(), self.judge(second="We measured."), self.judge("no")
        self.assertTrue(repairs.better(half, bad))
        self.assertTrue(repairs.better(clean, half))
        self.assertFalse(repairs.better(clean, {**clean, "min_p": 0.1}))
        self.assertFalse(repairs.better(bad, bad))
        self.assertGreater(repairs.rank(clean), repairs.rank(half))


class Tag(unittest.TestCase):
    def test_the_run_s_tag_is_in_the_command_line_of_the_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "fake_backend.py").write_text(textwrap.dedent("""
                class Fake:
                    def __init__(self, **_): pass
                    def generate(self, voice, text, seed, temperature): return [0.1] * 100, 1000
                    def close(self): pass
            """))
            write_wav(Path(tmp) / "ref.wav", sound(10), RATE)
            tag = guard.new_worker_tag()
            with mock.patch.dict(os.environ, {TAG_ENV: tag, "PYTHONPATH": tmp}):
                tts = ChatterboxTTS(Path(tmp) / "ref.wav", device="cpu", python=sys.executable, backend="fake_backend:Fake")
            try:
                pid = tts._worker.pid
                command = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode()
                tts.synthesize("Hello.", "clone-standard", "en", Path(tmp) / "a.wav")
            finally:
                tts.close()
            self.assertIn(f"--backend fake_backend:Fake#{tag} ", command)
            shell = FakePowerShell([row(pid, 5, command)])
            self.assertEqual(guard.tagged_worker_ids(tag, shell), {pid})
            self.assertEqual(guard.tagged_worker_ids(guard.new_worker_tag(), shell), set())

    def test_the_backend_loads_with_and_without_a_tag(self):
        for name in ("motion_studio.tts.mock:MockTTS", "motion_studio.tts.mock:MockTTS#run-1"):
            self.assertIs(_load_backend(name), MockTTS)


class MemoryFloor(unittest.TestCase):
    """The skip of the tests that run a heavy command (tests/guardskip.py)."""

    def outcome(self, problems, body):
        with mock.patch.object(guard, "memory_problem", side_effect=problems):
            try:
                below_floor(body)()
            except unittest.SkipTest:
                return "skip"
            except AssertionError:
                return "fail"
            return "pass"

    def refused(self):
        self.assertIsNone(guard.memory_problem())

    def test_when_a_test_is_skipped(self):
        self.assertEqual(self.outcome(["low"], self.fail), "skip")
        self.assertEqual(self.outcome([None, "low"], self.refused), "skip")  # memory fell while the test ran
        self.assertEqual(self.outcome([None, None], self.refused), "pass")
        self.assertEqual(self.outcome([None], self.fail), "fail")  # a real failure stays one


class Cli(unittest.TestCase):
    def run_cli(self, *argv):
        with mock.patch("motion_studio.repairs.run_repair", return_value=0) as run, tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {workdir.WORK_DIR_ENV: tmp}), redirect_stderr(io.StringIO()), \
                redirect_stdout(io.StringIO()):
            code = cli.main(["repair-lines", DAY, *argv])
        return code, run.call_args.kwargs if run.called else {}

    def test_options(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
            f.write("# numbers\nproject:a/0 = minus one = less\n\n")
            f.flush()
            code, got = self.run_cli("--lines", "a/0", "b/1", "--say-file", f.name, "--say", "b/1=two", "--takes", "9")
        self.assertEqual((code, got["action"], got["names"], got["takes"]), (0, "make", ["a/0", "b/1"], 9))
        self.assertEqual(got["say"], [("project:a/0", "minus one = less"), ("b/1", "two")])
        self.assertEqual(self.run_cli("--install", "--pick", "a/0=1238")[1]["picks"], [("a/0", "1238")])
        self.assertEqual(self.run_cli("--undo")[1]["action"], "undo")

    def test_options_that_do_not_fit(self):
        self.assertEqual(self.run_cli("--pick", "a/0=1")[0], renderday.BAD_INPUT)
        self.assertEqual(self.run_cli("--undo", "--say", "a/0=x")[0], renderday.BAD_INPUT)
        for argv in (["--install", "--undo"], ["--takes", "99"], ["--say", "x"]):
            with self.assertRaises(SystemExit):
                self.run_cli(*argv)

    def test_the_steps_fit_the_cli_and_take_their_locks(self):
        parser = cli.build_parser()
        with mock.patch.dict(os.environ, {guard.CLONE_VENV_ENV: "/bridge"}):
            self.assertEqual(cli._lock_for(parser.parse_args(["make-takes", "p"]))[0], guard.GPU)
        self.assertEqual(cli._lock_for(parser.parse_args(["score-takes", "p", "s"]))[0], guard.CPU)


if __name__ == "__main__":
    unittest.main()
