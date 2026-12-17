# Lesson 2026-12-24: When GitHub Actions cron runs hours late

The merged work behind this lesson: `l2p-wait-for-slot` in the lab-to-prod work ledger, pull request 33, merged
2026-11-17. https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/33

The first week is also in a blog article of the same project, "Build log #2: when GitHub cron runs 8 hours late"
(28 November). The count of 26 mornings is new, made on 2026-12-17 for this video. All times are local (UTC+7).

## Concept

- `on: schedule` starts a workflow from a cron line. The GitHub docs say: "The `schedule` event can be delayed during
  periods of high loads of GitHub Actions workflow runs", and "some queued jobs may be dropped".
  https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- One job may run for at most 6 hours on a GitHub runner. https://docs.github.com/en/actions/reference/limits
- So a cron line is a request, not a clock. A fix must work when the start is late, and when it is on time.

## Worked example

1. Monday 16 November: the post for 08:15 was not there at 09:20, so the workflow was started by
   hand. The diagnosis was "GitHub skipped the run". The run list shows a scheduled run that started at
   14:55, most likely the one for 08:15: not skipped, only very late. A backup cron, 45 minutes later, was added (pull request 29).
2. Tuesday 17 November: the run for 08:15 started at 16:09, 7 hours and 54 minutes late. The backup was 8 hours late.
3. The measurement (issue 32), runs of 12 to 17 November: publish 6.3 to 7.9 hours late, blog 6.3 to 7.9, metrics 4.5 to
   8.5. Not one run was on time.
4. The fix (pull request 33, 17 November): extra cron lines at 00:30 and 03:30. The first job of each run sleeps until
   08:15. It skips when the wait is longer than 5.5 hours, and when an older run is already waiting. The old lines at
   08:15 and 09:00 stay as a fallback. `wait_excerpt.py` is the core function; the script has 10 tests, and `test_excerpt.py` shows three
   of them. `publish_cron.txt` has the cron lines. The issue allowed no external scheduler, no new secret and no cost.
5. 18, 19 and 20 November: the post went out at 08:15 three times.

`runs.csv` lists all 100 scheduled runs of the workflow from 17 November to 17 December. `mornings.py` counts the 26
mornings after the fix, Monday to Saturday: 15 ok, 11 late. "ok" means that the run was on time, not that a post went
out. From 8 to 15 December, 7 mornings in a row were late
(Sunday is not in the cron line). The first run of 8 December came at 12:45, of 15 December at 20:25. On 2 and 12 December
a run started at 00:20 and 00:28: too early, so the script skipped it. It can wait only for a start from 02:45 on.
On 7 of the 11 late mornings the post went out because the workflow was started by hand (published.json and the list
of manual runs; it was started by hand on 8 of them); on 3 a late scheduled run did it; one was a Saturday without a post on that channel.

`run_log.txt` holds lines from the logs of 4 runs, without the time stamps (not every line of each log):
https://github.com/nghiep-pham-ecosys/lab-to-prod/actions/runs/44203428305 (18 November), 49637403328 (16 December),
48836640811 (12 December) and 47996741913 (8 December).

## Edge cases

- The line for 00:30 works only because GitHub is late. On time, it would face 7 hours and 45 minutes and skip.
- Cron lines here are in UTC. 17:30 on Sunday in UTC is 00:30 on Monday at UTC+7, so the early lines say days 0 to 5 and
  the late ones 1 to 6. On time, the line for 03:30 would wait 4 hours and 45 minutes, which is allowed.
- After a long sleep the code may be old. The job checks out the newest commit of the main branch after the wait.
- Two runs may start close together. Only the older one waits.
- GitHub does not say in the run which cron line started it, so the delay of one line cannot always be measured. The count
  uses a simpler question: was there a run that waited for 08:15?
- One repository, one month. Other accounts can see other delays.

## Quiz

1. Why is a backup cron 45 minutes later a weak fix?
   Answer: it has the same delay as the first one.
2. Why does the script skip when the wait is longer than 5.5 hours?
   Answer: a job may run for at most 6 hours, so it would be stopped while it sleeps.
3. What is missing if the first run of the day starts at 12:45?
   Answer: nothing can wait for 08:15 any more; the post is late, whatever the script does.
