# Fact check: GitHub Actions Cron Runs Hours Late: Can You Fix It?

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-24
Narration: 734e8598b3a2

Source: the study lesson late-cron.md, built from the merged work `l2p-wait-for-slot`. The blog article "Build log #2" of
28 November used the same work; this video adds the month after it.
Checked on 2026-12-17. The video is narrated by the cloned voice of the author.

Runs: `gh run list --workflow publish.yml --event schedule` (saved as runs.csv), `mornings.py` on it,
`gh run view <id> --log` for the 4 runs in run_log.txt, and the 10 tests of tools/wait_until.py (all pass).

Read these first:

- New, and in no post: the count of 26 mornings (15 ok, 11 late) and the conclusion that the fix works only part of the time.
  The blog article of 28 November stops after three good mornings.
- "ok" means that the run was on time: it waited and ended at 08:15. It does not mean that a post went out then.
- The count stops on 17 December.
- "More early lines" is an idea, not tested on 17 December, and the video says so.

- [x] Tuesday 17 November: set for 08:15, started at 16:09, 7 hours and 54 minutes late - source: runs.csv:2 (09:09:33 UTC) and https://nghiep-pham-ecosys.github.io/lab-to-prod/posts/build-log-2-when-github-cron-runs-8-hours-late/
- [x] The next three mornings (18, 19 and 20 November) were on time - source: mornings.expected:2 and the table in the blog article
- [x] Monday 16 November: no post at 09:20, started by hand, the wrong diagnosis "skipped", a backup 45 minutes later - source: the blog article and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/29
- [x] The Monday run was most likely not skipped, only very late: a scheduled run started at 14:55 ("five to three" in the voice) - source: the blog article and https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/43827258403
- [x] The backup on Tuesday was 8 hours late - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 (02:00 UTC, started 09:59)
- [x] The measurement of 12 to 17 November: the 08:15 line and the blog build up to 7.9 hours late, metrics up to 8.5, the shortest delay 4.5, no run on time - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32
- [x] The docs: scheduled runs can be delayed under high load and queued jobs may be dropped; no length is given - source: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows ("can be delayed during periods of high loads"; "some queued jobs may be dropped")
- [x] My notes said "several minutes late" - source: the blog article ("My own operations doc said \"several minutes late\"")
- [x] The four cron lines and the days: UTC, 7 hours behind, 0 to 5 for the early lines and 1 to 6 for the late ones - source: publish_cron.txt:2-8 (unchanged from publish.yml at 3d9cafd)
- [x] The decision: go when the time has passed, skip when the wait is too long, else wait - source: wait_excerpt.py:3-12 (unchanged, tools/wait_until.py lines 24-33)
- [x] The issue was closed on 18 November, after the first morning, and the article came later - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 (closed 2026-11-18 01:47 UTC) and the article (2026-11-28)
- [x] The log of 18 November: started 06:54, waited 1 h 20 min, done at 08:15 - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/44203428305
- [x] The three tests on the card: wait 3 h 15 min, go at once, skip at 7 h 45 min - source: test_excerpt.py:3-18 (unchanged, tests/test_wait_until.py lines 19-34)
- [x] A job may run for 6 hours at most; the script waits 5.5 hours at most - source: https://docs.github.com/en/actions/reference/limits ("Each job in a workflow can run for up to 6 hours of execution time") and tools/wait_until.py:71 (330 minutes)
- [x] Only the older of two runs waits; after the wait the job takes the newest commit; a review caught the mistakes in both before the merge - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/33 ("A correctness review raised 4 findings")
- [x] 26 mornings from 18 November to 17 December, Monday to Saturday: 15 ok, 11 late, 7 in a row from 8 to 15 December - source: mornings.expected:1-7
- [x] The first run came at 12:45 on 8 December and at 20:25 on 15 December - source: mornings.expected:12 and :18, https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/47996741913
- [x] On two of the late mornings (2 and 12 December) a run started too early and was skipped; the one on the card started at 00:28 - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/46701892521 and https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/48836640811
- [x] A start between 02:45 and 08:15 can be used - source: test_wait_exactly_at_limit_goes in tests/test_wait_until.py
- [x] On 7 of the 11 late mornings the post went out because the workflow was started by hand (24 November, 1, 2, 10, 11, 14 and 15 December) - source: `gh run list --workflow publish.yml --event workflow_dispatch` against published.json on the publish-state branch
- [x] One line in a runbook says to run the workflow by hand when the post is missing at 09:30 - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/main/docs/operations.md
- [x] No new service, no new secret, no cost was the choice of the issue - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 ("No external scheduler, no new secret, $0")
- [x] Opinion of the author: a cron line on a shared service is a wish, not a clock; fine for a post or a report, not for a bill, an alert or a deadline - source: the author's own view
