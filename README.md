# nghiep-motion-studio

An automated pipeline for long-form explainer videos (English and Vietnamese)
for the lab-to-prod content lab. Design: [docs/spec.md](docs/spec.md).

Status: in progress. Built: the `scenes.json` schema, the ffmpeg renderer,
local TTS narration (Kokoro for English, VieNeu-TTS for Vietnamese, a
cloned voice in both languages with VieNeu and Chatterbox, and a voice per
scene or speaker with a `voice_mix` policy; see [docs/voices.md](docs/voices.md)),
generated visuals (Manim diagrams and scenes, animated code, VHS terminal
recordings), subtitles, loudness normalisation, a quality gate for rendered videos, Shorts cut from
each video, thumbnails, a work dir with a size cap that is cleaned after upload, the hand-off to YouTube as
private, scheduled drafts, one command that runs every step from a topic file, the English lesson as a dialogue,
and the daily explainer of a lab-to-prod post (or a study lesson) with code, output and chart cards.

## One command

```sh
just video samples/pilot-cstr/cstr-en.topic.json              # script -> scenes -> voice -> visuals -> render -> subtitles -> gate -> shorts
just video samples/pilot-cstr/cstr-vi.topic.json --stand-in   # a preset voice reads the narrator's lines while no reference clip is set
```

A topic file names the script (a scenes.json with the narration), its `factcheck.md` and a casting preset from
[`voices.json`](voices.json). The run stops at the first failing step and says how to resume (`--from <step>`); the
video, its gate report and Shorts land in `~/.cache/nghiep-motion-studio/work/<job>/`. No LLM or paid API is called.
The narrator is the owner's cloned voice: set `MOTION_STUDIO_REF_WAV_EN` (English) and `MOTION_STUDIO_REF_WAV`
(Vietnamese), or pass `--stand-in`, which is written into the video's metadata. Details: "One command" in
[docs/spec.md](docs/spec.md). With an unchecked fact check, `--draft-factcheck` runs every step for review; the gate
report still fails, so the video cannot be staged until the claims are ticked and `just gate` runs again.

**Heavy-job guard.** Every heavy command holds one of two locks (`~/.cache/nghiep-motion-studio/locks/gpu.lock` or
`cpu.lock`) and waits while another process holds it, so one GPU job and one CPU job run at a time; it stops when
less than 4000 MB of memory is available. The GPU is off unless `MOTION_STUDIO_ALLOW_GPU=1`: every `--device`
defaults to `cpu`, `--device cuda`, `h264_nvenc`, `images-library` and `just poses` are refused without it, and a CPU
run stops at once if it opens the GPU device `/dev/dxg`. Long jobs refuse inputs, venvs and output folders under
`/tmp` or `/var/tmp`, which a WSL restart empties (tests set `MOTION_STUDIO_ALLOW_TMP_INPUTS=1`; `just test` does).
Details: "Heavy-job guard" in [docs/spec.md](docs/spec.md).

```sh
just status en-2026-12-21-standup-chibi   # run report, gate, fact check (unticked claims), staging, upload, renders on disk
just pending-cleanup                      # uploaded jobs whose renders are still on disk, staged batches not finished
```

```sh
just lesson samples/lesson-2026-11-26/ai-eng-p3.lesson.md     # one English lesson -> a 20-30 min dialogue video, an m4a, Shorts
```

A lesson is played by two original animated characters ([`samples/characters/`](samples/characters/sheet.svg)) with
preset Kokoro voices; the speaker's mouth follows its own audio. Details: "English lesson as a dialogue" in the spec.

```sh
just images-setup && just images-library                       # once: anime stills of both characters on the local GPU
just lesson samples/lesson-2026-11-26/ai-eng-p3.lesson.md --look illustrated
```

The illustrated look shows those stills ([contact sheet](samples/library/contact-sheet.jpg)) with a slow camera move on
the speaker and a large speech bubble. Details: "Illustrated look" in the spec.

### Explainer: one post (or study lesson) and its merged work

```sh
# a first talk file from the post (TODO lines to write; the build refuses them)
just explainer ../lab-to-prod/content/2026-W48/2026-11-27-ai-eng-p4 --draft-talk my.talk.md
# the pilot: post folder + talk file -> an 8-15 min explainer and 2 Shorts (job en-2026-11-27-ai-eng-p4-explainer)
just explainer samples/explainer-2026-11-27/2026-11-27-ai-eng-p4 --talk samples/explainer-2026-11-27/ai-eng-p4.talk.md
# the second source type: a study lesson (Concept, Worked example, Edge cases, Quiz)
just explainer samples/specialty-2026-11-27/saa-sqs-sns-eventbridge.md --talk samples/specialty-2026-11-27/saa-sqs-sns-eventbridge.talk.md
```

`motion-studio explainer SOURCE --talk TALK` reads a lab-to-prod post folder (`post.md` with its `## linkedin` blog
note, `image.png`, the scripts next to it and their `.expected` output, and the entries its `work:` names in the
nearest `work.yaml`) or one lesson file, plus a talk file written for the day. Lan and Minh (the lesson characters,
preset Kokoro voices) explain the problem, the method, the code that runs, the measured number and its limit.

- The talk file: `## Section {place}` starts a chapter (places: classroom, cafe, desk, interview, exam); `Lan:` and
  `Minh:` lines are split into sentences, one scene each, and each sentence must fit one subtitle cue.
- A `[...]` line sets what the next lines show: `[code FILE A-B hl C-D | title]` and `[output FILE A-B]` (lines of a
  file next to the source, at most 16), `[image FILE]`, `[chart TITLE | max N | label = value (text) | note ...]`,
  `[points TITLE | item | ...]` and `[flow TITLE | a -> b, c -> d]` become full-frame cards (the `card` visual: the
  panel, the speaker's still as an inset, the caption); `[card TITLE | line ...]` and `[still]` keep the
  illustrated look. `Lan: question? [pause 8]` adds 8 s of silence after the line (over 0, at most 30): with a cue
  and a countdown bar on the illustrated look, as a plain hold on a card, also in a narrated (`Host:`) talk.
- Every number in the voice or on a card must occur in the source (the post, its scripts and `.expected` files, its
  work entries, or the lesson file); the build stops on one that does not. Code and output cards are copied from
  the files. The draft `factcheck.md` lists each number with the file and line it came from, unchecked, so the gate
  fails until a person checks it (save the reviewed one as `<talk>.factcheck.md` next to the talk file).
- Study notes (a Markdown file with `series:` in its front matter, next to its code and run outputs) can be
  **narrated** by the owner's clone instead, in English or Vietnamese: the talk sets `Lang: en|vi`,
  `Narrator: NAME | STILL` and its `Job:`, and every `Host:` line shows a panel. Example: the d2l series in
  [`samples/d2l/`](samples/d2l/README.md) (Dive into Deep Learning, CC BY-SA 4.0).
- The job is `en-<post folder>-explainer` (or `Job:` in the talk file), the gate window 8-15 min, 2 Shorts, and the
  playlist "Lab to Prod — AI engineering in practice" (study lessons: "Study notes explained"). After the render it
  writes `<job>.<lang>.description.txt`, a preview of the description `stage-upload` builds.
- YouTube copy: the header of a talk or lesson file holds `Hook:`, `Bullets:`, `SummaryVI:`, `Links:`, `Sources:`
  and `Credits:`; a `Short: title | one sentence | Vietnamese line` line under a `## ` heading names the Short that
  starts there (`Short words: ...` in an English lesson). The builders keep them in scenes.json (the `youtube` block
  and `short_title` on the chapter's first scene) and add the blog note, the merged work and the samples folder.
  See [docs/youtube-description-template.md](docs/youtube-description-template.md); an example is
  `samples/specialty-2026-12-15/saa-edge.talk.md`.

### One day's videos

```sh
just render-day 2026-12-31 --dry-run         # the plan: jobs, limits, steps; starts nothing
just render-day 2026-12-31 --phase voice     # voices, then a list of the lines to listen to
just repair-lines 2026-12-31                 # new takes for the listed lines of the cloned narrator, scored; then listen
just repair-lines 2026-12-31 --install       # put the chosen takes in place (--undo puts the originals back)
just render-day 2026-12-31 --phase render    # after the line repairs: render, subtitles, gate, Shorts
```

It takes the `lesson-`, `explainer-` and `specialty-` samples of the date and runs one step at a time behind a memory
gate: a step starts after two good readings a minute apart and is stopped after two low ones. A rerun skips finished
steps. `--quiet 13:40-16:45` keeps a window free. Do not run it next to another build kit: they share no lock. Details: "One day's videos" and "Line repairs" in [docs/spec.md](docs/spec.md).

## Quick start

Needs Python 3.12, `jsonschema` and ffmpeg 6.1+ on PATH.

```sh
python3 -m pip install -e .
motion-studio validate samples/three-scenes/scenes.json
motion-studio render samples/three-scenes/scenes.json   # <work dir>/three-scenes/three-scenes.en.mp4 and .vi.mp4
MOTION_STUDIO_ALLOW_TMP_INPUTS=1 python3 -m unittest discover -s tests   # tests use temporary work dirs
```

Without installing: `PYTHONPATH=src python3 -m motion_studio ...`, or `just ci`
and `just sample`.

`render` normalises each video's audio to -14 LUFS and -2 dBTP true peak
with a two-pass ffmpeg `loudnorm`, the targets the quality gate checks. It
limits isolated clicks before `loudnorm`, encodes AAC without noise
substitution, and measures the encoded file. If its true peak is still too
close to the gate's -1 dBTP limit, it normalises again with a lower target. A
silent render (no narration) is left as it is and reported with a `WARN`
line; `--no-loudnorm` skips the step for drafts (see "Loudness" in
[docs/spec.md](docs/spec.md)).

Frames and visuals use the light theme by default; set `"theme": "dark"` in
`scenes.json` or pass `--theme dark` for the dark one (see "Theme" in
[docs/spec.md](docs/spec.md)).

### GPU encode

`--encoder h264_nvenc` (on `render`, `shorts`, `subtitles --burn`, `video`, `lesson` and `explainer`, or
`MOTION_STUDIO_ENCODER`) moves the H.264 encode to an NVIDIA GPU; it needs `MOTION_STUDIO_ALLOW_GPU=1` (without it
the command stops, and `auto` is libx264). libx264 stays the default. `--encoder auto` takes
h264_nvenc when ffmpeg lists it and a 1-frame test encode works, else libx264, and prints which. Only the encode moves:
every filter (drawtext, zoompan, scale, subtitles) still runs on the CPU. Both encoders write H.264 High, yuv420p,
BT.709 limited range, and the frame-count checks are the same. `--crf N` becomes `-rc vbr -cq N+4 -b:v 0`, and the
x264 preset becomes `-preset p1..p7` (medium -> p5). At most 3 NVENC encodes run at once (`--jobs` above 3 is capped),
because consumer cards limit NVENC sessions.

Measured on 2026-12-10 on one machine (RTX 4070 laptop GPU 8 GB, i9-13900HX, WSL2, ffmpeg 6.1.1): a 760 s explainer
(186 scenes, 1080p30), the render step from its cached visuals, one run at a time.

| Run | Wall | Peak RSS | CPU | GPU memory | File |
|-----|------|----------|-----|------------|------|
| render, libx264 medium crf 20, `--jobs 1` | 270 s | 1,386 MiB | 369 % | - | 31.6 MB |
| render, h264_nvenc p5 cq 24, `--jobs 1` | 396 s | 449 MiB | 120 % | 236 MiB | 34.8 MB |
| render, h264_nvenc p5 cq 24, `--jobs 3` | 178 s | 449 MiB a process | 350 % | 707 MiB | 34.8 MB (same bytes) |
| one 59 s Short, libx264 | 33 s | 1,845 MiB | 512 % | - | 2.3 MB |
| one 59 s Short, h264_nvenc | 32 s | 599 MiB | 415 % | 268 MiB | 2.6 MB |

- Quality against the libx264 output: render SSIM 0.9987, PSNR 52.2 dB; Short SSIM 0.9992, PSNR 53.9 dB. On a 90 s
  lossless cut of the same video, NVENC cq 24 scored SSIM 0.99932 and PSNR 45.8 dB (16 % larger) against libx264
  crf 20 at 0.99925 and 45.6 dB, so cq = crf + 4. Presets p4, p5 and p7 differed by under 2 % in size.
- The NVENC render passed the gate's duration, loudness (-14.1 LUFS, true peak -1.6 dBTP), black-frame and drift
  checks (median 10 ms, p90 60 ms, the same as the libx264 render).
- One NVENC encode is not faster here: under WSL2 each ffmpeg process takes about 1.5-1.9 s to open an NVENC session
  (libx264: 0.07 s), and the render runs one process per scene. The gain is memory: about a third of libx264's.

When to use it: `--encoder h264_nvenc --jobs 3` makes a render about 1.5 times faster than the default
`--jobs 1` with about the memory of one libx264 encode (3 x 449 MiB against 1,386 MiB), so it suits a busy laptop. For a single encode
(`--jobs 1`, one Short, a burn) it saves memory and CPU, not time.

Generated visuals (optional, free tools):

```sh
sudo apt install libcairo2-dev libpango1.0-dev pkg-config   # once, to build Manim CE
just visuals-setup     # Manim CE into ~/.cache/nghiep-motion-studio/visuals-venv
just vhs-install       # VHS and ttyd into ~/.cache/nghiep-motion-studio/bin (sha256-checked); VHS also needs Chrome or Chromium
just tools             # which visual kinds can run here
just sample-visuals    # <work dir>/visuals/visuals.en.mp4 and .vi.mp4
```

Tests skip an adapter whose tool is missing and say why.

Quality gate (every rendered video, before review):

```sh
just drift ~/.cache/nghiep-motion-studio/work/demo/demo.en.mp4   # subtitle drift report (faster-whisper, TTS venv)
just gate ~/.cache/nghiep-motion-studio/work/demo/demo.en.mp4 samples/demo/scenes.json   # duration, loudness, black frames, drift, variety, fact check
```

The gate exits 1 when any check fails and writes `demo.en.gate.json` next to the video. The variety checks
(static stretch, camera moves, still repeats) only warn on a scenes.json built before the camera fields.
It needs a `factcheck.md` next to `scenes.json` with a `Re-checked: YYYY-MM-DD <who>` line (an independent check
of every claim against its source); thresholds and the file format are in "Quality gate" in
[docs/spec.md](docs/spec.md). A hot true peak names the line it sits in. The just recipes pass every argument
quoted, so a value with spaces (`--playlist "English for engineers"`) reaches the command whole.

Shorts (three 45-60 s vertical clips per video, cut at chapter marks and sentence ends; see "Shorts" in [docs/spec.md](docs/spec.md)):

```sh
just shorts ~/.cache/nghiep-motion-studio/work/demo/demo.en.mp4 --scenes samples/demo/scenes.json   # <job>/shorts/demo-1.en.mp4 ...
```

Each clip is 1080x1920 with the chapter title, large burned-in subtitles and audio normalised to -14 LUFS.
A video too short for three clips is reported (exit 1), never padded. Windows with a Short of their own (a
`short_title` and `short_vi` from an explainer's `Short:` lines, each used once) come first. For an explainer, or
scenes with any `short_title`, a picked window without one is refused with its chapter name before anything is cut
(`--allow-untitled` lets it pass); scenes without Short lines (lessons) get a NOTE.

Thumbnail (1280x720, two short lines and one character; see "Thumbnails" in [docs/spec.md](docs/spec.md)):

```sh
just thumbnail --line1 "0.86" --line2 "is not 86%" --style poster --out ~/.cache/nghiep-motion-studio/work/demo/demo.en.thumb.png
just thumbnail --from samples/lesson-2027-01-04/back-to-work.lesson.md --out ~/.cache/nghiep-motion-studio/work/demo/demo.en.thumb.png   # the script's own lines
```

Styles: `night`, `poster`, `desk`, `window`; take another one than the last videos had. `--accent 1|2` colours a line,
`--host` and `--pose` pick the character. A line over 22 characters, or too long to read at 168 px, is refused. `--from`
reads the two lines from the comment `<!-- Thumbnail: "line 1" / "line 2" -->` of a `.talk.md` or `.lesson.md`. Pass the
file to `stage-upload --thumbnail`: a long video without one is refused, unless `--no-thumbnail`.

![One thumbnail in each style](docs/thumbnail-styles.jpg)

Upload to YouTube (private and scheduled; see "Upload to YouTube" in [docs/spec.md](docs/spec.md)):

```sh
just stage-upload ~/.cache/nghiep-motion-studio/work/demo/demo.en.mp4 --scenes samples/demo/scenes.json --publish-at 2026-12-01T19:00:00+07:00 --shorts --thumbnail ~/.cache/nghiep-motion-studio/work/demo/demo.en.thumb.png
# after the batch is approved, lab-to-prod's youtube-upload workflow uploads it (private, publishAt)
just finish-upload ~/.cache/nghiep-motion-studio/work/demo/demo.en.staged.json   # upload.json, then the cleanup
just upload-day 2026-12-26 --dry-run   # a day's whole set: plan only
just upload-day 2026-12-26             # skip finished jobs, dispatch only what no run uploaded, finish-upload each, pending-cleanup
```

`upload-day DATE` takes the jobs whose folder name carries the date and that hold `<job>.en.staged.json`. It is
rerun-safe: a job whose `upload.json` names its batch is skipped. By default it asks the youtube-upload runs,
read-only, whether each batch is up and dispatches (through lab-to-prod's helper, one at a time) only the ones that
are not; `--finish-only` never dispatches, `--dispatch` does so even when gh cannot tell. It stops at the first failure
(exit 1 dispatch, 2 finish-upload, 4 cannot tell, 5 bad input, 6 pending-cleanup).

lab-to-prod reads every uploaded item back from YouTube. `finish-upload` copies that live check into `upload.json` and
prints it: exit 3 means that the videos are up and recorded, but one is not right on YouTube. `upload-day` then goes on
with the next job, names the failed ones at the end and also exits 3. After the correction and the next youtube-upload
run, run `finish-upload` again.

`stage-upload` refuses a video whose quality gate did not pass, and a long video without `--thumbnail` (it prints the
command that draws one; `--no-thumbnail` stages without one on purpose). It puts the mp4, its SRT and the metadata (title,
description, tags, `synthetic_media: false`: no AI label, see "No AI label" in [docs/voices.md](docs/voices.md)) on
a draft release, which is not public. This repository holds no YouTube token. The description follows the channel template
([docs/youtube-description-template.md](docs/youtube-description-template.md)): hook, "In this video", the
Vietnamese block, chapters, links, sources, credits and the playlist; each Short gets its own title and the Short
layout. A description without the hook, the Vietnamese block or the Links/Sources block, or a Short without its
title or Vietnamese line, is refused unless `--allow-thin-description`; `--description-file` replaces the long
description; `--video-id` puts the long video's link in the Shorts. Before it stages, it counts the day's uploads
like lab-to-prod's `publish/youtube_dispatch.py` (uploaded on the current Pacific day, plus batches staged and
waiting, plus this batch) and refuses past 10, naming the reset at midnight Pacific time; `--no-daily-count` is for a
batch that goes up after the reset.

Disk (renders stay off the local disk; see "Work dir and disk" in [docs/spec.md](docs/spec.md)):

```sh
just disk                       # work dir size per job, free space on the Windows drive of the WSL disk
just prune                      # strip the oldest jobs to the cap (MOTION_STUDIO_WORK_CAP_GB, default 10)
just clean-uploaded <work dir>/<job>/upload.json   # after upload: delete videos, Shorts, intermediates
```

Renders go to `~/.cache/nghiep-motion-studio/work/<job>/` (set
`MOTION_STUDIO_WORK_DIR` to move it; `render -o <folder>` renders elsewhere).
Only `upload.json`, `*.staged.json`, `scenes.json`, the script, `factcheck.md` and `.srt` files
survive a cleanup. Copying the master mp4 to Google Drive with rclone first is
optional and off (`--copy-to gdrive:<folder>` or `MOTION_STUDIO_CLOUD_COPY`).

Rendered output (`out/`, `*.mp4`, `*.wav`) stays out of git.
