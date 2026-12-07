# Fact check: English for engineers: standup update on a benchmark run that hit its spend cap

Reviewed-by:
Date: 2026-12-07
Narration: 06b358b0942c

DRAFT for Nghiep's review: nothing below is ticked yet, so the gate's fact-check fails until a person checks each
claim, ticks it and writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word
(the Vietnamese gloss on screen), the IELTS test format it uses, and the story's numbers from the author's own public
benchmark repository. The narration hash is the one `motion-studio lesson` builds from `standup-ple.lesson.md`; a
changed lesson or builder makes it stale (the gate prints the new one).

Changed from the study book: the study-book section has the words (a), the script (b), a voice-mode standup with
three questions (c) and a quiz (d). The lesson format needs one model answer, IELTS Speaking and IELTS Writing Task 2,
so these parts were written for the video and are NOT in the study book: the model standup answer (last week, this
week, blockers, built from the script's own facts), the IELTS Speaking sample (Part 1, the Part 2 cue card "a time
something cost more than you expected" and its answer, Part 3, the phrases) and the Writing Task 2 essay (budgets and
deadlines against creativity, 259 words) with its band 7 notes. Please read them as new text. The study book's follow-up
"How much did that cost?" and the script's last line ("Every cost so far came out of credits, not real money") are
left out: no personal money facts in a public video. The follow-up is now "What exactly does the token budget do?",
answered from ple-harness PR #4; the script now ends "The writeup is still on track for the deadline", and the Anki
example of "credits" is "New cloud accounts often come with free credits." The quiz and the voice-mode prompt are not
part of the video. Two script sentences were split so each fits one subtitle cue ("It
ran on a cloud machine." and "Then I'll tear down the machine.").

- [ ] spend cap: a spending limit that stops a service when it is reached ("trần chi tiêu (tự dừng dịch vụ)") - source: https://dictionary.cambridge.org/dictionary/english/cap (a limit on the amount of money)
- [ ] to hit a limit: to reach a limit ("chạm giới hạn") - source: https://dictionary.cambridge.org/dictionary/english/hit (to reach a level)
- [ ] credits: an amount of free use given by a provider, spent before any payment ("tiền dùng thử miễn phí") - source: https://dictionary.cambridge.org/dictionary/english/credit
- [ ] runaway task: a task that keeps running out of control ("tác vụ chạy mất kiểm soát") - source: https://dictionary.cambridge.org/dictionary/english/runaway
- [ ] token budget: a limit on the number of model tokens a task may use ("hạn mức token") - source: https://github.com/nghiep-pham-ecosys/ple-harness/pull/4 (TOKEN_BUDGET)
- [ ] to misread an error: to understand an error message wrongly ("đọc nhầm lỗi") - source: https://dictionary.cambridge.org/dictionary/english/misread
- [ ] root cause: the basic reason a problem happens ("nguyên nhân gốc") - source: https://dictionary.cambridge.org/dictionary/english/root-cause
- [ ] blocker: something that stops work from going on ("việc đang chặn") - source: https://dictionary.cambridge.org/dictionary/english/blocker
- [ ] on track: likely to reach the planned result in time ("đúng tiến độ") - source: https://dictionary.cambridge.org/dictionary/english/on-track
- [ ] to tear down: to remove a machine or other cloud resources ("dỡ bỏ (máy, tài nguyên)") - source: https://dictionary.cambridge.org/dictionary/english/tear-down
- [ ] IELTS Speaking Part 2: one minute to prepare with a cue card, then up to two minutes of speaking - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [ ] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 259 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [ ] The four writing criteria named on screen (task response, coherence and cohesion, lexical resource, grammatical range and accuracy) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [ ] The story's numbers are the author's own results on the public Kaggle PLE benchmark repository: 29 practice (dev) tasks and a score of 0.17 (0.173 of 29, dev run 2) - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/writeup/draft.md (the runs table)
- [ ] Eight tasks failed within seconds with 403 "Spend cap breached" (failure analysis: 8 within 4-19 s; note that PR #4 counts 6 structural tasks within 7-19 s) - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/failure-analysis-2026-12-04.md (row A) and https://github.com/nghiep-pham-ecosys/ple-harness/pull/4
- [ ] Three runaway tasks used over sixty million input tokens each and scored 0 (60-68 M) - source: https://github.com/nghiep-pham-ecosys/ple-harness/pull/4
- [ ] The token budget counts input tokens over the whole task; past it the agent stops and writes its summary - source: https://github.com/nghiep-pham-ecosys/ple-harness/pull/4
