# Spec: long-form explainer video pipeline

Status: in progress. Built so far: the `scenes.json` schema and the ffmpeg
renderer (step 4, issue 6), the voice step with per-line timing (step 3,
issue 7), generated visuals (step 2, issue 8), subtitles (step 5,
issue 9), the quality gate (step 6, issue 10), the work dir that keeps
renders off the local disk (issue 22), Shorts and thumbnails (step 7, issues 11 and 109) and
the upload to YouTube as private, scheduled drafts (step 8, issue 12), and
one command from a topic file to a gated video with its Shorts (`motion-studio
video`, issue 13), and a full English lesson as an animated two-person dialogue
(`motion-studio lesson`, issue 31). Everything else is planned.

## Goal

Produce 3-5 videos a week, each 10-20 minutes, in English and Vietnamese,
about AI/ML and topics being studied. Production is fully automated: a
synthetic (TTS) voice, many illustrations and animations, no recorded voice
needed. Characters are original (robots first); nothing is copied from other
channels. Each video also yields a blog post and a short post (see "Link to
lab-to-prod"). Nothing is published without Nghiep's review.

## Formats

1. **Two-character dialogue** explaining one technique (e.g. RAG). One
   character asks, the other explains; scenes alternate between a character
   shot and a simple diagram.
2. **Narrated screen recording** of a notebook or code demo, with one voice,
   zooms on the relevant lines, and sentence subtitles.
3. **Animated architecture diagrams**: boxes and arrows built from a data
   description, animated step by step with narration.

## Pipeline

One `scenes.json` drives every language. Narration and on-screen text are
keyed by language code (`en`, `vi`); visuals are shared, so the English and
Vietnamese videos come from the same file and differ only in voice and text.

| # | Step | Input -> output | Free-first tool | Status |
|---|------|-----------------|-----------------|--------|
| 1 | Script | topic + outline -> `scenes.json` (EN + VI narration) | written in a Claude Code session (inside the subscription); `motion-studio video` reads it from the topic file and calls no LLM | **built** as an input (topic file, see "One command") |
| 2 | Visuals | `scenes.json` -> one image or clip per scene | Manim CE (diagrams from data, custom scenes, animated code), VHS (terminal recordings), SVG/code-drawn images | **built** for the generated kinds (`motion-studio visuals`, also run by `render`) |
| 3 | Voice | narration per language -> WAV per scene, written into `audio`, plus per-line timing | EN: Kokoro-82M or a Chatterbox clone of the author's own voice; VI: VieNeu-TTS v3 Turbo presets or a clone of the author's own voice; a voice per scene or speaker (all local; licences in `docs/voices.md`) | **built** (`motion-studio narrate`, `just voices`) |
| 4 | Assembly | `scenes.json` + visuals + audio -> 1080p MP4 per language | ffmpeg (title cards, fit and Ken Burns on images, clips, frame-exact audio, two-pass `loudnorm` on the final mix) | **built** (`motion-studio render`) |
| 5 | Subtitles | MP4 audio + narration -> SRT per language | narration timing, local speech-to-text alignment | **built** (`render`, `motion-studio subtitles`) |
| 6 | Quality gate | MP4 + sidecars + `factcheck.md` -> pass/fail and `.gate.json` | ffprobe and ffmpeg (`loudnorm` analysis, `blackdetect`), the drift report, the scenes and the last jobs: duration, loudness, black frames, subtitle drift, line reads, variety, fact check | **built** (`motion-studio gate`, `just gate`) |
| 7 | Extras | MP4 + `scenes.json` -> thumbnail, description, chapters, Shorts | ffmpeg + templates | Shorts **built** (`motion-studio shorts`, `just shorts`); description and chapters **built** (`stage-upload`); thumbnail **built** (`motion-studio thumbnail`, `just thumbnail`, see "Thumbnails") |
| 8 | Upload | gated MP4 + SRT (+ Shorts) -> private, scheduled YouTube videos, `upload.json` | a draft GitHub release + the `youtube-upload` workflow in lab-to-prod (YouTube Data API, free quota) | **built** (`motion-studio stage-upload`, `finish-upload`) |

### `scenes.json`

The schema lives in `src/motion_studio/schema/scenes.schema.json` (JSON Schema
2020-12; print it with `motion-studio schema`). A working example is
`samples/three-scenes/scenes.json`.

```json
{
  "version": 1,
  "title": {"en": "RAG explained", "vi": "Giải thích RAG"},
  "languages": ["en", "vi"],
  "output": {"width": 1920, "height": 1080, "fps": 30},
  "scenes": [
    {
      "id": "intro",
      "chapter": {"en": "Intro", "vi": "Mở đầu"},
      "narration": {"en": "...", "vi": "..."},
      "duration_s": 4,
      "audio": {"en": "audio/intro.en.wav", "vi": "audio/intro.vi.wav"},
      "visual": {"kind": "image", "src": "visuals/intro.svg", "motion": "zoom-in"}
    }
  ]
}
```

Rules beyond the JSON Schema (checked by `motion-studio validate`):

- every localized field (title, narration, chapter, title-card text) covers
  exactly the languages in `languages`;
- scene ids are unique;
- a scene without `duration_s` has `audio` for every language;
- a scene's `voice_seed` (issue 131, below) has at least one voice whose engine
  uses a seed;
- paths are relative to the folder of `scenes.json`, and the files exist.

Visual kinds: `title` (text on a solid background), `image` (PNG, JPEG or
SVG, fitted to the frame over the scene background, so transparent areas show
the background; `motion` is `none`, `zoom-in`, `zoom-out`, `pan-left` or
`pan-right`) and `video` (a clip such as a screen recording; its own audio is
dropped; `start_s` must be inside the clip; a short clip holds its last frame
unless `loop` is true, and a loop repeats from `start_s`), plus the generated
kinds below.

### Theme

One theme sets every colour and font: the frame background (title cards,
image pads, Manim and VHS backgrounds), title text, diagram node colours and
labels, code token colours, the VHS terminal palette and the burned-in
subtitle box. The themes live in `src/motion_studio/theme.py`: `light`
(the default: slate-50 background, slate-900 text) and `dark` (slate-900
background, slate-50 text). A scenes.json picks one with the top-level
`"theme": "light" | "dark"`; `render --theme` and `visuals --theme` override
it. A visual's own `background` (and a title card's `color`) still wins.

Every text colour meets WCAG 2.x AA (at least 4.5:1) against what it is drawn
on, with tinted surfaces composited first: node labels on their 16 % node
fill, code tokens and line numbers on the code window and inside the 12 %
highlight fill, the 16 ANSI terminal colours on the terminal background, and
subtitle text on its translucent box over a black, a white and the theme
frame. Node strokes, arrows and the accent reach at least 3:1 (WCAG 1.4.11).
`tests/test_theme.py` checks every pair. Lines dimmed by a code highlight are
deliberately below that while the highlight lasts.

### Generated visuals

A generated visual is built into an mp4 clip at the output size and frame
rate, then placed like a `video` visual. A working example of each kind is in
`samples/visuals/scenes.json` (`just sample-visuals`).

| Kind | Tool | The scene gives | Timing | Example |
|------|------|-----------------|--------|---------|
| `diagram` | Manim CE (built-in template) | `nodes` on a grid (`id`, `label`, `col` 0-7, `row` 0-5, optional `color`), `edges` (`from`, `to`, optional `label`), optional `steps` (node ids revealed together) and `title` | fits the scene: nodes appear step by step, each edge with the step that shows both ends, then a pulse runs along the edges | `{"kind": "diagram", "nodes": [...], "edges": [...]}` |
| `code` | Manim CE `Code` mobject (built-in template; theme colours, or the Pygments style named by `style`) | `src` (a code file, at most 40 lines), optional `language`, `style`, `title`, `highlight` (`[first, last]` line ranges) | fits the scene: lines are written one by one, then each range is framed while the rest dims | `{"kind": "code", "src": "code/rag.py", "highlight": [[1, 5]]}` |
| `manim` | Manim CE | `src` (a `.py` file) and `scene` (the Scene class) | its own length; the scene is stretched so the clip is never cut. The script may read `MOTION_STUDIO_TARGET_S`, `MOTION_STUDIO_LANG` and `MOTION_STUDIO_THEME` (path of the theme JSON) | `{"kind": "manim", "src": "manim/descent.py", "scene": "Descent"}` |
| `terminal` | VHS (with ttyd and Chrome or Chromium) | `src` (a `.tape` file without `Output`, `Set Width`, `Set Height` or `Set Framerate`: the renderer sets them, plus the theme's colours unless the tape has `Set Theme`) | its own length; the scene is stretched so the recording is never cut | `{"kind": "terminal", "src": "tapes/demo.tape"}` |

All kinds take an optional `background`; `manim` and `terminal` also take
`loop`. `title` and every `label` are one string for all languages or text per
language; a localized diagram is built once per language.

Rules beyond the JSON Schema: diagram node ids are unique, two nodes never
share a grid cell, edges join two different existing nodes, and `steps`
(when given) holds every node exactly once; highlight ranges run forward, end
inside the code file and frame at least one non-blank line; a tape does not
set `Output`, `Set Width`, `Set Height` or `Set Framerate`. Leading blank
lines of a code file are not shown, but line numbers still match the file.

`render` and `visuals` cache clips in `<job folder>/visuals/` (see "Work dir
and disk"; change it with `--visuals-dir`). Called as a library,
`render()` keeps its old default, `<scenes dir>/.cache/visuals/` (gitignored). The cache key covers the adapter and tool versions, the
visual with its text in one language, the output size, frame rate,
background, theme, the target length (for the kinds that fit the scene, and for
`manim`, whose script can read it), the language (for `manim`) and the bytes
of the source file and of the built-in template. Files a source loads by
itself (a module a Manim script imports) are not tracked: use
`--rebuild-visuals` after changing one.

`manim` scripts and `terminal` tapes run real code (Python, shell commands)
from the repository, so they come from trusted files only. `diagram` and
`code` take data only.

Tools: `just visuals-setup` installs Manim CE into
`~/.cache/nghiep-motion-studio/visuals-venv` (Linux builds it from source, so
`libcairo2-dev`, `libpango1.0-dev` and `pkg-config` come first); `just
vhs-install` fetches VHS and ttyd release binaries from GitHub into
`~/.cache/nghiep-motion-studio/bin` and checks their sha256. Both paths change
with `MOTION_STUDIO_VISUALS_VENV` and `MOTION_STUDIO_TOOLS_BIN`, and `just`
puts them first on PATH. `motion-studio tools` (or `just tools`) reports which
kinds can run. CI installs both and renders one scene of each kind at
640x360; locally a test whose tool is missing is skipped with the reason.

### Voices per scene (issue 17)

Schema v1 holds one narration per scene, and each scene can have its own
voice, so dialogue (format 1) and a narrator with a second speaker work from
one file:

- `speakers` (top level) names voices: per language, a TTS `engine` and one
  of its `voice` ids;
- a scene's `speaker` picks one of them; a scene's own `voice` (per
  language) wins over its speaker;
- `voice_mix` (top level) covers the scenes that name no speaker:
  `{"policy": "narrator", "narrator": "owner"}` gives them all to one
  speaker; `{"policy": "alternate-chapters", "speakers": ["owner", "guest"]}`
  lets the speakers take turns, starting a new turn at every scene with a
  `chapter`;
- anything left uses `narrate --engine --voice`; without them `narrate`
  names every scene without a voice.

`motion-studio validate` checks that every speaker named by a scene or by
`voice_mix` exists, that the policy has its field (`narrator` or two or more
`speakers`), that voice languages are in `languages` and that every engine
is known. Example: `samples/voice-mix/scenes.json` (the owner's clone
narrates, a preset voice asks the question, one scene picks its own voice).
Clone reference clips are passed at run time, never written into
scenes.json.

Missing audio (issue 164): `render` stops before the first frame when a scene of a narrated language has no audio (no
`audio` entry, or its file is gone), and names the scenes and the voice step. A language is narrated when any scene has
audio for it, its `timing.<lang>.json` exists, or the folder is a job of `video`, `lesson` or `explainer`; with none of
these the render is silent on purpose and goes on. A quiet scene in a narrated video needs a WAV of silence.

Timing: narration is decoded once and measured from its samples. A scene
lasts `max(duration_s, audio length + 0.5 s)`, rounded up to a whole frame,
so narration is never cut. Pictures are composed in RGB and encoded as BT.709
limited-range H.264; every segment's frame count is checked after encoding. Each scene is encoded to a
video-only segment and a WAV with a matching sample count; the segments are
joined without re-encoding the video and the audio is encoded once, so audio
and video stay in sync over any number of scenes. The encoder is libx264 unless `--encoder h264_nvenc` (or `auto`,
or `MOTION_STUDIO_ENCODER`) asks for the GPU; only the encode moves, the filters stay on the CPU, and the colour flags,
`yuv420p`, the timescale and the frame-count checks are the same (README, "GPU encode"). `render` also writes a
`<name>.<lang>.timeline.json` with each scene's start and length, for the
subtitle and Shorts steps.

### Loudness (issue 24)

`render` normalises the final mix of each language, so a narrated video
meets the `loudness` check of the quality gate without a manual step:

1. The scene WAVs are joined into one mix (48 kHz stereo, the planned sample
   count).
2. Clicks are limited first (issue 103). The mix's sample peak is read per
   50 ms window; the reference is the peak at rank max(5, 0.1 % of the
   windows). If the loudest window is more than 3 dB above the reference,
   `alimiter` at 192 kHz (attack 0.1 ms, release 20 ms, delay compensated,
   no auto level) holds everything at reference + 3 dB. Only the few
   loudest windows can change; the loudness report records how many were
   above the ceiling (`declick_windows`). Without such an outlier the filter
   is not added.
3. Pass 1 measures the mix with ffmpeg
   `loudnorm=I=-14:TP=-2:LRA=11:print_format=json`.
4. Pass 2 applies the measured `input_i`, `input_tp`, `input_lra`,
   `input_thresh` and `target_offset` (`measured_I`, `measured_TP`,
   `measured_LRA`, `measured_thresh`, `offset`) with `linear=true`, resamples
   back to 48 kHz and pads or trims to the exact sample count, so audio and
   video still end together.
5. The mix is encoded once to AAC with perceptual noise substitution off
   (`-aac_pns 0`, also for Shorts). PNS replaces high bands with random
   noise per channel, so on a mono narration it puts bursts between L and
   R. It was one cause of a quiet lesson (-26.4 LUFS in, -2.0 dBTP out of
   loudnorm) measuring +0.9 dBTP after the encode, with a 12 kHz burst in
   one channel. Turning PNS off removes the bursts (synthetic burst test: L
   minus R peak -17.9 dB with PNS, -46.6 dB without), but it is not the whole
   fix: the same lesson re-rendered with PNS off and step 2 measured
   -1.47 dBTP, and `loudnorm`'s dynamic mode can leave peaks above its
   target (step 6).
6. Safety net: the encoded file is measured as the gate measures it. If its
   true peak is above -1.2 dBTP (the limit minus 0.2 dB), steps 3-5 run
   again with loudnorm's TP target lowered by the excess over -1.5 dBTP;
   loudnorm keeps the integrated loudness on -14 LUFS. At most 2 passes. A
   file still above -1 dBTP or outside -14 +/- 0.5 LUFS is reported with a
   `WARN` line and left for the gate to refuse. The render never limits the
   finished mix without restoring its loudness.

| Target | Value | Why |
|--------|-------|-----|
| integrated | -14 LUFS | the gate's target (see "Quality gate") |
| true peak | -2 dBTP | the gate allows at most -1 dBTP on the finished AAC file; the encode raises peaks, so `loudnorm` aims 1 dB lower. Measured rises from the loudnorm report to the encoded file: the 2026-12-15 lesson -2.0 to -1.47 dBTP; the synthetic burst test -2.0 to +0.14 dBTP, and after one step 6 pass (TP target -3.64) -3.64 to -1.49 dBTP. Step 6 covers rises larger than the 1 dB headroom |
| loudness range | 11 LU | `linear=true` applies one gain when the mix's range is at most this and the gain keeps the true peak under the target; otherwise `loudnorm` falls back to its dynamic mode (a gentle compressor and true-peak limiter), which still lands on -14 LUFS |

The targets live in one place, `render.py` (`TARGET_LUFS`,
`MAX_TRUE_PEAK_DBTP`); `gate.py` imports them, so the renderer and the gate
cannot drift apart. The gate's tolerance (+/- 1 LU) stays in `gate.py`.

What happened is printed after each render (input and output loudness, true
peak, `linear` or `dynamic`, a `NOTE` when clicks were limited, then the
encoded file's loudness and true peak and any correction passes) and stored
under `loudness` in
`<name>.<lang>.timeline.json`. A mix with no sound (no narration in this
language, so pass 1 reads `-inf` or at most -70 LUFS, the BS.1770 absolute
gate) is not normalised: the render still succeeds, joins the silence
unchanged, prints a `WARN ... the audio is silent` line and records
`"status": "silent"`; the gate then fails `loudness` ("no sound"), as it
should for a video that will be published. `render --no-loudnorm` keeps the
mix as it is (quick drafts; `"status": "off"`).

Character consistency (when characters are drawn): a fixed character sheet is
reused for every scene and stored next to `scenes.json`.

## One command (issue 13)

`motion-studio video <topic file>` (or `just video <topic file>`) makes one
video with no hand step: it copies the script into a job folder of the work
dir and runs the existing commands in order, stopping at the first step that
fails. Example: `samples/pilot-cstr/` (a dialogue on the CSTR unit of
process-sim-lab, one topic file and one scenes file per language).

| # | Step | What runs | Python |
|---|------|-----------|--------|
| 1 | `script` | read the topic file and the scenes file; write `<job>/script.md` (who says what, by chapter) and print the length at 150 words per minute; check the tools the later steps need | system |
| 2 | `scenes` | copy the scenes file (as `scenes.json`), every file it names and `factcheck.md` into `<job>/`, with `factcheck.origin.json` (where the reviewed fact check lives); cast the voices; validate; check the fact check against the narration (when the gate will run; with `--draft-factcheck` an unchecked one only warns) | system |
| 3 | `voice` | first, on the CPU, a probe in the TTS venv (once per run, see "Heavy-job guard"); then `narrate <job>/scenes.json --lang <lang> --device <d>`, one process per language, so each model is closed before the next; `--device cpu` (the default) hides every GPU from torch before the first import (`cpuonly.py`), because asking torch about a GPU opens the device under WSL. On a GPU voice step (a GPU device, or a clone worker named by `MOTION_STUDIO_CLONE_EN_VENV`, which can be a bridge to a GPU outside WSL), a CUDA error (exit 75) runs the step again up to 3 times; the finished lines are kept | TTS venv |
| 4 | `visuals` | `visuals --jobs <n>`: 3 clip builds at a time, 2 when less than 5 GB of memory is available as the step starts, or `--visual-jobs` (skipped when no scene has a generated visual) | system |
| 5 | `render` | first (before `visuals` when both run, with or without the gate) every scene must have its narration audio, else it stops and names the scenes; then the planned length from the narration audio: outside the gate's window it stops here, with how many words to add or cut; then `render --metadata comment=<cast>` | system |
| 6 | `subtitles` | `subtitles <video> --check-drift --device <d>` (faster-whisper on the CPU by default; model and windows per language, see "Subtitles") | TTS venv |
| 7 | `gate` | `gate <video> --scenes <job>/scenes.json` (reads the drift report of step 6; loads no model); `--draft-factcheck` is passed on | system |
| 8 | `shorts` | `shorts <video> --scenes <job>/scenes.json --count <n>` | system |

The issue listed visuals before voice and subtitles before render. Here the
voice comes first because a generated clip is fitted to its scene, and a
narrated scene lasts as long as its audio: clips built before narration would
all be built again by `render`. The drift check needs the rendered audio, so
it follows `render` (which writes the SRT from the narration timing).

**Topic file** (JSON, `src/motion_studio/schema/topic.schema.json`; paths
relative to the topic file):

```json
{
  "version": 1,
  "job": "pilot-cstr-en",
  "topic": "The CSTR unit of process-sim-lab",
  "scenes": "scenes.en.json",
  "factcheck": "factcheck.en.md",
  "languages": ["en"],
  "cast": {"en": {"preset": "male-female", "guest": "af_heart"}},
  "shorts": 3
}
```

Optional: `assets` (extra files to copy, such as a module a Manim script
imports), `voices` (default: the nearest `voices.json` up from the topic
file), `stand_in` (see below), `gate` (`min_s`, `max_s`: a changed window is
for samples and tests; `stage-upload` refuses that gate report). The script
is the scenes file itself: its narration is written beforehand (in a Claude
Code session, P5: no paid API), and `video` never calls an LLM. Write short
sentences: a line that does not fit one subtitle cue (two rows of 42
characters) is split at a pause the renderer guesses, and in the pilot such
splits put cues up to 1.5 s off, which fails the drift check; the `script` step
warns about every long line. A sentence must not end in a single capital letter
(`... into B.`): the narration splitter reads it as an initial and joins the
next sentence to it. Every file the
scenes file names must lie under its folder, so the job folder holds
everything it needs. The source folder is never written to: narration audio,
clips and renders go to the job.

**Casting.** `voices.json` (repository root, `schema/voices.schema.json`)
holds the narrator per language and two presets:

| Preset | Guest EN | Guest VI | Stand-in narrator EN / VI |
|--------|----------|----------|---------------------------|
| `male-male` | Kokoro `am_michael` | VieNeu `Minh Đức` | Kokoro `bm_george` / VieNeu `Hải Đăng` |
| `male-female` | Kokoro `af_heart` (or `bf_emma`) | VieNeu `Trúc Ly` (or `Thùy Dung`) | Kokoro `am_michael` / VieNeu `Minh Đức` |

The narrator is the owner's clone: English `clone-en` with the voice
`clone-standard` (the original Chatterbox, not Turbo), Vietnamese `clone`.
The `scenes` step writes two speakers into the job's scenes.json:
`narrator` (read by every scene without a speaker, through the `narrator`
policy of `voice_mix`) and `guest` (scenes with `"speaker": "guest"`). A
Vietnamese clone next to a VieNeu guest is cast as `vieneu` with the voice
`clone`, so one model reads both voices. A preset's stand-in never equals one
of its guest voices (checked when the file is read).

**Stand-in narrator.** The clone engines read their reference clip from
`MOTION_STUDIO_REF_WAV_EN` (English) and `MOTION_STUDIO_REF_WAV`
(Vietnamese), named by `ref_env` in `voices.json`; the clip never enters the
repository or the job. When the variable is unset, `video` stops before
anything runs and says which variable to set. With `--stand-in` (or
`"stand_in": true` in the topic file) the preset's stand-in voice reads the
narrator's lines instead; this is printed as a `WARN`, written into the mp4's
`comment` tag (`stand-in narrator: kokoro am_michael reads the narrator's
lines in place of the owner's clone (MOTION_STUDIO_REF_WAV_EN is not set)`)
and into the run report. A variable that names a missing file is an error,
stand-in or not.

**Report and re-runs.** `<job>/<job>.video.json` records the cast, every step
(command, exit code, seconds, summary), the failed step and the outputs
(video, SRT, gate report, Shorts); it is written after each step. On a failure
the run prints the step and how to resume: fix the cause and run the same
command with `--from <step>` (script and scenes always run; narration audio of
unchanged scenes is kept, and narrate and the visuals cache reuse what did not
change). `--until <step>` stops early, `--lang` makes one language,
`--dry-run` prints the cast and the commands. The render step encodes one
scene at a time (`--jobs 1`, the default of `video`): on the 10 GB laptop two
parallel 1080p encodes (about 1.3 GB each, an image with a camera move is
scaled to 2160 lines first) took available memory down to 1.3 GB next to other
work; `--jobs N` allows more. The visuals step builds 3 clips at once (30 cards: 127 s at 1, 83 s at 2,
47.5 s at 3, no gain at 4; 3 builds peaked at 2.4 GB), 2 when less than 5 GB
is available (`--visual-jobs N` sets a number). Its clips stay libx264 whatever `--encoder` says: on a short clip
an NVENC session costs 0.7-2.4 s to open, more than the encode, and the file is
about twice as large. `--device` (default `cpu`) is the device of the voice
step and of the drift check; `cuda` and `auto` need `MOTION_STUDIO_ALLOW_GPU=1`
("Heavy-job guard"), and `auto` goes on with the CPU when CUDA fails. The run
holds the job's render lock, so the size cap never strips the job while it
runs. Each step command takes its own heavy-job lock; the pipeline itself takes
none.

**A draft fact check.** A video whose fact check is not ticked yet stops at the
`scenes` step. `--draft-factcheck` (on `video`, `lesson` and `explainer`) runs
every step instead: the `gate` step gets `--draft-factcheck`, which exits 0
when the fact check is the only failing check and prints `GATE DRAFT`, but the
report keeps `"ok": false` (and `"draft_factcheck": true`), so `stage-upload`
refuses the video. After the claims are ticked, run `gate` again; that report
can be staged. This replaces the three-step run (`--until subtitles`, `gate`,
`--from shorts`).

**Status and cleanup.** `motion-studio status <job>` (or `just status <job>`)
prints where a job stands from its own files: the run report (failed or last
step), each gate report (`PASS`, `FAIL` or `DRAFT` with the failing checks,
and whether it is older than the video), the fact check (checked and unchecked
claims, `Reviewed-by`, `Re-checked`), staged tags, the upload record and the
videos still on disk. Without a job it prints one line per job. A rendered
`<job>.<lang>.mp4` that is not uploaded is flagged in both views when it has no
gate record (`NO GATE RECORD (en)`) or one older than the video (`GATE OLDER
THAN THE VIDEO (en)`, never `gated`); the job view adds the `gate` command to
run, for a failed record too. The command carries `--min-s` and `--max-s` when
the topic file sets its own window: the run report keeps it as `gate_window`,
and without that field a note asks for the two flags. A run that skips the gate
step (`--from shorts`, or `--until` an earlier step) ends with a `WARN` and the
same command for each video whose record is missing, failed or stale.
`motion-studio pending-cleanup` lists the jobs whose upload record names
their videos while the files are still on disk (`CLEAN`, with the
`clean --after-upload` command), the jobs where only some videos are uploaded
(`WAIT`), and staged batches with no upload record yet (`STAGED`, with the
`finish-upload` command); `--check` exits 1 when anything is listed.

**Pilot (2026-11-25).** Both pilots ran with `--stand-in`: no reference clip
was set on the machine, so a preset voice read the narrator's lines (the mp4
`comment` tag and the report say so). Nghiep reviews both before anything is
staged.

| Video | Cast | Length | Gate | Shorts | Step times |
|-------|------|--------|------|--------|------------|
| `pilot-cstr-en.en.mp4` | male-female: stand-in Kokoro `am_michael`, guest `af_heart` | 799.3 s | passed: -14.3 LUFS, true peak -1.6 dBTP, drift median 10 ms, p90 50 ms, 22 claims | 3 (59.1, 58.4, 55.3 s) | voice 75 s, visuals 341 s, render 276 s, drift 37 s, gate 33 s, Shorts 97 s |
| `pilot-cstr-vi.vi.mp4` | male-male: stand-in VieNeu `Hải Đăng`, guest `Minh Đức` | 638.3 s | passed: -14.2 LUFS, true peak -1.4 dBTP, drift median 30 ms, p90 120 ms, 25 claims | 3 (54.7, 55.6, 50.6 s) | voice 26 s (27 new lines, 187 cached), visuals 139 s, render 237 s, drift 55 s, gate 29 s, Shorts 126 s |

What the pilot taught: the first English render failed the drift check
(p90 1390 ms) because of long sentences split into several cues and Whisper's
word starts after pauses (see "Subtitles"); short sentences and
`snap_to_speech` fixed both. The first Vietnamese run stopped at the length
check (555.7 s): the Vietnamese pilot runs at about 230 syllables per minute of video, the English one at
about 130 words, so a 10-minute Vietnamese script needs about 2,400 words
(syllables), and the hint now uses the voice's own pace.

## English lesson as a dialogue (issue 31)

`motion-studio lesson <file>` (or `just lesson <file>`) turns one daily
English lesson into one 20-30 minute video (9-15 minutes without the IELTS
parts), an audio-only file and Shorts.
The lesson file is public-safe Markdown copied from the study book
(`samples/lesson-2026-11-26/ai-eng-p3.lesson.md`): (a) a words table, (b) a
script marked with `/` (short pause), `//` (long pause) and `**bold**`, (c) a
model interview answer (`**Label:** text` paragraphs, the frame as `**a → b**`,
a follow-up with a Vietnamese hint after `→`), (d) IELTS Speaking (Part 1 and
3 as `**Q: ...**` and the answer, the Part 2 cue card in italics, useful
phrases as `a · b · c`; `**Sample:** line` before Part 1 replaces "This is a
band 7 sample."), (e) IELTS Writing Task 2 (the prompt in bold, the
essay, `- **Label:** note` bullets). An optional `<lesson>.vi.tsv`
(`English<TAB>Vietnamese` per sentence) adds a Vietnamese line under those
sentences.

**Short lesson.** (d) and (e) are optional together. A lesson without both
plays eight parts (no IELTS Speaking or Writing), says nothing about IELTS in
the intro, the description or the fact check, and its gate window is 9-15
minutes (aimed at 10-12). Writing only one of the two is an error, and so is a
`Short speaking:` or `Short writing:` line in a short lesson.

**Checks before the voice step (issue 123; refusals from 2026-12-26, warnings before: see the cutover in
"Heavy-job guard").** The builder refuses a spoken
line over 120 characters (lessons with 121-199-character lines failed the drift
gate; lines up to 112 passed it) and warns above 90 (aim at about 80: one cue
holds about 84). It estimates the length from the words: 0.381 s per word (slow
lines x 1.25, a repeat pause adds its share of the line) plus 1.19 s per scene
plus each pause's `add_s`, fitted on 18 rendered lessons (2026-11-26 to
2026-12-21, within -3.5 % / +5.4 % of the real length). More than 5 % over the
gate window is refused at build time (`--build-only` too): shorten the script
(about 190 words); under the window it warns (the planned-length check after the
voice step stops it before the render). Inside the window it prints the estimate.

Three optional fields: `Title: ...` in the header is the video title as
written (without it: "English for engineers: <topic>"); `Open:` in the header,
with `- Lan: line` and `- Minh: line` under it, plays those lines first, then
a short intro without a welcome;
`**Scene:** line` in (c) replaces "Now a job interview. I ask, and Minh
answers." when the question is not a job interview. A `[seed N]` mark can follow
a spoken sentence (see "`[seed N]` in a talk or lesson file"), but both voices of
a lesson are preset voices today, so the build refuses it.

**Parts, in order** (one chapter each): Intro, Words, Listen, Shadowing,
Listen again, Model answer, Follow-up, IELTS Speaking (band 7), IELTS Writing
(band 7), Recap. Every scene is one line of one of two original characters
(`samples/characters/`, `sheet.svg` shows every pose): Lan (her: teacher,
interviewer, examiner; Kokoro `af_heart`) and Minh (him: learner, candidate;
Kokoro `am_michael`). Words and recap: she says the word and the example, he
repeats (the example slowly); script and shadowing: he reads, she gives the
pause cue; model answer and follow-up: she asks, he answers; IELTS Speaking:
she is the examiner, he the candidate; IELTS Writing: he reads the essay with
the paragraph on the board, she explains the band 7 notes. Backgrounds per
part: classroom, desk, interview room, exam room. Slow lines use the same
voice at speed 0.8 (`am_michael@0.8`: Kokoro takes a speed after `@`). Both
voices are preset Kokoro voices, never the clone. No scene, line or
description says the voices are AI voices (decided 2026-12-23, see "No AI
label").

**Pauses.** A repeat pause lasts `scale` x the line's length + `add_s`: `/`
1.0 x + 0.5 s, `//` 1.2 x + 1.2 s, a word 1.0 x + 1.2 s, a slow example
1.0 x + 0.8 s, an answer or Part 2 sentence 1.0 x + 0.7 s; the follow-up
question waits 20 s and the Part 2 cue card 60 s. A pause shows a cue ("Your
turn") in a bubble at her side and a shrinking countdown bar.

**The `dialogue` visual** (a generated kind, `visuals/dialogue.py`, ffmpeg
only). The scene's narration is measured per video frame (RMS); the
speaker's mouth is closed, half or fully open by that loudness against the
clip's own loud level (95th percentile of voiced frames), so it follows its
own audio. The speaker glows and sways a little while the audio lasts; both
characters blink; the listener nods while the other speaks. Each distinct
pose is drawn once from the character SVG (groups `glow`, `head`, `eyes-*`,
`mouth-0..2`) and cached in `<job>/visuals/dialogue-sprites/`; one ffmpeg run
per scene lays the pose runs (concat demuxer) over the background, board and
caption (one SVG per scene). The clip lasts narration + 0.5 s, or narration +
0.25 s + the pause, and stretches its scene; `video`'s length check counts the
pauses. librsvg's premultiplied alpha is undone (`unpremultiply`) so
half-transparent pixels keep their colour.

**Runs.** The command writes the source into `<work dir>/<job>/lesson/`
(scenes.json, a topic file with the gate window 1200-1800 s, a voices config
whose narrator is a preset voice, the character files and `factcheck.md`),
then runs the `video` steps. A reviewed `<lesson>.factcheck.md` next to the
lesson is copied; without one a draft with unchecked claims is written. The
fact check is a person's review, so the gate's `fact-check` stays red until
Nghiep ticks the claims (the scenes step refuses an unticked one when the
gate is selected: run `--until subtitles` and gate by hand until then). After
the render it writes `<job>.en.m4a` (the audio as mono speech AAC with one
chapter per part; the bitrate comes from the duration, 48-96 kbps, so the file
stays under 28 MiB and can be sent as a file; a lesson too long for 48 kbps, or
an output still over the cap, fails the command and leaves no m4a),
`<job>.en.description.txt` (a preview of the description `stage-upload`
builds from the `youtube` block, see docs/youtube-description-template.md),
`<job>.en.intro.txt` (an older generic top text, only for
`stage-upload --description-file`) and
`<job>.en-vi.srt` (the SRT with the Vietnamese line under the cues that have
one). The `.srt` itself stays English only: the drift check matches its words
to the audio.

**Drift with repeated sentences.** A lesson says most sentences two or three
times, and one global word match paired cues with the same words minutes
away (pilot: median 20 ms but p90 120 s). The drift check now matches cues in
60 s stretches against the words heard within 10 s of them
(`subtitles.local_matches`), and a first word still more than 1 s off is
looked up again within 3 s of its cue, taking the occurrence whose next words
also match (`subtitles.anchor`). Speech further off than that counts as
unmatched, so a real offset still fails (at least half the cues must match).

**Pilot (2026-11-26).** `ai-eng-p3`: 276 scenes, 1754.5 s; voice 35 s,
visuals 486 s, render 508 s, drift 51 s; duration, loudness (-14.3 LUFS, true
peak -1.6 dBTP), black frames and drift (median 20 ms, p90 260 ms, 309 of 354
cues) pass; fact-check waits for Nghiep; 3 Shorts (59.9, 58.5, 59.3 s).

## Illustrated look (issues 34, 40)

`motion-studio lesson <file> --look illustrated` plays the same lesson (same
lines, voices, pauses and chapters) over anime stills of the two characters
instead of the flat SVGs; `--look flat` stays the default until Nghiep
approves the characters on the contact sheet. The illustrated job is named
`<job>-chibi`, so the renders can sit side by side (the 3D-cartoon render of
issue 34 kept its `-3d` job).

Two styles (issue 40, chosen from the style probe of issue 39): **D, chibi
anime figures**, is the main look; **A, clean anime**, is mixed in for whole
parts, about 1 line in 4.

**The library** is drawn once on the local GPU (RTX 4070, 8 GB) and reused by
every lesson: `just images-setup` (a venv with CUDA torch 2.11 and diffusers
0.39 in `~/.cache/nghiep-motion-studio/images-venv`), then
`just images-library`. Prompts, seeds and the model of each style are in
`samples/library/prompts.json`; images go to
`~/.cache/nghiep-motion-studio/library` (never git) with `library.json`
(model and revision, licence, seed, prompt, method, file and sha256 of every
image) and `contact-sheet.jpg`. A copy of both lives in `samples/library/`
(the sheet is a small preview under 2 MB).

| Model | Use | Licence |
|---|---|---|
| [Animagine XL 3.1](https://huggingface.co/cagliostrolab/animagine-xl-3.1), pinned revision `483f0c32`, fp16 diffusers files | every image of both styles | CreativeML Open RAIL++-M: commercial use allowed, with its use restrictions |

No other checkpoint, LoRA, adapter or VAE is used, no paid API and no web
service. The worker uses the local copy in `~/.cache/nghiep-motion-studio/models/`
when it is there (its weight files are byte-identical to the pinned
revision), else downloads that revision. Prompts are Animagine tags and never
name a studio, film, game, brand, channel or person; both characters are
adults in ordinary clothes (Lan: black bob, mustard cardigan; Minh: round
clear glasses, navy sweater), and every negative prompt keeps the adult-only
tags (`adult_negative`: child, loli, shota, school uniform; a test checks
each image). "talking" pulls in lettering, so poses are described instead
(open mouth, hand up) and "kanji" leads the negative. CLIP reads 77 tokens:
style and look come first, quality tags last.

**Style D** (composites). Each character is drawn once per pose (portrait,
talk, listen, think, point, laugh, nod) on a plain background at one pinned
seed (Lan 104, Minh 204; a pose whose hair or clothes drift gets another
seed under `seeds`). Each place gets an empty background ("no humans").
A shot is the background, the cut-out figures (the backdrop flood-filled
from the border, the floor under the feet dropped) with a soft shadow, Lan
on the left and Minh on the right, then one img2img pass at strength 0.30
that blends them in (above 0.4 the clothes colours drift). A two-person
prompt cannot bind clothes and hair to one person; a composite of our own
figures can. Per place: four two-shots (speaker talking or pointing, the
other listening or nodding) and two solo shots per character (talk, and
think or laugh). The worker records where each face landed, and the camera
and the bubble's tail go there.

**Style A** (drawn). Framed head and shoulders (`portrait`; the first probe
was too tight on the chest), a loose cardigan, `large breasts, cleavage` in
the negative. Per place: a talk and a listen panel per character
(1024 x 1024) and a wider talk shot (1344 x 768). A two-shot is a split
screen: her panel on the left, his on the right, the speaker talking and the
other listening.

**One model on the GPU at a time** (`images_worker.py`, run in the images
venv, about 10 GB RAM): the two text encoders encode every prompt and leave;
then the UNet and the VAE draw (28 Euler a steps, guidance 6, 1024 x 1024 or
1344 x 768) the figures, backgrounds and drawn shots, then blend the
composites (30 steps x 0.30); the VAE decodes in bf16 in 512 px tiles (fp16
overflows; the fp32 upcast failed on this GPU under WSL); Pillow scales the
shots to 1920 x 1080 (JPEG, quality 92). About 15 s a drawing, 8 s a blend.
An image whose parameters did not change is kept; a new seed of a figure
re-blends the shots built from it. `--only <id> --candidates 3` draws three
seeds (seed + 1000 x k) into `<library>/candidates/` to choose one by eye.

**The `illustrated` visual** (`visuals/illustrated.py`, ffmpeg only): the
still at 2x the output size and `zoompan` moving the camera, kept inside the
picture, as the scene's `move` says (issue 74): `push-in` (the default:
ease-out, 3 % + 1.2 % per second of the clip, at most 12 %, towards `focus`,
the speaker's face), `pull-out` (the same backwards), `pan` (16 % closer, from
the speaker to `aim`, the listener's face, on a two-shot) or `punch-in`
(holds for 35 % of the clip, then 10 % closer in 0.35 s); one transparent SVG per scene on top: the
part label, optional small faint `label` and `badge` chips (20 px, 55 % opacity,
top right; the builders set none since 2026-12-23), a large speech bubble at the
bottom on the speaker's side (52 px sentence, 38 px Vietnamese line, shrinks
to fit, the speaker's name on its edge, a tail pointing up at the speaker),
and the board as a card in the bottom corner beside the bubble, on the other
side (faces sit in the upper half, so the card never hides the listener of a
two-shot; a long word shrinks to the card's width). A board that only repeats the
paragraph around the line is left out (the bubble shows the line); word
cards, questions, lists and notes stay. The pause cue sits on the bubble's
edge and the countdown bar fills inside it. Clip length and pauses are the
same as the `dialogue` kind.

**Which style, which still** (`images.pick_styles`, `images.pick_shots`):
each part has a place (intro, words, recap: classroom; listen, shadowing,
listen again: cafe; model answer and follow-up: interview room; IELTS
Speaking: test room; IELTS Writing: desk). The first part sets the main
style; A takes whole parts, never two in a row, and the set of parts whose
share of lines is closest to A's share (25 %) wins, so a style changes only at a
part boundary and the choice is the same on every run. The job name seeds
the choice among the sets within 3 points of the best share, so two lessons
of the same shape mix in different parts. Within a part each speaker draws
from a shuffled bag of every still that shows them (solo shots and
two-shots): each one is used before any comes back, and the job name seeds
the order of each round. A part opens on a two-shot, a question or a
hand-over ("repeat after Minh") takes a two-shot so the listener is in the
frame, and a still never follows itself. Before issue 74 every lesson used
one fixed rotation: the 2026-12-11 and 2026-12-12 lessons showed the same
still at the same scene in 79 of 285 scenes (20 after).

**Which move** (`cues.py`, rules, no model): `cues.intent` tags each line
`greeting`, `question`, `turn` (hands the floor over), `number`, `contrast`,
`list`, `agree` or `explain`; `cues.camera_moves` turns that into a move: a
part opens with a pull-out, a question or a hand-over pans to the listener,
a number or a yes punches in, a contrast or a greeting pulls out, and the
other lines take turns (push-in, pull-out, pan or punch-in), never a
punch-in or pull-out twice in a row. On the 2026-12-11 lesson the most
common move covers 32 % of the scenes. The lesson and explainer builders
both use it; card scenes keep their own camera (`follow.py`).

**Every still shows the speaker**: the 3D library let a
listener's reaction shot carry the speaker's line, so at about 300 s of the
first pilot Minh's bubble sat on a still of Lan (issue 40). `focus_for`
refuses such a still. Only the stills a lesson uses are copied into its job
(`lesson/library/`). Lip-sync is out of scope.

**Pilot (2026-11-27, chibi library, issue 40).** Library: 101 images (14
figures, 5 backgrounds, 40 composites, 2 A portraits, 20 A panels, 10 A
shots, 10 split two-shots; 60 shots) in about 30 min of GPU time, after 46
candidate drawings to pick seeds (Minh's listen pose, three backgrounds, one
A shot with a stray hand) and two prompt passes (no "diorama" in the
backgrounds; Minh's A sweater pinned to navy). `ai-eng-p3 --look
illustrated` (job `en-2026-11-26-ai-eng-p3-chibi`, narration carried over
from the `-3d` job): 276 scenes on 44 of the 60 shots; style A on shadowing
and recap, 69 of 276 lines (25 %); every still shows its speaker. Pipeline:
visuals 951 s, render 697 s, subtitles 59 s. Gate (`--min-s 1200 --max-s
1800`): duration 1754.5 s, loudness (-14.3 LUFS, true peak -1.7 dBTP), black
frames and drift (median 20 ms, p90 210 ms, 315 of 354 cues) pass;
fact-check waits for Nghiep. 3 Shorts (59.8, 58.5, 59.4 s).

**Pilot (2026-11-26, 3D-cartoon library, issue 34).** `ai-eng-p3 --look illustrated`: 276
scenes on 35 of the 37 stills, 1754.5 s. Library: 2 portraits and 37 stills
in 748 s (about 16 s a still, 5.7 GiB on the GPU), after 30 two-shot
candidates. Pipeline: visuals 979 s (twice the flat look: the 2x zoom per
frame), render 746 s, subtitles 66 s. The gate run by hand needs the
lesson's window (`--min-s 1200 --max-s 1800`): duration, loudness (-14.3
LUFS, true peak -1.7 dBTP), black frames and drift (median 20 ms, p90 210
ms, 315 of 354 cues) pass; fact-check waits for Nghiep. 3 Shorts (59.8,
58.5, 59.4 s). The look stays opt-in until Nghiep approves the two
characters on `samples/library/contact-sheet.jpg`. Rendered again
after the hair pass and the smaller AI chips (issue 37): visuals 973 s,
render 707 s, subtitles 58 s; duration 1754.5 s, loudness (-14.3 LUFS, true
peak -1.7 dBTP), black frames and drift (median 20 ms, p90 200 ms, 300 of 354
cues) pass, fact-check waits; no card title touches its card; 3 Shorts (59.8,
58.5, 59.4 s).

## Explainer from a post and its merged work (issue 44)

Nghiep (2026-11-27): every working day one English lesson video and one project video, each with 2 Shorts; then a
third, a specialty explainer from a study lesson. `motion-studio explainer SOURCE --talk TALK` makes the project
and specialty videos; `src/motion_studio/explainer.py`.

- **Source.** A lab-to-prod post folder (`post.md`: front matter and channel sections, the `## linkedin` section is
  the blog note; `image.png`; scripts and their `.expected` output; the entries named by `work:` in the nearest
  `work.yaml`), or one study lesson file (`# Lesson YYYY-MM-DD: title`, `## Concept`, `## Worked example`,
  `## Edge cases`, `## Quiz` with numbered questions and `Answer:` lines). A post without merged work has no
  explainer (the ledger rule of lab-to-prod). A lesson uses only concepts with self-written examples, never graded
  course code.
- **Talk file.** The dialogue is written for the day (no LLM is called, P5): sections become chapters, each
  sentence one scene, and each sentence must fit one subtitle cue (a split cue lands late and fails the drift
  check). `--draft-talk FILE` writes a first talk from the source with `TODO` lines, which the build refuses.
- **Thinking pause (issue 157).** `[pause N]` at the end of a spoken line holds the picture for N seconds of silence
  after its last sentence, in a dialogue and in a narrated talk: `Host: Which rank after the fix? [pause 6]`. N is
  over 0 and at most 30 (`MAX_PAUSE_S`). The still look shows "Answer aloud" and a countdown bar. A panel stays as it
  is: no cue, no bar, and the camera ends its share of the move with the line. The pause is a field of the scene
  (`visual.pause`), so it changes neither the spoken text nor the voice cache key, and the audio file of the line is
  not padded. The clip lasts narration + 0.25 s + N and stretches its scene, so later lines, subtitles, chapters and
  Shorts cuts move with it. The line itself still ends with its speech: `line-reads` does not count the pause, and a
  silence inside the audio of a line still fails. The build refuses a mark that it cannot read (`[pause]`,
  `[pause -1]`, `[pause 8s]`), one in the middle of a line, and one on its own line; a mark is never spoken.
- **Voice seed (issue 163).** `[seed N]` right after a sentence of a `Host:` line keeps a good take of that sentence in
  a rebuild; see "`[seed N]` in a talk or lesson file".
- **Look.** The illustrated look of the lessons (Lan and Minh, the chibi D and anime A library) for plain lines; a
  new `card` visual for code, program output, a bar chart, points, a flow of boxes or the post's image: the panel
  fills the left of the frame, the speaker's still is a square inset cropped at the face, the source of the panel
  (file and lines) sits under the speaker's name, the caption runs along the bottom, and the top right stays free
  (no AI chip, decided 2026-12-23). Code is coloured by a small highlighter on the theme's code colours (no Manim
  run per card); long lines wrap at a space; the font shrinks from 30 to 22 px before a line wraps.
- **Cards follow the spoken line (issue 73).** A panel stays up for every sentence until the next directive, so the
  builder gives each of those scenes its own state, by rule (`follow.py`, no model): on `points` the item that shares
  the sentence's rarest content words is `active` (highlighted; later items dimmed; a sentence with no match keeps the
  item before it); on a `chart` the bars appear as they are named (`shown`, the rest are empty tracks) and the bar
  just named is framed; on `code` and `output` the `highlight` follows the identifiers and numbers of the sentence
  ("line 27" names a line), keeping the lines before it, and the card's `hl` until the first match. Each card also
  gets a `camera`: one slow move over the panel's content across all its scenes (push-in, pan right, pull-out, pan
  left, in turn per panel; at most 5 % closer), each scene carrying its share by sentence length, so the cuts do not
  jump. The content is drawn with a margin of the zoom, so no edge is cut at the closest point. The speaker's still is
  up to 2 % closer on loud syllables (the narration's loudness, smoothed). The frame is put together in yuv420p with
  each picture read once, which keeps a moving card about as cheap as the old still one. `static_stretches` measures
  the result: the longest run of scenes whose frame differs only in the subtitle and has no camera move.
- **Shadows drawn once (issue 79).** A blur filter in the per-scene SVG cost librsvg 1.6-1.8 s per card (0.15 s
  without it). The panel, inset and caption boxes sit at fixed places, so their drop shadows and the page background
  are one PNG per theme, size and layout, cached beside the clips (`card-shadows/`); each scene's SVG is drawn on a
  transparent canvas and laid over it once, before the loop. The `illustrated` bubble and board card get the same
  shadow from a flat copy of their shapes blurred by ffmpeg (`gblur`), cached per shape (`illustrated-shadows/`).
- **Numbers.** Every number in the voice or on a card must occur in the source; the build stops on one that does
  not (names such as `bm25`, `k1`, `EC2` are not numbers; dates count whole). The draft fact check lists each
  sentence with its numbers and the file and line each was found in (the source line that shares most words with
  the sentence), plus one claim per code and output card and one per work entry, all unchecked: the gate's
  fact-check fails until Nghiep reviews it. A reviewed `<talk>.factcheck.md` next to the talk file replaces the
  draft; the build stops when one of its auto claims (`N at FILE:LINE`) cites a source line that no longer holds
  that number (the source moved since the review: rebuild a fresh draft and merge the hand-checked claims back).
  The build writes `factcheck.origin.json` (where the reviewed file lives) for the gate.
- **Card checks (issue 123; refusals from 2026-12-26, warnings before, as for stale claims).** The build stops on a card the renderer would spoil: a code or output window whose
  wrapped rows do not fit the panel at the smallest size (long lines and URLs wrap; about 10 lines is safe); a
  bar whose value text runs past the panel (values from a million up are written with separators, never `1e+06`;
  give a short text such as `(1.2 M)` or use a points card); a `source NOTE` part that is not the panel's last part
  (an item starting with "Source" would become the caption); a flow box split by a thousands comma (`10,000`).
- **Same source.** The build warns when another source under `samples/` shares at least half of all their links
  with this one (an earlier video of the same lecture or article), unless the title says "part N".
- **Job.** `en-<post folder>-explainer` (a lesson: `en-<date>-<file>-explainer`, or `Job:` in the talk); gate
  window 480-900 s; 2 Shorts; playlist preset `lab-to-prod-ai-engineering` ("Lab to Prod — AI engineering in
  practice") or `study-notes-explained` for lessons, written into the job's `voices.json`.
- **Narrated, in English or Vietnamese (issue 56).** A third source type, *study notes*: a Markdown file whose
  front matter names a `series` (with `title`, `date`, optional `credit`, `link`, `licence`, `summary` and the
  `playlist`, `playlist_title`, `playlist_description` of the series), next to the code and run outputs it explains
  (`*.txt`, `*.py`, `*.expected`, `*.csv` in its folder and below: the places a number may come from). Its talk names
  its `Job:` (any lower-case name, e.g. `en-d2l-u01`), `Lang: en` or `Lang: vi` and `Narrator: NAME | STILL`, and
  every line is a `Host:` line with a panel. The scenes name no speaker, so the job's narrator reads them: the
  `host` preset casts the owner's clone (`clone-en` `clone-standard` for English, `clone` for Vietnamese, as in
  `voices.json`); without the reference clip the run stops (there is no guest line to fall back on). The inset shows
  `STILL` with `NAME`. With `@ID` instead of a file, the inset shows the pose of the character's set that fits
  each line (see "Character hosts"). No chip and no spoken line says the voice is AI (decided 2026-12-23). The
  notes' credit, licence and link become the description's credit line; a preview is written as
  `<job>.<lang>.description.txt`. Example: the d2l series, `samples/d2l/`.

**Pilots (2026-11-27).** `en-2026-11-27-ai-eng-p4-explainer` from the lab-to-prod post folder: 189 scenes (127
cards, 62 illustrated), 7 chapters, 685.7 s; voice 28 s, visuals 434 s, render 252 s, subtitles 23 s. Gate (window
480-900 s): duration, loudness (-14.1 LUFS, true peak -1.7 dBTP), black frames and drift (median 10 ms, p90 60 ms,
180 of 189 cues) pass; fact-check waits for Nghiep (36 unchecked claims). 2 Shorts (49.1, 59.6 s).
`en-2026-11-27-saa-explainer` from the study lesson: 184 scenes, 10 chapters, 795.0 s; visuals 464 s, render 282 s;
the same gate result (drift median 10 ms, p90 80 ms, 169 of 184 cues); 2 Shorts (57.7, 52.3 s).

## Character hosts and their pose library (issue 83)

The owner made five chibi characters of his own (no real faces): two looks of the adult host and three kids. They
live in `samples/characters/hosts/` as clean copies, 1024 px on the long side, each under 2 MB.

- **Clean copies.** Every third-party logo, mark and licensed character is removed; generic letters (L, B) and the
  owner's own slogans stay. The cleanup ran on the CPU (OpenCV and numpy, no model): a hand-placed polygon per mark,
  the mark's pixels masked by a colour rule, then filled with a smooth surface fitted to the plain surface around it
  (a quadratic per channel, outliers dropped), or, on an out-of-focus background, an inpaint blurred like the
  background. A large print (the kid's T-shirt) is filled with an inpaint near its edge that blends into the fitted
  cloth towards the middle. The contact sheet (before with the removed areas outlined, after) is attached to the PR.
- **Registry** (`characters.json`, `src/motion_studio/characters.py`): per character the name, role (`narrator`,
  `opener`, `kid`), source file, face box (x, y, w, h as shares of the image, measured by eye), style (`anime-2d` or
  `figure-3d`), voice (`narrator`: the owner's clone of `voices.json`; empty for the kids until they get one), the
  places it may appear (`explainer-inset`, `lesson`, `shorts`, `opener`, `thumbnail`) and whether it is an adult.
  `load_registry` refuses a face box outside the image, a speaking role or explainer inset without a voice, a kid
  marked adult, and a missing or 2 MB source.
- **Pose plan** (`poses.json`): 8-12 poses per character (explain, point-board, think, surprised, agree-nod, laugh,
  count-fingers, wave-hello, question, thumbs-up), each with the sentence intents it serves (`cues.INTENTS`:
  question, number, contrast, greeting, list, explain, agree, turn; every intent has a pose for every character). `expand_poses`
  makes one job per still: prompt, negative, seed, size, the reference image and its crop, the IP-Adapter weights and
  scale, and a hash of what decides the pixels. Adults keep the adult-only negative tags; kids keep `kid_negative`;
  every negative keeps nsfw, nude, logo, watermark and text. `pick_poses` gives each spoken line a pose from
  `cues.intent` of the line: the poses of that intent take turns, and a pose never follows itself.
- **Drawing** (`just poses`, `src/motion_studio/poses_worker.py`, images venv, GPU). Animagine XL 3.1 (the library's
  pinned model) with the IP-Adapter Plus Face for SDXL (`h94/IP-Adapter` at `018e4027`, Apache-2.0, ViT-H image
  encoder). The identity comes from a face crop of a clean source (`reference`, `reference_box`). The pose and the
  white background come from the prompt. One model is on the GPU at a time: the text encoders, then the image
  encoder, then the UNet and the VAE with the adapter (5.7 GiB). Each still takes about 16 s at 1024 x 1024.
  The stills go to `~/.cache/nghiep-motion-studio/poses` with a manifest and a contact sheet per character.
  `--candidates N` draws more seeds to choose from by eye. This is the first adapter next to the library's model;
  the library itself does not change.
- **What the host trials showed (2026-12-11).**
  - A whole-image reference with the Plus adapter copies the scene: the wall text comes back as gibberish, along
    with the robots and the hand at the chin.
  - A tight crop with the Plus adapter copies the framing.
  - The Face adapter on the face of `host-casual` (the same person, with no hand near the face) at scale 0.55 keeps
    the hair, eyes, earbuds, hoodie and watch, and follows the posed prompt.
  - "cowboy shot, from waist up" frames the stills waist up. "extra hands, extra arms, close-up" in the negative cut
    most stray hands.
  - Backgrounds come out pale blue rather than white, which suits the inset card.
- **Choosing and using.**
  - `just poses --only ID --candidates 3` draws 3 seeds per pose. The chosen seed goes under `seeds` in
    `poses.json`.
  - `just poses --only ID` then takes each chosen candidate as the still (no second drawing).
  - `just poses --only ID --export` writes the character's set to `samples/characters/hosts/poses/ID/`: 1024 px
    JPEGs and `set.json` (pose, intents, file, seed).
  - A narrated talk shows the set with `Narrator: NAME | @ID`. Each line's still comes from
    `pick_poses(set, captions)`, so the inset changes pose with the intent of the line. Only the stills used are
    copied into the job.
  - `Narrator: NAME | FILE` keeps one still.
  - Host, first set (2026-12-11): 10 poses, 33 candidates (30, plus 3 re-rolled for laugh and surprised, whose
    first seeds showed extra people). About 48 s per pose for 3 seeds. dxg stayed at -22 lines only. Approved by
    Nghiep; the set is `samples/characters/hosts/poses/host/` (1.4 MB).
  - Prompt lessons:
    - "letter L" draws envelopes (the model reads "letter" as mail), so the letters are left out.
    - "basketball jersey" brings jersey numbers and garbled words.
    - Child characters need "midriff, navel" in their negative (`kid_negative`).

## One day's videos (issue 130)

`motion-studio render-day DATE` (`just render-day DATE`) makes the videos of
one date in one gated, rerun-safe run. It replaces the scripts that were copied
and edited for each day. The samples are the folders `lesson-DATE` (one
`*.lesson.md`, built with `--look illustrated`), `explainer-DATE` and
`specialty-DATE` (one `*.talk.md` each, with its source file or post folder);
a kind without a folder is left out. The job names come from the same code as
`lesson` and `explainer`. The steps run one at a time, in this order (step
names end in `lesson`, `project` or `specialty`):

1. `bridge-check` (only when a talk has the cloned English narrator): one short
   line through the clone voice worker. When it fails, the run ends (exit 4);
   there is no fallback voice.
2. `voice-*`: each video up to its `voice` step; for a cloned narrator then
   `trim-tails JOB`, which cuts more than 2.5 s of silence at the end of a
   cached line to 0.35 s. A line with any sound after dead air (a stray noise
   or its last word) is not changed: the log and the line report name it with
   the times.
3. `line-check-*`: `line-check JOB` hears every cached line with faster-whisper
   `base` on the CPU, hears the suspects again with `large-v3-turbo`, and lists
   the lines to listen to: other words than the script, read twice, too long
   (the limits of `reads.py`), all silent, or with sound after dead air. It is a report, not a gate: it changes and
   refuses nothing.
4. `render-*`: the rest of each video, up to the gate and the Shorts.

`--phase voice` runs 1-3, so the listed lines can be repaired ("Line repairs"
below); `--phase render`
runs 4 and refuses (exit 5) while a voice step is not done, or while a line of a
video still to render is over the length limit of `line-reads`: the gate would
refuse that video after the render. A finished step
leaves a mark, and a rerun skips it. The mark holds a hash of the lesson file,
or of the talk and its source, so an edited script runs again; after another
change (a new image) use `--redo STEP`, which forgets the step
and the later steps of the same video.

Do not run `render-day` next to another build kit: the two share no lock.

**Memory gate.** A step starts after two good readings in a row, one minute
apart: WSL available at least 4608 MB, Windows free at least 2048 MB
(`--start-wsl-mb`, `--start-win-mb`; the first is refused under the guard's
4000 MB floor) and no other build or render. While it runs, memory is read
after 20 s and then every minute. The step is stopped after two low readings in
a row (Windows free under 700 MB or WSL available under 2048 MB;
`--stop-win-mb`, `--stop-wsl-mb`), after a low one that is followed by one
Windows does not answer, or after 3 unanswered in a row. Its process group ends,
and for a step that can use the clone also the clone workers on Windows that
carry the tag of this run ("Heavy-job guard"); when Windows does not answer, none
is stopped (WARN). Then the run waits again. A step that the heavy-job guard
refuses for lack of memory is paused the same way (the guard creates the file
in `MOTION_STUDIO_MEMORY_MARK`). After 3 memory pauses of one step the run ends
(GAVE UP, exit 7). An unanswered reading never starts a step. `--quiet
13:40-16:45` (may be given again; over midnight too) starts nothing in that
window and stops a running step within a minute. Finished voice lines stay
cached, so a stopped voice step goes on where it was; a stopped render step
starts again. When the command itself is stopped, it stops its step first.

Every step runs under `nice 19` with the GPU device hidden ("Heavy-job guard"),
6 threads and libx264. If a process in WSL still holds the real `/dev/dxg`, the
run ends (exit 3). The cloned narrator needs `MOTION_STUDIO_REF_WAV_EN` (or
`--ref-wav-en`) and the bridge in `MOTION_STUDIO_CLONE_EN_VENV` (default
`~/.cache/nghiep-motion-studio/clone-en-win`).

`<work dir>/render-day/DATE/` holds `status.txt` (START, CHECK, PEAK, DONE,
PAUSED, WINKILL, WARN, GAVE UP, FAILED, BLOCKED, DXG, ALL DONE), `memory.txt` (every reading),
`log.txt` (the output of the steps), `line-check-*.txt` and `done/` (the marks).
Exit codes: 0 done, 2 a step failed, 3 GPU opened, 4 bridge check failed, 5 bad
input, 6 another `render-day` is running, 7 short of memory. `--dry-run` prints the plan and starts
nothing.

### Line repairs (issue 159)

`motion-studio repair-lines DATE` (`just repair-lines DATE`) runs between
`--phase voice` and `--phase render`. It makes new takes of the lines that the
line checks mark `LISTEN` (or of `--lines KIND:SCENE/N ...`). Only a line of the
English clone (`clone-en`) can be repaired: the preset voices read a line the
same every time. Three actions:

1. **Make and score** (no option). It copies each original, then runs two steps
   behind the memory gate of `render-day`, with the same limits and `--quiet`:
   `repair-takes` speaks the line with seeds 1235, 1236, ... (the voice step
   uses 1234, or the scene's `voice_seed`, which is left out; same voice and
   temperature)
   and `repair-score` hears every take and the original with `large-v3-turbo` and `base`. No video line changes.
2. **`--install`** puts each chosen take under the file name of the cached line
   and forgets the finished render of that video, so `--phase render` joins the
   lines again. `--pick LINE=SEED` installs a take that a person chose by ear;
   later runs keep that choice.
   For each take it prints the sentence with its `[seed N]` mark, as it must stand
   in the talk file, and the line where it goes.
3. **`--undo`** puts the originals back (all, or `--lines`). A later `--install`
   leaves an undone line alone unless it is named.

A line gets 5 takes, and 15 when none is good; a line of up to 7 words gets 15
at once; `--takes N` sets the number. The voice gets the script text, or the text
given with `--say LINE=TEXT` or `--say-file FILE` (one `LINE = TEXT` per line),
for example with numbers and acronyms spelled out. The text is kept for the next
run; an empty one goes back to the script. The script itself does not change.

A take is **clean** when `large-v3-turbo` hears exactly the script (numbers
compared as words) and the audio has none of these: words heard twice; sound more
than 0.5 s before or after the heard words; more than 0.6 s of lead or 1 s of
tail (a longer tail of a take is cut to 0.35 s first); dead air; a pace outside
1.4-5 words/s (from 1 word/s under 4 words). The best clean take is chosen by
what `base` hears, then by the lowest and the mean word probability. It replaces
the original only when the original is not clean, or when `base` hears the script
in the take and not in the original. Else the line is reported as `KEEP` and left
alone. The models check words, not how a line sounds: a person listens before
`--install`.

The files are in `<work dir>/render-day/DATE/repairs/`: `original/`, `takes/`,
`repairs.txt` (the choice and every reading with its file), `state.json`,
`verdicts.json` and the `status.txt`, `memory.txt` and `log.txt` of the gate. A
rerun makes and scores only what is missing. A cached line is replaced by a
rename, so a stop leaves the old or the new file, never a part. A failed take is
passed over; three in a row end the step, and no line changes. The command shares
the lock of `render-day`. Do not run `narrate --force` after an install: it makes
every line again from its seed. Exit codes: those of `render-day`; 5 also for an
unknown line or one without a take to install. `--dry-run` works with all three
and changes nothing.

**`voice_seed` (issue 131).** An install lives only in the line cache of one job:
`--force` or a cleaned cache brings the first take back. A
scene's `voice_seed` keeps the choice in the script instead: an integer from 0 to
4294967295 that `narrate` uses in place of the engine's seed for that scene, also
in the hash of the line's file name. The other scenes keep their files, and a
file without the field has the same names as before. The two fit together so:

- `repair-lines` finds the seed; written as `voice_seed`, it makes that take
  again, without the cut of a long tail. This needs the script's own text (a take
  made with `--say` stays an install) and the same device: listen once more when
  the line was made on another one.
- Setting or changing the field gives the line a new file name, so it drops an
  installed take of that line, and `repair-lines` leaves the old choice alone
  ("voiced again since").
- After such a change the voice step must run. The `scenes` step carries a
  scene's audio over only when its text and `voice_seed` are unchanged, and stops
  a run that starts after voice (`--from render`) with the scenes to retake.
  `narrate` saves nothing when the field changed while it ran.
- A `--stand-in` narrator ignores the field: it was chosen for the clone.
- Write it in the scenes file the topic names. The `scenes` step of a run
  replaces the job's own copy. `lesson` and `explainer` build theirs from the
  lesson or talk: write the mark below there.

**`[seed N]` in a talk or lesson file (issue 163).** The mark stands right after a
spoken sentence, and the build writes `"voice_seed": N` to the scene that says it:

```text
Host: We count 12 numbers. [seed 1237] Their sum is 66. [seed 1240] [pause 2]
```

- **What it applies to.** One mark, one sentence: the one before it, not the whole
  `Host:` line. The build makes one scene per sentence, and `voice_seed` belongs to
  a scene, so the take `KIND:SCENE/0` of `repair-lines` is that sentence. In the rare
  scene that `narrate` splits again (`/0`, `/1`, for example after a sentence that
  ends in bold), all its lines get the seed and are made again.
- **Never spoken or shown.** The mark is removed before the text is used, so the voice,
  subtitles, screen, description, fact check and its `Narration:` hash are those of
  the file without it. Only the cache key of that scene's lines changes. The build
  refuses, with the line number, a mark it cannot read, one inside a sentence, two in
  a row, one after the `[pause N]`, and one in a heading, header, `Short:` or
  directive. A file without a mark builds the same scenes.json as before.
- **Preset voices.** Kokoro takes no seed. A mark on a `Lan:` or `Minh:` line of a
  talk is refused with the talk line and the voice. The check of scenes.json would
  refuse it too, but it names only the scene's number, not the line to correct.
- **Lessons.** Every line of a lesson is read by Lan or Minh, so today **no lesson
  can use a seed**: the build reads the mark and refuses it with the lesson line. It
  works as soon as `ENGINES` in `lesson.py` gives a character an engine that takes a
  seed. A lesson says a sentence more than once, so the seed goes to every scene in
  which that character says exactly this sentence at normal speed (Listen and Listen
  again; the answer and its repeat). The slow lines and the shadowing phrases have
  another voice or text and keep their own take. The mark can follow a sentence of
  the script, an answer, the cue card, the writing prompt or the essay. An `Open:`
  line, a word's example, a question (inside its quotes or bold) and the `**Scene:**`
  line are one scene each: the mark goes at the end. A word itself (both characters
  say it) and the builder's own lines take no mark.
- **After an install.** `repair-lines --install` prints the text to write. The edit
  changes the script, so run `--phase voice` again: the line is made once more from
  its seed; listen to it. For a take made with `--say` it says that the seed alone
  does not bring the take back, because a rebuild speaks the talk's own words: leave
  the mark out and install the take again after a rebuild that made the line again.
  The same holds for two takes in one scene with different seeds: no single mark keeps both, and one note says so.

## Work dir and disk (issue 22)

The laptop has about 30 GB free on each Windows drive, and the WSL disk lives
on one of them. A 15-minute 1080p video with its intermediates is roughly
0.3-1 GB, so renders go to one work dir with a size cap and are deleted after
upload.

**Layout.** The work dir is `$MOTION_STUDIO_WORK_DIR`, else
`~/.cache/nghiep-motion-studio/work` (outside every checkout; `/`, the home
folder and its parents are refused). Each video is a *job* folder named like
its outputs (the folder of `scenes.json`, else the file's stem):

```
<work dir>/<job>/
  .motion-studio-job          marker and lock (only folders with it are ever cleaned)
  <job>.<lang>.mp4            render, plus .timeline.json, .lines.json, .srt,
                              .burned.mp4, .drift.json, .gate.json
  visuals/                    generated-clip cache
  shorts/                     Shorts (step 7): <job>-<n>.<lang>.mp4 and .srt, <job>.<lang>.shorts.json
  .render-*/  .burn-*/        temporary folders of a running render or burn
  shorts/.shorts-*/           temporary folder of a running Shorts cut
  upload.json                 the upload record (written by the upload step, issue 12)
```

`render` without `-o` writes there; `-o <folder>` still renders anywhere
else (that folder gets the same layout but no cap and no cleanup).
Narration audio (`narrate`) stays next to `scenes.json` under `audio/`,
since scenes.json paths are relative to its folder.

**Size cap.** `$MOTION_STUDIO_WORK_CAP_GB`, default 10 GB (10^9 bytes). Before
and after each render (and `visuals` build), and on `motion-studio clean
--cap` (`just prune`), the oldest jobs (newest file time) are stripped until
the work dir fits. A job is never touched while a render holds it: `render`
holds a shared `flock` on the marker, and cleanup takes an exclusive lock
without waiting and skips a job it cannot lock (so the job being rendered
right now is safe, in this process or another). A job over the cap on its own
gives a `WARN` line.

**What is kept.** Stripping a job (by the cap or after upload) deletes every
file except: `upload.json`, `scenes.json`, `factcheck.md`, `script.md` (or `.txt`, `.json`), every
`.staged.json` (so `finish-upload` can run again), every `.srt` and the marker. Folders left empty are removed. A symbolic link is
removed, never followed, so nothing outside the job is deleted. A stripped job
can be rendered again from its scenes.json.

**After upload.** The upload step (issue 12) writes `<job>/upload.json` and
then runs `motion-studio clean --after-upload <job>/upload.json` (`just
clean-uploaded <record>`):

```json
{
  "version": 1,
  "status": "uploaded",
  "job": "rag",
  "files": [
    {"path": "rag.en.mp4", "remote_id": "<id the platform returned>"},
    {"path": "shorts/rag-1.en.mp4", "remote_id": "<id>"}
  ]
}
```

It refuses, and deletes nothing, unless: the record is a regular file in a
job folder directly inside the work dir; `version` is 1, `status` is
`uploaded` and `job` is that folder's name; every entry has a relative `path`
inside the job and a non-empty `remote_id`; every named file exists (first
clean only); every finished video in the job (top-level `*.mp4`, `shorts/**/
*.mp4`) is named, or is the `.burned.mp4` or clean twin of a named one; and no
render holds the job. Then the job is stripped and a `cleaned` entry (time,
bytes freed, files deleted, cloud copies) is added to the record. Running it
again is harmless.

**Optional cloud copy (off by default).** With `--copy-to REMOTE:PATH` or
`$MOTION_STUDIO_CLOUD_COPY` (for example `gdrive:motion-studio`, a Google
Drive remote set up with `rclone config`, free tier), the master videos
(top-level `<job>.<lang>.mp4`, not the burned copies) are copied first with
`rclone copyto --checksum` to `<remote>/<job>/<name>`; rclone checks size and,
where the remote supports it, the hash. Any copy failure, or a missing
rclone, stops the cleanup before anything is deleted. `$MOTION_STUDIO_RCLONE`
names the rclone binary (tests use a fake). No remote is configured in the
repository.

**`just disk`** (`motion-studio disk`) prints the work dir size against the
cap, each job's size and last use, and the free space on the Windows drive
that holds the WSL disk. The drive comes from `$MOTION_STUDIO_HOST_DRIVE`
(for example `/mnt/d`), else from this distro's `BasePath` in the Windows
registry (`reg.exe query HKCU\...\Lxss /s`, read-only), else `/mnt/c`.

The WSL disk file grows as files are written and does not shrink by itself
when they are deleted: deleted space is reused inside it, so the cap bounds
its growth, but it hands no space back to Windows unless sparse mode is on
(`wsl --manage <distro> --set-sparse true`) or the disk is compacted.

## Shorts (issue 11)

Each long video gives up to three Shorts. `motion-studio shorts
<name>.<lang>.mp4 [--scenes scenes.json]` (or `just shorts <video> --scenes
<scenes.json>`) reads the clean render with its `.timeline.json` and
`.lines.json` (else its `.srt`) and writes into the job folder:

```
<job>/shorts/<job>-<n>.<lang>.mp4     n = 1..3, in video order
<job>/shorts/<job>-<n>.<lang>.srt     the cues of that clip, on its own clock
<job>/shorts/<job>.<lang>.shorts.json windows, marks, chapter, cue count and loudness of each clip
```

`clean --after-upload` treats these mp4s like the main videos (see "Work dir
and disk"), and a new cut first removes the clips of an earlier one.

**Where a clip may start and end.** Candidates are every scene boundary of
the timeline (a *chapter mark* where the scene's `chapter` differs from the
one before it, so chapters come from `scenes.json`; no new field is needed),
the start and end of the video, and every gap between two narration lines
where the first line ends a sentence (`.`, `!`, `?`, `…`). Each candidate is
moved into the silence around it, read from the video's audio in 10 ms energy
frames (as for subtitles): a clip starts 0.25 s before the first word after
the pause and ends 0.6 s after the last word before it, on whole frames. A
candidate with no pause of at least 0.1 s within 0.5 s is dropped, so a clip
never cuts a word. Without `--scenes` (and no `scenes.json` next to the
video) every scene start still counts, but there are no chapter marks or
titles.

**Which windows.** Every pair of marks 45-60 s apart is a window. The chosen
set never overlaps and holds as many windows as fit, up to `--count` (3);
among sets of that size it has the most windows with a Short of their own,
then the best marks: a window scores 10 x its start mark (chapter 3, scene 2,
sentence 1) + 3 x its end mark (chapter or end of video 3, scene 2, sentence
1), plus a little for length (at most 40), and a window with its own Short
adds count x 40 + 1, more than the marks of any set. A window's Short is the
`short_title` and `short_vi` stage-upload gives its clip (of the scene the
window starts in, else of the scene that starts its chapter; issue 133); it
counts only with both, and each title counts once per set, wherever its
windows are (two windows in one long chapter, or two chapters with the same
`short_title`, find the same Short). Repeated titles are allowed in the
scenes: the choice then prefers a set with other titles (issue 137). Between
equal sets, the one whose last window ends first wins. Short titles are required when the scenes give a
`short_title` in any language, the job is an explainer (`<job>/explainer/
topic.json`, or `short_titles: true` in the topic file, which the explainer
writes and the pipeline passes on as `--require-short-titles`), or that flag
is given. Then a chosen window with no `short_title` in the video's
language, no `short_vi`, or the same title as another window is printed with
its chapter, with the chapters that have a whole Short line; nothing is cut
(an earlier cut stays) and the command exits 1, unless `--allow-untitled`
(then a NOTE; stage-upload still needs `--allow-thin-description`). Without
any `short_title` (lessons) the Shorts are cut as before, with a NOTE. When fewer windows
fit (a video under about 2.5 minutes), the ones found are cut, the command
prints `FAIL only N of 3 Shorts windows ...` and exits 1: nothing is padded
or looped. `--dry-run` prints the windows, each with its `short_title` and
whether it has a `short_vi`, without cutting, and prints every failure (no
Short of their own, too few windows) before it exits 1.

**Picture.** 1080x1920 (9:16) on the theme's background (`--theme`, else the
file's theme, else light). The 16:9 frame is scaled to the full width (1072
px plus a 4 px outline in the theme's border colour), not cropped, so
diagrams and code stay whole; its top is at 29 % of the height. The chapter
title of the window's start (80 px, two rows of at most 22 characters) sits
above it, and the subtitles below it: bold 64 px text, at most two rows of
20 characters, on the theme's subtitle box, side margins of 12 % of the width.
Everything stays out of the top 15 % and the bottom 25 %, where the Shorts
player draws its own title, buttons and progress bar. Cues are rebuilt from
the narration lines whose middle lies in the window, moved to the clip's
clock and trimmed to the speech in the clip's audio, then drawn by libass from
an ASS file at the frame's own resolution.

**Sound.** The window's audio is cut sample-exact (48 kHz stereo) and goes
through the same two-pass `loudnorm` as a render (`render.normalize_mix`), so
every clip lands on -14 LUFS with its true peak under -1 dBTP, whatever the
loudness of that part of the long video. The encoded clip goes through the
render's safety net (Loudness, step 6, `render.fit_encoded_peak`; issue 139:
a clip measured -2.0 dBTP out of `loudnorm` and -0.79 dBTP after the AAC
encode): if its true peak is above -1.2 dBTP, the window's audio is
normalised again with a lower TP target and the clip is encoded again, at most
2 passes. The clip's `loudness` in the report records `peak_passes`, the final
`target_true_peak_dbtp`, `encoded_tp` and `encoded_ok`. The finished clip is measured again
with the gate's analysis; a clip outside the gate's tolerance (+/- 1 LU) is a
`FAIL` line and exit 1. Video and audio have the same length (whole frames,
checked after encoding).

Checked on 2026-11-25 with a 147.6 s mock-narrated render (12 title-card
scenes, chapters every three scenes, 1920x1080): three clips of 47.2, 47.4 and
48.8 s, each 1080x1920 with audio, at -14.07, -14.01 and -14.03 LUFS and a
true peak of -12.0 to -12.4 dBTP.

## Thumbnails (issue 109)

`motion-studio thumbnail --line1 "0.86" --line2 "is not 86%" --out X.png` (or `just thumbnail ...`) draws the picture
YouTube shows for a long video (without one it picks a frame). The tool is `src/motion_studio/thumbnail.py`: one SVG, rasterised by ffmpeg's librsvg
decoder on the CPU. It uses no model, no browser and no new dependency.

- **Output.** 1280x720 (16:9), PNG or JPEG by the ending of `--out`, under 2,000,000 bytes.
- **Text.** Two lines, at most 22 characters each. The ink of each line is measured in the font that draws it and
  scaled to the line's box. A long line is condensed to 78 % of its width at most, and breaks into two rows when that
  makes the type at least 15 % larger. Type under 84 px (11 px when YouTube shows the picture 168 px wide) is refused
  with the line's name. `--accent 1|2` picks the line in the accent colour.
- **From the script.** `--from FILE` (a `.talk.md` or `.lesson.md`) reads the two lines from the comment
  `<!-- Thumbnail: "line 1" / "line 2" -->` instead of `--line1` and `--line2`. A missing, second or malformed comment and a
  line over 22 characters are refused. A test reads every dated script in `samples/`; from 2027-01-04 each needs the comment.
- **Styles.** `night` (dark blue, amber), `poster` (yellow, a red disc, a black slab), `desk` (mint wall, indigo desk)
  and `window` (orange, monospaced type in a dark window). They differ in colours, composition, the character's side
  and type. Without `--style` the text picks one, always the same for the same text; pass another one when the last
  videos had it.
- **Corner.** YouTube prints the length of the video in the bottom right corner. No style draws text or a character in
  the last 240 x 120 px; a test checks the pixels.
- **Character.** `--host` takes any character whose `places` include `thumbnail`, `--pose` a pose of its set (default:
  the pose for the intent of the text, as in the videos; the characters without a set have the pose `still`).
  `samples/characters/hosts/cutouts.json` holds the outline of each picture as an SVG path, traced once on the CPU
  (OpenCV GrabCut with hand-placed hints). The white sticker edge is that outline with a stroke. Each outline names the
  sha256 of its picture: a pose that is drawn again must be traced again, and until then it is refused.
- **Upload.** `stage-upload --thumbnail X.png` checks the file (type by content, size, dimensions), puts it on the
  draft release and names it in the `thumbnail` field of the long video's item. lab-to-prod sets it with
  `thumbnails.set` after the upload. Shorts get none. Without the flag `stage-upload` refuses the
  long video (issue 167), also in a `--dry-run`, and prints the `thumbnail` command for it, with the script it finds
  through the job's `factcheck.origin.json`. `--no-thumbnail` stages without one on purpose and prints a NOTE; the two
  flags together are refused. `render-day` ends before the staging and `upload-day` takes only staged jobs, so neither
  needs the picture.

Before an upload, look at the picture at full size and at 168 px.

## Upload to YouTube (issue 12)

Uploads are automatic but stay private until Nghiep approves the weekly
batch. The YouTube secrets live only in lab-to-prod (GitHub Secrets), so the
upload runs there, in GitHub Actions; this repository never holds or reads a
token. Three steps:

1. **Stage** (`motion-studio stage-upload <job>.<lang>.mp4 --scenes
   scenes.json --publish-at 2026-12-01T19:00:00+07:00 --thumbnail X.png
   [--shorts] [--tags a,b] [--description-file f]`, or `just stage-upload`). It refuses, and
   calls nothing, unless the video is the clean `<job>.<lang>.mp4` in its job
   folder and its `.gate.json` names it, is newer than it, says `ok`, lists
   all five checks as passed and used the default limits
   (`--allow-gate-limits` is for a test upload only). A refusal ends with the
   exact `gate` command to run. The publish time needs
   a UTC offset and must be in the future. Then it builds the metadata:
   - title: `title` of scenes.json in that language (at most 100 characters,
     no `<` or `>`);
   - description: the channel template (docs/youtube-description-template.md)
     built from the `youtube` block of scenes.json (the topic file's block wins
     field by field): the hook, "In this video", "Tiếng Việt", `Chapters` with
     one `M:SS Name` line per chapter, "Links", "Sources", "Credits" (the voice
     model of the voices that read the scenes, unless a credit names one) and
     "Playlist: <title>" (at most 5,000 bytes, no `<` or `>`). Without the hook,
     the Vietnamese block or the Links/Sources block it refuses, and calls
     nothing, unless `--allow-thin-description` (the title then stands in for
     the hook); missing bullets fall back to the chapter names with a NOTE.
     `--description-file` text replaces the built description (the chapters
     follow it). There is no "made with AI" paragraph (decided 2026-12-11) and
     no other AI label (decided 2026-12-23, see "No AI label"). Chapters start
     where the scene's `chapter` changes (as for Shorts), in whole seconds from the render's
     `.timeline.json`; the first starts at 0:00 (the video title when the
     first scene has no chapter). YouTube shows chapters only when there are
     at least 3 and each is at least 10 s long, so anything else is refused;
   - tags (at most 500 characters), language (`defaultLanguage` and
     `defaultAudioLanguage`), `publish_at`, and `synthetic_media: false`
     (YouTube's "AI use" setting off, decided 2026-12-23; see "No AI label").
   With `--shorts`, each clip of the video's Shorts report (all clips found
   and inside the loudness targets, newer than the video) is an item too:
   title `<short_title> #Shorts` (the `short_title` of the scene the clip
   starts in, else of the scene that starts its chapter), the Short layout
   (one sentence: `short_line`, else the narration of the clip's first
   scene, else its subtitles up to the first sentence end, with a NOTE; "Full video:" with
   the long video's link when `--video-id` or the job's `upload.json` knows
   it; the playlist; "Tiếng Việt:" `short_vi`), its own SRT, public
   `--shorts-every-days` (1) x n days after the video. A clip without its
   `short_title` or `short_vi` is refused unless `--allow-thin-description`
   (the chapter name stands in for the title, but never a bare "Intro" or
   "Recap": then the first words of the clip's first scene). A title over 70
   characters with " #Shorts" gets a NOTE.
   Every item (the video and its Shorts) carries the same `playlist` block
   `{title, description, privacy}`: `--playlist <title>` (a preset's title
   keeps that preset's description), else the `playlist` preset named by the
   topic file (`--topic`), else the preset of the video's language in
   voices.json (`playlists.by_language`: EN `Process Simulation Lab — Python
   from scratch`, VI `Mô phỏng quá trình hoá học bằng Python`). The preset
   `english-for-engineers` (`English for engineers — learn with me`) is for
   the lesson videos. lab-to-prod finds the playlist by exact title among the
   channel's playlists, creates it when missing (public by default), and adds
   each video once.
   With `--thumbnail X.png`, the picture is an asset too and the long video's item has
   `"thumbnail": "X.png"`; without it staging is refused unless `--no-thumbnail` (see "Thumbnails").
   The mp4s, SRTs and `manifest.json` go up as assets of the **draft**
   release `yt-<job>-<lang>` of lab-to-prod (`gh release create --draft`,
   `gh release upload --clobber`; manifest last). Draft releases and their
   assets are visible only to people with push access; a release that is not
   a draft, or a draft that already holds a `result.json` (an upload has
   started), is refused. The job holds its render lock meanwhile, so the cap
   cannot delete the files. `<job>/<job>.<lang>.staged.json` records the
   repository, the tag and the manifest. `--dry-run` prints the manifest and
   calls nothing.
   **The day's upload count (issue 125).** The channel takes about ten
   uploads a day, and the day starts at midnight Pacific time; lab-to-prod's
   `publish/youtube_dispatch.py` refuses a dispatch past that. Before anything
   goes up, `stage-upload` counts with the same rule (read-only `gh run list`,
   `gh run download`, `gh api`): the videos uploaded on the current Pacific day
   (`uploaded_at` in the `result.json` of the day's youtube-upload runs, plus
   the `youtube` records in `published.json` on lab-to-prod's `publish-state`
   branch, each video id once), plus the batches staged in the work dir on the
   same Pacific day that have no upload record yet (a batch whose result is
   among today's counts once, as uploaded; the batch being staged again does
   not count twice; an older unfinished batch and a batch staged with
   `--no-daily-count`, whose record says `"daily_count": false`, do not
   count), plus this batch (the video and each Short are one upload each). It prints
   `uploads on <day> (Pacific): N done + W staged and waiting + B in this
   batch = T of 10; the count resets at midnight Pacific time (<reset in the
   offset of --publish-at>, in H h MM min)`, and past 10 (`--daily-limit`) it
   refuses, stages nothing and names the waiting batches. A batch that goes up
   after the reset is staged with `--no-daily-count` (the dispatch counts
   again). When `gh run list` fails, staging is refused (fail closed) with a
   message that names `--no-daily-count` and says the dispatch counts again.
   When `published.json` cannot be read, or a run's artifacts cannot be
   downloaded for another reason than having none (gh: "no valid artifacts"),
   a NOTE says what is not counted and the count line says it may be low.
   Videos uploaded by hand in Studio are not seen. `--dry-run` does not count.
2. **Upload**, after Nghiep approves the batch: the orchestrator runs
   lab-to-prod's `youtube-upload` workflow with the tag (`live=true`; without
   it the workflow is a dry run). It uploads every item as **private** with
   `publishAt` (YouTube makes it public then), adds the SRT as captions,
   logs the quota of every call, keeps `result.json` (video ids) on the draft
   so a re-run skips what is up, saves it as the artifact
   `youtube-upload-<tag>` and deletes the draft only when every item is up
   and right on YouTube: it reads every item back (the live check) and writes
   the outcome as `live_check` into `result.json`. A failed check turns the
   run red and normally keeps the draft, although every video is up
   (`"complete": true`).
   The daily scheduled run (or a dispatch without a tag) drains the queue of
   staged drafts: its title is `youtube upload live queue` and its artifact
   `youtube-upload-queue` holds `<tag>/result.json` for every batch.
   Details: lab-to-prod `publish/README.md`.
3. **Finish** (`motion-studio finish-upload <job>/<job>.<lang>.staged.json`,
   or `just finish-upload`). It reads `result.json` from the newest live run
   that has it (`gh run list`, `gh run download`): a tag run
   (`youtube upload live <tag>`, artifact `youtube-upload-<tag>`; one that is
   not green counts only when its result is complete, else the search goes
   on), or a queue run of any conclusion whose `youtube-upload-queue` holds a
   complete `<tag>/result.json` (another batch can turn a queue run red). A
   result whose items all have an `uploaded_at` older than the record's
   `staged_at` belongs to an earlier staging under the same tag and is
   ignored (`--run` refuses it), with 15 minutes of allowance for the clocks
   of the two machines; an item without a time counts as new. At most the 30
   newest queue runs are opened. When gh cannot download an artifact for
   another reason than the run having none, it stops instead of calling the
   batch not uploaded. `--run ID` reads that run, a tag run or a
   queue run; `--result FILE` reads a file. It checks that the result is
   complete and matches the staged items, and writes `<job>/upload.json` in
   the format of "Work dir and disk", with `platform`, `url`, `publish_at`,
   `captions`, `release` and `uploaded_at` on each file. An earlier record of the job is
   merged (the English and Vietnamese videos are uploaded one after the
   other). Then it runs `clean --after-upload`, but only once every finished
   video of the job is in the record; until then it says which videos wait
   and deletes nothing. When the size cap already deleted the videos, or an
   earlier run cleaned the job, a NOTE says so. `--no-clean` writes the record only.

   **Live check.** The `live_check` block of the result is copied as it is to
   `live_check.<tag>` at the top level of `upload.json`, so the batches of one
   job stay apart; `version` stays 1 and `files` is unchanged, so readers of
   the record are not affected. The command prints one line for the batch
   (`passed`, `failed`, `waiting`, `not_checked`, or that the result has none)
   and one for each item with problems or warnings. Running it again after a
   later run replaces the block and the file entries. The recorded block stays
   when the result has none, and a `failed` one also when the later run is
   only `not_checked` (with a NOTE), as long as the videos are the same.
   Exit codes: 0 recorded (a check that is `waiting`,
   `not_checked` or missing is a NOTE), 1 nothing recorded or the cleanup
   refused, 3 recorded and cleaned as usual, but the live check failed.

   **Cleanup after a failed check: as usual.** The correction needs no local
   video: titles, descriptions, playlists and times are changed on YouTube
   (`youtube-metadata` in lab-to-prod, or Studio). A refused thumbnail comes
   from the draft release (`gh release download <tag>`), which normally stays,
   with the mp4, the SRT and the thumbnail, until the check passes. It is gone
   when lab-to-prod could not keep `result.json` on it, or when the author
   deleted it; then draw the thumbnail again (`motion-studio thumbnail`). The
   staging record survives the cleanup for the next `finish-upload`.

   **Draft gone.** Without the draft no run checks the batch again, so the
   recorded check stays `failed`. Do not stage the batch again: its videos
   would go up twice. Correct the video, look at it on YouTube, then record
   that by hand: download the run's artifact (`gh run download <run> --name
   youtube-upload-<tag>`, or `youtube-upload-queue` with
   `<tag>/result.json`; kept 30 days), set `status` to `passed` in its
   `live_check` block and in the corrected items, empty their `problems`, and
   run `motion-studio finish-upload <staged> --result <file>`.

Every `gh` call goes through one wrapper (`$MOTION_STUDIO_GH` names the
binary), so the tests use a fake gh. `$MOTION_STUDIO_RELEASE_REPO` (or
`--repo`) changes the repository, `nghiep-pham-ecosys/lab-to-prod` by default.

### One day's set (issue 143)

`motion-studio upload-day DATE` (`just upload-day DATE`) replaces the
upload script written for each day. Its jobs are the job folders in the work
dir whose name carries the date as a whole word (`en-2026-12-25-...`) and
that hold `<job>.<lang>.staged.json` (`--lang`, default `en`), earliest
publish time first; a job of the date without one is named in a NOTE. For
each job, one at a time:

- **Skip** when `<job>/upload.json` names the staged tag (`release`), so a
  rerun never dispatches a finished batch again. A job staged again under the
  same tag after that upload (`uploaded_at` older than `staged_at`, as for
  `finish-upload`) is not skipped.
- **Auto** (default): read the runs as `finish-upload` does (read-only `gh run
  list`, `gh run download`). A complete result means a live run (the daily
  queue or an earlier dispatch) uploaded the batch: only `finish-upload`
  runs. No live run with a complete result (`NoUploadYet`) means it is not
  up: dispatch first. A dispatch of a half-uploaded batch is safe, since the
  workflow skips what `result.json` on the draft lists. When gh fails or a
  result cannot be read, it stops (exit 4) and dispatches nothing.
  `--finish-only` never dispatches. `--dispatch` dispatches also when gh
  cannot tell, but not a batch known to have a complete result.
- **Dispatch**: lab-to-prod's guarded helper, run in the lab-to-prod checkout
  (`--lab-to-prod`, else `$MOTION_STUDIO_LAB_TO_PROD`, else the sibling of
  this checkout, else `~/projects/nghiep-pham-ecosys/projects/lab-to-prod`)
  as `mise exec -- uv run -q --with-requirements tools/requirements.txt
  python -m publish.youtube_dispatch --tag <tag> --live --go`
  (`$MOTION_STUDIO_MISE` names mise). It refuses while another upload run is
  busy and past the daily limit, and watches the run to its end. When it
  ends non-zero, the runs are read again: with a complete result only the live
  check failed, so the day goes on; a refused dispatch or an incomplete upload
  stops it (exit 1), and so does a result that cannot be read (exit 4).
- **Finish**: `motion-studio finish-upload <staged>`; it must leave an upload
  record that names the tag. Its exit 3 (live check failed) does not stop the
  day.

Then `pending-cleanup` runs, and the summary names each job of the date whose
recorded live check failed (exit 3) or has not passed yet (a NOTE). A rerun
names them again, without a dispatch, until `finish-upload <staged>` has
recorded a later check. Every command runs without `GH_TOKEN` or
`GITHUB_TOKEN`, so gh uses its stored login. The first failure stops the run:
exit 1 a dispatch, 2 a finish-upload, 3 all uploaded but a live check failed
(at the end, nothing is skipped), 4 cannot tell, 5 bad input (date, no
staged job, bad staging record, no lab-to-prod), 6 pending-cleanup.
`--dry-run` prints the plan and runs and asks nothing. It takes no
heavy-job lock.

## Quality checks per step

1. Script: `motion-studio validate` passes; every scene has narration in every
   declared language; length matches
   the target runtime (about 150 words per minute); factual claims reviewed by
   Nghiep.
2. Images: one per scene; resolution 1920x1080; spot-check character
   consistency on a contact sheet.
3. Voice: no clipped audio; per-scene duration recorded; loudness normalised
   (target -14 LUFS for the final mix, done by `render`, see "Loudness").
4. Assembly: 1920x1080, H.264 yuv420p, AAC 48 kHz stereo; audio/subtitle drift
   under 200 ms; no black frames; chapters match scene boundaries; output
   plays in a standard player. The render tests check resolution, codecs,
   frame count and audio/video end alignment.
5. Extras: thumbnail readable at small size (168 px wide; `motion-studio thumbnail` refuses smaller type); description lists chapters.

## Link to lab-to-prod

Each video also yields a blog post and a short post, generated from the same
`scenes.json`. Nghiep reviews both, and the video, before anything goes to
YouTube. The pipeline never publishes by itself: it stages a draft release,
and the upload (private, scheduled) runs only when the batch is approved
(see "Upload to YouTube").

## Cost and constraints

- Free tools first. If a paid API or image service is needed, state the
  estimated monthly cost and stop for Nghiep's yes.
- No publishing from automation.
- No material from any employer or client.
- Rendered output stays out of git (add to `.gitignore`); at most a small
  preview may be committed.

## First trial: 2-3 minute RAG dialogue

Plan (tracked in issue 2):

1. Hand-write or generate a `scenes.json` of about 400 words: two characters
   discuss what RAG is, retrieval, then generation.
2. Voices: Kokoro running locally, two voices.
3. Images: 6-10 original scenes drawn with SVG/code: two robot characters
   and simple diagrams.
4. Assembly with ffmpeg first (fewer dependencies), subtitles per sentence.
5. One command renders the MP4 locally.

Success: Nghiep can watch the clip and judge voice, visuals and pacing before
any long video is made.

## Tool choices and reasons

- **Kokoro (local)**: free, runs offline, Apache-2.0 licence, so the voice is
  safe to publish later. edge-tts is not used: it needs network access and is
  an unofficial client of an online service.
- **SVG/code scenes first**: free, consistent from scene to scene, and
  renderable in CI. A local image model may come later if the machine has a
  GPU; a paid image service only after a cost estimate and Nghiep's yes.
- **ffmpeg for assembly**: enough for title cards, Ken Burns, clips and
  subtitles, and it runs in CI. Animated diagrams and code come from Manim as
  clips that ffmpeg places like any other visual, so no second assembly tool
  is needed.
- **Manim for animated code, not Motion Canvas**: Motion Canvas renders
  through its browser editor and needs a Node project per video, which is too
  heavy for an unattended pipeline and for CI. Manim's `Code` mobject gives
  syntax colours, line-by-line writing and highlights from one Python tool
  that the diagrams already use.
- **Diagrams from data**: the script step (an LLM) writes nodes and edges as
  JSON, not Python, so a generated video never runs generated code.
- **VHS for terminal recordings**: a `.tape` file is a readable, reviewable
  script of keystrokes, and the recording is reproducible.
- **One `scenes.json` for every language**: one file drives the EN and VI
  videos, the blog post and the short post, and is easy to review and diff.

## Decisions (Nghiep, 2026-11-13)

- Character style: **robots first** (two original robot characters).
- Scene images: **SVG/code drawn**, no image model for the trial.
- Voice: **Kokoro, local**; edge-tts is not used.

## Decisions (Nghiep, 2026-11-25)

- Target: 3-5 videos a week, 10-20 minutes each, English and Vietnamese,
  fully automated with a TTS voice and more illustrations.
- One `scenes.json` per video, shared by EN and VI.
- Voice: Kokoro for English; a local Vietnamese TTS model for Vietnamese.
- Visuals: Manim, Motion Canvas and VHS clips plus SVG/code-drawn images.
  (Built in issue 8 with Manim for animated code instead of Motion Canvas;
  see "Tool choices and reasons".)
- Assembly: ffmpeg (Remotion is dropped).

## Decisions (2026-11-25, voice step)

- Vietnamese TTS: VieNeu-TTS v3 Turbo, the only local Vietnamese model found
  whose licence and model card allow a monetised channel. F5-TTS, viXTTS, MMS
  and the other options checked are non-commercial (see `docs/voices.md`).
- The cloned voice is made from a local reference clip of the author's own
  voice; the clip stays outside the repo. The final VI voice is chosen by ear
  on the comparison page.
- No AI label (decided 2026-12-23, replaces the disclosure rule of 2026-12-11). See "No AI label" below.

## No AI label (Nghiep, 2026-12-23)

Issue 145. New renders and uploads carry no AI label anywhere:

- no chip or badge on screen ("AI voice", "Made with AI", "Giọng AI", "Làm bằng AI"): the lesson and explainer
  builders set no `label` or `badge`; the renderers keep them as optional generic chips;
- no spoken line about AI voices or a voice "cloned by AI" (lesson intro and recap, the `draft_talk` template, the
  talk files from 2026-12-26 on; a test scans them);
- no AI wording in descriptions, playlist descriptions (`PLAYLISTS` in `explainer.py`, `voices.json`) or the
  mp4 and m4a comment tags;
- YouTube's "AI use" (altered or synthetic content) setting off: `synthetic_media: false` on every upload item
  (`publish.SYNTHETIC_MEDIA`).

Why the setting may be off: YouTube Help, "Disclosing use of GenAI content" (answer 14328491, read 2026-12-23),
lists "Cloning one's own voice to create voice overs or dubs" and non-realistic animated content ("Using an
AI-generated or altered animation of a missile in a fully animated video") under "Examples of content creators
don't have to disclose". The lessons and explainers are cartoon characters with preset voices or the owner's own
cloned voice. The same page puts "AI generated music" on the must-disclose list: no pipeline here makes music
(checked 2026-12-23), so a video that ever carries AI-generated music sets the flag for that video. The Credits line
of a description still names the voice model and its licence (`ytcopy.VOICE_MODELS`); that is a licence credit,
not a label. Videos rendered or uploaded before the decision keep what they were made with.

## Decisions (2026-11-25, issue 17)

- English clone: Chatterbox (Resemble AI), MIT code and weights, local, with
  its Perth watermark on every line. XTTS-v2 and F5-TTS are non-commercial;
  OpenVoice V2 stays the fallback (see `docs/voices.md`). Two models are
  offered (`clone`: Turbo, `clone-standard`); Nghiep picks by ear before the
  English clone is used in a video.
- Chatterbox runs in its own venv and, from the other commands, as a worker
  process, because its pinned libraries clash with the Kokoro and VieNeu venv.

## Subtitles (issue 9)

`render` writes `<name>.<lang>.srt` from the narration timing by default
(`--subtitles none|srt|burn`); `burn` also writes `<name>.<lang>.burned.mp4`
with the text drawn in by libass on a translucent box in the theme's
subtitle colours (portrait frames get larger text, 20 characters per row,
placed above the Shorts buttons; `subtitles --burn` takes the theme from
`--theme` or `--scenes`, else light). No model is needed:
each narration line is trimmed to the speech in the rendered audio (10 ms
energy frames) and a long line is split at its nearest real pause.
`motion-studio subtitles <video> [--burn] [--align --scenes scenes.json]
[--check-drift]` rebuilds the SRT, aligns lines with faster-whisper when no
timing exists, or measures drift (`just drift <video>`).

Drift is the systematic offset between cue starts and faster-whisper word
starts. The gate: median offset, mean absolute offset and first-to-second
half change each at most 200 ms, and the 90th percentile at most 350 ms, so
one scene that is consistently off still fails. Single words can be off by up
to about 300 ms in Whisper itself: on the sample, the two worst English cues
(a breath before "then", the acronym "ffmpeg") start exactly where the audio
energy rises from silence, and large-v3-turbo puts those words in the same
wrong place. Whisper runs with Silero VAD and 30 ms padding; with the default
400 ms padding, word starts come out up to 0.5 s early.

Measured on 2026-11-25. The sample is the narration of
`samples/three-scenes` and `samples/visuals` (7 scenes) as title-card
scenes, narrated with `just narrate <file> en kokoro af_heart` and
`just narrate <file> vi vieneu "Trúc Ly"`, rendered at 1280x720, then
`just drift <video>` per language:

| Model | EN median / mean abs / p90 / max | VI median / mean abs / p90 / max | Gate | Time for 45 s audio (CPU int8) |
|-------|----------------------------------|----------------------------------|------|-------------------------------|
| tiny | 100 / 120 / 390 / 390 ms | 100 / 113 / 210 / 210 ms | fails (EN p90) | 2.4 s |
| base (default) | 10 / 70 / 230 / 230 ms | 25 / 43 / 90 / 90 ms | passes | 3.1 s |

After a pause, faster-whisper often starts the next word where the speech
before the pause ended, so a word "starts" inside the silence (seen on the
CSTR pilot: 1.0-1.5 s early after the 1.2 s gaps between Kokoro sentences). The
recogniser therefore moves a word with less than half of its 10 ms frames
voiced to the next speech onset, when that comes before the next recognised
word (`subtitles.snap_to_speech`); every other word keeps Whisper's time.

`base` is the smallest model that passes, and `tiny` also carries a +100 ms
bias of its own. `--align` without narration timing gave cue starts within
220 ms (EN) and 80 ms (VI) of the timing path on the same videos. Licences
(checked 2026-11-25): faster-whisper MIT, Whisper models MIT,
Systran/faster-whisper-tiny and -base MIT. Models live in
`~/.cache/huggingface`, never in the repo.

**Drift per language (issue 30).** The model and how much audio it hears at
once are set per language in `subtitles.DRIFT_SETUPS`; `--model` and
`--window-s` override them on `subtitles` and `gate`. English keeps `base`
on the whole file. Vietnamese uses `large-v3-turbo` on windows of at most
15 s (`--window-s 15`): `speech_windows` cuts the rendered audio in the
middle of pauses of at least 0.25 s (from the audio alone, never from the
cues being measured), each window is transcribed on its own, and its words
are put back on the video clock before the usual matching. Inside a window
the VAD only trims the edges (`window_vad`): with the whole-file setting it
cuts out every pause of 150 ms or more, Whisper hears the sentences glued
together, and the first word after a pause lands on the last word before it,
about 1 s early (seen on most of the 13 cues off by more than 350 ms in
d2l unit 2 with 15 s windows; keeping the pauses put those words within
0.1 s). On a whole file, `base` mishears the cloned Vietnamese voice (half
the cues unmatched) and even `large-v3-turbo` misplaces words around pauses
by up to 2 s, mostly around English terms and numbers, while the cues are
right (silencedetect puts the cue starts within p90 8 ms of the speech
onsets). `--align` still
hears the whole file with `base` (or `--model`). The report records the
window length (`window_s`, 0 = whole file).

Measured on 2026-12-11 on the existing renders, same cues, CPU int8
(median / mean abs / p90 / max in ms, matched cues). Vietnamese before:
`large-v3-turbo` on the whole file; English is the unchanged whole-file
`base` path:

| Video | Before | After | Drift check |
|-------|--------|-------|-------------|
| d2l unit 1, vi (13.5 min) | 0 / 255 / 1180 / 1840, 148/210 | 90 / 138 / 170 / 2465, 137/210 | fail -> pass |
| d2l unit 2, vi (12.7 min) | -20 / 164 / 910 / 1740, 129/175 | 100 / 126 / 160 / 2445, 126/175 | fail -> pass |
| process sim 02, vi (16.3 min) | -10 / 183 / 790 / 2580, 169/245 | 90 / 117 / 160 / 2195, 195/245 | fail -> pass |
| d2l unit 1, en | 0 / 46 / 50 / 1910, 188/212 | the same | pass |
| process sim 02, en | 0 / 42 / 50 / 1730, 227/242 | the same | pass |

Windows put Whisper's Vietnamese word starts about 90-100 ms after the
cue starts (median), half of the 200 ms limit; the remaining large single
offsets (max) are first words that Whisper misheard, matched to the same
word in the sentence before. A 13-16 min Vietnamese video takes about 7-14
min on the CPU (about 55 windows of up to 15 s for `large-v3-turbo`), against
under 1 min for English with `base`.

**GPU (issue 86).** The ctranslate2 wheel opens cuBLAS by its soname
(`libcublas.so.12`) at run time, and the loader does not look in the venv's
`site-packages/nvidia/*/lib`, where torch's `nvidia-cublas-cu12` wheel puts
it. So `--device cuda` failed with "libcublas.so.12 is not found" (and `auto`
fell back to the CPU). Before a CUDA model loads, `cudalibs` now opens
`libcublasLt.so.12`, `libcublas.so.12` and (when present) `libcudnn.so.9`
with `RTLD_GLOBAL` from the first `nvidia/*/lib` folder that has them; a
library the loader already finds by soname (system CUDA, `LD_LIBRARY_PATH`)
is left alone. Measured on 2026-12-11 on the laptop GPU (`int8_float16`)
against the CPU (`int8`), same code and cues, wall time of the whole
`subtitles --check-drift` command:

| Video | CPU | GPU | Drift check |
|-------|-----|-----|-------------|
| d2l unit 2, vi, `large-v3-turbo`, 15 s windows | 100 / 126 / 160 / 2445, 127/175; 943 s (next to an image job; 7-14 min alone) | 100 / 128 / 160 / 2445, 123/175; 95 s | pass, pass |
| d2l unit 1, en, `base` | 0 / 46 / 50 / 1910, 188/212; 76 s | 0 / 49 / 50 / 2580, 187/212; 57 s | pass, pass |

The SRT is the same file either way. Since issue 123 every command defaults to
`cpu`, and `cuda` or `auto` take the GPU only with `MOTION_STUDIO_ALLOW_GPU=1`
("Heavy-job guard"): the GPU is off in WSL until a fix is tested.

## Heavy-job guard (issue 123)

The laptop has 10 GB for WSL. Parallel model loads and renders filled it and
restarted WSL with every agent session; GPU work inside WSL ended in Windows
bug checks (0x10E, 0x116), so the GPU stays off there until a fix is tested;
and a run asked to stay on the CPU still opened the GPU device `/dev/dxg`,
because libraries ask torch about CUDA at import time. These rules live in the
CLI (`guard.py`), not in a runbook:

- **One GPU job and one CPU job.** Two `flock` files in
  `~/.cache/nghiep-motion-studio/locks` (`$MOTION_STUDIO_LOCK_DIR` moves them):
  `gpu.lock` and `cpu.lock`. Every heavy command holds one while it runs and
  waits (with a line naming the holder: pid, command, start time) while
  another process holds it: `narrate` (the GPU lock on a GPU device, or when
  `MOTION_STUDIO_CLONE_EN_VENV` names a worker venv, which can be a bridge to
  a GPU outside WSL; else the CPU lock), `visuals` (CPU), `render`, `shorts`
  and `subtitles --burn` (the GPU lock with NVENC, else CPU), `subtitles
  --check-drift` / `--align` and `gate --check-drift` (by device), `voices`,
  `images-library` and the pose worker (`just poses`, GPU). A command never
  takes the second lock while it holds one (two nested flocks block each
  other); `video`, `lesson` and `explainer` take none, since each step command
  takes its own. Light commands (`validate`, `gate` without `--check-drift`,
  `stage-upload`, `status`) take none. The render tests take the CPU lock too (see Tests below).
- **Memory floor.** Once the lock is held, the command stops (exit 3) when
  less than 4000 MB is available (`MemAvailable`), or when less than 6000 MB
  is available and the machine is swapping: more than 25 pages in and out in
  each of two one-second samples (one burst is not a storm).
- **Clean stop.** The CLI turns SIGTERM into a normal exit (code 143): it
  sends SIGTERM to its children, then every `finally` runs, so the lock is
  released, the watchdog stops and temporary folders go.
- **Tests.** `just test` points the locks at a temporary folder, so a real job
  in another session never makes the suite wait; the tests that run a heavy
  command in process are skipped below the memory floor, with the reason. It
  also sets `MOTION_STUDIO_ALLOW_TMP_INPUTS=1` (see "Not under /tmp" below); a
  plain `python3 -m unittest` run needs it too.
- **GPU only on opt-in.** `MOTION_STUDIO_ALLOW_GPU=1` turns the GPU on.
  Without it `--device cuda`, the `h264_nvenc` encoder (also from
  `$MOTION_STUDIO_ENCODER`), `images-library` and the pose worker are refused
  (exit 3), `--device auto` runs on the CPU and `--encoder auto` is libx264.
  Every `--device` defaults to `cpu`.
- **CPU checked at the device.** On a CPU run of `narrate`, `voices`,
  `subtitles` with a model and `gate --check-drift`, a watchdog looks every
  second for a file descriptor of the process or its children that points at
  the `/dev/dxg` device number, and stops the run at once (exit 3). Before its
  first CPU voice or subtitles step, the pipeline runs a probe in the TTS venv
  with the CPU settings (it imports torch, asks `device_count()` and
  `is_available()`, imports `thinc.api`) and does not start the step when the
  probe opened the device. Where there is no `/dev/dxg` (not WSL) neither runs.
- **GPU device hidden (issue 128).** `guard.hide_gpu_argv` wraps a command in
  `unshare -U -r -m` and binds `/dev/full` over `/dev/dxg` there, so no library
  can reach the GPU; `render-day` runs every step this way. Never `/dev/null`:
  the CPU check above compares device numbers, and a process whose stdin is
  `/dev/null` would look like a GPU user.
- **Clone worker on Windows (issue 129).** `guard.clone_workers` finds it among
  the `Win32_Process` rows by `CommandLine` (`chatterbox_worker`), not by exe
  path: the venv's `python.exe` is a launcher of about 4 MB, and the python it
  starts holds the model (3.2 GB at peak). The working sets of all matches are
  summed. Each `render-day` or `repair-lines` run makes its own tag
  (`MOTION_STUDIO_WORKER_TAG`), and the adapter puts it in the worker's command
  line behind the backend name (`--backend module:Class#run-<16 hex digits>`):
  the bridge to Windows forwards that option, so the bridge needs no change.
  `stop_clone_workers` stops by `ProcessId` only the workers with the whole tag
  of its run, then asks again which are gone. A worker without a tag, or with
  another one, is never stopped.
- **Not under /tmp (issue 125).** A WSL restart after an out-of-memory stop
  emptied `/tmp` in the middle of a multi-hour render, with its venv and
  inputs. So a long job refuses (exit 3) any input, venv or output folder under
  `/tmp` or `/var/tmp` (and the temp dir `$TMPDIR` when it lies under `/tmp`),
  each path checked as written and resolved: a venv's `bin/python` is a link to
  the system python, and a link elsewhere can point into `/tmp`: `video`, `lesson` and `explainer` (the
  topic, lesson, source or talk file, `--tts-python`, `--out`, `--library`, the
  work dir; not with `--dry-run`, `--build-only` or `--draft-talk`), `render`
  (scenes, `-o` or the work dir, `--visuals-dir`), `narrate` (scenes, the
  reference WAVs), `visuals`, `subtitles` with a model or `--burn`, `gate
  --check-drift`, `shorts` (video and scenes), `voices` and `images-library`;
  and the python running the command. Keep them in
  `~/.cache/nghiep-motion-studio/` or the repository. Tests, whose work dirs
  are temporary folders, set `MOTION_STUDIO_ALLOW_TMP_INPUTS=1` (`just test`
  and CI do); nothing else should.

**Cutover of the issue-123 content checks.** The `Re-checked:` stamp of the
gate, the line-length and planned-length refusals of the lesson builder, and the
explainer's card refusals and stale-claim refusal refuse only videos dated on or
after `STRICT_FROM` (`gate.py`, now `2026-12-26`). An earlier video, already
reviewed for the daily rhythm of 21-25 December, gets the same text as a
warning (`WARN ... (a refusal from 2026-12-26)`; in the gate a passing
`fact-check` with `WARN`). The date is the first `YYYY-MM-DD` of: the fact
check's `Date:` line, else the job folder's name (gate); the lesson's heading
date (lesson builder); the source's date, else its file or folder name (explainer).
Nothing dated counts as strict. The heavy-job guard itself applies at once.

## Quality gate (issue 10)

A broken render must never reach YouTube. `motion-studio gate
<name>.<lang>.mp4 --scenes scenes.json` (or `just gate <video> <scenes>`)
runs nine checks and exits 1 if any fails. It writes
`<name>.<lang>.gate.json` (every check with `ok`, `warn`, a summary and the
measured values, plus the limits used) and prints one `PASS`/`WARN`/`FAIL`
line per check; a `WARN` check passes. The gate fails closed: a check that cannot run (a missing file, an
ffmpeg error, an unreadable report) fails. Only a video with a passing
`.gate.json` goes on to Nghiep's review.

| Check | Passes when | Why this limit |
|-------|-------------|----------------|
| `duration` | the video has a video and an audio stream whose lengths differ by at most 0.1 s; the video length matches `<name>.<lang>.timeline.json` (written by `render`) within 0.1 s; and it is between 600 and 1200 s | the target is 10-20 minute videos; `--min-s` and `--max-s` change the window (for samples and Shorts). 0.1 s is three frames at 30 fps and covers AAC's 21 ms frames; a cut or a lost scene is longer than that |
| `loudness` | integrated loudness is -14 LUFS +/- 1 LU and the true peak is at most -1.0 dBTP (ffmpeg `loudnorm` analysis, which measures per EBU R128 / ITU-R BS.1770). A hot peak is located (the loudest 0.1 s window, 4x oversampled) and mapped through `.lines.json` (else `.timeline.json`) to its line, which the summary names: a clone voice gives the same waveform for the same text, so that line is reworded | YouTube's playback normalisation turns videos louder than about -14 LUFS down (a third-party measurement; YouTube does not publish the number) and does not turn quieter ones up, so a quieter video sounds weak next to others. +/- 1 LU is the usual delivery tolerance; -1 dBTP leaves room for the lossy re-encode, which raises peaks. Silence fails |
| `black-frames` | ffmpeg `blackdetect` finds no run of 0.1 s or more where 98 % of the pixels have luma below 5 % of the range (`d=0.1:pix_th=0.05:pic_th=0.98`) | no scene is meant to be black; three frames is the shortest flash a viewer notices. The ffmpeg default `pix_th=0.10` (luma 38 in limited range) flags the dark theme background (slate-900, luma 36) as black on a title card; 0.05 (luma 27) does not, and pure black (16) still fails |
| `subtitle-drift` | `<name>.<lang>.srt` exists, and `<name>.<lang>.drift.json` exists, is newer than the video and the SRT, and passes the drift limits in "Subtitles": median, mean absolute and first-to-second-half change at most 200 ms, 90th percentile at most 350 ms, at least half the cues matched | the limits are re-applied from the code, never read from the report, so an edited report cannot loosen them. The report comes from `just drift <video>` (faster-whisper in the TTS venv) or from `gate --check-drift` where faster-whisper is installed |
| `line-reads` | no line of `.lines.json` is read twice or is far too long. Read twice: the words heard during the line (kept per line under `heard` in `.drift.json` by the drift check, so no second model run) hold its text two times (each copy at least 80 % alike), and the audio lasts at least 1.3 times the expected length. Too long: the audio lasts more than 2.5 times the expected length and at least 1.5 s over it. Expected: 0.4 s + 0.065 s per spoken character (a digit counts as 8, an acronym letter as 3). A `[pause N]` of the talk file comes after the line, so it does not count. The summary lists the ids as `<scene>/<line>` | the clone voice sometimes reads a short sentence twice in one take or adds a long silence (issue 138). Measured on the 644 lines of the three 2026-12-29 videos: the accepted lines reach 2.39 times; one line at 6.14 times held 22 s of silence that nobody had caught. Double readings from 2026-12-28 and 29 lie at 1.94-3.58 times, so length alone cannot find them all and the heard words are needed |
| `static-stretch` | no run of consecutive scenes with the same frame (apart from the subtitle) and no move lasts more than 15 s; scene lengths come from `.timeline.json`. Moving: an illustrated still, a card whose `camera` runs, a clip (video, dialogue, Manim, diagram, code, terminal) and an image with a `motion` (`follow.static_stretches`) | a sentence is 3-8 s, so 15 s is two or three sentences on a frozen frame. With issue 73 every card moves (0 s); before it the card explainers held one frame for 9-41 s (the 2026-12-11 eval explainer: 19.2 s). A long run of title cards or plain images only warns: no builder moves those kinds yet |
| `camera-moves` | the card and illustrated scenes use at least 3 kinds of move, and the most common covers at most 45 % of them. Card moves count as `push-in`, `pull-out`, `pan-left`, `pan-right` (`none` when the camera does not run); a still without `move` counts as `push-in`. Fewer than 10 such scenes: does not apply | after issues 73 and 74 every lesson and explainer sample uses 4 kinds (6 in an explainer with cards and stills), and the most common move covers 30-35 % (lessons 30-33 %, card-only explainers 26-35 %, mixed explainers 24-34 %). Before them it was 0 or 1 kind on 53-100 % of the scenes |
| `still-repeats` | against the last 5 jobs in the work dir (other job folders whose `scenes.json` is older and shows at least 10 illustrated stills): at most 20 % of the job's runs of 10 consecutive stills appeared in one of them, and at most 25 % of its stills sit at the same index as in any one of them. Fewer than 10 stills, or no earlier job: does not apply | with the seeded still order of issue 74, the lesson and explainer samples built in date order reach at most 2 % overlap and 18 % same index (7 of the 38 stills of the shortest explainer; lessons at most 14 %). The lessons built before it repeated 41-72 % of their 10-still runs and up to 31 % of their indexes |
| `fact-check` | `factcheck.md` next to `scenes.json` has a `Reviewed-by:` line, a `Date: YYYY-MM-DD` line, a `Narration:` line with the first 12 hex characters of the narration hash, a `Re-checked: YYYY-MM-DD <who>` line, at least 3 checked claims (`- [x] ...`), each with a source (an `http(s)://` link or `source:`), and no unchecked claim (`- [ ] ...`). An indented line under a claim that starts no new item continues the claim, so a wrapped `source:` counts | factual claims are reviewed by a person before publishing (see "Quality checks per step"). The narration hash (sha256 over every scene's id and narration in every language) makes the file stale when the script changes, but not when `narrate` writes audio paths. A 10-minute explainer makes more than three factual claims, so fewer means the review was skipped. `Re-checked:` records the independent claim-by-claim check against the sources before ticking: approved fact checks still held narration errors twice (2026-12-09, 2026-12-15). The gate prints the expected hash when it does not match; when it fails and the job has `factcheck.origin.json`, it names the reviewed file (missing, or different from the job's copy, with the `cp` command). A video dated before `STRICT_FROM` (2026-12-26) without the stamp passes with `WARN` ("Heavy-job guard", cutover) |

**Variety and older jobs.** `static-stretch`, `camera-moves` and
`still-repeats` fail only a scenes.json built with the camera fields: every
illustrated still has `move` (issue 74) and every card has `camera` (issue
73). An older scenes.json gets `WARN` with the reason, so a job built before
those issues can still be gated, and its report still passes. `--variety
warn` turns the three into warnings for any job (a test render) and
`--variety fail` fails older jobs too; the mode is part of the report's
limits, so `stage-upload` refuses a `--variety warn` report without
`--allow-gate-limits`. Measured on the work dir (2026-12-11): the
2026-12-12 standup lesson re-rendered after issue 74 passes (0.0 s, 4 kinds,
pull-out 31 %, overlap 0.0 %, same index max 13.4 %), the eval explainer
re-rendered after issue 73 passes (0.0 s, 4 kinds, push-in 31 %, no
stills); the same lesson before issue 74 warns on `camera-moves` and
`still-repeats` (push-in on 100 %, 71 % of its 10-still runs seen before),
and the first d2l unit warns on `static-stretch` (31.9 s) and `camera-moves`.

One `factcheck.md` covers every language of a video, since the narration of
all languages is reviewed together. Example:

```markdown
# Fact check: RAG explained

Reviewed-by: nghiep
Date: 2026-11-25
Narration: 3f2a9c0d41be
Re-checked: 2026-11-25 independent agent

- [x] RAG retrieves passages before generating - source: https://arxiv.org/abs/2005.11401
- [x] ...
```

The gate checks the clean `<name>.<lang>.mp4` with its sidecars; a
`.burned.mp4` copy is made from it and needs no gate of its own. `render`
normalises the final mix to the gate's loudness targets (see "Loudness"), so
a narrated render passes `loudness`; a silent one fails it.
