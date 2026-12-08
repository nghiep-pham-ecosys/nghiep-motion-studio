# Fact check: English for engineers: architecture walkthrough of a token-saving agent harness

Reviewed-by:
Date: 2026-12-08
Narration: d4b263727318

DRAFT for Nghiep's review: nothing below is ticked yet, so the gate's fact-check fails until a person checks each
claim, ticks it and writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word
(the Vietnamese gloss on screen), the IELTS test format it uses, and the story's numbers from the author's own public
benchmark repository. The narration hash is the one `motion-studio lesson` builds from `architecture-ple.lesson.md`; a
changed lesson or builder makes it stale (the gate prints the new one).

Changed from the study book: the study-book section has the words (a), the script (b), a four-step demo answer (c),
IELTS Speaking (d) and a quiz (e). The lesson format needs IELTS Writing Task 2 as part (e), so the Writing Task 2
essay (measure first or act quickly, 259 words) and its band 7 notes were written for the video and are NOT in the
study book: please read them as new text. The quiz and the voice-mode prompt are not part of the video. The script
and the answers were split into shorter sentences so each fits one subtitle cue; the meaning is unchanged. Three
wordings changed: the script says "An earlier full run finished nineteen tasks" (the study book says "My first full
run", but dev run 2 had already run all 29 tasks); the last checkpoint line is "it checks one thing. Does the
deliverable exist?"; the Part 2 cue card is two sentences ("You should say what was wasted and how you noticed it.
Then say what you changed and how you felt about the result."). The follow-up answer is the study book's, with the
answer hints in Vietnamese added. The step "send the transcript for grading" is left out of the three steps.

- [ ] harness: the framework that runs an agent, linking the model to tools and tasks ("khung chạy agent (nối model với tool và task)") - source: https://dictionary.cambridge.org/dictionary/english/harness (to control and use something)
- [ ] to walk someone through: to explain something to someone step by step ("trình bày từng bước cho ai") - source: https://dictionary.cambridge.org/dictionary/english/walk-through
- [ ] leak: a loss that happens without being noticed ("chỗ rò (tốn mà không thấy)") - source: https://dictionary.cambridge.org/dictionary/english/leak
- [ ] hard cap: a limit that cannot be passed ("trần cứng (không vượt được)") - source: https://dictionary.cambridge.org/dictionary/english/cap (a limit on the amount)
- [ ] compaction: shortening the conversation that goes to the model ("nén hội thoại (cắt bớt prompt)") - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/design-2026-12-05.md (H2)
- [ ] to re-read: to read again ("đọc lại") - source: https://dictionary.cambridge.org/dictionary/english/reread
- [ ] deliverable: a thing that must be handed in ("sản phẩm phải nộp") - source: https://dictionary.cambridge.org/dictionary/english/deliverable
- [ ] checkpoint: a point where something is checked ("mốc kiểm tra") - source: https://dictionary.cambridge.org/dictionary/english/checkpoint
- [ ] reasoning effort: how much reasoning the model does before it answers ("mức suy luận của model") - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/experiments.md (dev run B2, `REASONING_EFFORT` medium)
- [ ] points per million tokens: score divided by millions of input tokens ("điểm trên mỗi triệu token") - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/experiments.md (dev run B1 and B2)
- [ ] IELTS Speaking Part 2: one minute to prepare with a cue card, then up to two minutes of speaking - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [ ] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 259 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [ ] The four writing criteria named on screen (task response, coherence and cohesion, lexical resource, grammatical range and accuracy) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [ ] The run before the fixes (final1) finished 19 tasks with 222.4 M input tokens ("two hundred and twenty-two million") - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/experiments.md (final run 1) and https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/design-2026-12-05.md (§1)
- [ ] Three leaks: notes (summary) calls 42.2 M tokens, 19 % ("almost one fifth"), not counted by the budget; compaction set at 90 k while prompts grew to 128-228 k ("past two hundred thousand"); 21 % of tool calls re-read a file already read ("one in five") - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/design-2026-12-05.md (§1, W1, W3)
- [ ] Four changes: every call counts (H1), compaction cuts to a target of 60,000 tokens in one pass (H2), the harness shows notes.md every 25 calls (H3), package checkpoints at 30, 50 and 80 % of the budget (H4) - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/experiments.md (harness changes for dev run B) and https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/submission.yaml (COMPACT_AT_TOKENS 90000, COMPACT_TARGET_TOKENS 60000)
- [ ] On the five-task test input tokens fell by 27 %; points per M input tokens stayed equal after the fixes (0.0294 vs 0.0295) and doubled with effort medium (0.0605) - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/experiments.md (dev run B1 and B2)
- [ ] The harness is a small server that runs a loop per task (call the model, run the tools, add the results); a judge grades the deliverables - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/serve.py and https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/competition-fit-2026-12-05.md (§2)
- [ ] The demo paragraph is an illustration of the checkpoint (H4), not a quote from one real step log; one task moved a lot between runs (landscape-sheet-revision 0.922 → 0.390 → 0.805) - source: https://github.com/nghiep-pham-ecosys/ple-harness/blob/main/docs/experiments.md (dev run B1 and B2)
