# d2l: Dive into Deep Learning, unit by unit

Based on Dive into Deep Learning, Zhang, Lipton, Li and Smola, d2l.ai, CC BY-SA 4.0.

A study series on the book [Dive into Deep Learning](https://d2l.ai/) ([source](https://github.com/d2l-ai/d2l-en)),
PyTorch edition. Each unit takes 2-4 sections of the book and gives:

- the PyTorch code of those sections, run headless on a local machine, with the printed outputs;
- study notes in English and Vietnamese, in our own words: the idea, the key code, the output it printed, one common
  mistake and three self-check questions per section;
- two explainer videos of 10-15 minutes, one in English and one in Vietnamese, built from the same scenes, each with
  2 Shorts (`unit-NN/*.talk.md`, built with `motion-studio explainer`). Every number on screen comes from the run
  outputs. The narrator is the presenter's own voice, cloned locally; the description's credit line names the
  voice model. The video carries no AI label: no chip, no spoken line, no "made with AI" text and YouTube's AI-use
  setting off (decided 2026-12-23, "No AI label" in [docs/voices.md](../../docs/voices.md)). Units 1 and 2 were
  uploaded before that, with the line; a new unit's talk has no line or bullet about the cloned voice.

The run outputs, the notes and the plan of all units live in a separate private repository (`d2l-notes`, cloned
next to this one); this folder keeps the video scripts (`unit-NN/*.talk.md`) and their fact checks.

## Licence

Everything under `samples/d2l/` (and in `d2l-notes`) is licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), because it adapts the book's text. The videos made
from it are adapted material too and carry the same licence and credit line in their description.

The book's licence files, quoted from the source repository (commit `23d7a5a`, read on 2026-12-03):

`LICENSE-SUMMARY`:

> The documentation is made available under the Creative Commons Attribution-ShareAlike 4.0 International License.
> See the LICENSE file.
>
> The sample code within this documentation is made available under a modified MIT license. See the
> LICENSE-SAMPLECODE file.

`LICENSE` begins:

> Creative Commons Attribution-ShareAlike 4.0 International Public License

`LICENSE-SAMPLECODE` (the "modified MIT" licence, MIT-0; the `d2l` package says `license='MIT-0'`):

> Copyright 2019 Amazon.com, Inc. or its affiliates. All Rights Reserved.
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
> documentation files (the "Software"), to deal in the Software without restriction, including without limitation
> the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
> permit persons to whom the Software is furnished to do so.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
> THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
> CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
> IN THE SOFTWARE.

The code cells kept with the run outputs keep this licence as well. The notes are written in our own words; they
copy no paragraph of the book. Vietnamese terms follow the community translation
[d2l.aivivn.com](https://d2l.aivivn.com/).

## Run the code

The environment follows the book's pins (Installation chapter and `static/build.yml`): Python 3.9, PyTorch 2.0.0
with CUDA 11.8, `d2l==1.0.3`. Everything stays in `~/.cache/d2l` (nothing paid, nothing in the repo):

```sh
git clone --depth 1 https://github.com/d2l-ai/d2l-en ~/.cache/d2l/d2l-en
uv venv -p 3.9 ~/.cache/d2l/venv
uv pip install -p ~/.cache/d2l/venv/bin/python "torch==2.0.0+cu118" "torchvision==0.15.1+cu118" --extra-index-url https://download.pytorch.org/whl/cu118 --index-strategy unsafe-best-match
uv pip install -p ~/.cache/d2l/venv/bin/python "d2l==1.0.3" nbclient nbformat ipykernel cairosvg
P=~/.cache/d2l/d2l-en/chapter_preliminaries
~/.cache/d2l/venv/bin/python ../d2l-notes/run_sections.py ~/.cache/d2l/runs/unit-01 2.1-ndarray=$P/ndarray.md 2.2-pandas=$P/pandas.md 2.3-linear-algebra=$P/linear-algebra.md
```

`run_sections.py` keeps the cells of the PyTorch tab (and `%%tab all`), runs them as one notebook per section,
and writes the executed notebook, a text transcript (code and output per cell), any figure as PNG (a `d2l.plot`
SVG is kept with a PNG copy made by `cairosvg`) and `run.json`
with the versions. Random cells (`torch.randn`) and memory ids print other values on every run.

## Build the videos

```sh
MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer ../d2l-notes/units/unit-01/notes.en.md --talk samples/d2l/unit-01/en.talk.md
MOTION_STUDIO_REF_WAV=/path/to/own-voice.wav just explainer ../d2l-notes/units/unit-01/notes.vi.md --talk samples/d2l/unit-01/vi.talk.md
```

The reference clip is read in place and never copied into the repo or the job. The fact check of each video is a
draft until a person ticks every claim (see "Explainer" in [docs/spec.md](../../docs/spec.md)). The builder reads `host.png` from the notes folder, so
`d2l-notes/units/unit-NN/` keeps a copy of it. From unit 2 the Vietnamese talk uses `host.vi.png`
(`unit-02/host.vi.png`, the same inset with its text in Vietnamese), also copied next to the notes.
