# Fact check: Behavioral Interview English: When You Changed Your Mind

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-30
Narration: 98069895f2b1
Re-checked: 2026-12-24 a second Claude Code agent, not the writer (every claim and the whole narration, against the sources opened the same day; examples rerun)

Draft of 2026-12-24. A ticked line was compared with its source on 2026-12-24. The opinions, and the
lines without a source that says them as written, were ticked the same day, after the approval of Nghiep.
The facts are those of the project video of the same day (explainer-2026-12-30). Pull request 157 of ecosys and its three
commits were opened on 2026-12-24. Every page below was opened on 2026-12-24.

Read these first:

- The tool, the review change and the numbers are real. The interview, the job, Example Co and the weak first answer
  ("they didn't like my version") are made up. The opening says so before the first exercise.
- The pull request does not say who reviewed. The lesson says "in the review" and names no person, no quarrel and no
  feeling. "This point came up in the review" follows the approved post ("In review I changed
  that").
- "I was convinced that a strict check was a safe check" is an example sentence for the phrase, not a claim about what the
  author believed. The story and the model answer do not use the phrase.
- "I" covers work done with a coding agent, as in the approved post.
- Sample answers, not the owner's life or feelings: everything in (d), the grandmother and the flat cake included. The study
  page says so in Vietnamese, and the examiner says "These are sample answers".
- Written for this lesson, with no earlier source: the interview, the follow-up, all IELTS answers and the essay.
- Nearest earlier lessons: 2026-12-09 and 2026-12-14 (STAR) and 2026-12-23 (a project with numbers). None is about a
  changed opinion, and no phrase of the list is in an earlier list.

- [x] I was convinced that: "tôi đã tin chắc rằng"; example "I was convinced that a strict check was a safe check." - source: https://en.wiktionary.org/wiki/convinced ("In a state of believing, especially from evidence but not necessarily")
- [x] what changed my mind: "điều làm tôi đổi ý"; example "What changed my mind was one simple point." - source: https://en.wiktionary.org/wiki/change_one%27s_mind ("To decide differently than one had decided before")
- [x] fair point: "nói có lý"; example "Fair point. I hadn't thought of that." - source: https://en.wiktionary.org/wiki/fair_enough (a near synonym: "Used to acknowledge a person's point or argument"); no page for "fair point" itself could be opened, so check it in a dictionary. Approved by Nghiep on 2026-12-24
- [x] to push back (on): "phản biện, không đồng ý ngay"; example "You can push back on a review politely." - source: https://en.wiktionary.org/wiki/push_back ("To refute or argue against a position or an accusation; to express one's own view on a situation")
- [x] to concede: "thừa nhận (là người kia đúng)"; example "I conceded that the rule was too strict." - source: https://en.wiktionary.org/wiki/concede ("To admit or agree to be true; to acknowledge")
- [x] on reflection: "sau khi nghĩ lại"; example "On reflection, a warning was enough." - source: https://en.wiktionary.org/wiki/on_reflection ("After thinking about something")
- [x] a middle ground: "giải pháp ở giữa hai phía"; example "A warning was the middle ground." - source: https://en.wiktionary.org/wiki/middle_ground ("A compromised position between extremes")
- [x] a false alarm: "báo động nhầm"; example "Too many false alarms, and people stop reading." - source: https://en.wiktionary.org/wiki/false_alarm ("A warning signal ... which turns out to have been given erroneously")
- [x] to stand your ground: "giữ vững ý kiến"; example "Stand your ground when you have proof." - source: https://en.wiktionary.org/wiki/stand_one%27s_ground ("To maintain or adhere to an opinion or position")
- [x] to come around to: "dần dần đồng ý với"; example "I came around to the idea of a warning." - source: https://en.wiktionary.org/wiki/come_around ("To change one's mind, especially to begin to agree or appreciate what one was reluctant to accept at first")
- [x] The check reads a task before an AI agent starts, stops it only when a file proves that something is missing, and warns on the rest - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/157 ("Blocks only what files on disk decide"; "Warns otherwise")
- [x] Twice, a task had a test command that didn't fit the project - source: the lab-to-prod post of 2026-12-30 (content/2026-W53/2026-12-30-ai-eng-p13/post.md, status approved: "Twice, a brief had a test command that did not fit the repo")
- [x] The first version stopped a task when it could not find the test command in the project - source: the approved post of 2026-12-30 ("The first version blocked any test command it could not find") and samples/explainer-2026-12-30/try_hook.expected:6
- [x] The point of the review: a project can run a command in a way that the check does not see - source: the approved post of 2026-12-30 ("In review I changed that: a repo may run a command in a way the hook does not read")
- [x] What was kept: a task with no test command is still stopped - source: samples/explainer-2026-12-30/try_hook.expected:2
- [x] Tried on 24 old tasks: 20 would be stopped, not one because of its test command, and most (16) only for a line that was new - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/157 ("24 lane briefs, 20 block (16 only for the new Checked line, 4 for a missing Test line), none on a real Test command")
- [x] Follow-up: a command that could not be found was treated as wrong; now it only gets a warning - source: samples/explainer-2026-12-30/try_hook.expected:6 (first version BLOCK, merged version warn)
- [x] Listening item: Julia Galef, "Why you think you're right -- even if you're wrong" (TEDxPSU, recorded 2016-02-28, about 11 and a half minutes); the part about the scout mindset runs from 7:55 to 11:18 (the study page gives the same times); Vietnamese subtitles exist - source: https://www.ted.com/talks/julia_galef_why_you_think_you_re_right_even_if_you_re_wrong/transcript (transcript times and language list in the page data, 2026-12-24)
- [x] Opinion of the author: a strong answer to this question names the point that changed your mind, what you gave up and what you kept - source: the author. Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: admit the one part that was wrong and stand your ground on the part that you can prove - source: the approved post of 2026-12-30 supports it for guards ("let a guard block only what a file can prove"), not for interviews. Approved by Nghiep on 2026-12-24
- [x] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking (the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 254 words - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("at least 250 words in about 40 minutes")
- [x] "They aim at band 7" is an aim; no examiner graded the samples. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
