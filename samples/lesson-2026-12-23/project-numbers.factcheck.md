# Fact check: Job Interview English: Explain a Project With Numbers

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-23
Narration: 008919b68ac1

Draft of 2026-12-17. No claim is ticked until a person has checked it and written a name after `Reviewed-by:`.
The facts are copied from the project video of the same day (explainer-2026-12-23).
Pull requests 53 and 135 of ecosys were opened again on 2026-12-17.

Every page below was opened on 2026-12-17.

Read these first:

- Alex Example is made up, and so is his practice interview. The story says so. 50 to 30 minutes comes from alex.yaml.
- Nothing here is about a real application, employer or interview. The speaker does not say that he used the tool to apply.
- The hole ("5k" was not seen) was real. It was fixed on 2026-12-17 (ecosys pull request 135, two new tests).
- Written for this lesson, with no earlier source: the story, the model answer, the follow-up, all IELTS answers and the essay.

- [x] vague: "chung chung, mơ hồ"; example "'A lot' is too vague for an interview." - source: https://en.wiktionary.org/wiki/vague ("Not clearly expressed; stated in indefinite terms")
- [x] to cut from fifty to thirty: "giảm từ 50 xuống 30"; example "He cut the job from fifty minutes to thirty." - source: https://en.wiktionary.org/wiki/cut ("To reduce, especially intentionally")
- [x] to cut by forty percent: "giảm 40 phần trăm"; example "That cuts the time by forty percent." - source: https://en.wiktionary.org/wiki/cut ("To reduce, especially intentionally"; (50 - 30) / 50 = 40 %)
- [x] to measure: "đo"; example "How did you measure that?" - source: https://en.wiktionary.org/wiki/measure ("To ascertain the quantity of a unit of material via calculated comparison with respect to a standard")
- [x] the outcome: "kết quả cuối cùng"; example "Start with the outcome, then explain the work." - source: https://en.wiktionary.org/wiki/outcome ("That which is produced or occurs as a result of an event or process")
- [x] a ballpark figure: "con số ước chừng"; example "I can give you a ballpark figure." - source: https://en.wiktionary.org/wiki/ballpark_figure ("An educated guess or estimation within acceptable bounds")
- [x] off the top of my head: "nhớ ngay, không cần tra"; example "I don't know it off the top of my head." - source: https://en.wiktionary.org/wiki/off_the_top_of_one%27s_head ("without careful thought, preparation, or investigation")
- [x] to be in charge of: "phụ trách"; example "Say what you were in charge of." - source: https://en.wiktionary.org/wiki/in_charge ("Having the responsibility of leading or overseeing")
- [x] to dig deeper: "hỏi sâu hơn"; example "A good interviewer will dig deeper." - source: https://en.wiktionary.org/wiki/dig ("To investigate, to research")
- [x] to leave out: "bỏ ra, không nhắc tới"; example "Leave out the numbers you can't explain." - source: https://en.wiktionary.org/wiki/leave_out ("To omit, to not include, to neglect to mention")
- [x] The job took 50 minutes and now takes 30 (made-up person) - source: samples/explainer-2026-12-23/alex.yaml, fact ach-acme-speed
- [x] 50 to 30 minutes is 40 % less time, but about 1.67 times as fast, so "forty percent faster" is wrong (a note on screen, in Vietnamese) - source: arithmetic: 20 / 50 = 0.40 and 50 / 30 = 1.67
- [x] The tool builds a CV from a file of facts and refuses a number that is in no fact with an ID; a CV is a list of IDs - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/53 ("every number sits inside a fact with an id") and samples/explainer-2026-12-23/cv-facts.md
- [x] A corrected fact is right in the next build of every CV - source: samples/explainer-2026-12-23/cv-facts.talk.md ("When you correct a fact, the next build of every CV has it right")
- [x] It came with 13 tests - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/53 ("13 new tests")
- [x] It was run on 7 copies of a made-up CV, one change in each; it stopped a number without a source and a retired fact, and before the fix it missed "5k users" - source: samples/explainer-2026-12-23/cv-facts.md ("on 7 copies, each with one change") and try_it.expected:9-15
- [x] It does not prove that a number is true - source: samples/explainer-2026-12-23/try_it.expected:24-25 (900 in place of 12: ok)
- [x] Follow-up: the old pattern allowed no letter next to the digits, so that S3 and B2B are not numbers; the fix keeps the letters and is merged with two new tests; one of them puts 5k outside a fact and expects an error - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/135 and samples/explainer-2026-12-23/cv-facts.md ("It came with two new tests")
- [x] Part 2: "5k users" without a source, and before the fix the tool said ok; now it reads 5k - source: samples/explainer-2026-12-23/try_it.expected:14-15 and try_after.expected:14-15
- [x] Listening item: the part about project walkthroughs starts at 25:13; the video is 64 min long - source: https://datatalks.club/podcast/s06/e02-data-interview-behavioral-and-portfolio-prep-guide/transcript (time stamps) and https://www.youtube.com/watch?v=tRdLVUKU7Bo (both opened 2026-12-17)
- [x] Opinion of the author: If you can't explain a number, leave it out - source: the author's own view
- [x] Opinion of the author: A tool like this finds where a number comes from; a person still has to read the page - source: the author's own view
- [x] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking (the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 255 words; the criteria named on screen - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] "This sample aims at band 7" is an aim; no examiner graded it. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
