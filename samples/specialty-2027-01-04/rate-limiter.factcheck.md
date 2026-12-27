# Fact check: Rate Limiter Explained: Why 100 per Minute Lets In 200

Reviewed-by: Nghiep Pham (approved 2026-12-27 as one batch of three, from the titles and every opinion line; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2027-01-04
Narration: cb4a88bd8214
Re-checked: 2026-12-27 a second Claude Code agent, not the writer (the text of commit 33e7a4e; the edits it asked for were applied afterwards, checked by the writer, and read by the orchestrating agent)

Draft of 2026-12-27, by the writer. A ticked line was compared with its source on 2026-12-27. The opinions were
ticked the same day, after the approval of Nghiep. A second agent found every number right
and asked for corrections in the text; they are in this version.

Source: the study lesson rate-limiter.md. Every page below was opened on 2026-12-27. `rate_limiter.py` was run on the same day with
Python 3.12, and its output equals rate_limiter.expected.

How it is new: no earlier sample explains rate limiting. The REST API video of 2026-12-16 only names it.

Read these first:

- rate_limiter.py was written for this video. The traffic is made up and chosen to hit the weak spot of each limiter. The video says so.
- "200 in 2 seconds" is the design of the test traffic: 100 requests in second 59 and 100 in second 60. The fixed window allows all of them.
- The bucket gives 199 and not 200, because the refill of one minute is not quite complete inside the busiest 60 seconds.
- The race is a model of the worst case: every read comes before the first write. It is not a test with real servers.
- "Wrongly allowed or limited: 0.003 %" is Cloudflare's own number, from 2017, for its own traffic.

- [x] Code cards: rate_limiter.py lines 18-25, 34-40, 49-57, 67-73, 103-106 and 109-115, shown unchanged - source: rate_limiter.py:18
- [x] Output cards: rate_limiter.expected lines 1-3, 1-4, 1-6, 15-18 and 22-24 equal a fresh run - source: rate_limiter.expected:1
- [x] Fixed window at the edge: 200 requests allowed, all inside seconds 59 and 60 - source: rate_limiter.expected:2 and rate_limiter.py:97
- [x] HTTP 429 means too many requests in a given amount of time - source: https://www.rfc-editor.org/rfc/rfc6585.html#section-4 ("the user has sent too many requests in a given amount of time (\"rate limiting\")")
- [x] The sliding log allows 100 in every kind of traffic - source: rate_limiter.expected:3
- [x] The log stores up to 100 times per caller - source: rate_limiter.py:34-40 (one entry per allowed request, at most the limit)
- [x] The sliding counter: the old count times the part still in view, plus the new count; it assumes an even spread - source: https://blog.cloudflare.com/counting-things-a-lot-of-different-things/ ("rate = 42 * ((60-15)/60) + 18"; "assumes a constant rate of requests during the previous sampling period")
- [x] The sliding counter allows 102 at the edge and 152 in the last column; 152 = 100 + 52 - source: rate_limiter.expected:4
- [x] The second burst comes about 30 seconds after the first one, so all of the first 100 are still in view - source: rate_limiter.py:99 (second 59 and second 90)
- [x] Second burst after 66 seconds: the log allows 100, the sliding counter 12 - source: rate_limiter.expected:17-18
- [x] Cloudflare: 400 million requests, 270,000 sources, 0.003 % wrongly allowed or limited - source: https://blog.cloudflare.com/counting-things-a-lot-of-different-things/ (7 June 2017: "an analysis on 400 million requests from 270,000 distinct sources"; "0.003% of requests have been wrongly allowed or rate limited")
- [x] Token bucket: tokens drip in at a steady rate up to the size of the bucket, and a request takes one - source: https://en.wikipedia.org/wiki/Token_bucket ("A token is added to the bucket every 1 / r seconds. The bucket can hold at the most b tokens")
- [x] Stripe uses a token bucket - source: https://stripe.com/blog/rate-limiters ("We use the token bucket algorithm to do rate limiting")
- [x] Amazon API Gateway uses a token bucket - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html ("API Gateway throttles requests to your API using the token bucket algorithm")
- [x] The Claude API uses a token bucket - source: https://platform.claude.com/docs/en/api/rate-limits ("The API uses the token bucket algorithm to do rate limiting")
- [x] A bucket needs no timer: the level is worked out from the time since the last request - source: rate_limiter.py:67-73
- [x] A bucket of 100 with 100 per minute lets the greedy caller have 199 in the busiest minute; 50 and 50 gives 99 - source: rate_limiter.expected:5-6
- [x] By hand, the most in one minute is the size plus the refill of that minute - source: the definition of the token bucket above; rate_limiter.expected:5-6 stays under it (199 of 200, 99 of 100)
- [x] In 5 minutes the greedy caller gets 500 with the log, 599 with the bucket of 100 and 299 with the bucket of 50 - source: rate_limiter.expected:10-13
- [x] Five servers that read 99 before anyone writes: 5 allowed; add first, then check: 1 allowed - source: rate_limiter.expected:23-24
- [x] Adding first gives 100, 101, 102 and so on - source: rate_limiter.py:109-115
- [x] Redis INCR adds 1 and returns the new value, and it is atomic - source: https://redis.io/docs/latest/commands/incr/ ("Increments the number stored at key by one"; "Redis atomic increment operations"; the example returns 11 after 10)
- [x] INCR is enough for a plain counter; a log or a bucket changes more than one value (a list of times; a level and a time) - source: https://redis.io/docs/latest/commands/incr/ (INCR changes one number) and rate_limiter.py:34-40 and 67-73
- [x] A Redis script can do the whole update in one step - source: https://redis.io/docs/latest/develop/programmability/eval-intro/ ("Redis guarantees the script's atomic execution"; "perform conditional updates across multiple keys")
- [x] The clock in the script is perfect; real clocks drift apart a little - source: rate_limiter.py:4 (no clock) and https://www.rfc-editor.org/rfc/rfc1305.txt (Appendix E: "local clocks used in computing equipment almost always are designed with uncompensated crystal oscillators"; their offset "is not constant, which results in a gradual change in frequency with time")
- [x] A race at any of the four limiters: each of them reads its state and writes it later - source: rate_limiter.py:18-25, 34-40, 49-57 and 67-73
- [x] Quiz, by hand: 20 + 60 = 80 - source: the rule above
- [x] Opinion of the author: start with what must not happen, and ask what you want to protect, a server that breaks at a number or a fair share; a token bucket for a soft limit, with a burst chosen on purpose; a sliding log, or size plus refill, for a small hard limit - source: the author; follows from the output of the script. Approved by Nghiep on 2026-12-27
- [x] Opinion of the author: always write one test for the edge of the minute - source: the author; close to his approved views on testing the finished result. Approved by Nghiep on 2026-12-27
