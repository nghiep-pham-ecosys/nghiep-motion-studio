# Fact check: GitHub Actions Cron Runs Hours Late: Can You Fix It?

Reviewed-by:
Date: 2026-12-24
Narration: d2c3a5100ec5

Source: the study lesson late-cron.md, built from the merged work `l2p-wait-for-slot`. The blog article "Build log #2" of
28 November used the same work; this video adds the month after it.
Draft by the lane on 2026-12-17 (narrated by the owner's clone). Nothing is ticked, so the gate stops until a person
checks each claim, ticks it and writes a name after `Reviewed-by:`.

Run by the lane on 2026-12-17: `gh run list --workflow publish.yml --event schedule` (saved as runs.csv), `mornings.py` on it,
`gh run view <id> --log` for the 4 runs in run_log.txt, and the 10 tests of tools/wait_until.py (all pass).

Read these first:

- New, and in no post: the count of 26 mornings (15 ok, 11 late) and the conclusion that the fix works only part of the time.
  The blog article of 28 November stops after three good mornings.
- "ok" means that a run waited and ended at 08:15. It says nothing about the content of the post: on 7 December the run
  was on time, but the post went out later, by hand.
- The count stops on 17 December. Run `gh run list` again if the video should say "until today".
- "More early lines" is an idea, not tested, and the video says so.

- [ ] Tuesday 17 November: set for 08:15, started at 16:09, 7 hours and 54 minutes late - source: runs.csv:2 (09:09:33 UTC) and https://nghiep-pham-ecosys.github.io/lab-to-prod/posts/build-log-2-when-github-cron-runs-8-hours-late/
- [ ] The next three mornings (18, 19 and 20 November) were on time - source: mornings.expected:2 and the table in the blog article
- [ ] Monday 16 November: no post at 09:20, started by hand, the wrong diagnosis "skipped", a backup 45 minutes later - source: the blog article and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/29
- [ ] The Monday run did start, at 14:55 ("five to three" in the voice); the link between that run and the 08:15 line is "most likely" in the article - source: the blog article and https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/43827258403
- [ ] The backup on Tuesday was 8 hours late - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 (02:00 UTC, started 09:59)
- [ ] The measurement of 12 to 17 November: publish and blog up to 7.9 hours late, metrics up to 8.5, the shortest delay 4.5, no run on time - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32
- [ ] The docs: scheduled runs can be delayed under high load and queued jobs may be dropped; no length is given - source: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows ("can be delayed during periods of high loads"; "some queued jobs may be dropped")
- [ ] My notes said "several minutes late" - source: the blog article ("My own operations doc said \"several minutes late\"")
- [ ] The four cron lines and the days: UTC, 7 hours behind, 0 to 5 for the early lines and 1 to 6 for the late ones - source: publish_cron.txt:2-8 (unchanged from publish.yml at 3d9cafd)
- [ ] The decision: go when the time has passed, skip when the wait is too long, else wait - source: wait_excerpt.py:3-12 (unchanged, tools/wait_until.py lines 24-33)
- [ ] The log of 18 November: started 06:54, waited 1 h 20 min, done at 08:15 - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/44203428305
- [ ] The three tests on the card: wait 3 h 15 min, go at once, skip at 7 h 45 min - source: test_excerpt.py:3-18 (unchanged, tests/test_wait_until.py lines 19-34)
- [ ] A job may run for 6 hours at most; the script waits 5.5 hours at most - source: https://docs.github.com/en/actions/reference/limits ("Each job in a workflow can run for up to 6 hours of execution time") and tools/wait_until.py:71 (330 minutes)
- [ ] Only the older of two runs waits; after the wait the job takes the newest commit; a review found both problems before the merge - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/33 ("A correctness review raised 4 findings")
- [ ] 26 mornings from 18 November to 17 December, Monday to Saturday: 15 ok, 11 late, 7 in a row from 8 to 15 December - source: mornings.expected:1-7
- [ ] The first run came at 12:45 on 8 December and at 20:25 on 15 December - source: mornings.expected:12 and :18, https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/47996741913
- [ ] On two mornings (2 and 12 December) a run started too early and was skipped; the one on the card started at 00:28 - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/46701892521 and https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/48836640811
- [ ] A start between 02:45 and 08:15 can be used - source: test_wait_exactly_at_limit_goes in tests/test_wait_until.py
- [ ] On 7 of the 11 late mornings the workflow was started by hand and the post went out then (24 November, 1, 2, 10, 11, 14 and 15 December) - source: `gh run list --workflow publish.yml --event workflow_dispatch` against published.json on the publish-state branch
- [ ] No new service, no new secret, no cost was the choice of the issue - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32 ("No external scheduler, no new secret, $0")
- [ ] Opinion: a cron line on a shared service is a wish, not a clock; fine for a post or a report, not for a bill, an alert or a deadline - source: the narrator's view, to be confirmed by Nghiep
