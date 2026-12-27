# Lesson 2027-01-04: Rate limiters: four ways to count to 100

Track: system design notes, rate limiting. Our own small Python code, written for this note.

The question of the lesson: **the rule says 100 requests per minute. Why can 200 get through in two seconds?** Because "per minute" can
mean two things: the minute on the clock, or any 60 seconds in a row.

The links were opened on 2026-12-27. All counts come from `rate_limiter.py`, with made-up traffic and a limit of 100 per minute.

## Concept

- **Rate limiter:** it counts the requests of one caller and refuses the ones over the limit. The HTTP answer is 429 Too Many Requests. It
  may carry a Retry-After header that says how long to wait. https://www.rfc-editor.org/rfc/rfc6585.html#section-4
- **Fixed window:** one counter per calendar minute. It starts again at zero when the minute changes.
- **Sliding log:** keep the time of every request that got through in the last 60 seconds. It is exact, but it stores up to 100 times per
  caller here.
- **Sliding counter:** two counters, this minute and the last one. The last one counts only for the part that is still in view. Cloudflare
  described this method in 2017. https://blog.cloudflare.com/counting-things-a-lot-of-different-things/
- **Token bucket:** a bucket holds tokens, new ones drip in at a steady rate, and each request takes one. Two settings: the size of the
  bucket (the burst) and the refill rate. https://en.wikipedia.org/wiki/Token_bucket
- Stripe, Amazon API Gateway and the Claude API say that they use a token bucket. https://stripe.com/blog/rate-limiters ,
  https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html ,
  https://platform.claude.com/docs/en/api/rate-limits

## Worked example

### The edge of the minute

A caller sends 100 requests in second 59, and 100 more in second 60, the first second of the next minute. The fixed window sees 100 in the
first minute and 100 in the second one. Both are allowed: 200 requests in 2 seconds.

### Three kinds of traffic

The table shows the largest number of allowed requests in any 60 seconds.

| Limiter | edge | greedy | half |
|---|---|---|---|
| fixed window | 200 | 100 | 200 |
| sliding log | 100 | 100 | 100 |
| sliding counter | 102 | 100 | 152 |
| bucket 100, refill 100 per minute | 103 | 199 | 153 |
| bucket 50, refill 50 per minute | 51 | 99 | 76 |

- **edge:** the two bursts above.
- **greedy:** 10 requests a second, for 5 minutes: 3,000 requests.
- **half:** 100 requests in second 59, and 100 more in second 90, the middle of the next minute.

The sliding counter in the half case, by hand: at second 90, half of the last minute is still in view, so the old 100 counts as 50. The
limiter lets 50 more in, and a few extra while the second passes: 52. But all of the old 100 came in the last
second of the minute, only about 30 seconds ago, so they are all still in view. The real
number is 152.

It can also be too strict. 100 requests at second 0, then 100 at second 66. At second 66 the first burst is more than 60 seconds old, so all 100
could go through. The sliding counter still counts 90 of them, and allows only 12. The sliding log allows all 100.

The estimate assumes that the requests of the last minute were spread evenly. In Cloudflare's own check, on 400 million requests from
270,000 sources, 0.003 % of the requests were wrongly allowed or limited.

### The bucket and the size of a burst

A full bucket of 100 lets 100 requests through at once. In the next 60 seconds, up to 100 new tokens drip in. So the busiest minute can hold almost
100 + 100 = 200. The greedy caller gets 199.

The rule: the most in one minute is the size of the bucket plus the refill of one minute. For a hard limit of 100, take 50 and 50. Then the
greedy caller gets 99 in the busiest minute. The price is the average: over 5 minutes the caller gets 299 requests, against 500 with the
sliding log and 599 with the large bucket.

### Five servers, one counter

The counter stands at 99, and one more request may pass. Five servers read 99 at the same moment. Each one thinks that there is room, and lets
its request through: 5 in place of 1. If each server adds 1 first, in one atomic step, and then looks at the result, the numbers are 100, 101, 102, 103 and 104.
Only the first one passes. Redis has INCR for this: it adds 1 and returns the new value, in one step. https://redis.io/docs/latest/commands/incr/

INCR is enough for a plain counter. A log or a bucket changes more than one value, so the whole update must be one step. Redis runs a
script as one atomic step. https://redis.io/docs/latest/develop/programmability/eval-intro/

## Edge cases

- The traffic is built to hit the weak spots. Real traffic is usually kinder.
- The limiters here run in one process, with a clock that never jumps. Real clocks drift apart a little.
- `read_then_write` shows the worst case, in which all five reads come before the first write.
- An INCR counter also needs an expiry time. The Redis page shows how a counter stays forever when the expiry is lost.
- Amazon calls its limits targets, not guaranteed ceilings.
- Another question is what to count by: user, key or IP address. This lesson leaves it out.

## Quiz

1. The limit is 100 per minute, with a fixed window. What is the most that can pass in 2 seconds?
   Answer: 200, 100 on each side of the change of the minute.
2. A bucket holds 20 tokens, and 60 per minute drip in. What is the most in one minute?
   Answer: about 80, the size plus the refill.
3. Two servers both read 99 and both let a request through. What do you change?
   Answer: add first, in one atomic step, and then look at the number that comes back.
