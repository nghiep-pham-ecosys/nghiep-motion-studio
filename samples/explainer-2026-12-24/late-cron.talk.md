<!-- Talk file of the narrated explainer for late-cron.md (next to this file): ledger entry l2p-wait-for-slot. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-24/late-cron.md --talk samples/explainer-2026-12-24/late-cron.talk.md -->
<!-- Thumbnail: "Set for 08:15" / "Ran at 16:09" -->
Title: GitHub Actions Cron Runs Hours Late: Can You Fix It?
Job: en-2026-12-24-late-cron-explainer
Lang: en
Narrator: Nghiep | @host
Hook: GitHub Actions cron started my 08:15 job at 16:09, almost 8 hours late. I merged a fix, and a month later I counted
  26 mornings, 15 on time and 11 late.
Bullets:
- Why my first guess was wrong, and the backup cron did not help
- Start early, then sleep until the right minute, in ten lines of Python
- Three traps: the 6 hour limit, two runs at once, and old code after a long sleep
- The count after a month, from the real run list
- When I would stop using a cron on GitHub
SummaryVI: Job đặt lúc 08:15 nhưng GitHub Actions chạy lúc 16:09, trễ gần 8 tiếng. Cách sửa của tôi là đặt cron thật sớm rồi
  cho job ngủ tới đúng giờ. Một tháng sau tôi đếm lại 26 buổi sáng, 15 buổi đúng giờ, 11 buổi vẫn trễ. Video cho xem code,
  log thật và lý do cách sửa này chỉ đúng một nửa.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/33
- The measurement: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/32
- Blog article on the first week: https://nghiep-pham-ecosys.github.io/lab-to-prod/posts/build-log-2-when-github-cron-runs-8-hours-late/
Sources:
- GitHub docs, the schedule event: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- GitHub docs, limits: https://docs.github.com/en/actions/reference/limits

## Set for 08:15, ran at 16:09
Short: My 08:15 job ran at 16:09 | GitHub started my scheduled job almost 8 hours late; with my fix, the run was on time on 15 of 26 mornings. | Job đặt 08:15 nhưng chạy lúc 16:09; với cách sửa của tôi, job chạy đúng giờ 15 trên 26 buổi sáng.
[points Tuesday, 17 November | The plan: 08:15 | The real start: 16:09 | 7 hours and 54 minutes late | source issue 32 and the blog article]
Host: I set a job for a quarter past eight in the morning.
Host: GitHub started it after four in the afternoon.
Host: So I built a fix, and the next three mornings were on time.
Host: Then comes a count of a whole month.
Host: On 15 mornings the run was on time, and on 11 it was not.
[points What happened, in order | A wrong guess | A measurement | A fix that sleeps | A count after one month]
Host: This is the full story, with the part that went wrong again.
Host: The job is small. It publishes my morning posts.
Host: Nothing breaks when it is late. But why is it late?

## Monday: the wrong guess
[flow What I believed | 08:15: no run -> GitHub skipped it -> add a second cron]
Host: It started on a Monday. At 09:20, the post was not there.
Host: I started the job by hand, and looked for a reason.
Host: The GitHub docs say that a scheduled job may be dropped under high load.
Host: So I had my answer: GitHub skipped my run.
Host: And I added a backup. A second cron line, 45 minutes later.
[points What the run list said later | Most likely not skipped, only very late | One run started at 14:55 | The backup on Tuesday: 8 hours late | source the blog article and issue 32]
Host: But the run was most likely not skipped, only very late.
Host: The run list shows one that started at five to three in the afternoon.
Host: And on Tuesday, the backup was 8 hours late too.
Host: Of course. I had fixed "one run is missing".
Host: The real problem was "every run is late".
Host: A backup with the same weakness is not a backup.

## Measure first
[chart Longest delay, runs of 12 to 17 November, in hours | publish, the 08:15 line = 7.9 (7.9) | blog = 7.9 (7.9) | metrics = 8.5 (8.5) | source issue 32]
Host: So I did what I should have done on Monday. I measured.
Host: One command lists every scheduled run, with its real start.
Host: The 08:15 line was up to 7.9 hours late. The blog build, the same.
Host: The job for metrics was up to 8.5 hours late.
Host: The shortest delay that I found was 4.5 hours.
Host: Not one run was on time.
[points What the docs promise | Scheduled runs can be delayed under high load | Some queued jobs may be dropped | No promise about the minute | source GitHub docs: events that trigger workflows]
Host: That is a working day, not a few minutes.
Host: Is that a bug? The docs leave room for it.
Host: The docs say that scheduled runs can be delayed.
Host: They do not say for how long.
Host: My own notes said "several minutes late". That was my number, not theirs.

## Start early, then sleep
[flow The idea | start far too early -> the first job sleeps -> 08:15: go -> publish]
Host: Here is the idea. If GitHub starts late, ask much earlier.
Host: I added two lines: half past midnight, and half past three.
Host: The run starts at some point in the night.
Host: Then its first job does nothing but wait, until the right minute.
[code publish_cron.txt 2-8 hl 4-5 | publish.yml: four cron lines]
Host: These are the cron lines in the workflow.
Host: The two early ones are new. The two late ones stay, as a fallback.
Host: And there is a small trap in the days.
Host: The times are in UTC, and my local time is 7 hours ahead.
Host: My Monday, half past midnight, is still Sunday in UTC.
Host: So the early lines say: days 0 to 5. The late ones say: 1 to 6.
Host: Get that wrong, and you lose the early run on Monday.
[code wait_excerpt.py 3-12 hl 5-7 | tools/wait_until.py: the decision]
Host: This is the heart of it, unchanged from my repository.
Host: It takes the time of the start, and the time that I want.
Host: The difference is the wait.
Host: If the time has passed, go now.
Host: If the wait is too long, skip. I will come back to that.
Host: If not, sleep, and then go.
[output run_log.txt 1-6 hl 2-2 | The real log, the morning after]
Host: And this is the log of the next morning.
Host: The run started at 06:54. It waited one hour and twenty minutes.
Host: The post was out at a quarter past eight.
Host: The same on Thursday. The same on Friday.
Host: I had closed the issue after the first one, and I wrote an article.
Host: The article was right, for the mornings that it had seen.

## Testing a night in a millisecond
[code test_excerpt.py 3-18 hl 3-6 | Three of the ten tests (excerpt)]
Host: How do you test something that sleeps for hours?
Host: You don't let it sleep. You test the decision.
Host: The function gets the time as an input. It never looks at a clock.
Host: So a test can say: it is five in the morning. What do you do?
Host: The answer must be: wait three hours and fifteen minutes.
Host: The second test uses my bad Tuesday: go at once.
Host: And the third one is strange. It starts exactly on time.
Host: At half past midnight, the wait is 7 hours and 45 minutes. So: skip.
Host: Think about that. If GitHub were on time, this line would do nothing.
Host: Half of my fix needs the bug that it works around.
Host: The line for half past three would still work. That one is the honest half.

## Three traps in a sleeping job
Short: Three traps in a job that sleeps | The 6 hour limit, two runs at the same time, and old code after a long wait. | Giới hạn 6 tiếng, hai lượt chạy cùng lúc, và code cũ sau khi ngủ dậy.
[points Three traps | A job may run for 6 hours at most | Two runs can wait at the same time | After the sleep, the code can be old | source pull request 33 and the GitHub docs]
Host: A sleeping job has three traps. A review caught my mistakes in two.
Host: One. GitHub stops a job after 6 hours.
Host: So my script refuses to wait longer than five and a half.
Host: Two. Two runs can start close together.
Host: Then only the older one waits, and the other one leaves.
Host: Three is the dangerous one. The run remembers its commit.
Host: If I merge a fix while it sleeps, it wakes up with the old code.
Host: So after the wait, it fetches the newest commit of the main branch.

## Counting a month
Short: On time on 15 of 26 mornings | Three good mornings looked like a fix, and a month of data looked different. | Ba buổi sáng đẹp trông như đã sửa xong, dữ liệu một tháng nói khác.
[code mornings.py 18-20 | mornings.py: what counts as "ok"]
Host: For this video, we take the list of all runs since the fix.
Host: And we ask one simple question about every morning.
Host: Was there a run that waited, and finished at 08:15?
[output mornings.expected 1-7 | 26 mornings after the fix]
Host: Here is the answer. One row is one week.
Host: The first days are fine. Then there is a bad Tuesday, and a bad Wednesday.
Host: A week later, the same. And then look at December.
Host: From the eighth to the fifteenth, 7 mornings in a row were late.
Host: In all: 26 mornings, 15 ok, and 11 late.
Host: That is a bit more than half. I can't call that fixed.
Host: Before the fix, every run that I measured was late. So it is better.
Host: But it is not good.
[output mornings.expected 8-18 | The 11 late mornings]
Host: What happened on the late ones?
Host: On 8 December, the first run of the day came at 12:45.
Host: On the fifteenth, it came in the evening, at 20:25.
Host: My script can wait for a time. It can't go back to it.
Host: Why are some weeks worse? I don't know.
Host: It may be the load on their side, the time of day, or my account.
Host: I can't see that from the outside, so this video does not guess.
[output run_log.txt 11-15 hl 12-12 | Two runs that could not help]
Host: And on two of these late mornings, a run came too early.
Host: This one started at 00:28. That is more than 7 hours to wait.
Host: The script skipped it, because of the 6 hour limit.
Host: So there is a window. The run must start between 02:45 and 08:15.
Host: The fix works when the delay is about right. That is luck.

## What I take from this
Short: A cron on a free runner is a wish | If the minute matters, the clock must belong to you. | Nếu cần đúng phút thì đồng hồ phải là của bạn.
[points My view | A cron line is a wish, not a clock | Three good days are not a proof | If the minute matters, own the clock | source my own view]
Host: Here is what I take from this.
Host: A cron line on a shared service is a wish. It is not a clock.
Host: My fix made the wish more likely. It did not make it a promise.
Host: And I stopped measuring too early.
Host: Three good mornings are not a proof. They are three mornings.
[points When is it good enough? | A post, a report, a cleanup: yes | A bill, an alert, a deadline: no | Somebody must notice when it is late | source my own view]
Host: Would I still use it? For a post or a nightly report, yes.
Host: It is free, and a late post hurts nobody.
Host: For a bill, an alert or a deadline, no.
Host: Then I want a scheduler that I run, or one that I pay for.
Host: I chose not to do that here. No new service, no new secret, no cost.
Host: That was a choice, and 11 late mornings are its price.
[points What I could try next | More early lines, one for each hour of the night | Then count again | Not tested on 17 December | source my own view]
Host: What could I try next? More early lines, maybe one for each hour.
Host: Then there are more chances that one run lands in the window.
Host: The script already handles that, because only one run waits.
Host: On 17 December I had not tested it.
Host: This time I would count a full month.
Host: One more thing from the list of late mornings.
Host: On 7 of them, the post went out because the job was started by hand.
Host: So the real safety net was a person, and one line in a runbook.

## Check your own
[points Try this today | List your scheduled runs with the gh command | Compare the start with the cron line | Count a month, not three days]
Host: You can check your own repository in five minutes.
Host: List the scheduled runs, and compare the start with the cron line.
Host: This is one repository and one month. Yours can be different.
Host: The script, the run list and the fact check are linked below.
Host: The voice is mine, cloned by a local AI model.
Host: How late is your worst one?
