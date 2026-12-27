<!-- Talk file of the narrated specialty explainer for the study lesson rate-limiter.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2027-01-04/rate-limiter.md --talk samples/specialty-2027-01-04/rate-limiter.talk.md -->
<!-- Thumbnail: "Limit: 100" / "Let in: 200" -->
Title: Rate Limiter Explained: Why 100 per Minute Lets In 200
Job: en-2027-01-04-rate-limiter-explainer
Lang: en
Narrator: Nghiep | @host
Hook: The limit is 100 requests per minute, and 200 get through in 2 seconds. The counter did nothing wrong, it just starts
  again when the clock does. Here are four rate limiters in Python, with the same traffic against each one.
Bullets:
- Fixed window, and the hole at the edge of the minute
- Sliding log and sliding counter, exact against cheap
- Token bucket, and why a bucket of 100 can let in 199
- A rule for a hard limit, size plus refill
- Five servers, one counter, and a race
SummaryVI: Giới hạn là 100 request mỗi phút, vậy mà 200 request lọt qua chỉ trong 2 giây. Video chạy bốn kiểu rate limiter bằng Python
  với cùng một dòng truy cập, gồm fixed window, sliding log, sliding counter và token bucket. Bạn sẽ thấy mỗi kiểu yếu ở đâu, cách
  chọn kích thước bucket cho giới hạn cứng, và lỗi tranh chấp khi năm server dùng chung một bộ đếm.
Sources:
- HTTP 429 (RFC 6585): https://www.rfc-editor.org/rfc/rfc6585.html#section-4
- Cloudflare, sliding window counter: https://blog.cloudflare.com/counting-things-a-lot-of-different-things/
- Stripe, rate limiters: https://stripe.com/blog/rate-limiters
- Token bucket: https://en.wikipedia.org/wiki/Token_bucket
- Amazon API Gateway throttling: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html
- Claude API rate limits: https://platform.claude.com/docs/en/api/rate-limits
- Redis INCR: https://redis.io/docs/latest/commands/incr/
- Redis scripts: https://redis.io/docs/latest/develop/programmability/eval-intro/

## 200 requests past a limit of 100
Short: Limit 100, and 200 get in | A counter that starts again with the clock has a hole at the edge of the minute. | Bộ đếm về 0 theo đồng hồ có một lỗ hổng ngay lúc sang phút.
[flow Two seconds at the edge | second 59: 100 requests -> the minute changes, the counter goes to 0 -> second 60: 100 requests -> 200 allowed]
Host: The rule says: 100 requests per minute.
Host: In the next 2 seconds, 200 will get in.
Host: And the counter works exactly as written.
Host: The trick is the change of the minute. The counter goes back to zero.
Host: 100 just before it, and 100 just after it.
Host: The repair is to look at the last 60 seconds, not at the clock.
Host: But every way to do that has a price. Let's break all of them.
[code rate_limiter.py 18-25 hl 19-21 | rate_limiter.py: the fixed window]
Host: This is the simple one, the fixed window.
Host: It works out which minute it is. If it's a new one, the count is zero.
Host: If the count is at the limit, the answer is no.
Host: In HTTP, that "no" has a number: 429, too many requests.
Host: It's short, it's cheap, and it's correct for the clock.
Host: But nobody's server gets tired by the clock.

## Remember every request
[code rate_limiter.py 34-40 hl 35-36 | rate_limiter.py: the sliding log]
Host: The most honest repair is a list.
Host: Write down the time of every request that you let in.
Host: Before each new one, throw away what is older than 60 seconds.
Host: Then count what's left.
[output rate_limiter.expected 1-3 hl 2-3 | The busiest 60 seconds, for three kinds of traffic]
Host: Here is my test. For each limiter, I look for the worst minute.
Host: Not a minute on the clock. Any 60 seconds in a row.
Host: The first column is our trick at the edge. The fixed window: 200.
Host: The log: 100. And it's 100 in every column.
Host: So why doesn't everybody use the log? [pause 2.5]
Host: Because it stores up to 100 times, for every single caller.
Host: With a limit of 100, that's fine. With a big limit, it adds up.

## Guess the last minute
Short: Two counters and a good guess | The sliding counter is cheap, and it can be wrong in both directions. | Sliding counter rất rẻ, nhưng có thể sai theo cả hai hướng.
[code rate_limiter.py 49-57 hl 54-54 | rate_limiter.py: the sliding counter]
Host: Can we get close with only two numbers?
Host: Keep the count of this minute, and the count of the last one.
Host: Say we are halfway into this minute.
Host: Then half of the last minute is still in view.
Host: So take half of the old count, and add the new one.
Host: It's a guess. It assumes that the old requests were spread evenly.
[output rate_limiter.expected 1-4 hl 4-4 | The sliding counter: close, and then not]
Host: At the edge, it's great: 102.
Host: But look at the last column. 152. What happened? [pause 2.5]
Host: 100 requests came in the last second of the old minute.
Host: 30 seconds later, all of them are still in view.
Host: The limiter counts only half of them, and lets in 52 more.
[output rate_limiter.expected 15-18 hl 17-18 | And the other way round: too strict]
Host: It can fail the other way too.
Host: 100 requests at the start of a minute, and 100 more after 66 seconds.
Host: The first ones are out of view, so all the new ones may pass.
Host: The log lets in 100. The sliding counter lets in 12.
Host: A caller who did nothing wrong gets a "no".
[points How bad is it in real life? | Cloudflare checked 400 million requests | From 270,000 sources | Wrongly allowed or limited: 0.003 % | source Cloudflare blog, 2017]
Host: So is it a bad idea? No. My traffic is built to hurt it.
Host: Cloudflare checked this method on 400 million requests.
Host: Only 0.003 percent of them were wrongly allowed, or wrongly stopped.
Host: My test is built to be mean. Theirs was real traffic.

## A bucket that drips
Short: A bucket of 100 can let in 199 | Size and refill add up, so don't set both to the limit. | Kích thước và tốc độ nạp cộng lại với nhau, đừng đặt cả hai bằng giới hạn.
[flow Token bucket | new tokens drip in -> the bucket, up to its size -> each request takes one -> no token: 429]
Host: The fourth one thinks in another way. It doesn't count requests.
Host: It has a bucket of tokens. New ones drip in, all the time.
Host: Each request takes one. If the bucket is empty, the answer is no.
Host: Stripe uses this. So does Amazon's API Gateway.
Host: If you call the Claude API, you meet one too.
[code rate_limiter.py 67-73 hl 68-68 | rate_limiter.py: the token bucket]
Host: And there's no timer that fills it.
Host: You store the level, and the time of the last visit.
Host: When a request comes, you work out what dripped in since then.
Host: One line, two numbers, and it never holds more than its size.
Host: Now a question. The limit is 100 per minute.
Host: So I take a bucket of 100, and refill 100 per minute.
Host: Now a greedy caller sends 10 requests every second.
Host: What's the most that gets in, in one minute? [pause 8]
[output rate_limiter.expected 1-6 hl 5-5 | The greedy caller, in the middle column]
Host: 199. Almost double, again.
Host: The caller empties the full bucket. That's 100.
Host: And during the whole minute, new tokens drip in. That's almost 100 more.
Host: Is the bucket broken? No. I set it up wrong.
[points The rule for a hard limit | Most in one minute = size + refill | 100 + 100 = 200 | 50 + 50 = 100 | source rate-limiter.md]
Host: The most in one minute is the size, plus the refill.
Host: So for a hard limit of 100, split it. 50 and 50, for example.
Host: Then the worst minute has 99.
[chart Greedy caller, allowed in 5 minutes | max 599 | Sliding log = 500 (500) | Bucket 100, refill 100 = 599 (599) | Bucket 50, refill 50 = 299 (299) | source rate_limiter.expected]
Host: But that has a price as well. Look at 5 minutes.
Host: The log lets in 500. The small bucket lets in only 299.
Host: You protect the worst minute, and you pay with the average.
Host: So ask what you want to protect. A server that breaks at 101?
Host: Or a fair share, where a short burst is fine?

## Five servers and one counter
Short: 5 servers all see the number 99 | Read, then write lets five requests through. Add, then check lets one. | Đọc rồi mới ghi thì lọt năm request, cộng trước rồi kiểm tra thì chỉ lọt một.
[code rate_limiter.py 103-106 hl 105-106 | rate_limiter.py: read, then write]
Host: So far, there was one program and one counter.
Host: Now put five servers in front of the same counter.
Host: It stands at 99. There's room for exactly one more.
Host: All five read it at the same moment. All five see 99.
Host: And all five say: fine, come in.
[output rate_limiter.expected 22-24 hl 23-24 | The same counter, two orders]
Host: Five requests, for one free place.
Host: It doesn't matter which of the four limiters you picked.
Host: If you read first and write later, there's a gap in between.
[code rate_limiter.py 109-115 hl 113-114 | rate_limiter.py: add, then check]
Host: The repair is to change the order. Add first, then look.
Host: The first server gets 100 back. The next ones get 101, 102, and so on.
Host: Only one of them is inside the limit.
Host: But adding and reading must be one step, with nothing in between.
Host: Redis has a command for that, called INCR.
Host: That is enough for a plain counter.
Host: A log or a bucket changes more than one value.
Host: So the whole update must be one step.
Host: In Redis, a small script can do that.

## Pick by what must not happen
[points My view | Start with the question: what breaks, and at which number? | A soft limit: token bucket, and choose the burst on purpose | A hard limit: sliding log, or size + refill | Test the edge of the minute | source my own view]
Host: So which one would I pick? I start with another question.
Host: What must not happen? What breaks, and at which number?
Host: If a short burst is fine, I'd take the token bucket.
Host: And I'd choose the size of the burst on purpose.
Host: If the limit is hard, and it's small, I'd take the log.
Host: And in every case, I'd write one test: the edge of the minute.
Host: It takes a few lines, and it finds the hole from the start of this video.
[points What this leaves out | The traffic is made up, to hit the weak spots | One process, and a perfect clock | Who is one caller: a user, a key, an address? | source rate-limiter.md]
Host: Now the limits. My traffic is made up, and it's mean on purpose.
Host: The clock in the script is perfect. Real clocks drift apart a little.
Host: And I didn't ask who one caller is. A user? A key? An address?
Host: This video leaves that question open.

## One for you
[points Your turn | A bucket of 20 tokens | 60 new tokens per minute | What's the most in one minute?]
Host: Here's one to try. A bucket holds 20 tokens.
Host: 60 new ones drip in every minute.
Host: What's the most that can get in, in one minute? [pause 10]
Host: Size plus refill. About 80.
Host: The script and the fact check are linked in the description.
Host: Which limiter is in front of your API, and did you test the edge?
