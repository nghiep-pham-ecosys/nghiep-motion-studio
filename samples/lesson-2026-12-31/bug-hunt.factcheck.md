# Fact check: Technical Interview English: How Did You Find the Bug?

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-31
Narration: 5f9a640a8e6b
Re-checked: 2026-12-24 a second Claude Code agent, not the writer (every claim and the whole narration, against the sources opened the same day; examples rerun)

Draft of 2026-12-24. A ticked line was compared with its source on 2026-12-24. The opinions, and the
lines without a source that says them as written, were ticked the same day, after the approval of Nghiep.
The facts are those of the project video of the same day (explainer-2026-12-31, true-peak.factcheck.md).

Every page below was opened on 2026-12-24.

Read these first:

- The bug, the wrong first fix and the numbers are real. The interview and the interviewer are made up. The opening says so before
  the first script ("I'm not a real interviewer. But the bug is real."), and the scene line in (c) says it again.
- "Too loud" is the simple word of the opening. Exactly: the true peak was over the limit. The script gives the numbers.
- "The sound was fine" means that the report of the loudness filter looked fine. The script calls that report a red herring. The
  project video explains why the report was not a full measurement.
- Said with its limit: noise substitution was one cause, not the only one. The model answer and the follow-up both say it.
- "I" covers work that was done with a coding agent.
- "I turned that setting off, and measured again": the pull request and the approved post give the two values with noise substitution on and off. They do
  not say if the clicks were already limited in the second measurement. The toys of the project video show the same effect with
  only that setting changed.
- "I measured the sound at three points": the lesson log gives the three points as the way to find the stage, and names the
  burst that was found. It has no table of the three measurements.
- Sample answers, not the owner's habits or feelings: all of IELTS Part 1 and Part 3, and the details "I blamed the recording"
  and "it took ages" in Part 2. The study page says so in (d), and the examiner says "These are sample answers".
- Written for this lesson, with no earlier source: the dialogue, the follow-up, all IELTS answers and the essay.
- Not repeated from the last lessons: "to rule out" (24/12), "upstream" (28/12), "to turn out" (25/12). "Root cause" was in one
  earlier word list; it is here again because the topic needs it.

- [x] a symptom: "triệu chứng, dấu hiệu của lỗi"; example "The symptom was a peak above the limit." - source: https://en.wiktionary.org/wiki/symptom ("(figuratively) A signal; anything that indicates, or is characteristic of, the presence of something else, especially of something undesirable")
- [x] to suspect: "nghi ngờ"; example "At first, I suspected the wrong step." - source: https://en.wiktionary.org/wiki/suspect ("To imagine or suppose (something) to be true, or to exist, without proof"; "To believe (someone) to be guilty")
- [x] to jump to conclusions: "vội kết luận"; example "Don't jump to conclusions. Measure first." - source: https://en.wiktionary.org/wiki/jump_to_conclusions ("To make conclusions before being presented with all the evidence")
- [x] a red herring: "manh mối đánh lạc hướng"; example "The good report was a red herring." - source: https://en.wiktionary.org/wiki/red_herring ("(figuratively) A clue, information, argument, etc, that is misleading")
- [x] to isolate: "tách riêng ra để tìm"; example "I isolated the step that changed the sound." - source: https://en.wiktionary.org/wiki/isolate ("To set apart or cut off from others")
- [x] to pinpoint: "xác định chính xác"; example "Three measurements helped me pinpoint the step." - source: https://en.wiktionary.org/wiki/pinpoint ("To identify or locate (someone or something) precisely or with great accuracy")
- [x] the culprit: "thủ phạm"; example "The culprit was a default setting." - source: https://en.wiktionary.org/wiki/culprit ("The person or thing at fault for a problem or crime")
- [x] the root cause: "nguyên nhân gốc"; example "Name the root cause, not just the symptom." - source: https://en.wiktionary.org/wiki/root_cause ("An initiating cause of a chain of events which leads to an outcome or effect of interest")
- [x] to reproduce: "làm cho lỗi xảy ra lại"; example "I could reproduce the jump with a test sound." - source: https://en.wiktionary.org/wiki/reproduce ("To produce again; to recreate")
- [x] to confirm: "xác nhận"; example "To confirm it, I turned the setting off." - source: https://en.wiktionary.org/wiki/confirm ("To assure the accuracy of previous statements")
- [x] The peak was at +0.9, the limit is -1, and the filter had reported -2 - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/103 ("passed the render's own loudness report (-2.0 dBTP) but the gate measured +0.9 dBTP on the final mp4 (limit -1)")
- [x] The first fix pushed the peak down, cost a full render, and the video came out too quiet - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md ("one full re-render was spent on the wrong stage and came out at -16.5 LUFS"; "a peak fix that ignores integrated loudness then cost about 2 LU"); the order (failed gate, limiter fix and quiet render, then the comparison of the encoder options) was read in the session records of 2026-12-15 on 2026-12-24
- [x] The sound was compared before the filter, after the filter and in the finished file; the original was clean and the same in both channels; the finished file had a short burst in one channel - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md ("its mix was mono and clean"; "a 0.5 ms burst in one channel"; "compare L/R and spectra of the source mix, the loudness-normalised mix and the decoded AAC to find the stage that made it")
- [x] The setting is on by default and replaces some high sounds with noise - source: https://ffmpeg.org/ffmpeg-codecs.html (aac_pns: "By default, it's enabled")
- [x] The noise is different in each channel, and it pushed the peak up - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107 (render.py: "random noise per channel"; "lifted the true peak by up to 3 dB")
- [x] The noise between the channels dropped by about twenty decibels: from -18.7 to -38.8 dB - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107 ("side peak -18.7 dB, now -38.8 dB")
- [x] Very short clicks are limited too, and every finished file is measured; the new file was at -1.5 and passed every check (8 of 8) - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107
- [x] Follow-up: a similar jump was reproduced with a test sound - source: samples/explainer-2026-12-31/peak_steps.expected:2-5 (from a reported -2.00 to +1.54 dBTP, made on 2026-12-24) and the test in pull request 107 (from -2.0 to +0.14)
- [x] Follow-up: whether anyone could hear the noise was not checked - source: the lab-to-prod post of 2026-12-25 ("Not checked: whether PNS on a voice is audible. I only measured it.")
- [x] Listening item: Working Software (Acima Development Podcast), episode 7, "Debugging Skills", 21 December 2022, 40:03 long, transcript on the page; the wolf story and the flooded window come first. "Minutes 0-12" is an estimate from the share of words in the transcript, which has no time stamps - source: https://acima-development.fireside.fm/7
- [x] Opinion of the author: in a bug story, keep the cause for the end and bring the proof - source: the author. Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: say what you did not check - source: the approved post of 2026-12-25 does it ("Not checked: ..."); as advice for an interview it is new. Approved by Nghiep on 2026-12-24
- [x] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking ("You have one minute to prepare your talk"; "keep talking for 2 minutes"; the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 256 words - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("at least 250 words in about 40 minutes")
- [x] "They aim at band 7" is an aim; no examiner graded the samples. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
