# Fact check: English for engineers: standup update on a benchmark run that hit its spend cap

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-08)
Date: 2026-12-07
Narration: f0f24dfe66d4

Checked on 2026-12-08: all 17 claims hold and are ticked. The first render had two wrong story numbers ("Eight
tasks failed in a few seconds" and "over sixty million tokens"); the script was changed to "Eleven tasks failed in a
few seconds" and "sixty to seventy million tokens" (story, listen again, shadowing and model answer), checked again
against the run-2 `results.json` and trial logs, and the video was rendered again. The Anki example of "spend cap"
now says "partway through the run" instead of "halfway through the run". Dictionary senses were checked against the
Cambridge entries, the IELTS format against ielts.org, and the story numbers against the run-2 `results.json` and
trial logs behind the ple-harness docs.

Original draft note: nothing below was ticked, so the gate's fact-check fails until a person checks each
claim, ticks it and writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word
(the Vietnamese gloss on screen), the IELTS test format it uses, and the story's numbers from the author's own public
benchmark repository. The narration hash is the one `motion-studio lesson` builds from `standup-ple.lesson.md`; a
changed lesson or builder makes it stale (the gate prints the new one).

Changed from the study book: the study-book section has the words (a), the script (b), a voice-mode standup with
three questions (c) and a quiz (d). The lesson format needs one model answer, IELTS Speaking and IELTS Writing Task 2,
so these parts were written for the video and are NOT in the study book: the model standup answer (last week, this
week, blockers, built from the script's own facts), the IELTS Speaking sample (Part 1, the Part 2 cue card "a time
something cost more than you expected" and its answer, Part 3, the phrases) and the Writing Task 2 essay (budgets and
deadlines against creativity, 258 words) with its band 7 notes. Please read them as new text. The study book's follow-up
"How much did that cost?" and the script's last line ("Every cost so far came out of credits, not real money") are
left out: no personal money facts in a public video. The follow-up is now "What exactly does the token budget do?",
answered from ple-harness PR #4; the script now ends "The writeup is still on track for the deadline", and the Anki
example of "credits" is "New cloud accounts often come with free credits." The quiz and the voice-mode prompt are not
part of the video. Two script sentences were split so each fits one subtitle cue ("It
ran on a cloud machine." and "Then I'll tear down the machine.").

- [x] spend cap: a spending limit that stops a service when it is reached ("trần chi tiêu (tự dừng dịch vụ)") - source: https://dictionary.cambridge.org/dictionary/english/cap (a limit on the amount of money)
- [x] to hit a limit: to reach a limit ("chạm giới hạn") - source: https://dictionary.cambridge.org/dictionary/english/hit (to reach a level)
- [x] credits: an amount of free use given by a provider, spent before any payment ("tiền dùng thử miễn phí") - source: https://dictionary.cambridge.org/dictionary/english/credit
- [x] runaway task: a task that keeps running out of control ("tác vụ chạy mất kiểm soát") - source: https://dictionary.cambridge.org/dictionary/english/runaway
- [x] token budget: a limit on the number of model tokens a task may use ("hạn mức token") - source: https://github.com/nghiep-pham-ecosys/ple-harness/pull/4 (TOKEN_BUDGET)
- [x] to misread an error: to understand an error message wrongly ("đọc nhầm lỗi") - source: https://dictionary.cambridge.org/dictionary/english/misread
- [x] root cause: the basic reason a problem happens ("nguyên nhân gốc") - source: https://dictionary.cambridge.org/dictionary/english/root (root, CAUSE/ORIGIN: the cause or origin of something bad; the root-cause page has no entry of its own)
- [x] blocker: something that stops work from going on ("việc đang chặn") - source: https://dictionary.cambridge.org/dictionary/english/blocker
- [x] on track: likely to reach the planned result in time ("đúng tiến độ") - source: https://dictionary.cambridge.org/dictionary/english/on-track
- [x] to tear down: to remove a machine or other cloud resources ("dỡ bỏ (máy, tài nguyên)") - source: https://dictionary.cambridge.org/us/dictionary/english/tear-down (to intentionally destroy a structure; the machine and cloud resources sense is the usual cloud usage of it)
- [x] IELTS Speaking Part 2: one minute to prepare with a cue card, then about two minutes of speaking (the page: keep talking for 2 minutes; the video states only the one minute) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: an essay of at least 250 words in no more than 40 minutes (the sample has 258 words; the video states neither number) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The four writing criteria named on screen (task response, coherence and cohesion, lexical resource, grammatical range and accuracy) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The story's numbers are the author's own results on the public Kaggle PLE benchmark repository: 29 practice (dev) tasks and a score of 0.17 (0.173 of 29, dev run 2) - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/writeup/draft.md (the runs table)
- [x] Eleven tasks failed within a few seconds with 403 "Spend cap breached": run 2's `results.json` has 11 tasks that ended in 4-19 s (emergency-spillway-check, cooling-water-flush-plan, fill-compaction-acceptance, wind-diaphragm-shear, shoring-design-verification, the three rubric tasks pre-application-capacity-response, permission-to-operate-memo and backfeed-energization-reply, roof-deck-design, and seismic-diaphragm-shear and lv-cable-sizing in attempt 3), and every one of their trial logs has 403 "Spend cap breached" (the failure analysis counts 8 because it files 3 of them under their run-3 result; PR #4 counts 6 structural tasks) - source: ple-harness run-2 `results.json` and trial logs (runs/vm-2026-12-04, ple-harness-20261203-090101), https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/failure-analysis-2026-12-04.md (row A) and https://github.com/nghiep-pham-ecosys/ple-harness/pull/4
- [x] Three runaway tasks each sent sixty to seventy million input tokens and scored 0: data-hall-device-takeoff 67.0 M, data-hall-mep-routing 68.4 M and data-hall-mep-routing-offset 59.97 M (60.0 M rounded), all with score 0.0 in run 2 - source: ple-harness run-2 `results.json`, https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/writeup/draft.md (68.4 M and 60.0 M for 0) and https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/failure-analysis-2026-12-04.md (67 M)
- [x] The token budget counts input tokens over the whole task; past it the agent stops and writes its summary - source: https://github.com/nghiep-pham-ecosys/ple-harness/pull/4
