# YouTube description templates

The channel template for video descriptions and Short titles, approved on 2026-12-11 (issue #95). `stage-upload`
builds every description from it (`publish.build`, `ytcopy`), and anyone writing copy by hand follows it too.
Every template is plain text, at most 5,000 bytes, with no `<` or `>` (YouTube rejects them; `publish.check_text`
checks both). No AI label (decided 2026-12-23; the rule and its source: "No AI label" in `docs/voices.md`): no
"Made with AI" paragraph or other AI wording, and YouTube's "AI use" (altered or synthetic content) setting off.
The motion-studio uploads send `synthetic_media: false` in the manifest, which lab-to-prod
`publish/youtube_release.py` turns into `containsSyntheticMedia`; the post Shorts (lab-to-prod `publish/youtube.py`)
send `containsSyntheticMedia: False` too. YouTube asks for the setting only for realistic content, and for
AI-generated music: a video that ever carries AI-generated music sets it for that video.

`{field}` marks a value. The table under each template says where the builder finds it.

## How the pipeline fills it

1. Write the fields in the header of the lesson file (before `### (a)`), the talk file (before the first `## `) or
   the study lesson (before its first `## `; the talk's fields win):

   ```text
   Hook: one or two sentences, first person, with a number from the video.
   Bullets:
   - one thing the video shows
   SummaryVI: two to four Vietnamese sentences, the same numbers.
   Links:
   - Blog note: https://...
   Sources:
   - How AWS WAF works: https://...
   Credits:
   - Based on ..., licensed CC BY-SA 4.0 (https://...).
   ```

   Lists take `- item` lines (or `a | b` on one line); `Hook:` and `SummaryVI:` may wrap onto the next lines.
2. Name each Short: `Short: title | one sentence | Vietnamese line` under a `## ` heading of a talk (the Short that
   starts at that chapter), or `Short <part>: ...` in the header of an English lesson (`Short words: ...`; parts:
   intro, words, listen, shadowing, listen-again, answer, follow-up, speaking, writing, recap).
3. `motion-studio lesson` and `motion-studio explainer` store them in scenes.json: the `youtube` block (`hook`,
   `bullets`, `summary_vi`, `links`, `sources`, `credits`) after the title, and `short_title`, `short_line`,
   `short_vi` on the scene that starts the chapter. They add what they know: the blog note and the merged work of a
   post, the samples folder on GitHub, and a study lesson's `Sources:`, `Slides:` and `Readings:` lines when the
   talk names no sources. A hand-written topic file (Process Sim Lab) may carry the same `youtube` block;
   `stage-upload --topic` uses its fields over those of the scenes file.
4. `stage-upload` builds the layouts below. The voice credit comes from the voices that read the scenes
   (`kokoro`, `clone-en`, `vieneu`, `clone`) unless a credit line starts with "Voice model". The chapters come from
   the render. Missing bullets fall back to the chapter names (a NOTE). It refuses, before any upload, a description
   without the hook, the Vietnamese block or the Links/Sources block, and a Short without its title or Vietnamese
   line; `--allow-thin-description` accepts it (the title stands in for the hook, the chapter name for the Short
   title, but never "Intro" or "Recap": then the first words of the clip's first scene). A Short without
   `short_line` takes the narration of its first scene, else its subtitles up to the first sentence end (a NOTE).
   A merged-work link appears only when its repo is public in the workspace `repos.yaml`. `--description-file` replaces the long description (the chapters follow it). The Shorts' "Full video"
   line has the long video's link when its id is known (`--video-id`, or `upload.json` of the job).

## Layout shared by all long videos

```text
{hook}

In this video
- {bullet 1}
- {bullet 2}
- {bullet 3}
- {bullet 4, optional}
- {bullet 5, optional}

Tiếng Việt
{vi_paragraph}

Chapters
0:00 {chapter 1}
{m:ss} {chapter 2}
...

Links
- {label}: {url}

Sources
- {label}: {url}

Credits
- {credit line}

Playlist: {playlist title}
```

Order: the hook and bullets first, because YouTube shows only the first two or three lines above "more". The
Vietnamese paragraph follows the English text (Nghiep, 11 Dec). Chapters stay in the body so YouTube builds them.
Leave out "Sources" when there are none.

### Rules for each field

| Field | Rule | Where it comes from |
|---|---|---|
| hook | 1-2 sentences, first person, with a specific number or a common mistake; no question to the viewer, no hype words | `Hook:` in the talk or lesson file (a post's `card.lesson` or the first line of its `## linkedin` section is a good start); required |
| bullets | 3-5 lines, each one thing the video shows, numbers kept | `Bullets:`; else the chapter names (a NOTE) |
| vi_paragraph | 2-4 Vietnamese sentences, same voice, same numbers (decimal comma) | `SummaryVI:` in the talk or lesson file, or `summary_vi` in a topic file; required |
| chapters | first at 0:00, at least 3, each at least 10 s | built today: `publish.chapters()` from the render timeline and the `chapter` fields of `scenes.json` |
| links | public URLs only: the blog note, the merged work, the script and fact check folder on GitHub | post note: `site_url` + `/notes/{post folder}/` (lab-to-prod `publish/config.yaml`); merged work: `ref` of each `work:` id in lab-to-prod `content/work.yaml`, linked only when its repo is public in the workspace `repos.yaml` (a private repo is never linked); scripts: `https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/tree/main/samples/{folder}` |
| sources | papers, docs or slides the video relies on | the post's `sources:` front matter; the `Sources:` / `Slides:` / `Readings:` lines of a study lesson |
| credit lines | the open models behind the voices, and any licence the content inherits | the voices that read the scenes (`ytcopy.VOICE_MODELS`): `kokoro` = "Kokoro-82M (Apache-2.0)", `clone-en` = "Chatterbox (MIT), cloned from my own voice", `vieneu` = "VieNeu-TTS (Apache-2.0)", `clone` (or any voice named `clone...`) = "VieNeu-TTS (Apache-2.0), cloned from my own voice"; d2l: the notes' `credit`, `licence`, `link` front matter |
| playlist | the title of the playlist block in the manifest | `choose_playlist()`: `--playlist`, else the topic preset, else `playlists.by_language` |

Never put in a description: personal data, employer or client names, names of paid classes, claude.ai links, links
to private repos, or any AI label ("Made with AI", "AI voice", "AI characters").

## 1. English lesson ("English for engineers")

```text
{story in one or two sentences, with the number from the post}. This lesson {what it practises} in English.

In this video
- {N} words with example sentences: {word 1}, {word 2}, {word 3}, {word 4} and {N-4} more
- A short story {about X}, to listen to and then shadow
- An interview answer: {model question}
- {follow-up question, if any}, then IELTS Speaking and Writing samples at band 7

Tiếng Việt
Bài học tiếng Anh từ bài viết "{post title}". Bạn học {N} từ, shadowing một câu chuyện ngắn, rồi luyện {loại câu trả lời phỏng vấn}. Cuối bài có mẫu IELTS band 7.

Chapters
0:00 Intro
...

Links
- Blog note: {post url}
- Lesson notes and fact check: {samples/lesson-YYYY-MM-DD url}

Credits
- Voice model: Kokoro-82M (Apache-2.0) for both characters.

Playlist: English for engineers — learn with me
```

Source fields: the lesson file `samples/lesson-{date}/{name}.lesson.md` (title, words, story, interview question,
follow-up), its post, the job's `scenes.json` (title, chapters). Title pattern: `English for engineers: {topic}`, at
most 70 characters.

## 2. Project explainer ("Lab to Prod")

```text
{the measured result in one sentence}. {the limit or the surprise in one sentence}.

In this video
- {the problem}
- {the work: what was merged}
- {the test or measurement, with its numbers}
- {the fix or lesson}
- The limits: {what is not tested}

Tiếng Việt
{2-4 câu: vấn đề, con số, bài học}

Chapters
...

Links
- Blog note: {post url}
- The merged work: {work.yaml ref}
- Script, sources and fact check: {samples/explainer-YYYY-MM-DD url}

Credits
- Voice model: Chatterbox (MIT), cloned from my own voice.

Playlist: Lab to Prod — AI engineering in practice
```

Source fields: the post folder (`post.md`: title, `card`, `sources`, `work`), `content/work.yaml` (`ref`, `what`),
the talk file `samples/explainer-{date}/{name}.talk.md`. Title pattern: `Lab to Prod: {post title}`.

## 3. Specialty explainer ("Study notes explained" and topic playlists)

```text
{the one rule or trap that decides most exam or interview questions}. {why it matters}.

In this video
- {concept 1}
- {concept 2}
- {the numbers to know}
- A worked example ({the scenario}), traps and a quiz

Tiếng Việt
Bài học thứ {n} trong ghi chú {track}: {chủ đề}. {1-2 câu về ý chính}.

Chapters
...

Links
- Lesson notes and fact check: {samples/specialty-YYYY-MM-DD url}

Sources
- {doc or slide title}: {url}

Credits
- Voice model: Chatterbox (MIT), cloned from my own voice.

Playlist: {topic playlist, e.g. AWS Solutions Architect — study notes}
```

Source fields: the lesson file `samples/specialty-{date}/{name}.md` (title line, `Track:`, the question of the
lesson, `Sources:` lines), the talk file. Add the video to "Study notes explained" as well as its topic playlist.
A public course may be named with a link to its public slides; a paid class is never named.

## 4. Series episode (Process Sim Lab, d2l units)

```text
{the key number of the episode, with its comparison}.

In this video
- {unit or section 1}
- {unit or section 2}
- {the code and its tests}
- {sizing, comparison or common mistake}
- {limits, or self-check questions}

Tiếng Việt
Tập {n} của series {tên series}: {chủ đề}. {1-2 câu với con số chính}.

Chapters
...

Links
- Code: {repo url}
- The merged work: {pull request url}
- Script, sources and fact check: {samples folder url}

Credits
- {d2l only} Based on Dive into Deep Learning by Aston Zhang, Zachary C. Lipton, Mu Li and Alexander J. Smola (d2l.ai), licensed CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). This video adapts the book and is shared under the same licence. The book's sample code is under a modified MIT licence (MIT-0).
- {voice credit}

Playlist: {series playlist} (episode {n})
```

Source fields: Process Sim Lab: the topic file `samples/psl-{nn}-{unit}/psl-{nn}-{lang}.topic.json`, `script.{lang}.md`,
`factcheck.{lang}.md`, the PR in `work.yaml`. d2l: `samples/d2l/unit-{nn}/{lang}.talk.md` and the notes' front matter
(`title`, `credit`, `link`, `licence`, `summary`, `playlist_title`). Title patterns:
`Process Sim Lab, episode {n}: {unit}` (EN), `Mô phỏng quá trình, tập {n}: {unit}` (VI),
`Dive into Deep Learning, unit {n}: {topics}` (EN), `Dive into Deep Learning, bài {n}: {topics}` (VI).
For a VI video the title is Vietnamese (the language of the audio); the description is still English first.

## 5. Short

```text
{what the clip shows, one sentence}
Full video: {long video title} https://youtu.be/{long video id}
Playlist: {playlist title}
Tiếng Việt: {one Vietnamese line}
```

Title: `{clip title} #Shorts`, at most 70 characters, saying what the clip shows (not "Intro" or "Recap").
Source fields: `short_title` (a `Short:` line, see "How the pipeline fills it"), `short_line` or else the
narration of the clip's first scene for the line, `short_vi`, and the long video's id from the upload result (known only after the long
video is uploaded, so the Shorts of a batch are written after the batch's long video id exists, or the line names the
video by title only).

Post Shorts (lab-to-prod publisher): the title stays the first line of the post's `## youtube` section; the
description is the rest of that section, then `Full note: {post url}`, the longer video when one exists, the
playlist, and one Vietnamese line.
