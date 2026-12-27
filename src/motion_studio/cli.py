"""Command line: ``motion-studio video|lesson|explainer|images-library|validate|render|narrate|subtitles|gate|shorts|thumbnail|stage-upload|render-day|upload-day|...``."""

from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import json
import os
import re
import sys
from pathlib import Path

from . import __version__, guard
from .encoder import ENCODER_ENV, ENCODERS, default_encoder
from .gate import MAX_DURATION_S as GATE_MAX_S, MIN_DURATION_S as GATE_MIN_S, VARIETY_MODES
from .publish import DAILY_UPLOADS
from .render import RenderError, RenderOptions, missing_audio, plan, render, with_generated_visuals
from .schema import Scenes, ScenesError, load, load_schema
from .subtitles import DEFAULT_MODEL as DEFAULT_WHISPER_MODEL, DRIFT_SETUPS
from .theme import THEMES
from .thumbnail import MAX_CHARS as THUMB_CHARS, STYLES as THUMB_STYLES
from .visuals import GENERATED_KINDS, VisualError, missing_tools
from . import workdir
from .workdir import WorkDirError

REF_ENV = "MOTION_STUDIO_REF_WAV"
REF_EN_ENV = "MOTION_STUDIO_REF_WAV_EN"


def output_stem(path: Path) -> str:
    """Name outputs after the folder of a scenes.json, else after the file."""
    resolved = path.resolve()
    stem = resolved.parent.name if resolved.name == "scenes.json" else resolved.stem
    return stem or "video"


def _non_negative(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return value


def _non_negative_float(text: str) -> float:
    value = float(text)
    if not 0 <= value < float("inf"):  # also refuses nan
        raise argparse.ArgumentTypeError("must be a number >= 0")
    return value


def _drift_defaults() -> str:
    """For --help: the drift model (and windows) of each configured language, then the rest."""
    parts = [f"{lang} {s.model}" + (f" in {s.window_s:g} s windows" if s.window_s else "")
             for lang, s in sorted(DRIFT_SETUPS.items())]
    return ", ".join(parts + [f"others {DEFAULT_WHISPER_MODEL}"])


def _crf(text: str) -> int:
    value = int(text)
    if not 0 <= value <= 51:
        raise argparse.ArgumentTypeError("must be between 0 and 51")
    return value


def _encoder(args: argparse.Namespace) -> str:
    """``--encoder``, else $MOTION_STUDIO_ENCODER, else libx264 (raises ValueError for a bad value)."""
    return getattr(args, "encoder", None) or default_encoder()


def _add_encoder(parser: argparse.ArgumentParser, what: str = "every video encode") -> None:
    parser.add_argument("--encoder", choices=ENCODERS,
                        help=f"H.264 encoder of {what}: libx264 (CPU), h264_nvenc (NVIDIA GPU; filters stay on the "
                             f"CPU) or auto (h264_nvenc when a test encode works, else libx264); default: "
                             f"${ENCODER_ENV}, else libx264")


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def _add_gate_options(rd: argparse.ArgumentParser) -> None:
    """The memory gate, the quiet window and the cloned voice, for render-day and repair-lines."""
    rd.add_argument("--quiet", action="append", type=_quiet, default=[], metavar="HH:MM-HH:MM",
                    help="every day in this window start no step and stop a running one; may be given again")
    rd.add_argument("--start-wsl-mb", type=_positive, default=4608, metavar="MB",
                    help="start a step only with this much memory available in WSL (default: 4608)")
    rd.add_argument("--start-win-mb", type=_positive, default=2048, metavar="MB",
                    help="start a step only with this much memory free on Windows (default: 2048)")
    rd.add_argument("--stop-wsl-mb", type=_positive, default=2048, metavar="MB",
                    help="stop a step after two readings below this in WSL (default: 2048)")
    rd.add_argument("--stop-win-mb", type=_positive, default=700, metavar="MB",
                    help="stop a step after two readings below this on Windows (default: 700)")
    rd.add_argument("--ref-wav-en", metavar="WAV", help=f"reference clip of the cloned narrator (default: ${REF_EN_ENV})")


def _add_pipeline_options(parser: argparse.ArgumentParser) -> None:
    """The options every pipeline command (video, lesson, explainer) shares besides --jobs and --encoder."""
    parser.add_argument("--visual-jobs", type=_positive,
                        help="parallel clip builds in the visuals step (default: 3, or 2 when less than 5 GB of "
                             "memory is available when the step starts)")
    parser.add_argument("--device", choices=("auto", "cuda", "cpu"), default="cpu",
                        help="device of the voice step and of the subtitles drift check: cpu (default; never opens "
                             f"the GPU), cuda (needs ${guard.ALLOW_GPU_ENV}=1) or auto (the GPU when one is found "
                             f"and ${guard.ALLOW_GPU_ENV}=1, else the CPU)")
    parser.add_argument("--draft-factcheck", action="store_true",
                        help="run every step with an unchecked fact check (a draft for review): the gate step "
                             "passes when the fact check is its only failing check, but its report still fails, "
                             "so stage-upload refuses the video until the claims are ticked and `gate` runs again")


def _tag(text: str) -> tuple[str, str]:
    key, sep, value = text.partition("=")
    if not sep:
        raise argparse.ArgumentTypeError("use KEY=VALUE")
    return key.strip(), value


def _cmd_validate(args: argparse.Namespace) -> int:
    status = 0
    for path in args.files:
        try:
            scenes = load(path, check_files=not args.no_files)
        except (ScenesError, OSError) as exc:
            print(f"FAIL {exc}", file=sys.stderr)
            status = 1
            continue
        print(f"OK   {path}: {len(scenes.scenes)} scene(s), languages {', '.join(scenes.languages)}")
    return status


def _cmd_render(args: argparse.Namespace) -> int:
    try:
        scenes = load(args.file)
    except (ScenesError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    langs = args.lang or scenes.languages
    unknown = [lang for lang in langs if lang not in scenes.languages]
    if unknown:
        print(f"FAIL language(s) {', '.join(unknown)} not in {args.file} (has {', '.join(scenes.languages)})", file=sys.stderr)
        return 2
    problems = [p for p in (missing_audio(scenes, lang) for lang in langs) if p]  # every language, before any frame
    if problems:
        print("\n".join(f"FAIL {args.file}: {p}" for p in problems), file=sys.stderr)
        return 1
    try:
        opts = RenderOptions(
            preset=args.preset, crf=args.crf, encoder=_encoder(args), jobs=args.jobs, font=args.font, theme=args.theme,
            visuals_dir=args.visuals_dir, rebuild_visuals=args.rebuild_visuals, normalize_audio=not args.no_loudnorm,
            metadata=dict(args.metadata or []),
        )
    except ValueError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 2
    stem = output_stem(Path(args.file))
    try:
        if args.out_dir is not None:
            return _render_langs(args, scenes, langs, opts, Path(args.out_dir), stem)
        root, cap = workdir.work_dir(), workdir.cap_bytes()
        with workdir.active_job(workdir.job_dir(stem, root)) as job:
            _prune(root, cap, job)
            try:
                return _render_langs(args, scenes, langs, opts, job, stem)
            finally:
                _prune(root, cap, job)
    except (WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


def _prune(root: Path, cap: int, current: Path | None) -> None:
    """Hold the work dir to its cap, oldest jobs first; never the current job or one another render holds."""
    result = workdir.enforce_cap(root, cap, current)
    for name, freed in result.pruned:
        print(f"NOTE work dir over its {workdir.human(cap)} cap: removed the renders of {name} ({workdir.human(freed)})")
    if result.skipped_active:
        print(f"NOTE skipped job(s) being rendered: {', '.join(result.skipped_active)}", file=sys.stderr)
    if result.over_cap:
        print(f"WARN work dir {root} holds {workdir.human(result.after)}, over its {workdir.human(cap)} cap, "
              "with only active jobs left", file=sys.stderr)


def _render_langs(args: argparse.Namespace, scenes: Scenes, langs: list[str], opts: RenderOptions, out_dir: Path,
                  stem: str) -> int:
    """Render every language into ``out_dir``; intermediates and the visuals cache go there too."""
    if opts.visuals_dir is None:
        opts.visuals_dir = out_dir / "visuals"
    opts.temp_dir = out_dir
    for lang in langs:
        output = out_dir / f"{stem}.{lang}.mp4"
        try:
            result = render(scenes, lang, output, opts)
            output.with_suffix(".timeline.json").write_text(result.timeline_json(), encoding="utf-8")
        except (RenderError, VisualError, ValueError, OSError) as exc:
            print(f"FAIL {exc}", file=sys.stderr)
            return 1
        print(f"OK   {result.output} ({result.width}x{result.height}, {result.fps} fps, {result.duration_s:.2f} s)")
        _print_loudness(output, result.loudness)
        lines = _write_lines(scenes, lang, output, result.timeline_json())
        if args.subtitles == "none":
            for suffix in (".srt", ".burned.mp4"):  # files from an earlier render no longer match this video
                output.with_suffix(suffix).unlink(missing_ok=True)
        elif not _render_subtitles(args, output, lines, result.width, result.height, args.theme or scenes.theme,
                                   opts.encoder):
            return 1
    return 0


def _print_loudness(output: Path, loudness: dict) -> None:
    """One line on what happened to the mix; a mix the gate will refuse is a WARN."""
    status = loudness.get("status")
    if status == "normalised":
        print(f"OK   {output.name} loudness: {loudness['input_i']} -> {loudness['output_i']} LUFS, true peak "
              f"{loudness['output_tp']} dBTP ({loudness['mode']}; target {loudness['target_lufs']:g} LUFS)")
        if loudness.get("declick_ceiling_dbfs") is not None:
            print(f"NOTE {output.name} clicks limited above {loudness['declick_ceiling_dbfs']} dBFS before loudnorm "
                  f"({loudness.get('declick_windows', '?')} window(s) of 50 ms)")
        if "encoded_tp" in loudness:
            passes = loudness.get("peak_passes", 0)
            fix = (f", after {passes} correction pass(es) with loudnorm TP={loudness['target_true_peak_dbtp']:g}"
                   if passes else "")
            ok = loudness.get("encoded_ok", False)
            note = "" if ok else "; outside the render limits (<= -1 dBTP, -14 +/- 0.5 LUFS): check the gate"
            print(f"{'OK  ' if ok else 'WARN'} {output.name} encoded audio: {loudness['encoded_i']} LUFS, true peak "
                  f"{loudness['encoded_tp']} dBTP{fix}{note}", file=sys.stdout if ok else sys.stderr)
    elif status == "silent":
        print(f"WARN {output.name} loudness not normalised: the audio is silent (no narration for this language); "
              "the gate's loudness check will fail", file=sys.stderr)
    elif status == "off":
        print(f"WARN {output.name} loudness not normalised (--no-loudnorm); the gate's loudness check may fail",
              file=sys.stderr)


def _render_subtitles(
    args: argparse.Namespace, output: Path, lines: list | None, width: int, height: int, theme: str | None = None,
    encoder: str = "libx264",
) -> bool:
    """Write the SRT (and the burned copy) for one render. False only when a requested burn failed."""
    from .subtitles import SubtitleError, burn, sidecar, write_srt

    srt = sidecar(output, ".srt")
    sidecar(output, ".burned.mp4").unlink(missing_ok=True)  # made again below only when asked; never an old cut
    if not lines:
        srt.unlink(missing_ok=True)
        print(f"WARN {srt.name} skipped: no narration timing for this render; run `motion-studio narrate`, "
              f"or `motion-studio subtitles {output} --scenes <scenes.json> --align`", file=sys.stderr)
        return args.subtitles != "burn"
    try:
        srt, cues = write_srt(output, lines, width, height)
        print(f"OK   {srt} ({len(cues)} cue(s))")
        if args.subtitles == "burn":
            burned = burn(output, srt, preset=args.preset, crf=args.crf, encoder=encoder, font=args.font, theme=theme)
            print(f"OK   {burned} (subtitles burned in)")
    except (SubtitleError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return False
    return True


def _write_lines(scenes: Scenes, lang: str, output: Path, timeline_text: str) -> list | None:
    """Best effort: if a narration timing file matches this render, place every line on the video clock.

    A missing or stale timing file never fails the render; a stale one removes any old lines file.
    """
    from .narrate import StaleTiming, check_timing, line_timeline, timing_path

    lines_path = output.with_suffix(".lines.json")
    tpath = timing_path(scenes.base_dir, lang)
    if not tpath.is_file():
        lines_path.unlink(missing_ok=True)
        return None
    try:
        timing = json.loads(tpath.read_text(encoding="utf-8"))
        check_timing(timing, scenes, lang)
        lines = line_timeline(timing, json.loads(timeline_text))
        lines_path.write_text(json.dumps(lines, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return lines
    except (StaleTiming, ValueError, KeyError, TypeError, OSError) as exc:
        lines_path.unlink(missing_ok=True)
        print(f"WARN {lines_path.name} skipped: {exc}; run `motion-studio narrate --lang {lang}` again", file=sys.stderr)
        return None


def _ref_wav(args: argparse.Namespace) -> Path | None:
    value = args.ref_wav or os.environ.get(REF_ENV) or ""
    return Path(value).expanduser() if value else None


def _ref_wav_en(args: argparse.Namespace) -> Path | None:
    """The reference for the English clone: its own clip if given, else the general one."""
    value = getattr(args, "ref_wav_en", None) or os.environ.get(REF_EN_ENV) or ""
    return Path(value).expanduser() if value else _ref_wav(args)


def engine_options(engine: str, voices: set[str], args: argparse.Namespace) -> dict[str, object]:
    """Options for one engine of a narration run: the device, and a reference clip where a clone needs one."""
    options: dict[str, object] = {"device": args.device}
    if engine == "clone-en":
        ref = _ref_wav_en(args)
    elif engine == "clone" or "clone" in voices:
        ref = _ref_wav(args)
    else:
        ref = None
    if ref is not None:
        options["ref_wav"] = ref
    return options


CUDA_EXIT = 75  # a CUDA error of the voice engine (transient; the pipeline runs the voice step again on the GPU)
_CUDA_ERROR = re.compile(r"CUDA error|cudaError|CUDA[^\n]*unknown error", re.IGNORECASE)


def is_cuda_error(text: str) -> bool:
    return bool(_CUDA_ERROR.search(text))


def _cmd_narrate(args: argparse.Namespace) -> int:
    from .cpuonly import stay_on_cpu

    stay_on_cpu(args.device)  # before any import of torch: libraries probe the GPU at import time
    from .narrate import narrate, save_scenes, timing_path
    from .tts import TTSAdapter, TTSError, get_adapter
    from .voice_mix import plan_voices

    try:
        scenes = load(args.file)
    except (ScenesError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    if args.lang not in scenes.languages:
        print(f"FAIL language {args.lang} not in {args.file} (has {', '.join(scenes.languages)})", file=sys.stderr)
        return 2
    if bool(args.engine) != bool(args.voice):
        print("FAIL pass --engine and --voice together (the default voice)", file=sys.stderr)
        return 2
    try:
        choices = plan_voices(scenes.doc, args.lang, (args.engine, args.voice) if args.engine else None)
    except ValueError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 2
    wanted: dict[str, set[str]] = {}
    for choice in choices:
        wanted.setdefault(choice.engine, set()).add(choice.voice)
    adapters: dict[str, TTSAdapter] = {}
    try:
        try:
            for engine, voices in wanted.items():
                adapters[engine] = get_adapter(engine, **engine_options(engine, voices, args))
            result = narrate(scenes, args.lang, adapters, choices=choices, pause_s=args.pause, force=args.force)
        finally:
            for adapter in adapters.values():
                adapter.close()
        save_scenes(scenes, Path(args.file), args.lang)
    except (TTSError, ScenesError, ValueError, OSError, RuntimeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return CUDA_EXIT if is_cuda_error(str(exc)) else 1
    total = sum(s.duration_s for s in result.scenes)
    voices_used = ", ".join(sorted({f"{s.engine}:{s.voice}" for s in result.scenes}))
    print(
        f"OK   {args.file} [{args.lang}] {voices_used}: {len(result.scenes)} scene(s), "
        f"{total:.1f} s of narration, {result.synthesized} line(s) made, {result.reused} reused; timing in {timing_path(scenes.base_dir, args.lang, result.audio_dir)}"
    )
    return 0


def _cmd_voices(args: argparse.Namespace) -> int:
    from .cpuonly import stay_on_cpu

    if not args.mock:
        stay_on_cpu(args.device)  # before any import of torch
    from .tts import TTSError
    from .voices_page import build_page, default_candidates, mock_candidates, whisper_recogniser

    langs = tuple(args.lang or ("vi", "en"))
    if args.mock:
        cands = mock_candidates(langs)
    else:
        cands = default_candidates(ref_wav=_ref_wav(args), device=args.device, langs=langs, ref_wav_en=_ref_wav_en(args))
    recognise = None
    if args.asr:
        try:
            recognise = whisper_recogniser(device=args.device)
        except TTSError as exc:
            print(f"FAIL {exc}", file=sys.stderr)
            return 1
    page = build_page(cands, Path(args.out_dir), recognise=recognise)
    print(f"OK   {page.resolve()}")
    return 0


def _cmd_visuals(args: argparse.Namespace) -> int:
    try:
        scenes = load(args.file)
    except (ScenesError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    langs = args.lang or scenes.languages
    unknown = [lang for lang in langs if lang not in scenes.languages]
    if unknown:
        print(f"FAIL language(s) {', '.join(unknown)} not in {args.file} (has {', '.join(scenes.languages)})", file=sys.stderr)
        return 2
    opts = RenderOptions(jobs=args.jobs, visuals_dir=args.visuals_dir, rebuild_visuals=args.rebuild, theme=args.theme)
    try:
        if args.visuals_dir is not None:
            return _build_visuals(scenes, langs, opts)
        root, cap = workdir.work_dir(), workdir.cap_bytes()
        with workdir.active_job(workdir.job_dir(output_stem(Path(args.file)), root)) as job:
            opts.visuals_dir = job / "visuals"
            _prune(root, cap, job)
            return _build_visuals(scenes, langs, opts)
    except (WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


def _build_visuals(scenes: Scenes, langs: list[str], opts: RenderOptions) -> int:
    for lang in langs:
        try:
            built, timeline = with_generated_visuals(scenes, lang, plan(scenes, lang, opts), opts)
        except (RenderError, VisualError, ValueError, OSError) as exc:
            print(f"FAIL {exc}", file=sys.stderr)
            return 1
        for scene, timing in zip(built.scenes, timeline):
            original = scenes.scenes[timing.index]["visual"]["kind"]
            if original in GENERATED_KINDS:
                print(f"OK   {lang} {timing.id} ({original}, {timing.duration_s:.2f} s): {scene['visual']['src']}")
    return 0


def _lang_of(video: Path) -> str | None:
    """``x.en.mp4`` -> ``en``."""
    parts = video.name.split(".")
    return parts[-2] if len(parts) >= 3 and len(parts[-2]) == 2 and parts[-2].isalpha() else None


def _narration_lines(scenes_file: str, lang: str) -> tuple[list[str], list[str]]:
    from .narrate import split_lines

    scenes = load(scenes_file)
    if lang not in scenes.languages:
        raise ScenesError([f"language {lang} is not in this file (has {', '.join(scenes.languages)})"], scenes_file)
    texts, ids = [], []
    for scene in scenes.scenes:
        for text in split_lines(scene["narration"][lang]):
            texts.append(text)
            ids.append(scene["id"])
    return texts, ids


def _cmd_subtitles(args: argparse.Namespace) -> int:
    from .cpuonly import stay_on_cpu

    stay_on_cpu(args.device)
    from .subtitles import (DEFAULT_MODEL, SubtitleError, burn, drift, drift_setup, sidecar, video_size,
                            whisper_recogniser, write_drift, write_srt)

    video = Path(args.video)
    lang = args.lang or _lang_of(video)
    if not video.is_file():
        print(f"FAIL {video} not found", file=sys.stderr)
        return 1
    if not lang:
        print(f"FAIL cannot tell the language from {video.name}; pass --lang", file=sys.stderr)
        return 2
    if args.align and not args.scenes:
        print("FAIL --align needs --scenes (the narration text)", file=sys.stderr)
        return 2
    lines_path = sidecar(video, ".lines.json")
    if not args.align and not lines_path.is_file():
        print(f"FAIL no {lines_path.name}: render a narrated scenes.json, or pass --scenes and --align", file=sys.stderr)
        return 1
    words = None
    setup = drift_setup(lang, args.model, args.window_s)
    try:
        if args.align:
            from .subtitles import align_lines

            model = args.model or DEFAULT_MODEL  # alignment always hears the whole file
            texts, ids = _narration_lines(args.scenes, lang)
            words = whisper_recogniser(model, args.device)(video, lang)
            lines = align_lines(texts, words, ids)
            lines_path.write_text(json.dumps(lines, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"OK   {lines_path} ({len(lines)} line(s) aligned with faster-whisper {model})")
        else:
            lines = json.loads(lines_path.read_text(encoding="utf-8"))
        w, h = video_size(video)
        srt, cues = write_srt(video, lines, w, h)
        print(f"OK   {srt} ({len(cues)} cue(s))")
        if args.burn:
            theme = args.theme or (load(args.scenes).theme if args.scenes else None)
            print(f"OK   {burn(video, srt, theme=theme, encoder=_encoder(args))} (subtitles burned in)")
        if args.check_drift:
            if words is not None:
                print("NOTE drift after --align compares the cues with the words they were aligned from "
                      "(a self-consistency check only)", file=sys.stderr)
            if words is not None:
                report = drift(cues, words, lang, args.model or DEFAULT_MODEL)
            else:
                recognise = whisper_recogniser(setup.model, args.device, window_s=setup.window_s)
                words = recognise(video, lang)
                report = drift(cues, words, lang, setup.model, setup.window_s)
            write_drift(video, report, words)
            print(f"{'OK  ' if report.ok else 'FAIL'} {report.summary()}")
            if not report.ok:
                return 1
    except (SubtitleError, ScenesError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    return 0


def _cmd_gate(args: argparse.Namespace) -> int:
    from .gate import Limits, run_drift, run_gate, sidecar

    video = Path(args.video)
    lang = args.lang or _lang_of(video)
    if not video.is_file():
        print(f"FAIL {video} not found", file=sys.stderr)
        return 1
    if not lang:
        print(f"FAIL cannot tell the language from {video.name}; pass --lang", file=sys.stderr)
        return 2
    limits = Limits(min_duration_s=args.min_s, max_duration_s=args.max_s, variety=args.variety)
    if limits.min_duration_s > limits.max_duration_s:
        print("FAIL --min-s is larger than --max-s", file=sys.stderr)
        return 2
    if args.check_drift:
        from .subtitles import SubtitleError, drift_setup, whisper_recogniser

        try:
            setup = drift_setup(lang, args.model, args.window_s)
            run_drift(video, lang, whisper_recogniser(setup.model, args.device, window_s=setup.window_s), setup.model,
                      setup.window_s)
        except (SubtitleError, OSError, ValueError) as exc:
            print(f"WARN drift not measured: {exc}", file=sys.stderr)  # the drift check below then fails
    report = run_gate(video, Path(args.scenes), lang, limits, draft_factcheck=args.draft_factcheck)
    out = Path(args.report) if args.report else sidecar(video, ".gate.json")
    out.write_text(report.json(), encoding="utf-8")
    print(report.summary())
    print(f"     report: {out}")
    return 0 if report.ok or (args.draft_factcheck and report.draft_ok) else 1


def _cmd_shorts(args: argparse.Namespace) -> int:
    from .shorts import ShortOptions, ShortsError, make_shorts

    video = Path(args.video)
    if video.name.endswith(".burned.mp4"):
        print(f"FAIL {video.name} already has subtitles burned in; pass the clean <name>.<lang>.mp4", file=sys.stderr)
        return 1
    lang = args.lang or _lang_of(video)
    if not lang:
        print(f"FAIL cannot tell the language from {video.name}; pass --lang", file=sys.stderr)
        return 2
    # An explainer job (the explainer command writes <job>/explainer/topic.json) always needs Short titles.
    explainer_job = (video.resolve().parent / "explainer" / "topic.json").is_file()
    try:
        opts = ShortOptions(count=args.count, min_s=args.min_s, max_s=args.max_s, theme=args.theme,
                            preset=args.preset, crf=args.crf, encoder=_encoder(args),
                            require_titles=args.require_short_titles or explainer_job,
                            allow_untitled=args.allow_untitled)
    except ValueError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 2
    scenes_file = Path(args.scenes) if args.scenes else video.parent / "scenes.json"
    doc, theme = None, None
    try:
        if args.scenes or scenes_file.is_file():
            scenes = load(scenes_file)
            doc, theme = scenes.doc, scenes.theme
        else:
            print(f"NOTE no scenes.json given or next to {video.name}: every scene start counts as a mark, "
                  "but no chapter marks or titles (pass --scenes)", file=sys.stderr)
        parent = video.resolve().parent
        if workdir.is_job(parent) and not args.dry_run:
            with workdir.active_job(parent):
                result = make_shorts(video, lang, doc, opts, theme)
        else:
            result = make_shorts(video, lang, doc, opts, theme, dry_run=args.dry_run)
    except (ShortsError, ScenesError, WorkDirError, OSError, ValueError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    for clip in result.clips:
        w = clip.window
        where = f"{w.start_s:.2f}-{w.end_s:.2f} s ({w.duration_s:.2f} s, {w.start_kind} -> {w.end_kind})"
        title = f" [{w.chapter}]" if w.chapter else ""
        title += f", short_title {w.short_title!r}" if w.short_title else ", no short_title"
        title += "" if not w.short_title else ", short_vi" if w.short_vi else ", no short_vi"
        if args.dry_run:
            print(f"OK   {clip.path.name}: {where}{title}")
            continue
        m = clip.measured
        print(f"{'OK  ' if clip.loudness_ok else 'FAIL'} {clip.path}: {where}{title}, {clip.cues} cue(s), "
              f"{m['integrated_lufs']:.1f} LUFS, true peak {m['true_peak_dbtp']:.1f} dBTP")
    for note in result.notes:
        print(f"NOTE {note}", file=sys.stderr)
    failed = False
    if result.untitled:
        failed = not args.allow_untitled  # only a dry run gets here unallowed: a cut refuses before it starts
        print(f"{'FAIL' if failed else 'NOTE'} {result.untitled}", file=sys.stderr)
    if len(result.clips) < result.wanted:
        print(f"FAIL only {len(result.clips)} of {result.wanted} Shorts windows of {opts.min_s:g}-{opts.max_s:g} s "
              f"fit {video.name} ({result.duration_s:.1f} s); nothing is padded", file=sys.stderr)
        failed = True
    if failed:
        return 1
    if not args.dry_run and not result.ok:
        print("FAIL a Short is outside the gate's loudness targets", file=sys.stderr)
        return 1
    if result.report:
        print(f"OK   report: {result.report}")
    return 0


def _cmd_clean(args: argparse.Namespace) -> int:
    try:
        root = workdir.work_dir()
        if args.after_upload:
            result = workdir.clean_after_upload(Path(args.after_upload), root, copy_to=args.copy_to)
            for item in result.copied:
                print(f"OK   copied {item['path']} -> {item['to']}")
            print(f"OK   {result.job}: removed {len(result.deleted)} file(s), {workdir.human(result.freed)}; "
                  "kept the upload record, subtitles, scenes.json and the script")
            return 0
        cap = workdir.cap_bytes(args.cap_gb)
        _prune(root, cap, None)
        print(f"OK   work dir {root}: {workdir.human(workdir.tree_size(root) if root.is_dir() else 0)} "
              f"(cap {workdir.human(cap)})")
        return 0
    except (WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


def _cmd_thumbnail(args: argparse.Namespace) -> int:
    from .thumbnail import ThumbnailError, draw, script_lines

    try:
        given = [line is not None for line in (args.line1, args.line2)]
        if args.script is not None:
            if any(given):
                raise ThumbnailError("give --from, or --line1 and --line2, not both")
            line1, line2 = script_lines(args.script)
        elif all(given):
            line1, line2 = args.line1, args.line2
        else:
            raise ThumbnailError("give --from FILE (a .talk.md or .lesson.md), or both --line1 and --line2")
        done = draw(line1, line2, args.out, accent=args.accent, host=args.host, pose=args.pose,
                    style=args.style)
    except (ThumbnailError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print(f"OK   {done.path}: style {done.style}, {done.character}/{done.pose}, {done.bytes / 1000:.0f} kB")
    print("     look at it at 168 px wide too, then: motion-studio stage-upload ... --thumbnail " + str(done.path))
    return 0


def _cmd_stage_upload(args: argparse.Namespace) -> int:
    from .publish import PublishError, build, stage

    try:
        text = Path(args.description_file).read_text(encoding="utf-8") if args.description_file else None
        tags = [t for t in (args.tags or "").split(",") if t.strip()]
        notes: list[str] = []
        common = dict(text=text, tags=tags, shorts=args.shorts, shorts_every_days=args.shorts_every_days,
                      allow_gate_limits=args.allow_gate_limits, playlist=args.playlist,
                      topic=Path(args.topic) if args.topic else None,
                      allow_thin_description=args.allow_thin_description, video_id=args.video_id, notes=notes,
                      thumbnail=Path(args.thumbnail) if args.thumbnail else None, no_thumbnail=args.no_thumbnail)
        if args.dry_run:
            tag, manifest, files = build(Path(args.video), Path(args.scenes), args.publish_at, **common)
            print(json.dumps(manifest, indent=2, ensure_ascii=False))
            print(_playlist_line(manifest))
            print(_thumbnail_line(manifest))
            for note in notes:
                print(f"NOTE {note}")
            print("NOTE dry run: the day's uploads are not counted (stage-upload counts them before it stages)")
            print(f"OK   dry run: {len(files)} file(s) would go to the draft release {tag}; nothing staged")
            return 0
        staged = stage(Path(args.video), Path(args.scenes), args.publish_at, repo=args.repo,
                       count=not args.no_daily_count, daily_limit=args.daily_limit, **common)
    except (PublishError, ScenesError, WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    if staged.count is not None:
        tz = _dt.datetime.fromisoformat(args.publish_at).tzinfo
        print(f"OK   {staged.count.line(tz, _dt.datetime.now(_dt.timezone.utc))}")
    else:
        print("NOTE the day's uploads were not counted (--no-daily-count): dispatch this batch after the reset at "
              "midnight Pacific time; publish.youtube_dispatch in lab-to-prod counts again before the upload")
    for item in staged.manifest["items"]:
        print(f"OK   {item['key']}: {item['title']!r}, private until {item['publish_at']}")
    print(_playlist_line(staged.manifest))
    print(_thumbnail_line(staged.manifest))
    for note in notes:
        print(f"NOTE {note}")
    print(f"OK   staged {len(staged.files)} file(s) and manifest.json on the draft release {staged.tag} "
          f"of {staged.repo} (not public)")
    print(f"     record: {staged.record}")
    print(f"     next, after the batch is approved: gh workflow run youtube-upload.yml --repo {staged.repo} "
          f"-f tag={staged.tag} -f live=true; then motion-studio finish-upload {staged.record}")
    return 0


def _playlist_line(manifest: dict) -> str:
    block = manifest["items"][0].get("playlist")
    if not block:
        return "NOTE no playlist: pass --playlist <title> or --topic, or set playlists.by_language in voices.json"
    return f"OK   playlist {block['title']!r} ({block['privacy']}) for every item"


def _thumbnail_line(manifest: dict) -> str:
    name = manifest["items"][0].get("thumbnail")
    if not name:
        return "NOTE no thumbnail (--no-thumbnail): YouTube will pick a frame for the long video"
    return f"OK   thumbnail {name} for the long video"


def _cmd_finish_upload(args: argparse.Namespace) -> int:
    from .publish import CHECK_FAILED_EXIT, PublishError, finish

    try:
        done = finish(Path(args.staged), result_file=Path(args.result) if args.result else None, run_id=args.run,
                      clean=not args.no_clean, copy_to=args.copy_to)
    except (PublishError, WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    for entry in done.files:
        print(f"OK   {entry['path']} -> {entry['remote_id']} (private until {entry['publish_at']})")
    print(f"OK   upload record: {done.record}")
    print("\n".join(done.check_lines))
    if done.cleaned:
        print(f"OK   {done.cleaned.job}: removed {len(done.cleaned.deleted)} file(s), {workdir.human(done.cleaned.freed)}")
    if done.note:
        print(f"NOTE {done.note}")
    return CHECK_FAILED_EXIT if done.check_failed else 0


def _cmd_video(args: argparse.Namespace) -> int:
    from .pipeline import STEPS, Pipeline, PipelineError, load_topic

    try:
        topic = load_topic(args.topic)
        pipe = Pipeline(topic, langs=args.lang, stand_in=args.stand_in,
                        tts_python=Path(args.tts_python).expanduser() if args.tts_python else None,
                        jobs=args.jobs, encoder=args.encoder, visual_jobs=args.visual_jobs, device=args.device,
                        from_step=args.from_step or STEPS[0],
                        until_step=args.until or STEPS[-1], draft_factcheck=args.draft_factcheck)
        report = pipe.run(dry_run=args.dry_run)
    except (PipelineError, WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    return 0 if report.ok else 1


def _cmd_lesson(args: argparse.Namespace) -> int:
    from .images import ImagesError
    from .lesson import LessonError, job_name, load_lesson, write_extras, write_source
    from .pipeline import STEPS, Pipeline, PipelineError, load_topic

    path = Path(args.file)
    try:
        lesson = load_lesson(path)
        job = job_name(path, lesson, args.look)
        out = Path(args.out) if args.out else workdir.job_dir(job, workdir.work_dir()) / "lesson"
        src = write_source(path, out, characters=Path(args.characters) if args.characters else None,
                           shorts=args.shorts, look=args.look,
                           library=Path(args.library).expanduser() if args.library else None)
        scenes = json.loads(src.scenes.read_text(encoding="utf-8"))["scenes"]
        print(f"OK   {src.topic}: {len(scenes)} scene(s) in 10 parts for the job {job}")
        for note in src.notes:
            print(note if note.startswith("NOTE") else f"WARN {note}", file=sys.stderr)
        if not src.factcheck_ready:
            print(f"WARN no reviewed fact check next to {path.name}: wrote a draft with unchecked claims to "
                  f"{src.folder / 'factcheck.md'}; check them, set Reviewed-by and Narration: {src.narration}, and "
                  f"save it as {path.name.replace('.lesson.md', '')}.factcheck.md", file=sys.stderr)
        if args.build_only:
            return 0
        pipe = Pipeline(load_topic(src.topic), tts_python=Path(args.tts_python).expanduser() if args.tts_python else None,
                        jobs=args.jobs, encoder=args.encoder, visual_jobs=args.visual_jobs, device=args.device,
                        from_step=args.from_step or STEPS[0],
                        until_step=args.until or STEPS[-1], draft_factcheck=args.draft_factcheck)
        report = pipe.run(dry_run=args.dry_run)
        if args.dry_run or not report.ok:
            return 0 if report.ok else 1
        if STEPS.index(args.until or STEPS[-1]) < STEPS.index("render"):
            return 0  # the audio file and the description need the render
        extras = write_extras(lesson, Path(report.job_dir), job)
    except (LessonError, ImagesError, PipelineError, WorkDirError, OSError, ValueError, KeyError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print(f"OK   audio only: {extras.audio}")
    print(f"OK   description preview (stage-upload builds it again from scenes.json): {extras.description}")
    if extras.bilingual:
        print(f"OK   subtitles with the Vietnamese lines: {extras.bilingual}")
    return 0


def _cmd_explainer(args: argparse.Namespace) -> int:
    from .explainer import (ExplainerError, draft_talk, earlier_sources, job_name, load_source, load_talk,
                            write_description, write_source)
    from .images import ImagesError
    from .pipeline import STEPS, Pipeline, PipelineError, load_topic

    try:
        source = load_source(args.source)
        if args.draft_talk:
            out = Path(args.draft_talk)
            if out.exists():
                raise ExplainerError(f"{out} exists; the draft never overwrites a talk file")
            out.write_text(draft_talk(source), encoding="utf-8")
            print(f"OK   draft talk: {out} (write every TODO line, then build with --talk {out})")
            return 0
        if not args.talk:
            raise ExplainerError("give the talk file with --talk (or write a first draft with --draft-talk FILE)")
        job = job_name(source, load_talk(args.talk))
        out = Path(args.out) if args.out else workdir.job_dir(job, workdir.work_dir()) / "explainer"
        src = write_source(args.source, args.talk, out, library=Path(args.library).expanduser() if args.library else None,
                           shorts=args.shorts)
        print(f"OK   {src.topic}: {src.count} scene(s) for the job {job}; every number has a source")
        for note in src.notes:
            print(f"WARN {note}", file=sys.stderr)
        talk_title = load_talk(args.talk).title
        for other in earlier_sources(source, talk_title):
            print(f"WARN {other} looks like the same source (most links match): an earlier video may cover it; pick "
                  "a new source, or say 'Part 2' in the Title", file=sys.stderr)
        if not src.factcheck_ready:
            talk = Path(args.talk)
            print(f"WARN no reviewed fact check next to {talk.name}: wrote a draft with unchecked claims to "
                  f"{src.folder / 'factcheck.md'}; check them, set Reviewed-by and Narration: {src.narration}, and "
                  f"save it as {talk.name.replace('.talk.md', '')}.factcheck.md", file=sys.stderr)
        if args.build_only:
            return 0
        pipe = Pipeline(load_topic(src.topic), tts_python=Path(args.tts_python).expanduser() if args.tts_python else None,
                        jobs=args.jobs, encoder=args.encoder, visual_jobs=args.visual_jobs, device=args.device,
                        from_step=args.from_step or STEPS[0],
                        until_step=args.until or STEPS[-1], draft_factcheck=args.draft_factcheck)
        report = pipe.run(dry_run=args.dry_run)
        if args.dry_run or not report.ok:
            return 0 if report.ok else 1
        if STEPS.index(args.until or STEPS[-1]) < STEPS.index("render"):
            return 0
        intro, desc = write_description(source, Path(report.job_dir), job)
    except (ExplainerError, ImagesError, PipelineError, WorkDirError, OSError, ValueError, KeyError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print(f"OK   description preview (stage-upload builds it again from scenes.json): {desc}")
    return 0


def _cmd_images_library(args: argparse.Namespace) -> int:
    from .images import SPEC, ImagesError, default_library, expand, images_python, load_spec, run_worker, worker_cmd

    spec = Path(args.spec) if args.spec else SPEC
    out = Path(args.out).expanduser() if args.out else default_library()
    try:
        items = expand(load_spec(spec))
    except ImagesError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    unknown = [s for s in args.only if s not in {x.id for x in items}]
    if unknown:
        print(f"FAIL unknown image id(s): {', '.join(unknown)}", file=sys.stderr)
        return 1
    if args.dry_run:
        for it in items:
            built = f"from {' + '.join(it.deps)}" if it.deps else it.prompt
            print(f"{it.id:34} {it.kind:10} seed {it.seed:5}  {built}")
        print(f"OK   {len(items)} images ({sum(1 for x in items if x.is_shot)} shots) into {out}")
        return 0
    python = Path(args.python).expanduser() if args.python else images_python()
    return run_worker(worker_cmd(python, spec, out, only=args.only, force=args.force, sheet_only=args.sheet_only,
                                 candidates=args.candidates))


def _cmd_status(args: argparse.Namespace) -> int:
    from .status import find_job, job_status

    root = workdir.work_dir()
    try:
        folders = [find_job(name, root) for name in args.jobs] if args.jobs else workdir.jobs(root)
    except FileNotFoundError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    if not folders:
        print(f"NOTE no jobs in {root}")
        return 0
    for folder in folders:
        st = job_status(folder)
        print("\n".join(st.lines()) if args.jobs else st.lines()[0])
    return 0


def _cmd_pending_cleanup(args: argparse.Namespace) -> int:
    from .status import pending_cleanup

    root = workdir.work_dir()
    items = pending_cleanup(root)
    for item in items:
        print(item.line)
    print(f"OK   {len(items)} job(s) waiting for a cleanup or a finish-upload in {root}" if items else
          f"OK   every uploaded job in {root} is cleaned")
    return 1 if items and args.check else 0


def _cmd_upload_day(args: argparse.Namespace) -> int:
    from .uploadday import BAD_INPUT, run_day

    try:
        root = workdir.work_dir()
    except WorkDirError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return BAD_INPUT
    return run_day(args.date, root, mode=args.mode, dry_run=args.dry_run, lang=args.lang,
                   lab=Path(args.lab_to_prod).expanduser() if args.lab_to_prod else None)


def _quiet(text: str) -> tuple[_dt.time, _dt.time]:
    from .renderday import parse_quiet

    try:
        return parse_quiet(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None


def _assignment(text: str) -> tuple[str, str]:
    from .repairs import assignment

    try:
        return assignment(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None


def _takes(text: str) -> int:
    from .repairs import MAX_TAKES

    value = _positive(text)
    if value > MAX_TAKES:
        raise argparse.ArgumentTypeError(f"must be {MAX_TAKES} or less")
    return value


def _cmd_render_day(args: argparse.Namespace) -> int:
    from .renderday import BAD_INPUT, Limits, run_day

    try:
        root = workdir.work_dir()
    except WorkDirError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return BAD_INPUT
    limits = Limits(args.start_wsl_mb, args.start_win_mb, args.stop_wsl_mb, args.stop_win_mb)
    return run_day(args.date, root, phase=args.phase, limits=limits, quiet=args.quiet, redo=args.redo,
                   dry_run=args.dry_run, ref_wav=args.ref_wav_en,
                   tts_python=Path(args.tts_python).expanduser() if args.tts_python else None,
                   samples=Path(args.samples).expanduser().resolve() if args.samples else None)


def _cmd_repair_lines(args: argparse.Namespace) -> int:
    from .renderday import BAD_INPUT, Limits
    from .repairs import read_say_file, run_repair

    try:
        root = workdir.work_dir()
        say = [*(read_say_file(Path(args.say_file).expanduser()) if args.say_file else ()), *args.say]
    except (WorkDirError, OSError, ValueError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return BAD_INPUT
    if (args.pick and args.action != "install") or ((say or args.takes) and args.action != "make"):
        print("FAIL --pick goes with --install; --say, --say-file and --takes only with making takes", file=sys.stderr)
        return BAD_INPUT
    limits = Limits(args.start_wsl_mb, args.start_win_mb, args.stop_wsl_mb, args.stop_win_mb)
    return run_repair(args.date, root, action=args.action, names=args.lines, say=say, picks=args.pick, takes=args.takes,
                      limits=limits, quiet=args.quiet, dry_run=args.dry_run, ref_wav=args.ref_wav_en,
                      tts_python=Path(args.tts_python).expanduser() if args.tts_python else None,
                      samples=Path(args.samples).expanduser().resolve() if args.samples else None)


def _cmd_make_takes(args: argparse.Namespace) -> int:
    from .repairs import make_takes, read_json
    from .tts.base import TTSError
    from .tts.chatterbox_tts import ChatterboxTTS

    try:  # device: the bridge picks it on its own side
        return make_takes(read_json(Path(args.plan)), lambda: ChatterboxTTS(os.environ.get(REF_EN_ENV), device="cpu"))
    except (TTSError, OSError, EOFError, ValueError, KeyError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


def _cmd_score_takes(args: argparse.Namespace) -> int:
    from .linecheck import FAST_MODEL, SURE_MODEL
    from .repairs import hearer, read_json, score_takes
    from .subtitles import SubtitleError
    from .tts.base import TTSError

    try:
        score_takes(read_json(Path(args.plan)), Path(args.store), lambda: hearer(SURE_MODEL), lambda: hearer(FAST_MODEL))
    except (SubtitleError, TTSError, ImportError, OSError, EOFError, ValueError, KeyError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    return 0


def _cmd_bridge_check(args: argparse.Namespace) -> int:
    from .renderday import bridge_check
    from .tts.base import TTSError

    try:
        print(f"OK   clone voice bridge: {bridge_check(Path(args.out), args.ref_wav_en or os.environ.get(REF_EN_ENV, ''))}")
    except (TTSError, OSError) as exc:
        print(f"FAIL clone voice bridge: {exc}", file=sys.stderr)
        return 1
    return 0


def _cmd_trim_tails(args: argparse.Namespace) -> int:
    from .linecheck import trim_job
    from .status import find_job
    from .tts.base import TTSError

    try:
        cut = trim_job(find_job(args.job, workdir.work_dir()))
    except (TTSError, WorkDirError, OSError, EOFError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print(f"OK   {args.job}: {cut} dead tail(s) cut")
    return 0


def _cmd_line_check(args: argparse.Namespace) -> int:
    from .linecheck import check_job
    from .status import find_job
    from .subtitles import SubtitleError
    from .tts.base import TTSError

    try:
        text = check_job(find_job(args.job, workdir.work_dir()), args.lang)
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
    except (SubtitleError, TTSError, WorkDirError, ImportError, OSError, EOFError, ValueError, KeyError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print(text, end="")
    return 0


def _cmd_disk(_: argparse.Namespace) -> int:
    try:
        report = workdir.disk_report(workdir.work_dir(), workdir.cap_bytes())
    except (WorkDirError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print("\n".join(report.lines()))
    return 0


def _cmd_tools(_: argparse.Namespace) -> int:
    status = 0
    for kind, why in missing_tools().items():
        if why:
            status = 1
        print(f"{'OK  ' if why is None else 'MISS'} {kind}" + (f": {why}" if why else ""))
    return status


def _cmd_schema(_: argparse.Namespace) -> int:
    print(json.dumps(load_schema(), indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="motion-studio", description="Scene-based video renderer (scenes.json -> mp4).")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    from .pipeline import STEPS

    vd = sub.add_parser("video", help="one command from a topic file to a gated video and its Shorts: "
                        f"{' -> '.join(STEPS)}; stops at the first failing step")
    vd.add_argument("topic", help="a topic file (JSON; see docs/spec.md, 'One command')")
    vd.add_argument("--lang", action="append", help="language to make (repeatable); default: the topic file's")
    vd.add_argument("--stand-in", action="store_true",
                    help="when the narrator's reference clip is not set, read the narrator's lines with the casting "
                         "preset's stand-in voice (written into the video's metadata and the report) instead of stopping")
    vd.add_argument("--from", dest="from_step", choices=STEPS,
                    help="skip the steps before this one (script and scenes always run); for a re-run after a fix")
    vd.add_argument("--until", choices=STEPS, help="stop after this step")
    vd.add_argument("--jobs", type=int, default=1,
                    help="parallel scene encodes in the render step (default: 1; each 1080p encode can use ~1.3 GB of RAM)")
    vd.add_argument("--tts-python", help="python of the TTS venv for the voice and subtitles steps "
                    "(default: $MOTION_STUDIO_TTS_VENV/bin/python, else ~/.cache/nghiep-motion-studio/tts-venv)")
    vd.add_argument("--dry-run", action="store_true", help="check the topic and the casting, print the steps; run nothing")
    _add_encoder(vd, "the render and Shorts steps")
    _add_pipeline_options(vd)
    vd.set_defaults(func=_cmd_video)

    ls = sub.add_parser("lesson", help="one English lesson file -> one 20-30 min video played by two animated "
                        "characters, an audio-only m4a, a description with chapters and Shorts (runs the video steps)")
    ls.add_argument("file", help="a lesson file, e.g. samples/lesson-2026-11-26/ai-eng-p3.lesson.md")
    ls.add_argument("--out", help="folder for the generated topic, scenes and fact check (default: <work dir>/<job>/lesson)")
    ls.add_argument("--characters", help="folder with the character and background SVGs (default: the nearest "
                    "characters/ folder at or above the lesson file)")
    ls.add_argument("--look", choices=("flat", "illustrated"), default="flat",
                    help="flat: the SVG characters (default); illustrated: anime stills of the image library "
                         "(build it first with images-library), a slow move on the speaker and a speech bubble; "
                         "its job name ends in -chibi")
    ls.add_argument("--library", help="the image library folder (default: $MOTION_STUDIO_LIBRARY, else "
                    "~/.cache/nghiep-motion-studio/library)")
    ls.add_argument("--shorts", type=int, default=3, help="how many Shorts (default: 3)")
    ls.add_argument("--build-only", action="store_true", help="write the topic, scenes and fact check; run nothing")
    ls.add_argument("--from", dest="from_step", choices=STEPS, help="as for video: skip the steps before this one")
    ls.add_argument("--until", choices=STEPS, help="as for video: stop after this step")
    ls.add_argument("--jobs", type=int, default=1, help="parallel scene encodes in the render step (default: 1)")
    ls.add_argument("--tts-python", help="python of the TTS venv (default: as for video)")
    ls.add_argument("--dry-run", action="store_true", help="write the source, print the steps; run nothing")
    _add_encoder(ls, "the render and Shorts steps")
    _add_pipeline_options(ls)
    ls.set_defaults(func=_cmd_lesson)

    ex = sub.add_parser("explainer", help="one lab-to-prod post folder (or one study lesson .md, or study notes) and a "
                        "talk file -> one 8-15 min explainer played by Lan and Minh (or narrated by the owner's clone "
                        "in English or Vietnamese) with code, output and chart cards, and 2 Shorts (runs the video "
                        "steps; the job name ends in -explainer, or is the Job: of a talk on study notes)")
    ex.add_argument("source", help="a lab-to-prod post folder (post.md, scripts, .expected, image.png; work.yaml at or "
                    "above it), a lesson file (# Lesson YYYY-MM-DD: ..., Concept, Worked example, Edge cases, Quiz) or "
                    "study notes (a front matter with series:, title:, date:; code and run outputs next to them)")
    ex.add_argument("--talk", help="the talk file: '## section {place}', 'Lan:' and 'Minh:' lines and [directives]; "
                    "or 'Narrator: NAME | STILL', 'Lang: en|vi' and 'Host:' lines, each with a panel")
    ex.add_argument("--draft-talk", metavar="FILE", help="write a first talk from the source (TODO lines to fill) and stop")
    ex.add_argument("--out", help="folder for the generated topic, scenes and fact check (default: <work dir>/<job>/explainer)")
    ex.add_argument("--library", help="the image library folder (default: $MOTION_STUDIO_LIBRARY, else "
                    "~/.cache/nghiep-motion-studio/library)")
    ex.add_argument("--shorts", type=int, default=2, help="how many Shorts (default: 2)")
    ex.add_argument("--build-only", action="store_true", help="write the topic, scenes and fact check; run nothing")
    ex.add_argument("--from", dest="from_step", choices=STEPS, help="as for video: skip the steps before this one")
    ex.add_argument("--until", choices=STEPS, help="as for video: stop after this step")
    ex.add_argument("--jobs", type=int, default=1, help="parallel scene encodes in the render step (default: 1)")
    ex.add_argument("--tts-python", help="python of the TTS venv (default: as for video)")
    ex.add_argument("--dry-run", action="store_true", help="write the source, print the steps; run nothing")
    _add_encoder(ex, "the render and Shorts steps")
    _add_pipeline_options(ex)
    ex.set_defaults(func=_cmd_explainer)

    il = sub.add_parser("images-library", help="draw the illustrated lesson library (style D chibi anime figures and "
                        "style A anime, 5 places) on the local GPU with Animagine XL 3.1, plus library.json and a "
                        "contact sheet")
    il.add_argument("--spec", help="the prompts file (default: samples/library/prompts.json)")
    il.add_argument("--out", help="the library folder (default: $MOTION_STUDIO_LIBRARY, else "
                    "~/.cache/nghiep-motion-studio/library)")
    il.add_argument("--only", action="append", default=[], help="draw only this image id (repeatable; --dry-run lists them)")
    il.add_argument("--force", action="store_true", help="redraw images that already exist")
    il.add_argument("--sheet-only", action="store_true", help="only rewrite the contact sheet")
    il.add_argument("--candidates", type=int, default=0, help="draw N seeds of each --only shot into "
                    "<library>/candidates/ to pick one for the seeds of the prompts file (the library is left alone)")
    il.add_argument("--python", help="python of the images venv (default: $MOTION_STUDIO_IMAGES_VENV/bin/python, "
                    "else ~/.cache/nghiep-motion-studio/images-venv; `just images-setup` makes it)")
    il.add_argument("--dry-run", action="store_true", help="list every image with its seed and prompt; draw nothing")
    il.set_defaults(func=_cmd_images_library)

    v = sub.add_parser("validate", help="check scenes.json files against the schema")
    v.add_argument("files", nargs="+")
    v.add_argument("--no-files", action="store_true", help="skip the check that referenced files exist")
    v.set_defaults(func=_cmd_validate)

    r = sub.add_parser("render", help="render a scenes.json to one mp4 per language")
    r.add_argument("file")
    r.add_argument("--lang", action="append", help="language to render (repeatable); default: all")
    r.add_argument("-o", "--out-dir",
                   help=f"output folder (default: <work dir>/<name>, where the work dir is ${workdir.WORK_DIR_ENV} "
                        "or ~/.cache/nghiep-motion-studio/work, held to its size cap)")
    r.add_argument("--preset", default="medium", help="x264 preset; h264_nvenc maps it to p1-p7 (default: medium)")
    r.add_argument("--crf", type=_crf, default=20, help="x264 quality, lower is better; h264_nvenc uses it as -cq (default: 20)")
    r.add_argument("--jobs", type=_non_negative, default=0,
                   help="parallel scene encodes (default: automatic; h264_nvenc runs at most 3 at once)")
    _add_encoder(r, "the scene segments and the burned copy")
    r.add_argument("--font", help="fontconfig font name for title cards and subtitles (default: the theme's)")
    r.add_argument("--theme", choices=sorted(THEMES), help="colours and fonts (default: the file's theme, else light)")
    r.add_argument("--visuals-dir", type=Path, help="cache for generated clips (default: <output folder>/visuals)")
    r.add_argument("--rebuild-visuals", action="store_true", help="build generated clips even when cached")
    r.add_argument("--no-loudnorm", action="store_true",
                   help="keep the audio mix as it is, without loudness normalisation (drafts; the gate needs it on)")
    r.add_argument("--metadata", type=_tag, action="append", metavar="KEY=VALUE",
                   help="extra mp4 tag (repeatable), e.g. comment=stand-in narrator; the title tag comes from scenes.json")
    r.add_argument("--subtitles", choices=["none", "srt", "burn"], default="srt",
                   help="srt: write <name>.<lang>.srt from the narration timing (default); "
                        "burn: also write <name>.<lang>.burned.mp4 with the subtitles drawn in")
    r.set_defaults(func=_cmd_render)

    n = sub.add_parser("narrate", help="synthesise narration audio for one language and record per-line timing")
    n.add_argument("file")
    n.add_argument("--lang", required=True)
    n.add_argument("--engine", help="default engine for scenes that scenes.json gives no voice: mock, kokoro, vieneu, clone or clone-en")
    n.add_argument("--voice", help="default voice id of that engine (clone and clone-en: 'clone')")
    n.add_argument("--ref-wav", help=f"reference WAV for the cloned voice (default: ${REF_ENV})")
    n.add_argument("--ref-wav-en", help=f"reference WAV for the English clone (default: ${REF_EN_ENV}, else --ref-wav)")
    n.add_argument("--device", default="cpu",
                   help=f"cpu (default), cuda or auto; cuda and auto use the GPU only with ${guard.ALLOW_GPU_ENV}=1")
    n.add_argument("--pause", type=float, default=0.3, help="silence between lines in seconds (default: 0.3)")
    n.add_argument("--force", action="store_true", help="synthesise every line again")
    n.set_defaults(func=_cmd_narrate)

    vo = sub.add_parser("voices", help="build a local listening page that compares voices")
    vo.add_argument("-o", "--out-dir", default="out/voices")
    vo.add_argument("--lang", action="append", choices=["vi", "en"], help="languages to include (default: both)")
    vo.add_argument("--ref-wav", help=f"reference WAV for the cloned voice (default: ${REF_ENV}; skipped if unset)")
    vo.add_argument("--ref-wav-en", help=f"reference WAV for the English clone (default: ${REF_EN_ENV}, else --ref-wav; skipped if unset)")
    vo.add_argument("--device", default="cpu",
                    help=f"cpu (default), cuda or auto (the GPU only with ${guard.ALLOW_GPU_ENV}=1)")
    vo.add_argument("--mock", action="store_true", help="use the model-free test engine")
    vo.add_argument("--asr", action="store_true", help="transcribe every sample with local faster-whisper and show the word error rate")
    vo.set_defaults(func=_cmd_voices)

    g = sub.add_parser("visuals", help="build the generated clips (manim, diagram, code, terminal) of a scenes.json")
    g.add_argument("file")
    g.add_argument("--lang", action="append", help="language to build (repeatable); default: all")
    g.add_argument("--jobs", type=_non_negative, default=0, help="parallel builds (default: 1)")
    g.add_argument("--visuals-dir", type=Path, help="cache for generated clips (default: <work dir>/<name>/visuals)")
    g.add_argument("--rebuild", action="store_true", help="build clips even when cached")
    g.add_argument("--theme", choices=sorted(THEMES), help="colours and fonts (default: the file's theme, else light)")
    g.set_defaults(func=_cmd_visuals)

    st = sub.add_parser("subtitles", help="make the SRT of a rendered video, burn it in, or check its drift with faster-whisper")
    st.add_argument("video", help="a rendered <name>.<lang>.mp4 (its .lines.json is used when present)")
    st.add_argument("--lang", help="language (default: from the file name)")
    st.add_argument("--scenes", help="scenes.json with the narration (needed by --align)")
    st.add_argument("--align", action="store_true", help="time the narration lines from faster-whisper word timestamps")
    st.add_argument("--burn", action="store_true", help="also write <name>.<lang>.burned.mp4")
    st.add_argument("--theme", choices=sorted(THEMES),
                    help="subtitle box colours for --burn (default: the theme of --scenes, else light)")
    st.add_argument("--check-drift", action="store_true",
                    help="compare cue starts with faster-whisper word starts; exit 1 when the drift gate fails (writes .drift.json)")
    st.add_argument("--model", help=f"faster-whisper model (default for drift: per language, {_drift_defaults()}; "
                    f"for --align: {DEFAULT_WHISPER_MODEL})")
    st.add_argument("--window-s", type=_non_negative_float,
                    help="drift: transcribe windows of at most this many seconds, cut at pauses; 0 = the whole file "
                    "(default: per language)")
    st.add_argument("--device", default="cpu", help="cpu (default), cuda or auto")
    _add_encoder(st, "--burn")
    st.set_defaults(func=_cmd_subtitles)

    gt = sub.add_parser("gate", help="quality gate for a rendered video: duration, loudness, black frames, "
                        "subtitle drift, line reads, variety, fact check; exit 1 when any check fails (writes .gate.json)")
    gt.add_argument("video", help="a rendered <name>.<lang>.mp4 (its .timeline.json, .lines.json, .srt and "
                    ".drift.json are read)")
    gt.add_argument("--scenes", required=True, help="the scenes.json it was rendered from (factcheck.md sits next to it)")
    gt.add_argument("--lang", help="language (default: from the file name)")
    gt.add_argument("--draft-factcheck", action="store_true",
                    help="exit 0 when the fact check is the only failing check (a draft render for review); the "
                         "report still fails, so stage-upload refuses the video")
    gt.add_argument("--min-s", type=float, default=GATE_MIN_S, help=f"shortest allowed length in seconds (default: {GATE_MIN_S:g})")
    gt.add_argument("--max-s", type=float, default=GATE_MAX_S, help=f"longest allowed length in seconds (default: {GATE_MAX_S:g})")
    gt.add_argument("--check-drift", action="store_true",
                    help="measure drift with faster-whisper first (needs the subtitles extra); else .drift.json is read")
    gt.add_argument("--model", help=f"faster-whisper model for --check-drift (default: per language, {_drift_defaults()})")
    gt.add_argument("--window-s", type=_non_negative_float,
                    help="--check-drift: windows of at most this many seconds, cut at pauses; 0 = the whole file "
                    "(default: per language)")
    gt.add_argument("--device", default="cpu", help="cpu (default), cuda or auto")
    gt.add_argument("--report", help="where to write the JSON report (default: <name>.<lang>.gate.json)")
    gt.add_argument("--variety", choices=VARIETY_MODES, default="auto",
                    help="static-stretch, camera-moves and still-repeats: auto (default) fails a scenes.json with the "
                    "camera fields and only warns an older one; warn never fails (a test render; stage-upload then "
                    "needs --allow-gate-limits); fail fails both")
    gt.set_defaults(func=_cmd_gate)

    sh = sub.add_parser("shorts", help="cut 45-60 s vertical Shorts (9:16, large subtitles) from a rendered video, "
                        "at chapter marks and sentence ends; exit 1 when fewer than --count fit")
    sh.add_argument("video", help="a rendered clean <name>.<lang>.mp4 (its .timeline.json and .lines.json or .srt are read)")
    sh.add_argument("--scenes", help="the scenes.json it was rendered from, for chapter marks and titles "
                    "(default: scenes.json next to the video, if any)")
    sh.add_argument("--lang", help="language (default: from the file name)")
    sh.add_argument("--count", type=int, default=3, help="how many Shorts (default: 3)")
    sh.add_argument("--min-s", type=float, default=45.0, help="shortest Short in seconds (default: 45)")
    sh.add_argument("--max-s", type=float, default=60.0, help="longest Short in seconds (default: 60)")
    sh.add_argument("--theme", choices=sorted(THEMES), help="colours and fonts (default: the file's theme, else light)")
    sh.add_argument("--preset", default="medium", help="x264 preset; h264_nvenc maps it to p1-p7 (default: medium)")
    sh.add_argument("--crf", type=_crf, default=20, help="x264 quality, lower is better; h264_nvenc uses it as -cq (default: 20)")
    sh.add_argument("--dry-run", action="store_true", help="print the windows only; cut nothing")
    sh.add_argument("--require-short-titles", action="store_true",
                    help="every Short needs its own short_title and short_vi (on by itself when the scenes give a "
                    "short_title in any language or the job is an explainer; the pipeline passes it from the topic)")
    sh.add_argument("--allow-untitled", action="store_true",
                    help="cut windows without a Short of their own even when Short titles are required (default: "
                    "refuse, naming the chapters; stage-upload then needs --allow-thin-description)")
    _add_encoder(sh, "the Shorts")
    sh.set_defaults(func=_cmd_shorts)

    c = sub.add_parser("clean", help="free disk space in the work dir: after an upload, or down to the size cap")
    mode = c.add_mutually_exclusive_group(required=True)
    mode.add_argument("--after-upload", metavar="UPLOAD_JSON",
                      help="<work dir>/<name>/upload.json: delete that job's videos, Shorts and intermediates "
                           "once the record says every video was uploaded")
    mode.add_argument("--cap", action="store_true", help="remove the oldest jobs' renders until the work dir fits its cap")
    c.add_argument("--cap-gb", type=float, help=f"size cap in GB for --cap (default: ${workdir.CAP_ENV}, else "
                   f"{workdir.DEFAULT_CAP_GB:g})")
    c.add_argument("--copy-to", metavar="REMOTE:PATH",
                   help=f"with --after-upload: copy the master mp4s there with rclone first (default: "
                        f"${workdir.CLOUD_COPY_ENV}; off when unset)")
    c.set_defaults(func=_cmd_clean)

    th = sub.add_parser("thumbnail", help="draw the 1280x720 thumbnail of a long video: two short lines and one character "
                        "of the pose library (CPU only)")
    th.add_argument("--from", dest="script", metavar="FILE", help="read the two lines from the comment "
                    "'<!-- Thumbnail: \"line 1\" / \"line 2\" -->' of a .talk.md or .lesson.md, instead of --line1 "
                    "and --line2")
    th.add_argument("--line1", help=f"first line, at most {THUMB_CHARS} characters, e.g. '0.86'")
    th.add_argument("--line2", help=f"second line, at most {THUMB_CHARS} characters, e.g. 'is not 86%%'")
    th.add_argument("--accent", type=int, choices=(1, 2), default=1, help="the line in the accent colour (default: 1)")
    th.add_argument("--host", default="host", metavar="CHARACTER",
                    help="a character of samples/characters/hosts/characters.json (default: host)")
    th.add_argument("--pose", help="a pose of its set, e.g. surprised (default: the pose for what the text says)")
    th.add_argument("--style", choices=tuple(THUMB_STYLES), help="the look; take another one than the last videos had "
                    "(default: one picked from the text, always the same for the same text)")
    th.add_argument("--out", required=True, help="the .png or .jpg to write")
    th.set_defaults(func=_cmd_thumbnail)

    su = sub.add_parser("stage-upload", help="put a gated video (and its Shorts) on a draft release of lab-to-prod "
                        "for the youtube-upload workflow; private and scheduled, never public")
    su.add_argument("video", help="the clean <work dir>/<job>/<job>.<lang>.mp4 whose .gate.json passed")
    su.add_argument("--scenes", required=True, help="the scenes.json it was rendered from (title and chapters)")
    su.add_argument("--publish-at", required=True,
                    help="when YouTube makes it public, ISO 8601 with offset, e.g. 2026-12-01T19:00:00+07:00")
    su.add_argument("--description-file", help="text that replaces the built long description (the chapters follow "
                    "it); default: the template layout from the youtube block of scenes.json and the topic file")
    su.add_argument("--tags", help="comma-separated tags")
    su.add_argument("--shorts", action="store_true", help="also stage the Shorts cut from this video")
    su.add_argument("--shorts-every-days", type=float, default=1.0,
                    help="Short n goes public n times this many days after the video (default: 1)")
    su.add_argument("--repo", help="owner/name of the release repository (default: $MOTION_STUDIO_RELEASE_REPO, "
                    "else nghiep-pham-ecosys/lab-to-prod)")
    su.add_argument("--allow-gate-limits", action="store_true", help="accept a gate run with changed limits (test uploads only)")
    su.add_argument("--playlist", metavar="TITLE", help="YouTube playlist for the video and its Shorts (found by title "
                    "or created; default: the topic file's preset, else the language's preset in voices.json)")
    su.add_argument("--topic", help="the video's topic file: its playlist preset and voices config")
    su.add_argument("--allow-thin-description", action="store_true",
                    help="stage even when the built description lacks the hook, the Vietnamese block or the "
                         "Links/Sources block, or a Short lacks its title or Vietnamese line")
    picture = su.add_mutually_exclusive_group()
    picture.add_argument("--thumbnail", metavar="FILE", help="the long video's thumbnail: a 1280x720 PNG or JPEG under "
                         "2 MB (motion-studio thumbnail draws one); without it staging is refused")
    picture.add_argument("--no-thumbnail", action="store_true",
                         help="stage the long video without a thumbnail on purpose: YouTube picks a frame")
    su.add_argument("--video-id", help="the long video's YouTube id for the Shorts' 'Full video' line (default: "
                    "<job>/upload.json when the video went up first, else the title only)")
    su.add_argument("--daily-limit", type=_positive, default=DAILY_UPLOADS,
                    help=f"uploads a Pacific day (default: {DAILY_UPLOADS}, as publish.youtube_dispatch in lab-to-prod)"
                         "; staging is refused when the videos uploaded today, the batches staged and waiting and "
                         "this batch together pass it")
    su.add_argument("--no-daily-count", action="store_true",
                    help="stage without counting the day's uploads, for a batch that goes up after the reset at "
                         "midnight Pacific time (the dispatch counts again)")
    su.add_argument("--dry-run", action="store_true", help="check and print the manifest; call nothing")
    su.set_defaults(func=_cmd_stage_upload)

    fu = sub.add_parser("finish-upload", help="after the youtube-upload workflow: write <job>/upload.json from its "
                        "result and clean the job once every video is uploaded; exit 1: nothing recorded or the cleanup "
                        "was refused, exit 3: recorded, but the live check on YouTube failed")
    fu.add_argument("staged", help="the <job>.<lang>.staged.json written by stage-upload")
    fu.add_argument("--result", help="a result.json already downloaded (default: the workflow run's artifact, via gh)")
    fu.add_argument("--run", help="the workflow run id, a tag run or a queue run (default: the newest live run "
                    "with the result: a green tag run, or a red tag run or a queue run where the batch is complete)")
    fu.add_argument("--no-clean", action="store_true", help="write the upload record only")
    fu.add_argument("--copy-to", metavar="REMOTE:PATH", help=f"copy the master mp4s with rclone before the cleanup "
                    f"(default: ${workdir.CLOUD_COPY_ENV}; off when unset)")
    fu.set_defaults(func=_cmd_finish_upload)

    stt = sub.add_parser("status", help="where a job stands, from its own files: run report, gate (a rendered "
                         "video without a gate record is flagged, with the command to run), fact check "
                         "(unticked claims, re-check), staging, upload record, videos on disk; no job: one line "
                         "per job")
    stt.add_argument("jobs", nargs="*", help="job names in the work dir, or job folders")
    stt.set_defaults(func=_cmd_status)

    pc = sub.add_parser("pending-cleanup", help="jobs whose videos are uploaded but still on disk (clean them), and "
                        "staged batches without an upload record (finish-upload them)")
    pc.add_argument("--check", action="store_true", help="exit 1 when anything is waiting")
    pc.set_defaults(func=_cmd_pending_cleanup)

    ud = sub.add_parser("upload-day", help="upload and finish every staged job of one date, one at a time: skip a "
                        "job whose upload.json names its batch, dispatch through lab-to-prod's helper only when no "
                        "live run uploaded it, finish-upload each, then pending-cleanup; rerun-safe")
    ud.add_argument("date", help="YYYY-MM-DD: the jobs whose folder name carries it, e.g. en-2026-12-26-...")
    mode = ud.add_mutually_exclusive_group()
    mode.add_argument("--auto", dest="mode", action="store_const", const="auto",
                      help="(default) ask the youtube-upload runs, read-only, whether each batch is up: finish-upload "
                           "it when it is, else dispatch it first; stop when gh cannot tell")
    mode.add_argument("--finish-only", dest="mode", action="store_const", const="finish-only",
                      help="never dispatch: the scheduled run uploaded the batches")
    mode.add_argument("--dispatch", dest="mode", action="store_const", const="dispatch",
                      help="dispatch every job not finished yet, then finish-upload it, also when gh cannot tell "
                           "whether it is up; a batch with a complete upload is not dispatched again")
    ud.set_defaults(mode="auto")
    ud.add_argument("--lang", default="en", help="the staging record <job>.<lang>.staged.json to take (default: en)")
    ud.add_argument("--lab-to-prod", metavar="DIR", help="the lab-to-prod checkout the dispatch runs in (default: "
                    "$MOTION_STUDIO_LAB_TO_PROD, else the sibling of this checkout, else "
                    "~/projects/nghiep-pham-ecosys/projects/lab-to-prod)")
    ud.add_argument("--dry-run", action="store_true", help="print the plan; run and ask nothing")
    ud.set_defaults(func=_cmd_upload_day)

    rd = sub.add_parser("render-day", help="make the videos of one date: check the clone voice bridge, voice the "
                        "lesson, explainer and specialty samples, check the lines, then render, gate and cut Shorts; "
                        "one step at a time behind a memory gate, rerun-safe (docs/spec.md, \"One day's videos\")")
    rd.add_argument("date", help="YYYY-MM-DD: the samples folders lesson-DATE, explainer-DATE and specialty-DATE")
    rd.add_argument("--phase", choices=("all", "voice", "render"), default="all",
                    help="voice: up to the line checks, so lines can be repaired; render: the rest (default: all)")
    rd.add_argument("--redo", action="append", default=[], metavar="STEP",
                    help="forget that STEP and the later steps of the same video are done, e.g. line-check-project")
    _add_gate_options(rd)
    rd.add_argument("--tts-python", help="python of the TTS venv (default: as for `lesson`)")
    rd.add_argument("--samples", metavar="DIR", help="the samples folder (default: this checkout's)")
    rd.add_argument("--dry-run", action="store_true", help="print the plan; start and ask nothing")
    rd.set_defaults(func=_cmd_render_day)

    rl = sub.add_parser("repair-lines", help="new takes for the lines of the cloned narrator that the line checks of "
                        "render-day list: make and score them behind the memory gate (no video line changes), then "
                        "--install, or --undo (docs/spec.md, \"Line repairs\")")
    rl.add_argument("date", help="YYYY-MM-DD, after `render-day DATE --phase voice`")
    action = rl.add_mutually_exclusive_group()
    action.add_argument("--install", dest="action", action="store_const", const="install",
                        help="put the chosen takes in place of the cached lines")
    action.add_argument("--undo", dest="action", action="store_const", const="undo", help="put the originals back")
    rl.set_defaults(action="make")
    rl.add_argument("--lines", nargs="+", action="extend", default=[], metavar="LINE",
                    help="only these lines, KIND:SCENE/N, e.g. project:intro/0 (default: the listed ones)")
    rl.add_argument("--pick", action="append", type=_assignment, default=[], metavar="LINE=SEED",
                    help="with --install: this take, chosen by ear; may be given again")
    rl.add_argument("--say", action="append", type=_assignment, default=[], metavar="LINE=TEXT",
                    help="give the voice this text for the line, e.g. numbers as words; kept for the next run")
    rl.add_argument("--say-file", metavar="FILE", help="the same for many lines: one LINE = TEXT per line")
    rl.add_argument("--takes", type=_takes, metavar="N", help="takes per line (default: 15 for up to 7 words, else 5 and "
                    "15 when none of them is good)")
    _add_gate_options(rl)
    rl.add_argument("--tts-python", help="python of the TTS venv (default: as for `lesson`)")
    rl.add_argument("--samples", metavar="DIR", help="the samples folder (default: this checkout's)")
    rl.add_argument("--dry-run", action="store_true", help="print the plan; change and start nothing")
    rl.set_defaults(func=_cmd_repair_lines)

    mt = sub.add_parser("make-takes", help="a step of repair-lines: make the takes of its plan file")
    mt.add_argument("plan")
    mt.set_defaults(func=_cmd_make_takes)

    sc = sub.add_parser("score-takes", help="a step of repair-lines: hear and judge the takes (in the TTS venv)")
    sc.add_argument("plan")
    sc.add_argument("store", help="the verdicts file")
    sc.set_defaults(func=_cmd_score_takes)

    bc = sub.add_parser("bridge-check", help="speak one short line with the clone voice to see that its worker works")
    bc.add_argument("out", help="the WAV to write")
    bc.add_argument("--ref-wav-en", metavar="WAV", help=f"reference clip (default: ${REF_EN_ENV})")
    bc.set_defaults(func=_cmd_bridge_check)

    tt = sub.add_parser("trim-tails", help="cut dead air at the end of a job's cached voice lines")
    tt.add_argument("job", help="a job name in the work dir, or a job folder")
    tt.set_defaults(func=_cmd_trim_tails)

    lc = sub.add_parser("line-check", help="hear a voiced job's lines with speech recognition (in the TTS venv, on "
                        "the CPU) and list those to listen to: other words, read twice, too long")
    lc.add_argument("job", help="a job name in the work dir, or a job folder")
    lc.add_argument("--lang", default="en")
    lc.add_argument("--out", metavar="FILE", help="also write the report here")
    lc.set_defaults(func=_cmd_line_check)

    d = sub.add_parser("disk", help="print the work dir size and the free space on the Windows drive of the WSL disk")
    d.set_defaults(func=_cmd_disk)

    t = sub.add_parser("tools", help="report which visual adapters can run on this machine (exit 1 if any cannot)")
    t.set_defaults(func=_cmd_tools)

    s = sub.add_parser("schema", help="print the scenes.json JSON Schema")
    s.set_defaults(func=_cmd_schema)
    return p


def _resolve_gpu(args: argparse.Namespace) -> None:
    """Apply the GPU opt-in to --device and --encoder before anything runs (guard.py). Raises GuardError."""
    note = lambda text: print(text, file=sys.stderr)  # noqa: E731
    if getattr(args, "device", None) is not None:
        args.device = guard.resolve_device(args.device, note=note)
    if hasattr(args, "encoder"):
        if args.encoder:
            args.encoder = guard.resolve_encoder(args.encoder, note=note)
        else:
            try:
                env = default_encoder()
            except ValueError:
                return  # the command reports the bad $MOTION_STUDIO_ENCODER
            if (resolved := guard.resolve_encoder(env, note=note)) != env:
                args.encoder = resolved


def _lock_for(args: argparse.Namespace) -> tuple[str, str] | None:
    """The lock a command holds while it runs (guard.py): None for light commands. The pipeline commands take none:
    each of their steps is one of the commands below and takes its own."""
    cmd = args.command
    try:
        encoder = _encoder(args) if hasattr(args, "encoder") else "libx264"
    except ValueError:
        encoder = "libx264"  # the command itself reports a bad encoder
    device = getattr(args, "device", "cpu")
    if cmd == "narrate":
        return guard.step_kind(device), f"narrate {args.file} [{args.lang}]"
    if cmd == "voices" and not args.mock:
        return guard.step_kind(device), "voices"
    if cmd == "bridge-check":
        return guard.step_kind("cpu"), "bridge-check"
    if cmd == "line-check":
        return guard.CPU, f"line-check {args.job}"
    if cmd == "make-takes":
        return guard.step_kind("cpu"), "make-takes"
    if cmd == "score-takes":
        return guard.CPU, "score-takes"
    if cmd == "visuals":
        return guard.CPU, f"visuals {args.file}"
    if cmd == "render":
        return guard.kind_for(encoder=encoder), f"render {args.file}"
    if cmd == "subtitles" and (args.check_drift or args.align):
        return guard.kind_for(device), f"subtitles {args.video}"
    if cmd == "subtitles" and args.burn:
        return guard.kind_for(encoder=encoder), f"subtitles --burn {args.video}"
    if cmd == "gate" and args.check_drift:
        return guard.kind_for(device), f"gate --check-drift {args.video}"
    if cmd == "shorts" and not args.dry_run:
        return guard.kind_for(encoder=encoder), f"shorts {args.video}"
    if cmd == "images-library" and not (args.dry_run or args.sheet_only):
        guard.require_gpu("images-library")
        return guard.GPU, "images-library"
    return None


def _work_dir_or_none() -> Path | None:
    try:
        return workdir.work_dir()
    except WorkDirError:
        return None  # the command reports a bad work dir itself


def _long_job_paths(args: argparse.Namespace) -> tuple[str, dict[str, object]] | None:
    """The inputs, venvs and output folders of a long job, which must not lie under /tmp (guard.check_not_tmp);
    None for light commands, dry runs and build-only runs."""
    cmd = args.command
    a = lambda name: getattr(args, name, None)  # noqa: E731
    if cmd in ("video", "lesson", "explainer"):
        if a("dry_run") or a("build_only") or a("draft_talk"):
            return None
        own = {"video": {"topic": a("topic")}, "lesson": {"lesson": a("file")},
               "explainer": {"source": a("source"), "--talk": a("talk")}}[cmd]
        paths = {**own, "--tts-python": a("tts_python"), "--out": a("out"), "--library": a("library")}
        return cmd, {**paths, "work dir": _work_dir_or_none(), "python": sys.executable}
    if cmd == "render":
        out = a("out_dir") or _work_dir_or_none()
        return cmd, {"scenes": args.file, "--out-dir" if a("out_dir") else "work dir": out,
                     "--visuals-dir": a("visuals_dir"), "python": sys.executable}
    if cmd == "narrate":
        return cmd, {"scenes": args.file, "--ref-wav": a("ref_wav") or os.environ.get(REF_ENV),
                     "--ref-wav-en": a("ref_wav_en") or os.environ.get(REF_EN_ENV), "python": sys.executable}
    if cmd == "visuals":
        return cmd, {"scenes": args.file, "--visuals-dir": a("visuals_dir") or _work_dir_or_none(),
                     "python": sys.executable}
    heavy = ((cmd == "subtitles" and (a("check_drift") or a("align") or a("burn")))
             or (cmd == "gate" and a("check_drift")) or (cmd == "shorts" and not a("dry_run")))
    if heavy:
        return cmd, {"video": args.video, "--scenes": a("scenes"), "python": sys.executable}
    if cmd == "voices" and not a("mock"):
        return cmd, {"--out-dir": a("out_dir"), "--ref-wav": a("ref_wav") or os.environ.get(REF_ENV),
                     "--ref-wav-en": a("ref_wav_en") or os.environ.get(REF_EN_ENV), "python": sys.executable}
    if cmd == "images-library" and not (a("dry_run") or a("sheet_only")):
        return cmd, {"--spec": a("spec"), "--out": a("out"), "--python": a("python"), "python": sys.executable}
    return None


def _watched(args: argparse.Namespace) -> str | None:
    """Commands that load a model: on the CPU, the device watchdog runs for their whole run."""
    cmd = args.command
    if cmd in ("narrate", "line-check", "score-takes") or (cmd == "voices" and not args.mock) or (cmd == "gate" and args.check_drift) \
            or (cmd == "subtitles" and (args.check_drift or args.align)):
        return cmd
    return None


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        _resolve_gpu(args)
        long_job = _long_job_paths(args)
        if long_job:
            guard.check_not_tmp(long_job[1], long_job[0])
        lock = _lock_for(args)
        with guard.terminate_cleanly(), contextlib.ExitStack() as stack:
            if lock:
                stack.enter_context(guard.hold(*lock))
            what = _watched(args)
            if what:
                stack.enter_context(guard.watch_cpu_run(getattr(args, "device", "cpu"), what))
            return args.func(args)
    except guard.GuardError as exc:
        return guard.refusal(exc)


if __name__ == "__main__":
    raise SystemExit(main())
