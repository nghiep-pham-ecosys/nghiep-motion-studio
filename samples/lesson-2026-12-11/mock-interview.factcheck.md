# Fact check: English for engineers: Check an agent's cost cap before the call

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-10; claims checked against sources by Claude Code)
Date: 2026-12-11
Narration: 4c28ebe132c3

DRAFT for Nghiep's review (written by the lane on 2026-12-10): nothing below is ticked yet, so the gate's fact-check
fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. What the video states as
fact: the meaning of each word (the Vietnamese gloss on screen), the IELTS test format it uses, the price of Claude
Haiku 5.5, and the story's numbers from two public Lab to Prod posts (AI Engineering part 7 and Cloud & DevOps part 4).
The narration hash is the one `motion-studio lesson` builds from `mock-interview.lesson.md`; a changed lesson or
builder makes it stale (the gate prints the new one). The lane checked every claim below against its source on
2026-12-10 (Wiktionary, ielts.org and the Claude pricing page fetched that day; the posts and `cost_cap.py` read at
lab-to-prod commit 1b1711f, and `cost_cap.py` run again with the same output).

Changed from the study book: the section has 12 words (a), the script (b), a mock round of three questions (c), IELTS
Speaking (d), IELTS Writing Task 2 (e) and a quiz (f). The lesson format holds one model answer with one follow-up, so
(c) is question 2 ("How would you stop an agent from spending too much?"). "Tell me about yourself" is left out (it is
about the author's own career), and so is the STAR question 3 (its story is already the IELTS Part 2 answer). The
follow-up is the one the section prepared, "Why not just set a turn limit?"; the section gives only Vietnamese hints
for it, so its English answer is NEW TEXT written for the video from those hints and the p7 post. To keep the video
under 30 minutes (2,509 spoken words were estimated at about 1,940 s), these were cut: the words "list price" and
"mock mode" (10 words), the Q2 sentence about the three stop conditions (the script says it), "for small daily things
..." and "So I prefer to start small ..." in Part 1, "Every extra step adds something" and "A project that takes
twice as long ..." in Part 3, and six of the twelve band 7 phrases (start small, page through, a fake version of, I'd
argue, to some extent, state clearly what you haven't tested; the answers keep most of them). The Q2 answer was
rewritten in four labelled parts (about 105 words; the study book has about 190 in one paragraph), and the Part 2
answer was cut from about 190 to about 125 words (the sentence "it still worked on ordinary picture posts" is gone).
Long sentences were split so each fits one subtitle cue (script, Part 1 to 3, cue card, essay prompt), and the essay
prompt reads "Some people think new products should be tested thoroughly before release". Script edits: "Many people
check the total after each call" became "It is tempting to check the total after each call" (the p7 post's own
wording; the W50 fact check cut "a common mistake"), "by the time that check fires" became "when that check fires",
the toy run names its cap ("just four thousandths of a dollar") and ends "stopped just under the cap" (189 words).
The essay (about 235 words in the study book) gained "For example, a phone app may work well in the office but fail
on a slow network" and "Testing finds the problems we can imagine" (NEW TEXT, general examples) so it reaches the
250-word minimum (257 words); "however careful", "Yet the company" and "early testing" are small rewordings to fit
one cue. The (d) intro line "Band 7 cần ..." is the same generic line as earlier lessons. The Anki example for
"output ceiling" says "max tokens", not `max_tokens`, so the voice reads it. The listening item, the schedule, the
voice-mode prompt and the quiz are not part of the video.

Sources for the story: the Lab to Prod posts "Check an agent's cost cap before the call" (AI Engineering part 7)
https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/1b1711f/content/2026-W50/2026-12-11-ai-eng-p7/post.md with its
script `cost_cap.py` and `cost_cap.expected` in the same folder, and "Tested against a fake, then the live record"
(Cloud & DevOps part 4) https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/1b1711f/content/2026-W50/2026-12-10-cloud-p4/post.md.

- [x] cost cap: an upper limit on what one run may spend ("trần chi phí cho một lượt chạy") - source: https://en.wiktionary.org/wiki/cap (noun: "An artificial upper limit or ceiling") and the P7 post ("a cost cap")
- [x] stop condition: a condition that ends the agent loop ("điều kiện dừng") - source: P7 post ("Its agent loop has three stop conditions: the model's stop_reason, a turn limit and a cost cap")
- [x] turn limit: a maximum number of turns ("giới hạn số lượt") - source: P7 post ("a turn limit")
- [x] output ceiling: the most one call's output can cost, max_tokens times the output price ("mức trần tiền output của một lần gọi") - source: https://en.wiktionary.org/wiki/ceiling ("The upper limit of an object or action") and P7 post ("The ceiling is max_tokens times the output price")
- [x] a lower bound: a value at or below the true one ("cận dưới (thực tế có thể cao hơn)") - source: https://en.wiktionary.org/wiki/lower_bound ("A value that is less than or equal to every element of a given set of values")
- [x] to tighten (a check): to make it tighter, closer to the true value ("làm cho phép kiểm chặt hơn") - source: https://en.wiktionary.org/wiki/tighten ("To make tighter") and P7 post ("Counting input tokens first would tighten it")
- [x] a fake HTTP client: a working stand-in for the HTTP client, used in tests ("client HTTP giả dùng trong test") - source: https://martinfowler.com/articles/mocksArentStubs.html ("Fake objects actually have working implementations, but usually take some shortcut") and the P4 post ("passed 3 tests" with a fake HTTP client)
- [x] unverified: not yet confirmed ("chưa kiểm chứng") - source: https://en.wiktionary.org/wiki/unverified ("Not yet confirmed; not verified")
- [x] the live record: the record of the real run ("bản ghi từ lần chạy thật") - source: P4 post (title "Tested against a fake, then the live record"; "Then the publish record answered")
- [x] to refuse: to decline a request ("từ chối (request bị từ chối)") - source: https://en.wiktionary.org/wiki/refuse ("To decline (a request or demand)")
- [x] IELTS Speaking Part 2: one minute to prepare, then talk for about two minutes - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes (the sample has 257 words, counted on 2026-12-10; the video does not state the count) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("You must write a minimum of 250 words"; "no more than 40 minutes")
- [x] The four writing criteria named on screen (task response, coherence, lexical resource, grammar) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("Task achievement/response", "Coherence and cohesion", "Lexical resource", "Grammatical range and accuracy")
- [x] The agent loop in the author's Claude course has three stop conditions (stop reason, turn limit, cost cap) and checks the cap before each call - source: P7 post ("three stop conditions: the model's stop_reason, a turn limit and a cost cap. The cost cap is checked before each call, not after")
- [x] Checked after a call, the call that broke the cap is already paid for - source: P7 post ("By the time that check fires, the call that broke the cap is already paid for")
- [x] The rule: spent so far plus the output ceiling of the next call; if that passes the cap, stop; the ceiling is max tokens times the output price - source: P7 post ("does the money spent so far, plus the output ceiling of the next call, pass the cap? Then stop. The ceiling is max_tokens times the output price")
- [x] Toy run with a cap of four thousandths of a dollar ($0.004): checking after made 5 calls and went over; checking before made 4 calls and stopped just under the cap - source: P7 post ("A toy run with made-up token counts and a $0.004 cap: check after: 5 calls, $0.005224, over the cap; check before: 4 calls, $0.003924, under the cap") and cost_cap.expected
- [x] It is only a lower bound: the check leaves the input out, the input grows every turn, and counting input tokens first would tighten it - source: P7 post ("It is a lower bound. The check leaves out the input, which grows every turn as the history goes back in. Counting input tokens first would tighten it")
- [x] Lesson line: max tokens turns cost into a number you know before the call - source: P7 post ("The lesson: max_tokens turns cost into a number you know before the call")
- [x] Claude Haiku 5.5 output costs fifty cents per million tokens, for prompts up to a hundred thousand tokens - source: https://platform.claude.com/docs/en/about-claude/pricing ("Claude Haiku 5.5 (for prompts up to 100,000 tokens) ... $0.50 / MTok" output; checked 2026-12-10)
- [x] A 1024-token call has a ceiling of about half a thousandth of a dollar (1024 x $0.50 / 1,000,000 = $0.000512) - source: P7 post ("max_tokens = 1024, that is $0.000512 per call") and cost_cap.expected ("1024 x $0.50/MTok = $0.000512")
- [x] Follow-up answer (a turn limit counts calls, not money; the input grows every turn because the history goes back in; the same number of turns can cost very different amounts; keep the turn limit to stop a loop that never ends) is NEW TEXT, reasoning from the post - source: P7 post ("the input, which grows every turn as the history goes back in"); cost_cap.py (input tokens 3000 to 10500 per toy turn)
- [x] Part 2 story (a program that publishes posts; a document readers page through; tested only against a fake; all tests passed; a list of what the fake could not prove; posts appeared, the automatic comment with a link was refused both times; that step was on the list; cause not found yet) retells the P4 post - source: P4 post ("passed 3 tests"; "The pull request said what the fake left open ... the first comment on a rest/posts post, all unverified live"; "both document posts went out. On both, the first comment with the blog link was refused"; "I do not know the cause yet")
- [x] The IELTS Speaking answers (Part 1, Part 3), the band 7 phrases and the essay are from the study book, shortened; the follow-up answer, the essay's phone-app example and "Testing finds the problems we can imagine" are new text - source: none; read as new text
