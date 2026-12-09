# Fact check: English for engineers: technical interview on tool schemas, units and MCP tool errors

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-09; claims checked against sources by Claude Code)
Date: 2026-12-10
Narration: be54120f5fc3

DRAFT for Nghiep's review (written by the lane on 2026-12-09): nothing below is ticked yet, so the gate's fact-check
fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. What the video states as
fact: the meaning of each word (the Vietnamese gloss on screen), the IELTS test format it uses, the MCP error rules,
and the story's numbers from two public Lab to Prod posts (AI Engineering part 5 and part 6) and the Cloud & DevOps
part 4 post. The narration hash is the one `motion-studio lesson` builds from `tech-interview.lesson.md`; a changed
lesson or builder makes it stale (the gate prints the new one).

Changed from the study book: the study-book section has the words (a), the script (b), five technical interview
questions (c) and a quiz (d). The lesson format holds one model answer with one follow-up, so (c) is question 1 ("How
do you design tool schemas for an LLM agent?") with the follow-up the section prepared for it ("How would you test
whether the model reads the units?"); questions 2 to 5, the voice-mode prompt, the quiz, the schedule and the
listening times are not part of the video. The format needs IELTS Speaking as part (d) and IELTS Writing Task 2 as
part (e): the Part 1, Part 2 and Part 3 answers, the band 7 phrases, the essay (agree or disagree: "automatic checks
can now replace human review of technical work", 253 words) and its band 7 notes were written for the video from the
section's own facts and are NOT in the study book: please read them as new text. To keep the video inside 30 min
(a 260-word script rendered 1920 s on 2026-12-09), the script was cut from about 300 to about 210 words: it drops
"Last month I gave ... an agent layer" (the tool count stays), "and a validator that names the bad field", "because
four is a valid, positive number", the example description ("cubic metres per second, greater than zero") and "That
text is all the model ever sees of the unit", "I put an MCP server around the tools. The specification has two error
paths", the Python SDK 2 trap, "Then I tested the errors like answers" and "not a number ... with no model call". Long
sentences were split so each fits one subtitle cue: "The flow was zero point zero zero four cubic metres per second",
"Its code is minus thirty-two thousand six hundred and two", "But bad input is a normal result, with isError set to
true. So is a loop that does not converge", and the limit as two questions ("Does it read the units? Does it recover
from the errors?"). The model answer (Q1, 174 words in the study book) is cut to 133 words in four labelled parts;
it says "In my simulation library, a negative volume was rejected at once", "For a flow, it says 'cubic metres per
second, greater than zero'" (the study book: "volumetric flow, cubic metres per second, greater than zero") and
"Ten fixed cases, each tied to a hand-checked test, pass with no LLM call" (the study book: "pass 10 of 10"). The
follow-up answer is split into five sentences, with Vietnamese hints added. The (d) intro line "Band 7 cần ..." is
the same generic line as earlier lessons. The listening item above part (a) is not in the video.

Sources for the story: the Lab to Prod posts "A tool schema checks the range, not the unit" (AI Engineering part 5)
https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/1b1711f/content/2026-W50/2026-12-08-ai-eng-p5/post.md, "Two
kinds of MCP tool errors" (part 6) https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/1b1711f/content/2026-W50/2026-12-09-ai-eng-p6/post.md
and "Tested against a fake, then the live record" (Cloud & DevOps part 4)
https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/1b1711f/content/2026-W50/2026-12-10-cloud-p4/post.md.

- [x] a schema: a formal description of data and its structure ("lược đồ, khuôn mô tả dữ liệu") - source: https://en.wiktionary.org/wiki/schema (markup-languages sense: "A formal description of data, data types, and data file structures")
- [x] to validate: to check that something is valid ("kiểm tra hợp lệ") - source: https://en.wiktionary.org/wiki/validate ("To check or prove the validity of; verify")
- [x] a unit slip: a mistake in the unit ("nhầm đơn vị") - source: https://en.wiktionary.org/wiki/slip (noun: "A mistake or error")
- [x] to slip through: to get past a check without being caught ("lọt qua (không bị bắt)") - source: https://en.wiktionary.org/wiki/slip_through ("To get past an inspection or procedure without any issue")
- [x] a field path: the path to the wrong field, for example $.volume ("đường dẫn tới trường bị sai") - source: P5 post ("$.volume: must be > 0, got -2.0") and https://www.rfc-editor.org/rfc/rfc9535 (JSONPath, `$` is the root)
- [x] a protocol error: an error at the JSON-RPC protocol level ("lỗi giao thức (tầng JSON-RPC)") - source: https://modelcontextprotocol.io/specification/2025-11-25/server/tools (Error Handling: "Protocol Errors: Standard JSON-RPC errors for issues like: Unknown tools")
- [x] to self-correct: to correct itself without outside help ("tự sửa") - source: https://en.wiktionary.org/wiki/self-correct and the MCP tools page ("actionable feedback that language models can use to self-correct")
- [x] to converge: of an iterative process, to reach a stable end point ("hội tụ") - source: https://en.wiktionary.org/wiki/converge (computing sense)
- [x] a fake (client): a working stand-in used in tests, not fit for production ("bản giả dùng trong test") - source: https://martinfowler.com/articles/mocksArentStubs.html ("Fake objects actually have working implementations, but usually take some shortcut which makes them not suitable for production")
- [x] least privilege: giving only the permissions a task needs ("quyền tối thiểu") - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html ("Apply least-privilege permissions")
- [x] IELTS Speaking Part 2: one minute to prepare, then talk for about two minutes - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk ... keep talking for 2 minutes")
- [x] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 253 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The four writing criteria named on screen (task response, coherence and cohesion, lexical resource, grammatical range and accuracy) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The library has 9 tools, one JSON Schema per operation; the validator names the bad field - source: P5 post ("one JSON Schema per operation, 9 tools in all"; "names the bad field")
- [x] Flow 0.004 m3/s gives conversion 0.83; the flow typed as 4 (meant litres per second) is accepted and the conversion drops to 0.005 with no error; Part 2 says "from more than eighty percent to under one percent" (0.8333 and 0.0050) - source: P5 post (toy CSTR call: "right units: X = 0.8333", "flow written as 4 ... accepted, X = 0.0050", "drops from 0.83 to 0.005, and nothing fails")
- [x] A negative volume is rejected at once, with the field path - source: P5 post ("volume -2: rejected, with the field path")
- [x] A schema checks type and range, not the unit; every field description now states its unit, for a flow "m3/s, > 0" (spoken "cubic metres per second, greater than zero") - source: P5 post ("a schema checks type and range"; "volumetric flow Q, m3/s, > 0")
- [x] 10 fixed evaluation cases, each tied to a hand-checked test, pass with no LLM call - source: P5 post ("10 fixed evaluation cases, each tied to the hand-checked test it came from ... 10/10 pass with no LLM call")
- [x] Not tested yet: whether a model reads the units (script, model answer) - source: P5 post ("Not tested yet: whether a model actually reads the units")
- [x] An unknown tool is a protocol error, code -32602 - source: P6 post ("unknown tool name: protocol error -32602") and the MCP tools page (example protocol error with code -32602, "Unknown tool")
- [x] Bad input and a loop that does not converge come back as a normal result with isError set to true, so the model can read it and correct the call - source: P6 post ("A tool execution error is a normal result with isError set, for invalid input and business logic failures. Clients should pass those to the model to correct the call"; "a recycle loop that did not converge: result with isError")
- [x] The evaluation set grew from 11 to 25 cases; 5 expect an error; all 25 pass - source: P6 post ("grew from 11 to 25 cases. 5 of the new ones expect a structured error ... 25/25 pass")
- [x] Not tested yet: whether a model recovers from the errors - source: P6 post ("Not tested here: whether a model recovers from these errors")
- [x] Follow-up answer (same task twice, with the unit only in the description and with no unit; count wrong-unit values; plausibility bounds) is a test plan, not a claim about what happened - source: the study book (sample follow-up answer)
- [x] Part 2 story (a flow typed as four, meant in litres per second, accepted without an error; every field now says its unit) retells the P5 toy example - source: P5 post
- [x] The essay's examples (a validator that accepts a positive number in the wrong unit; a test with a fake that passes while the real service refuses a request) are general cases drawn from the P5 and Cloud & DevOps P4 posts - source: P5 post; P4 post ("passed 3 tests" with a fake HTTP client; live, "0 of 2 first comments")
- [x] The IELTS Speaking answers (Part 1, Part 2, Part 3), the band 7 phrases, the Writing Task 2 essay and its band 7 notes are new text (not in the study book) - source: none; read as new text
