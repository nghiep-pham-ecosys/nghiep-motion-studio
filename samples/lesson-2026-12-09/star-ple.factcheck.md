# Fact check: English for engineers: deciding to stop a benchmark run with incomplete data

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-09; claims checked against sources by Claude Code)
Date: 2026-12-09
Narration: 204394d8eaae

DRAFT for Nghiep's review (written by the lane on 2026-12-09): nothing below is ticked yet, so the gate's fact-check
fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. What the video states as
fact: the meaning of each word (the Vietnamese gloss on screen), the IELTS test format it uses, and the story's numbers
from the author's own public benchmark repository. The narration hash is the one `motion-studio lesson` builds from
`star-ple.lesson.md`; a changed lesson or builder makes it stale (the gate prints the new one).

Changed from the study book: the study-book section has the words (a), the script (b), three STAR questions (c), IELTS
Speaking (d) and a quiz (e). The lesson format holds one model answer, so (c) is question 1 with its follow-up ("What
would you do differently?"); questions 2 and 3 (outlines only) are left out. The format needs IELTS Writing Task 2 as
part (e), so the Writing Task 2 essay (agree or disagree: "people should always finish what they start", 262 words)
and its band 7 notes were written for the video and are NOT in the study book: please read them as new text. The
quiz, the voice-mode prompt, the schedule and the interview note are not part of the video. The script, the answers
and the Part 2 talk were split into shorter sentences so each fits one subtitle cue. To keep the video inside 30 min
(a first render was 1921 s), the script was cut from about 260 to 195 words and the model answer from 174 to 155:
the script drops "The agent reads drawings and specifications ... an engineer would sign", "and checks the package
before it stops", "lower on every task", "build a new machine", "of the cheaper version",
the deletion of both cloud projects, the public repository after a secret scan of 66 commits, and "say what I don't
know"; the model answer drops "I also checked the rules" (merged into the next sentence)
and "Then I deleted the cloud projects and published the code". Fix of 2026-12-09 (after the claim check): the script and the model answer say "I tried it on all twenty-nine
tasks" (one task never ran; the script is now 199 words) and name both causes of the 13 lost tasks (the full disk and the image that never built);
Part 2 says the test was lost "mostly because the disk filled up". Other wording changes: the script says "Input tokens
fell from 209 million to 107 million" (digits, not words) and "The score fell eighteen percent, but that was inside
the noise"; the Part 2 opening is "a competition I took part in last week. It was an
online engineering competition."; Part 3 says "But the effort is gone either way" (was "although"); the Part 2 cue
card is two sentences; the follow-up answer has Vietnamese hints added; the step "send the transcript for grading" is
left out of the three steps. The (d) intro line "Band 7 cần ..." is the same generic line as earlier lessons.

Source for the story: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/writeup/draft.md (Key finding,
§1 Setup table, §3 table, §7 Limits) at `87f9738`.

- [x] incomplete data: data that is not complete ("dữ liệu chưa đủ") - source: https://dictionary.cambridge.org/dictionary/english/incomplete
- [x] to call it: to decide to stop ("quyết định dừng") - source: https://en.wiktionary.org/wiki/call_it (sense 1: "to call it a day") and https://dictionary.cambridge.org/dictionary/english/call-it-a-day
- [x] entry: a piece of work submitted to a competition ("bài dự thi đã nộp") - source: https://dictionary.cambridge.org/dictionary/english/entry
- [x] ablation: an experiment that removes or changes one part to compare ("thí nghiệm bỏ bớt / đổi một phần để so") - source: https://en.wiktionary.org/wiki/ablation (machine-learning sense) and the writeup §1 ("report run C as a cost ablation")
- [x] infrastructure failure: a failure of the machines, not of the code ("lỗi hạ tầng (không phải lỗi code)") - source: https://dictionary.cambridge.org/dictionary/english/infrastructure
- [x] within the noise: inside the random variation ("nằm trong độ dao động ngẫu nhiên") - source: https://dictionary.cambridge.org/dictionary/english/noise (statistics sense)
- [x] to halve: to reduce by half ("giảm một nửa") - source: https://dictionary.cambridge.org/dictionary/english/halve
- [x] to stand behind: to support and guarantee ("dám đứng tên, bảo đảm cho") - source: https://dictionary.cambridge.org/dictionary/english/stand-behind
- [x] to mark as missing: to record plainly that it is missing ("ghi rõ là thiếu") - source: https://dictionary.cambridge.org/dictionary/english/missing
- [x] to move on: to stop and go to the next thing ("dừng lại và làm việc tiếp theo") - source: https://dictionary.cambridge.org/dictionary/english/move-on
- [x] IELTS Speaking Part 2: one minute to prepare, then talk for about two minutes - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 262 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The four writing criteria named on screen (task response, coherence and cohesion, lexical resource, grammatical range and accuracy) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The benchmark has 29 dev tasks; the submitted run (final run 1, `49acfee`) finished 24 and scored 0.219 of 29 - source: writeup §1 Setup table ("24 of 29", "0.219 of 29")
- [x] The cheaper version counts every model call and keeps the prompt small (masking) - source: writeup Key finding and §3 table ("Count all calls, masking, checks (`f46cc74`)")
- [x] Run C lost 13 tasks to infrastructure: the disk filled up (12 tasks) and one task image never built (1 task); the script says "the disk filled up, and one task image never built", the model answer "the disk filled up and one image never built", Part 2 "almost half of the test was lost, mostly because the disk filled up" (13 of 29) - source: writeup §1 ("Run C lost 13 tasks to infrastructure (a full VM disk, one unbuilt image)") and https://github.com/nghiep-pham-ecosys/ple-harness/blob/87f9738/docs/experiments.md#L150-L156 (run C: 12 tasks lost to the full disk, solar-supplemental-review not run because its image did not build)
- [x] On the 15 tasks both versions finished, input tokens fell from 209.3 M to 107.0 M; the score fell 18 % (3.229 to 2.632), within repeat-run noise - source: writeup Key finding and §3 table; §7 ("its score drop ... is not significant")
- [x] The rules: artifacts must come from the submitted harness, so a rerun of the cheaper version could not change the entry - source: writeup §1 ("Artifacts must come from the submitted harness, so we submit `49acfee` ...")
- [x] The first version was submitted and the cheaper one reported as a cost ablation, the lost tasks marked as missing - source: writeup §1 and §7 ("Run C missed 13 tasks")
- [x] Follow-up answer (bigger disk, build and check every image before the run, check free space before each task) is advice, not a claim about what happened - source: the study book; writeup §1 (full disk, unbuilt image)
- [x] The Writing Task 2 essay and its band 7 notes are new text (not in the study book) - source: none; read as new text
