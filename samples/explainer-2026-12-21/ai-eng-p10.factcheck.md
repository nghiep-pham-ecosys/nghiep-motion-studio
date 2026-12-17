# Fact check: AI Agent Guardrails: No Merged Work, No Post

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-21
Narration: 2b7263f8d4e3

Source: the lab-to-prod post 2026-12-18-ai-eng-p10 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-18-ai-eng-p10/) and its merged work.
Checked on 2026-12-17. The video is narrated by the cloned voice of the author.

Runs: `ledger_check.py` prints exactly `ledger_check.expected`; the real `tools/validate.py` on a
scratch clone of lab-to-prod at ce2a0e0, once per edit, gave the lines in `real_check.expected` (the cuts are listed in
work.yaml); without an edit it reports 0 errors.

Read these first:

- New in the video and NOT in the post: the three runs of the real check, the false topic that passes, the sentence that
  the review corrected, the 35 entries of today, and the parts "What I take from this" and "Try it on your own agent".
- The video does not claim that a fake post went out: the post says only that nothing would have stopped one.
- "Robot arm" and "my own language model" are invented for the test and say nothing about the author.

- [x] 66 planned posts from week 48 on, none with merged work behind it - source: post.md:26; https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 ("every item from W48 on had no merged work behind it"); `git show d492a8f -- content/calendar.yaml` removes 66 dated items
- [x] An AI agent drafts the posts each week from a calendar of topics; nothing tied a topic to finished work - source: post.md:28
- [x] Nothing would have stopped a post about work not done - source: post.md facebook section ("Nothing stopped a post about something I had not built")
- [x] The ledger: one entry per piece of merged work, with an ID, a link, a merge date and one or two sentences; 11 entries at first - source: post.md:30 and the header of https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/content/work.yaml
- [x] On 17 December: 35 entries, and all 66 items still parked (the same 66 as in November) - source: counted on lab-to-prod main at ce2a0e0
- [x] Only repositories on a list in that file can be a source - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 ("A `repos:` allow-list says which repos can be a post source")
- [x] Pull request 41, merged 2026-11-17, adds the ledger and the check and moves all 66 items to a parked list without dates - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41 and post.md:38
- [x] Code and output cards of the toy example are unchanged and equal a fresh run; one of four posts passes - source: ledger_check.py:12, ledger_check.py:22, ledger_check.expected:1
- [x] The card of the real check is the code of lab-to-prod, unchanged - source: validate_excerpt.py:3 equals tools/validate.py lines 207-223 at ce2a0e0
- [x] The script runs on every pull request, and an error blocks the merge - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/CLAUDE.md ("the checks that gate every pull request"; "A red `validate` check blocks the merge")
- [x] It also compares the work of a post with its calendar item - source: post.md:36 and the second error of runs 1 and 2 ("work is [...] but the calendar says [...]")
- [x] Run 1, the `work:` line of 14 December deleted: 2 errors, one of them on the card - source: real_check.expected:1
- [x] Run 2, an ID that is not in the ledger: an error - source: real_check.expected:6
- [x] Run 3, a real ID with a false topic: 0 errors - source: real_check.expected:11
- [x] Pull request 43: the fact check opens the merged change; a claim about built, measured or fixed work must show in the code, a test or the pull request text, or it is cut - source: post.md:40-42 and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/43
- [x] The review corrected a sentence of this post: "every post points to a merged pull request" became "a ledger entry of merged work", because the ledger also takes commits - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/content/2026-W51/fact-check.md (Judge round 1 of ai-eng-p10)
- [x] A week with less merged work gets fewer posts - source: post.md:44
- [x] Opinion of the author: a line in a prompt is a request, a check that fails is a rule - source: post.md:46 ("make \"no work, no post\" a check that fails, not a line in a prompt"); the last reader should be a person, the price is fine, and the limit (work that leaves no trace): opinion of the author
