"""Tests for the windowed drift check: per-language setup, windows cut at pauses, and the recogniser that uses them.

No model is loaded: faster-whisper is replaced by fakes, so these run everywhere.
"""

import io
import json
import shutil
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from guardskip import below_floor  # noqa: E402

from motion_studio import cli  # noqa: E402
from motion_studio import subtitles as S  # noqa: E402
from motion_studio.gate import check_drift, run_drift  # noqa: E402
from motion_studio.subtitles import Activity, Cue, Word, drift, drift_setup, recognise_windows, speech_windows  # noqa: E402

RATE = 16000


def speech(*runs: tuple[bool, float]) -> Activity:
    """An activity track from (voiced, seconds) runs."""
    voiced: list[bool] = []
    for on, seconds in runs:
        voiced += [on] * round(seconds / S.FRAME_S)
    return Activity(voiced)


class DriftSetupTest(unittest.TestCase):
    def test_vietnamese_uses_turbo_in_windows_and_english_base_on_the_whole_file(self):
        self.assertEqual(drift_setup("vi"), S.DriftSetup("large-v3-turbo", S.WINDOW_S))
        self.assertEqual(drift_setup("en"), S.DriftSetup("base", 0.0))
        self.assertEqual(drift_setup("fr"), S.DriftSetup(S.DEFAULT_MODEL, 0.0))

    def test_model_and_window_can_be_overridden(self):
        self.assertEqual(drift_setup("vi", "small"), S.DriftSetup("small", S.WINDOW_S))
        self.assertEqual(drift_setup("vi", None, 0), S.DriftSetup("large-v3-turbo", 0.0))
        self.assertEqual(drift_setup("en", None, 10), S.DriftSetup("base", 10.0))


class SpeechWindowsTest(unittest.TestCase):
    def test_windows_end_in_the_middle_of_pauses_and_cover_all_speech(self):
        # 4 s speech, 0.4 s pause, 4 s speech, 0.4 s pause, 4 s speech, 0.4 s pause, 4 s speech
        act = speech((True, 4), (False, 0.4), (True, 4), (False, 0.4), (True, 4), (False, 0.4), (True, 4))
        wins = speech_windows(act, max_s=10.0)
        self.assertEqual(wins, [(0.0, 8.6), (8.6, 17.2)])  # the last pause that fits: 8.6 s (4.2 and 13.0 s are pauses too)
        self.assertTrue(all(b - a <= 10.0 for a, b in wins))
        for i, on in enumerate(act.voiced):
            if on:
                t = i * S.FRAME_S
                self.assertTrue(any(a <= t < b for a, b in wins), t)

    def test_short_pauses_are_not_cut_points(self):
        act = speech((True, 5), (False, 0.1), (True, 5), (False, 0.3), (True, 5))
        self.assertEqual(speech_windows(act, max_s=12.0), [(0.0, 10.25), (10.25, 15.4)])

    def test_speech_without_a_pause_is_cut_at_the_limit(self):
        self.assertEqual(speech_windows(speech((True, 25)), max_s=10.0), [(0.0, 10.0), (10.0, 20.0), (20.0, 25.0)])

    def test_silent_stretches_get_no_window(self):
        act = speech((True, 3), (False, 20), (True, 3))
        self.assertEqual(speech_windows(act, max_s=5.0), [(0.0, 5.0), (23.0, 26.0)])

    def test_whole_track_fits_one_window(self):
        self.assertEqual(speech_windows(speech((False, 1), (True, 3), (False, 1)), max_s=15.0), [(0.0, 5.0)])
        self.assertEqual(speech_windows(speech((False, 2)), max_s=15.0), [])

    def test_window_length_must_be_positive(self):
        with self.assertRaises(ValueError):
            speech_windows(speech((True, 1)), max_s=0)


class RecogniseWindowsTest(unittest.TestCase):
    def test_words_are_put_on_the_track_clock(self):
        samples = list(range(20 * RATE))
        heard = []

        def transcribe(chunk, lang):
            heard.append((chunk[0] / RATE, len(chunk) / RATE, lang))
            return [Word(0.25, 0.5, "một"), Word(0.5, 0.9, "hai")]

        words = recognise_windows(transcribe, samples, [(0.0, 8.5), (8.5, 20.0)], "vi")
        self.assertEqual(heard, [(0.0, 8.5, "vi"), (8.5, 11.5, "vi")])
        self.assertEqual(words, [Word(0.25, 0.5, "một"), Word(0.5, 0.9, "hai"), Word(8.75, 9.0, "một"),
                                 Word(9.0, 9.4, "hai")])

    def test_late_whole_file_words_fail_and_windowed_words_pass(self):
        """The failure mode of issue 30: on the whole file Whisper puts the first word after a pause ~1 s late."""
        cues = [Cue(1.0 + 5 * k, 4.0 + 5 * k, f"câu số {k}") for k in range(10)]
        late = []
        for k, c in enumerate(cues):
            t = c.start_s + (1.0 if k % 2 else 0.0)
            late += [Word(t, t + 0.3, "câu"), Word(t + 0.3, t + 0.5, "số"), Word(t + 0.5, t + 0.8, str(k))]
        whole = drift(cues, late, "vi", "large-v3-turbo")
        self.assertFalse(whole.ok, whole.summary())
        self.assertEqual(whole.p90_abs_s, 1.0)

        def transcribe(chunk, lang):  # inside a window the first word starts where the speech starts
            begin = chunk[0] / RATE
            k = 0 if begin == 0 else round((begin - 1.0) / 5)
            t = 1.0 if begin == 0 else 0.0
            return [Word(t, t + 0.3, "câu"), Word(t + 0.3, t + 0.5, "số"), Word(t + 0.5, t + 0.8, str(k))]

        windows = [(0.0 if k == 0 else c.start_s, cues[k + 1].start_s if k + 1 < len(cues) else 50.0)
                   for k, c in enumerate(cues)]
        words = recognise_windows(transcribe, list(range(50 * RATE)), windows, "vi")
        report = drift(cues, words, "vi", "large-v3-turbo", 15.0)
        self.assertTrue(report.ok, report.summary())
        self.assertEqual((report.matched, report.p90_abs_s, report.window_s), (10, 0.0, 15.0))
        self.assertIn("15 s windows", report.summary())


class FakeModel:
    """Stands in for faster_whisper.WhisperModel: one word 0.1 s into whatever audio it is given."""

    calls: list = []

    def __init__(self, model, device, compute_type):
        self.model = model

    def transcribe(self, audio, **kw):
        FakeModel.calls.append((audio[0] / RATE, len(audio) / RATE, kw["vad_parameters"]["min_silence_duration_ms"]))
        return [types.SimpleNamespace(words=[types.SimpleNamespace(start=0.1, end=0.4, word=" xin")])], None


class WhisperRecogniserWindowsTest(unittest.TestCase):
    def recognise(self, window_s):
        FakeModel.calls = []
        act = speech((True, 6), (False, 0.5), (True, 6), (False, 0.5), (True, 6))  # 19 s
        fw = types.SimpleNamespace(WhisperModel=FakeModel)
        with mock.patch.dict(sys.modules, {"faster_whisper": fw}), \
                mock.patch.object(S, "decode_16k", return_value=list(range(19 * RATE))), \
                mock.patch.object(S, "activity", return_value=act), \
                mock.patch.object(S, "snap_to_speech", side_effect=lambda words, a: words):
            return S.whisper_recogniser("large-v3-turbo", "cpu", window_s=window_s)(Path("x.vi.mp4"), "vi")

    def test_windowed_recogniser_transcribes_each_window(self):
        words = self.recognise(10.0)
        self.assertEqual([(round(a, 2), round(n, 2)) for a, n, _ in FakeModel.calls], [(0.0, 6.25), (6.25, 6.5),
                                                                                       (12.75, 6.25)])
        self.assertEqual([w.start_s for w in words], [0.1, 6.35, 12.85])
        self.assertTrue(all(silence > 10_000 for _, _, silence in FakeModel.calls), "VAD keeps the pauses in a window")

    def test_whole_file_recogniser_transcribes_once(self):
        words = self.recognise(0.0)
        self.assertEqual(len(FakeModel.calls), 1)
        self.assertEqual(FakeModel.calls[0][2], S.VAD_PARAMETERS["min_silence_duration_ms"])  # unchanged
        self.assertEqual(words, [Word(0.1, 0.4, " xin")])

    def test_window_vad_only_trims_the_edges(self):
        vad = S.window_vad(15.0)
        self.assertEqual(vad["speech_pad_ms"], S.VAD_PARAMETERS["speech_pad_ms"])
        self.assertGreater(vad["min_silence_duration_ms"], 15_000)  # no pause inside a 15 s window is cut out


@below_floor
class CliDriftSetupTest(unittest.TestCase):
    """subtitles --check-drift and gate --check-drift pick the model and windows per language."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def video(self, lang):
        video = self.tmp / f"demo.{lang}.mp4"
        video.write_bytes(b"")
        video.with_suffix(".lines.json").write_text(
            json.dumps([{"text": "Acme makes rockets.", "start_s": 0.1, "end_s": 1.5}]), encoding="utf-8")
        return video

    def subtitles(self, video, *extra):
        made = []
        words = [Word(0.1, 0.4, "Acme"), Word(0.4, 0.8, "makes"), Word(0.8, 1.2, "rockets.")]

        def fake(model, device, log=None, window_s=0.0):
            made.append((model, device, window_s))
            return lambda _v, _l: words

        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(S, "whisper_recogniser", side_effect=fake), \
                mock.patch.object(S, "video_size", return_value=(320, 180)), \
                mock.patch.object(S, "activity", return_value=Activity([False] * 10 + [True] * 140)), \
                redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["subtitles", str(video), "--check-drift", *extra])
        return code, made, out.getvalue() + err.getvalue()

    def test_vietnamese_drift_uses_turbo_windows(self):
        video = self.video("vi")
        code, made, text = self.subtitles(video)
        self.assertEqual(code, 0, text)
        self.assertEqual(made, [("large-v3-turbo", "cpu", S.WINDOW_S)])
        report = json.loads(video.with_suffix(".drift.json").read_text(encoding="utf-8"))
        self.assertEqual((report["model"], report["window_s"]), ("large-v3-turbo", S.WINDOW_S))
        self.assertTrue(check_drift(video).ok)
        self.assertEqual(check_drift(video).details["window_s"], S.WINDOW_S)

    def test_english_drift_keeps_base_on_the_whole_file(self):
        video = self.video("en")
        code, made, text = self.subtitles(video)
        self.assertEqual(code, 0, text)
        self.assertEqual(made, [("base", "cpu", 0.0)])
        self.assertEqual(json.loads(video.with_suffix(".drift.json").read_text(encoding="utf-8"))["window_s"], 0.0)

    def test_flags_override_the_language_setup(self):
        with mock.patch.dict("os.environ", {"MOTION_STUDIO_ALLOW_GPU": "1"}):  # auto is the CPU without the opt-in
            code, made, text = self.subtitles(self.video("vi"), "--model", "small", "--window-s", "0", "--device",
                                              "auto")
        self.assertEqual(code, 0, text)
        self.assertEqual(made, [("small", "auto", 0.0)])
        code, made, text = self.subtitles(self.video("vi"), "--model", "small", "--device", "auto")
        self.assertEqual(made[-1][1], "cpu")
        for bad in ("-1", "inf", "nan"):
            with self.subTest(bad=bad), self.assertRaises(SystemExit) as stop, redirect_stderr(io.StringIO()):
                self.subtitles(self.video("vi"), "--window-s", bad)
            self.assertEqual(stop.exception.code, 2)

    def test_align_still_hears_the_whole_file_with_base(self):
        scenes = self.tmp / "scenes.json"
        scenes.write_text(json.dumps({
            "version": 1, "title": {"vi": "Acme"}, "languages": ["vi"], "output": {"width": 320, "height": 180, "fps": 30},
            "scenes": [{"id": "a", "narration": {"vi": "Acme makes rockets."}, "duration_s": 3,
                        "visual": {"kind": "title", "text": {"vi": "Acme"}}}]}), encoding="utf-8")
        code, made, text = self.subtitles(self.video("vi"), "--align", "--scenes", str(scenes))
        self.assertEqual(code, 0, text)
        self.assertEqual(made, [("base", "cpu", 0.0)])  # one whole-file recogniser; drift reuses its words
        self.assertIn("self-consistency", text)

    def test_gate_run_drift_records_the_window(self):
        video = self.video("vi")
        video.with_suffix(".srt").write_text("1\n00:00:00,100 --> 00:00:01,500\nAcme makes rockets.\n", encoding="utf-8")
        words = [Word(0.12, 0.4, "Acme"), Word(0.4, 0.8, "makes"), Word(0.8, 1.2, "rockets.")]
        run_drift(video, "vi", lambda _v, _l: words, "large-v3-turbo", 15.0)
        report = json.loads(video.with_suffix(".drift.json").read_text(encoding="utf-8"))
        self.assertEqual((report["window_s"], report["median_s"]), (15.0, 0.02))

    def test_gate_reads_a_report_written_before_windows(self):
        video = self.video("en")
        video.with_suffix(".srt").write_text("1\n00:00:00,100 --> 00:00:01,500\nAcme makes rockets.\n", encoding="utf-8")
        old = json.loads(drift([Cue(0.1, 1.5, "Acme makes rockets.")], [Word(0.1, 0.4, "Acme")], "en", "base").json())
        del old["window_s"]
        video.with_suffix(".drift.json").write_text(json.dumps(old), encoding="utf-8")
        result = check_drift(video)
        self.assertTrue(result.ok, result.summary)
        self.assertEqual(result.details["window_s"], 0.0)


if __name__ == "__main__":
    unittest.main()
