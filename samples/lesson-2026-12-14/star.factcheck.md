# Fact check: English for engineers: behavioural interview (STAR): a true number in a wrong sentence

Reviewed-by: Nghiep Pham (approved 2026-12-15; every claim re-checked against its source by an independent agent the same day)
Date: 2026-12-14
Narration: b77366b994d5

DRAFT for Nghiep's review (written by the lane on 2026-12-15 for the Wednesday 16/12 lesson): nothing below is ticked,
so the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
What the video states as fact: the meaning of each word (the Vietnamese gloss on screen), the IELTS test format it
uses, and the story's numbers from the public repository nghiep-motion-studio (pull requests 65 and 67). The narration
hash is the one `motion-studio lesson` builds from `star.lesson.md`; a changed lesson or builder makes it stale (the gate
prints the new one). The lane checked every claim below on 2026-12-15: `gh pr view 65` and `gh pr view 67` (bodies and
merge times), the publish time of the 09/12 videos in their upload records (11/12 and 12/12, after pull request 67 was
merged on 09/12), ADR 0001 of the ecosys repository (the note of 25/11), the S28 lessons in the ecosys repository
(`skills/lessons/lessons.md`), Wiktionary and ielts.org fetched that day.

Changed from the study book: the section (16/12, EN morning) has the words (a), the script (b), three STAR questions
(c) and a quiz (d). The lesson format needs one model answer, IELTS Speaking and IELTS Writing Task 2, so:

- The model answer is question 1 of (c) ("Tell me about a time you made a mistake."), shortened so each sentence fits
  one subtitle cue and the video stays under 30 minutes: "Last week" became "One day", "Then I had every claim checked
  against its source, one by one" became "Then every claim was checked against its source", "would have passed it"
  became "would pass it", "The sentence was wrong" and the line "A number check can't catch a true number in a wrong
  sentence" were dropped from the answer (the script still says both), "corrected" became "fixed", and "all five checks
  of the quality gate passed again" became "all five gate checks passed". Questions 2 and 3 (a repository made public
  after a history rewrite; a gate that ran on an old file) are not in the video; only their words "to rewrite history",
  "reachable" and "false confidence" stay in (a).
- The follow-up answer ("What would you do differently?") is the study book's, with "not before" dropped.
- The script (b) was cut from about 250 to 200 words: the sentence about the explainer number guard ("the pipeline
  stops if the voice says a number that is not in the source") was dropped, and "and that found two more errors" became
  its own sentence. The Anki example of "a quality gate" said "The quality gate runs five checks."; the gate has eight
  checks today, so it now says "All five checks of the quality gate passed." (true of the 09/12 re-render).
- NEW TEXT, NOT in the study book: the IELTS Speaking sample (Part 1, the Part 2 cue card "a mistake in something you
  had already approved" and its answer, which retells the same story in plain words, Part 3, the phrases) and the
  Writing Task 2 essay (computers check work, is human review still needed; 253 words) with its band 7 notes. Please
  read them as new text.
- Not in the video: the quiz, the schedule, the voice-mode prompt and the listening item.

The pipeline planned 1606.7 s after the voice step (estimated before it at about 1661 s from the word count).

Listening item for the day (from the study book, not in the video; checked 2026-12-15): BBC Learning English, 6 Minute
English "Are microplastics harming us?" (19/11/2026; the title is in the official RSS feed), MP3
http://open.live.bbc.co.uk/mediaselector/6/redir/version/2.0/mediaset/audio-nondrm-download-rss-low/proto/http/vpid/p0pnsz8p.mp3
(HTTP 200 after redirects, audio/mpeg, 3,308,399 bytes); the page
https://www.bbc.co.uk/learningenglish/english/features/6-minute-english_2026/ep-261119 was not opened from the lane
machine. Talk: Andrej Karpathy, "[1hr Talk] Intro to Large Language Models", minutes 30-45,
https://www.youtube.com/watch?v=zjkBMFhNj_g (YouTube oEmbed returned the title and author).

Sources for the story: nghiep-motion-studio pull request 65 (https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/65,
merged 2026-12-08) and pull request 67 (https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/67, merged
2026-12-09), called "PR 65" and "PR 67" below.

- [x] a fact check: a check of whether stated information is true ("bảng kiểm số liệu"); in this repository, the list of claims next to a video's script - source: https://en.wiktionary.org/wiki/fact_check ("A verification of the factuality of specific information") and the README ("It needs a `factcheck.md` next to `scenes.json`")
- [x] a claim: a statement that something is true, still to be verified ("một khẳng định kiểm được") - source: https://en.wiktionary.org/wiki/claim ("A new statement of something one believes to be the truth, usually when the statement has yet to be verified")
- [x] in one batch: all together, as one group ("cả loạt một lần") - source: https://en.wiktionary.org/wiki/batch ("A group or collection of things of the same kind")
- [x] claim by claim: one claim at a time ("từng khẳng định một"); the example says every claim was checked against its source - source: https://en.wiktionary.org/wiki/one_by_one ("Individually in succession", the same pattern) and PR 67 ("Source check after the owner approval found two narration errors")
- [x] to merge two causes: to treat two causes as one ("gộp hai nguyên nhân làm một") - source: https://en.wiktionary.org/wiki/merge ("To combine into a whole") and PR 67 (13 tasks: 12 the disk, 1 an image never built)
- [x] to re-render: to render (a video) again ("dựng lại (video)") - source: https://en.wiktionary.org/wiki/rerender ("(computing) To render again or anew") and PR 67 ("Both re-rendered")
- [x] a quality gate: the set of checks a video must pass before review ("cổng kiểm chất lượng"); example "All five checks of the quality gate passed." - source: the README ("Quality gate (every rendered video, before review)") and PR 67 ("gates pass on all five checks")
- [x] to rewrite history: to replace the commits of a git repository with changed ones ("viết lại lịch sử git"); example "We rewrote the history before the switch." - source: ADR 0001 of the ecosys repository, note of 25/11 ("`git filter-repo` rewrote the history" before the two course repositories became public)
- [x] reachable: still accessible ("vẫn truy cập được"); example "Pull-request refs keep old commits reachable." - source: https://en.wiktionary.org/wiki/reachable ("Within easy reach; accessible") and ADR 0001 ("A force-push does not purge old commits, because pull-request refs keep them reachable")
- [x] false confidence: a feeling of certainty that is not justified ("yên tâm sai"); example "A green check on the wrong file gives false confidence." - source: https://en.wiktionary.org/wiki/confidence ("A feeling of certainty; firm trust or belief") and the S27 lesson "Rerun the gate and the Shorts step after a new render" (the checks passed on a file that was no longer the video)
- [x] IELTS Speaking Part 2: one minute to prepare, then about two minutes of speaking (the video says "You have one minute to prepare. You can make notes.") - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk, and the examiner will give you a pencil and paper to make notes"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes (the sample has 253 words, counted on 2026-12-15; the video does not state the count) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("at least 250 words in about 40 minutes")
- [x] The writing criteria named on screen (task response, coherence, lexical resource, grammar) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("Task achievement/response", "Coherence and cohesion", "Lexical resource", "Grammatical range and accuracy")
- [x] The author makes short videos from his study notes and technical posts; an AI assistant drafts the narration and he reviews it - source: the README (the daily explainer of a lab-to-prod post or a study lesson), CLAUDE.md line 6 ("Videos reach YouTube only after Nghiep reviews them") and the study book section (b); every pull request of the videos is written with Claude Code
- [x] Every video has a fact check: a list of claims, each with its source - source: the README ("It needs a `factcheck.md` next to `scenes.json`") and docs/spec.md (the gate's fact-check row: each checked claim has a source)
- [x] One lesson said an agent run had eight fast failures; the run logs said eleven; the lesson was fixed and rendered again - source: PR 65 ("The 07/12 English lesson said eight fast fails ...; run 2's results and logs show eleven fast fails"; "video re-rendered (1477.6 s)")
- [x] "Last week" (the script; the video goes public on 16/12): PR 65 and PR 67 were merged on 08/12 and 09/12, the week before - source: PR 65 and PR 67 merge times
- [x] The next day three fact checks were approved in one batch; then every claim was checked one by one against its source, which found two more errors - source: PR 67 ("Source check after the owner approval found two narration errors"; "all three fact checks reviewed and ticked") and the S28 lesson "Check every fact-check claim against its source, even after approval" ("the owner approved three fact checks in one batch")
- [x] One video said a full disk lost all thirteen tasks; in fact twelve were the disk and one was an image that was never built - source: PR 67 ("the lesson said the disk lost all 13 tasks (12 were the disk, 1 image never built)")
- [x] The number thirteen was right, so a number check would have passed it; the sentence was wrong - source: PR 67 (13 is the true total) and the S28 lesson ("a loss count that merged two causes"); the "number check" is the explainer builder's guard ("Every number in the voice or on a card must occur in the source", README); reasoning from the study book
- [x] Both videos were fixed and re-rendered before they went public; all five checks of the quality gate passed again - source: PR 67 ("Both re-rendered"; "gates pass on all five checks"; merged 2026-12-09) and the upload record of en-2026-12-09-star-ple-chibi (publish times 2026-12-11 and 2026-12-12)
- [x] Learning: a number check catches a number that isn't in the source but not a true number in a wrong sentence; each claim is now compared with its source before a review is ticked - source: the S28 lesson ("before ticking a reviewed fact check, a read-only agent compares each claim and the narration with the cited source"); read as the author's conclusion
- [x] Model answer: the situation, task, action, result and learning retell the same facts as the script (three fact checks, one batch, two errors, thirteen tasks = twelve + one, both re-rendered, five gate checks) - source: PR 67 and the study book section (c), question 1
- [x] Follow-up answer (do not approve a batch in one go; check each claim against its source first; approving three at once felt efficient but moved the real check to the end) is the study book's answer - source: the study book section (c); read as opinion
- [x] The Part 2 answer is NEW TEXT that retells the story in plain words: a list of facts per video, three lists approved in one go, two errors found afterwards, one reason given for thirteen failed tasks when there were two, both fixed before they went public - source: PR 67; read as new text
- [x] The Part 1 and Part 3 answers, the band 7 phrases, the essay and its notes are NEW TEXT with no facts to check (general opinions and examples) - source: none; read as new text
