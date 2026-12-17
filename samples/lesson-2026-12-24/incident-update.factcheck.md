# Fact check: Incident Update in English: Your Job Ran Late

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-24
Narration: ee7423563bb9

Draft of 2026-12-17. No claim is ticked until a person has checked it and written a name after `Reviewed-by:`.
The facts are copied from the project video of the same day (explainer-2026-12-24).
Issue 32, pull request 33 and the blog article of 28 November were opened again on 2026-12-17.

Every page below was opened on 2026-12-17.

Read these first:

- The job, the times and the counts are real. The customer from Acme and the call are made up, and the lesson says so.
- The three updates were NOT sent in November. The story says "These are the updates I would write today".
- The story says "we" in the updates, because they are written for a team. The job belongs to one person.
- The count of 26 mornings stops on 2026-12-17, as in the project video.
- Written for this lesson, with no earlier source: the updates, the call, the follow-up, all IELTS answers and the essay.

- [x] to be delayed: "bị trễ, bị chậm"; example "The morning job is delayed." - source: https://en.wiktionary.org/wiki/delayed ("Happening later than is usual, expected, or desired")
- [x] so far: "cho tới lúc này"; example "The impact so far: one post is late." - source: https://en.wiktionary.org/wiki/so_far ("Until now; previously; yet")
- [x] to look into: "tìm hiểu, điều tra"; example "We're looking into it." - source: https://en.wiktionary.org/wiki/look_into ("To investigate, explore, or consider")
- [x] to rule out: "loại trừ"; example "We can't rule out another late start." - source: https://en.wiktionary.org/wiki/rule_out ("To reject an option from a list of possibilities")
- [x] due to: "vì, do"; example "The post went out late due to a scheduling delay." - source: https://en.wiktionary.org/wiki/due_to ("Caused by; resulting from; because of")
- [x] a workaround: "cách xử lý tạm"; example "The workaround is to start the job at night." - source: https://en.wiktionary.org/wiki/workaround ("A procedure or a temporary fix that bypasses a problem")
- [x] to keep someone posted: "báo tin đều đặn cho ai"; example "I'll keep you posted." - source: https://en.wiktionary.org/wiki/keep_someone_posted ("To inform (someone) regularly of the latest developments")
- [x] to be affected: "bị ảnh hưởng"; example "Who is affected?" - source: https://en.wiktionary.org/wiki/affected ("Influenced or changed by something")
- [x] as of: "tính tới (thời điểm)"; example "As of noon, the job hasn't started." - source: https://en.wiktionary.org/wiki/as_of ("At a specified time, with the implication that the said condition was or will be true at that time")
- [x] resolved: "đã xử lý xong"; example "It's better, but it's not resolved." - source: https://en.wiktionary.org/wiki/resolve ("To find a solution to (a problem)")
- [x] Tuesday 17 November: set for 08:15, started at 16:09 (7 h 54 min, "almost eight hours"), and the post went out then - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 ("the LinkedIn post went out at 16:09 instead of 08:15") and the blog article (table, "Tue 17 Nov 16:09")
- [x] Monday: no post, started by hand, the guess "skipped" was most likely wrong; the backup was late too - source: samples/explainer-2026-12-24/late-cron.md, steps 1 and 2, and the blog article
- [x] Then every start was measured, and not one was on time (the runs of 12 to 17 November) - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 and the blog article ("Not one measured run was on time")
- [x] The fix: the job starts at night and waits until 08:15 - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/33 ("new early crons at 00:30 and 03:30 local")
- [x] After one month: the run was on time on 15 of 26 mornings, and late on 11 (this says nothing about the posts) - source: samples/explainer-2026-12-24/mornings.expected:7
- [x] The service says that a start can be delayed - source: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows ("can be delayed during periods of high loads")
- [x] "We don't know the cause yet": the cause of the delay is still unknown - source: samples/explainer-2026-12-24/late-cron.talk.md ("Why are some weeks worse? I don't know")
- [x] "The text itself was fine" (the call) - source: part of the made-up call; no source says that the post had an error
- [x] Part 2 tells the same two days in plain words - source: the same sources as above
- [x] Listening item: the part about updates runs from 07:43 to 14:22 of the transcript; the video is 37 min long and may run a little behind it - source: https://incident.io/blog/podcast-how-communication-can-make-or-break-your-incidents (transcript) and https://www.youtube.com/watch?v=gYb3cdEvG8U (both opened 2026-12-17)
- [x] Opinion of the author: Promise when people will hear from you, not that it will never happen again - source: the author's own view
- [x] Opinion of the author: An update holds what happened, who is affected and when the next one comes: no guess and no excuse - source: the author's own view
- [x] Opinion of the author: If the exact minute matters, run your own scheduler - source: the author's own view
- [x] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking (the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 258 words; the criteria named on screen - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] "This sample aims at band 7" is an aim; no examiner graded it. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
