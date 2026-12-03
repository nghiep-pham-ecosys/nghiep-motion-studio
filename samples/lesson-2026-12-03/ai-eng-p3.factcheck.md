# Fact check: English for engineers: A format check next to the LLM judge

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-03)
Date: 2026-12-03
Narration: 6c7e91cf8ebb

DRAFT for Nghiep's review: nothing below is ticked yet, so the gate's fact-check fails until a person checks each
claim, ticks it and writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word
(the Vietnamese gloss on screen), the IELTS test format it uses, the prompt caching behaviour named in the follow-up
answer, and the story's numbers from the author's own post. The narration hash is the one `motion-studio lesson`
builds from `ai-eng-p3.lesson.md`; a changed lesson or builder makes it stale (the gate prints the new one).
The study book's part (c) has three interview questions; the lesson format has one question and one follow-up, so
the video uses question 1 (evaluation) and question 3 (prompt caching) and leaves out question 2 (agent loops). The
Part 2 answer is told as "a learning project I reviewed". Long sentences were split so each fits one subtitle cue,
and the essay gained four short sentences: the study-book essay had about 220 words, under the 250 minimum.

- [x] rubric: a set of criteria for scoring ("bảng tiêu chí chấm") - source: https://dictionary.cambridge.org/dictionary/english/rubric
- [x] deterministic: the same result for the same input every time ("cho cùng kết quả mỗi lần") - source: https://dictionary.cambridge.org/dictionary/english/deterministic
- [x] to gate (a release): to let a release through or stop it ("chặn / cho qua một bản phát hành") - source: https://dictionary.cambridge.org/dictionary/english/gate
- [x] informational: giving information only, here a check that does not block ("chỉ để tham khảo, không chặn") - source: https://dictionary.cambridge.org/dictionary/english/informational
- [x] a blind spot: an area someone does not see or notice ("điểm mù") - source: https://dictionary.cambridge.org/dictionary/english/blind-spot
- [x] to calibrate: to check or adjust against a standard ("hiệu chỉnh, so với chuẩn") - source: https://dictionary.cambridge.org/dictionary/english/calibrate
- [x] a regression: a new version that works worse than the old one ("lỗi lùi") - source: https://en.wikipedia.org/wiki/Software_regression
- [x] stop reason: the field stop_reason of a Messages API response says why the model stopped (end_turn, tool_use, max_tokens, ...) ("lý do mô hình dừng") - source: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
- [x] a prefix: the first part of something, here the start of a prompt ("phần đầu (của prompt)") - source: https://dictionary.cambridge.org/dictionary/english/prefix
- [x] trade-off: a balance between two opposing things ("sự đánh đổi") - source: https://dictionary.cambridge.org/dictionary/english/trade-off
- [x] Prompt caching caches the prompt prefix up to a cache breakpoint (tools, then system, then messages); content that changes after the breakpoint does not break the cached prefix - source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching (checked 2026-12-03)
- [x] The usage block reports cache hits as cache_read_input_tokens - source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching (checked 2026-12-03)
- [x] A cache write costs more than a normal input token, and a cache entry has a lifetime (5 minutes by default, 1 hour as an option), so calls further apart than the lifetime pay the write price again - source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching and https://platform.claude.com/docs/en/about-claude/pricing (checked 2026-12-03)
- [x] IELTS Speaking Part 2: one minute to prepare with a cue card, then up to two minutes of speaking - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 260 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The story's numbers (an LLM judge scoring posts on five things; it passed five of five posts in the first week; a format check found all five ended without an open question) are the author's own results - source: the post "A format check next to the LLM judge" (lab-to-prod content/2026-W48/2026-11-26-ai-eng-p3/post.md)
