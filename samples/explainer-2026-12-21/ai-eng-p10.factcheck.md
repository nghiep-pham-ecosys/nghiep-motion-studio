# Fact check: AI Agent Guardrails: No Merged Work, No Post

Reviewed-by:
Date: 2026-12-21
Narration: b679c87d6946

Source: the lab-to-prod post 2026-12-18-ai-eng-p10 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-18-ai-eng-p10/) and its merged work.
Draft by the lane on 2026-12-17 (narrated by the owner's clone). Nothing is ticked, so the gate stops until a person
checks each claim, ticks it and writes a name after `Reviewed-by:`. The blog link answers from 18/12 on.

Run by the lane on 2026-12-17: `ledger_check.py` prints exactly `ledger_check.expected`; the real `tools/validate.py` on a
scratch clone of lab-to-prod at ce2a0e0, once per edit, gave the lines in `real_check.expected` (the cuts are listed in
work.yaml); without an edit it reports 0 errors.

Read these first:

- New in the video and NOT in the post: the three runs of the real check, the false topic that passes, the sentence that
  the review corrected, the 35 entries of today, and the parts "What I take from this" and "Try it on your own agent".
- The video says that no fake post is claimed: the post says only that nothing would have stopped one.

- [ ] 66 planned posts from week 48 on, none with merged work behind it - source: post.md:26; https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 ("every item from W48 on had no merged work behind it"); `git show d492a8f -- content/calendar.yaml` removes 66 dated items
- [ ] An AI agent drafts the posts each week from a calendar of topics; nothing tied a topic to finished work - source: post.md:28
- [ ] Nothing would have stopped a post about work not done - source: post.md facebook section ("Nothing stopped a post about something I had not built")
- [ ] The ledger: one entry per piece of merged work, with an ID, a link, a merge date and one or two sentences; 11 entries at first - source: post.md:30 and the header of https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/content/work.yaml
- [ ] Today: 35 entries and 66 parked items, and the parked items are the same 66 as in November - source: counted on lab-to-prod main at ce2a0e0 on 2026-12-17 (count again before the voice is made)
- [ ] Only repositories on a list in that file can be a source - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 ("A `repos:` allow-list says which repos can be a post source")
- [ ] Pull request 41, merged 2026-11-17, adds the ledger and the check and moves all 66 items to a parked list without dates - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 and post.md:38
- [ ] Code and output cards of the toy example are unchanged and equal a fresh run; one of four posts passes - source: ledger_check.py:12, ledger_check.py:22, ledger_check.expected:1
- [ ] The card of the real check is the code of lab-to-prod, unchanged - source: validate_excerpt.py:3 equals tools/validate.py lines 207-223 at ce2a0e0
- [ ] The script runs on every pull request, and an error blocks the merge - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/CLAUDE.md ("the checks that gate every pull request"; "A red `validate` check blocks the merge")
- [ ] It also compares the work of a post with its calendar item - source: post.md:36 and the second error of runs 1 and 2 ("work is [...] but the calendar says [...]")
- [ ] Run 1, the `work:` line of 14 December deleted: 2 errors, one of them on the card - source: real_check.expected:1
- [ ] Run 2, an ID that is not in the ledger: an error - source: real_check.expected:6
- [ ] Run 3, a real ID with a false topic: 0 errors - source: real_check.expected:11
- [ ] Pull request 43: the fact check opens the merged change; a claim about built, measured or fixed work must show in the code, a test or the pull request text, or it is cut - source: post.md:40-42 and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/43
- [ ] The review corrected a sentence of this post: "every post points to a merged pull request" became "a ledger entry of merged work", because the ledger also takes commits - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/content/2026-W51/fact-check.md (Judge round 1 of ai-eng-p10)
- [ ] A week with less merged work gets fewer posts - source: post.md:44
- [ ] Opinion: a line in a prompt is a request, a check that fails is a rule - source: post.md:46 ("make \"no work, no post\" a check that fails, not a line in a prompt"); the limit (work that leaves no trace) is new, to be confirmed by Nghiep
