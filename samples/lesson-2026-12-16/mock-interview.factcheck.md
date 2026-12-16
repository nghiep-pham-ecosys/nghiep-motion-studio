# Fact check: English for engineers: a mock interview on turning a rule into a test

Reviewed-by: Nghiep Pham (approved 2026-12-16; the script was checked against its sources by independent agents the same day, and the errors they confirmed were fixed before the final render)
Date: 2026-12-16
Narration: 5303553f8733

Note from the draft, before the review above (written by the lane on 2026-12-16 for the Friday 18/12 lesson): nothing below is ticked, so
the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
What the video states as fact: the meaning of each word (the Vietnamese gloss on screen), the IELTS test format it
uses, and what two merged pull requests of lab-to-prod did (#41 and #43, both merged 2026-11-17). The narration hash is
the one `motion-studio lesson` builds from `mock-interview.lesson.md`; a changed lesson or builder makes it stale (the
gate prints the new one). The lane checked every claim below on 2026-12-16: both pull request texts with `gh pr view`,
`git show d492a8f` (the merge of #41), `tools/validate.py`, `CLAUDE.md` and `.claude/` of lab-to-prod at 3f5c9ab,
Wiktionary and ielts.org, fetched that day.

Changed from the study book (section 18/12, EN morning), please read these first:

- "The judge now opens each merged change" became "The judge is told to open each merged change": #43 changed the
  instructions of an AI agent, so it is what the agent is asked to do, not proof that it does it every time. "The
  fact-check cuts" became "must cut" for the same reason.
- "Every post I publish now points to something I built" was dropped: the check covers items from week 48 on, not every
  post, and the earlier posts have no work reference.
- The book's hint "a person approves at the end" was dropped from the model answer: lab-to-prod also has an automatic
  merge path, so the sentence would need a check of every run.
- "validate.py gates every pull request" became "The validation script gates every pull request", easier to say.
- The words "an outcome" and "honest" of (a) are not in the video (ten words fit the format).
- The speaking part says "This sample aims at band 7" (no examiner graded it). The Vietnamese note under the cue card
  says that the sample takes about 1 minute and that a candidate should speak for up to 2 minutes
  (`mock-interview.vi.tsv`).

Changed from the study book because of the format (one model answer, IELTS Speaking and Writing Task 2):

- The model answer is the technical question of section (c), "how would you stop an LLM agent from writing claims that
  are not true?", answered with the hints of the section. The other mock questions are not in the video.
- NEW TEXT, NOT in the study book: the wording of the model answer, the follow-up and its answer, the IELTS Speaking
  answers (Part 1 and Part 3 use questions of section (d); Part 2 uses its cue card "a rule you follow"), and the whole
  Writing Task 2 essay (should companies check what employees publish?) with its notes. Please read them as new text.
- The lesson does not repeat the mock interview of 2026-12-11 (cost cap, testing before release): other story, other
  question, other cue card, other essay.

Listening item (from the study book, not in the video): https://www.youtube.com/watch?v=LCEmiRjPEtQ, oEmbed answered on
2026-12-16 with the title "Andrej Karpathy: Software Is Changing (Again)".

The post goes out on 18/12 at 08:30, so the blog link in the description answers only from then.

Source names below: "PR 41" = https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 and "PR 43" =
https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/43.

- [x] a content calendar: a list of planned posts ("lịch nội dung"); example "The calendar had topics, but no link to real work." - source: https://en.wiktionary.org/wiki/calendar ("A list of planned events") and the post 2026-12-18-ai-eng-p10 ("The calendar had topics. Nothing tied a topic to work I had actually done.")
- [x] a ledger: a record book ("sổ ghi"); example "The ledger has one entry per piece of merged work." - source: https://en.wiktionary.org/wiki/ledger ("A book for keeping notes; a record book, a register") and lab-to-prod content/work.yaml
- [x] a piece of merged work: one change that is merged into the main branch ("một việc đã merge vào nhánh chính"); example "Every new note must point to a piece of merged work." - source: https://en.wiktionary.org/wiki/merge ("To combine two or more versions of a file into one file, especially using a version control system") and lab-to-prod CLAUDE.md ("From 2026-W48 every calendar item, post and Saturday article has `work:`")
- [x] to gate (a pull request): to let it through only when a check passes ("chặn pull request nếu kiểm không đạt"); example "The validation script gates every pull request." - source: lab-to-prod CLAUDE.md ("the checks that gate every pull request"; "A red `validate` check blocks the merge"); Wiktionary has the literal verb only, so the technical sense comes from this file
- [x] to back (a claim): to support it ("làm chỗ dựa cho một khẳng định"); example "A test or a code change can back a claim." - source: https://en.wiktionary.org/wiki/back (verb, "To support") and PR 43 ("must show in the diff, a test or the PR text")
- [x] to park: to put a matter off until later ("tạm gác lại, chưa xếp ngày"); example "All sixty-six items were parked, without dates." - source: https://en.wiktionary.org/wiki/park ("To defer (a matter) until a later date") and PR 41 ("all of them move to a new `parked:` list (series and topic only)")
- [x] a reference: here, a field that points to something else ("trường trỏ tới một thứ khác"); example "An item with no work reference fails the check." - source: https://en.wiktionary.org/wiki/reference ("An object containing information which refers to data stored elsewhere") and PR 41 ("a calendar item or post from 2026-W48 with no `work:` ref")
- [x] to differ from: not to be the same as ("khác với"); example "The check fails when a note's work differs from the calendar." - source: https://en.wiktionary.org/wiki/differ ("Not to have the same traits or characteristics; to be unalike or distinct") and PR 41 ("a post whose `work:` does not match its calendar item")
- [x] to cut (a claim): to remove it ("bỏ hẳn một khẳng định"); example "A claim with no evidence is cut." - source: https://en.wiktionary.org/wiki/cut ("To separate, remove, reject or reduce") and PR 43 ("If it does not, it is cut")
- [x] a trade-off: giving up some of one thing to get more of another ("cái giá phải đánh đổi"); example "The trade-off is that a quiet week has fewer posts." - source: https://en.wiktionary.org/wiki/trade-off ("Any situation in which the quality or quantity of one thing must be decreased for another to be increased") and lab-to-prod CLAUDE.md ("a week posts fewer times rather than fill a day with a topic nobody built")
- [x] IELTS Speaking Part 2: one minute to prepare, then about two minutes of speaking (the video says "You have one minute to prepare. You can make notes.") - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk, and the examiner will give you a pencil and paper to make notes"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes (the sample has more than 250 words, counted on 2026-12-16; the video does not state the count) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("You need to write at least 250 words in about 40 minutes")
- [x] The writing criteria named on screen (task response, coherence, lexical resource, grammar) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("Task achievement/response", "Coherence and cohesion", "Lexical resource", "Grammatical range and accuracy")
- [x] "I write my engineering notes with help from an AI agent. It drafts each week from a content calendar." - source: the post 2026-12-18-ai-eng-p10 ("These notes are drafted each week by an agent in this repo, from a content calendar") and lab-to-prod .claude/commands/draft-week.md
- [x] "The calendar had topics. But nothing tied a topic to work I had actually done." - source: the post 2026-12-18-ai-eng-p10, the same sentences
- [x] The work ledger: one entry per piece of merged work, with a merge date and a short summary - source: content/work.yaml at d492a8f (its header: "merged: merge date", "what: one or two sentences on what the work does")
- [x] It started with eleven entries - source: PR 41 ("`content/work.yaml`: 11 entries") and `git show d492a8f:content/work.yaml` (11 `- id:` lines)
- [x] The stricter validation script: no work reference fails, work merged after the post date fails, an id that is not in the ledger fails - source: PR 41 (the list under "`tools/validate.py` now fails each of these cases") and tools/validate.py, check_work_refs; the PR lists more cases, the video names three (and one more in the word list)
- [x] When the check was added, sixty-six items were planned from week forty-eight on, none of them had merged work behind it, and all moved to a parked list without dates - source: PR 41 ("every item from W48 on had no merged work behind it, so all of them move to a new `parked:` list") and `git show d492a8f -- content/calendar.yaml` (66 removed lines with `date:`)
- [x] The judge is told to open each merged change - source: PR 43 ("The judging subagent reads `content/work.yaml` and opens each merged change"; for a private commit only when it can) and .claude/skills/judge/SKILL.md
- [x] The fact check must cut any claim about my work that has no evidence: the code change, a test or the pull request text - source: PR 43 ("a claim about what the author built, measured or fixed must show in the diff, a test or the PR text. If it does not, it is cut")
- [x] The cost: a week with less merged work gets fewer posts - source: lab-to-prod CLAUDE.md ("No merged work, no post: a week posts fewer times rather than fill a day with a topic nobody built")
- [x] The lesson: make it a check that can fail, not a line in a prompt - source: the post 2026-12-18-ai-eng-p10 ("make \"no work, no post\" a check that fails, not a line in a prompt")
- [x] Model answer, approach: every claim points to a code change, a test or a pull request; a script checks the reference; a second agent compares the draft with the merged change; a claim that nothing shows is cut - source: PR 41 and PR 43 (the "judging subagent" is the second agent; the cut is the fact-check step)
- [x] Model answer, example: sixty-six items were already planned, none had merged work behind it, all were parked, and the plan was made again from finished work - source: PR 41 ("lab-to-prod#35 fills W48-W49 again") and lab-to-prod commit 40e3e2d ("docs: replan 2026-w48 and 2026-w49 from done work")
- [x] Model answer, limit: the script checks the link and not the sentence, and a careful reader can miss things too - source: tools/validate.py, check_work_refs (it compares ids and dates, and never reads the diff); the last part is the author's reasoning
- [x] Follow-up answer: the rule costs posts; a missing post does little harm, a false claim is harder to repair - source: lab-to-prod CLAUDE.md for the first part; the rest is the author's opinion (NEW TEXT)
- [x] The Part 2 answer is NEW TEXT that tells the same story in plain words: notes about my projects, an AI tool for the first draft, a list of finished work, every single topic had to wait when the rule was first applied - source: the post 2026-12-18-ai-eng-p10 and PR 41 (all 66 items from week 48 on); read as new text
- [x] The Part 1 and Part 3 answers, the band 7 phrases, the essay and its notes are NEW TEXT with no facts to check (general opinions and examples) - source: none; read as new text
