# Fact check: Retry Storm: Why Exponential Backoff Is Not Enough

Reviewed-by:
Date: 2027-01-06
Narration: 287f72274d4b
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 964d5a4; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line and
ran the script again the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson retry-storm.md. Every page below was opened on 2026-12-28. `retry_storm.py` was run on the same day with
Python 3.12, and its output equals retry_storm.expected.

How it is new: no earlier sample explains backoff, jitter or retry budgets. The REST API video of 2026-12-16 explains the key that makes a retry
safe, and the rate limiter video of 2027-01-04 explains the token bucket.

Read these first:

- retry_storm.py was written for this video. The traffic is made up. It is a model of one server and one queue, not a test with a real database.
- "The app stays down for good" holds inside the model: 3 x 800 calls never fit into 1,000. The script watches for 5 minutes. The second agent ran a
  copy for 30 minutes, and with the seeds 1 to 8 for 5 minutes: 0 good answers a second at the end each time, and a queue that only grows.
- It depends on one choice of the model: a queue without a limit. In the copy, a queue for 1,000 requests or fewer is healthy again within 1 second, and
  one for 1,100 or more stays down. Serving the newest request first also recovers at once. The video now says the first part. These runs are not
  stored. In the copy, a refused request gets no answer, and its client tries again after the timeout.
- "Three tries, 800 a second" is not a lucky choice: in the copy 340 a second and more stay down for 10 minutes, and so do 2 tries at 800.
- "Healthy" means 800 good answers in every second. With "skip dead work", some requests of the first seconds still fail, because the
  retries of the stop arrive as well.
- Throwing away a dead request costs nothing in the model. The video says that this is a little cheat.
- The page on the AWS SDKs describes the behavior of 2026, which still has to be switched on. The video uses only the 3 attempts and the retry quota of
  the standard mode.

- [x] Code cards: retry_storm.py lines 20-25, 40-48, 50-58 and 101-103, shown unchanged - source: retry_storm.py:20
- [x] Output cards: retry_storm.expected lines 1-7, 1-3, 9-11 and 13-17 equal a fresh run - source: retry_storm.expected:1
- [x] The model: 800 new requests a second, a database for 1,000, a timeout of 1 second, 3 tries, a stop of 10 seconds - source: retry_storm.py:11 and retry_storm.py:28
- [x] 3 tries with backoff and jitter: not healthy in 5 minutes, 2,400 calls and 0 good answers a second in minute 5 - source: retry_storm.expected:5
- [x] With a budget healthy after 37 seconds; with skip dead work 0 seconds after the restart; with one try 36 seconds - source: retry_storm.expected:2 and retry_storm.expected:6-7
- [x] Three tries in all is the usual number in the AWS SDKs - source: https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html ("the default of 3 max attempts (1 initial request + 2 retries)"; DynamoDB clients use 4)
- [x] The first request in the queue is 10 seconds old, and its client left 9 seconds ago - source: arithmetic (the stop is 10 s, the timeout 1 s)
- [x] Dead work: the server spends time on requests whose client has given up - source: https://sre.google/sre-book/addressing-cascading-failures/ ("The work the server did to respond is then wasted")
- [x] 3 x 800 = 2,400, and the queue grows by 1,400 a second - source: arithmetic
- [x] The queue of the stop is about 8,000 requests and shrinks by 200 a second with one try - source: arithmetic (10 x 800; 1,000 - 800); (8,000 - 1,000) / 200 = 35 s, close to the 36 s of the script
- [x] Retries are "selfish" - source: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ ("when a client retries, it spends more of the server's time to get a higher chance of success")
- [x] Exponential backoff doubles the wait; full jitter is a random time between 0 and the backoff - source: https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/ and https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html ("Full jitter spreads retries uniformly across the entire backoff window")
- [x] With new clients all the time, backoff moves the calls and does not remove them - source: https://brooker.co.za/blog/2022/08/11/backoff.html ("It does not reduce the total work in the system, or total amplification factor of retries")
- [x] Marc Brooker works at AWS and wrote "deferring load does not work" - source: https://brooker.co.za/blog/2022/08/11/backoff.html ("The only way to deal with long-term overload is to reduce load, deferring load does not work.")
- [x] The new traffic must fall below 333 a second; 300 recovers, 400 does not in 5 minutes - source: arithmetic (1,000 / 3) and retry_storm.expected:14-15
- [x] Room for 1,000 requests is 1 second of work, and the app comes back; with room for 1,100 it stays down - source: arithmetic (1,000 a second against a timeout of 1 second) and a changed copy of retry_storm.py, run on 2026-12-28 with 4 seeds, not stored
- [x] That is more than half of the traffic - source: arithmetic (from 800 to 333 is 58 percent less)
- [x] A stop of 1 second does no harm, a stop of 2 seconds is enough - source: retry_storm.expected:16-17
- [x] 1,000 clients at the same moment: 5,500 calls and 112 seconds with backoff, 3,589 calls and 21 seconds with jitter; the server works in 10 of the 112 seconds - source: retry_storm.expected:10-11
- [x] Other random numbers give 19 to 28 seconds - source: `crowd` with the seeds 1 to 200, run on 2026-12-28, not stored (middle value 23 seconds; 3,571 to 3,617 calls)
- [x] Without jitter the crowd comes back together - source: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ ("If all the failed calls back off to the same time, they cause contention or overload again when they are retried")
- [x] 3 x 3 x 3 = 27 calls for one click - source: retry_storm.expected:22
- [x] Google's SRE book: 4 attempts in 3 layers make 64 - source: https://sre.google/sre-book/addressing-cascading-failures/ ("a single user action may create 64 attempts (4^3) on the database")
- [x] Retry in one layer - source: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ ("our best practice is to retry at a single point in the stack")
- [x] The retries may look like a symptom and be part of the cause - source: https://sre.google/sre-book/addressing-cascading-failures/ ("may be confused as a symptom instead of a compounding cause")
- [x] The way out by hand: let only a part of the traffic in, then more, step by step; some users see errors - source: https://sre.google/sre-book/addressing-cascading-failures/ ("Drop Traffic": "Gradually ramping up the load"; "this tactic will cause a lot of user-visible harm")
- [x] The budget: a retry costs 10, a good answer pays back 1, at most 1,000 in the account, so empty after 100 retries - source: retry_storm.py:31, 48 and 53-56
- [x] In the long run one retry for 10 good answers: 800 + 80 = 880, under 1,000 - source: arithmetic
- [x] In the model all clients share one account; in real life each has its own, and it takes longer until all are empty - source: retry_storm.py:31 and https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html ("typically scoped to a single SDK client instance"); a changed copy with 50 accounts is healthy after 61 seconds, run on 2026-12-28, not stored
- [x] The AWS SDKs have a retry quota in standard mode - source: https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html ("Standard mode includes a retry quota, a token bucket that deducts tokens for each retry and replenishes tokens when requests succeed")
- [x] Do not retry a malformed request - source: https://sre.google/sre-book/addressing-cascading-failures/ ("Don't retry permanent errors or malformed requests in a client")
- [x] A real server needs the deadline from the client - source: https://sre.google/sre-book/addressing-cascading-failures/ (deadline propagation)
- [x] A few workers that do one job at a time: backoff is enough there - source: https://brooker.co.za/blog/2022/08/11/backoff.html ("Each client backing off in this case helps a lot because they are serial")
- [x] A timeout does not mean that nothing happened, so a retried payment needs a key - source: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ ("A timeout or failure doesn't necessarily mean that side effects haven't happened") and samples/specialty-2026-12-16/rest-api.md
- [x] Quiz: 4 x 500 = 2,000 - source: arithmetic
- [ ] Opinion of the author: write the budget first and the backoff second, retry in one layer only, and ask of each rule whether it removes calls or moves them; the limits are that backoff is enough for a few workers that do one job at a time, and that a budget lets some calls fail that one more try would have saved - source: the author; follows from the model and the pages above. Waiting for Nghiep
