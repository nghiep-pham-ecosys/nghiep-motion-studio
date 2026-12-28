<!-- Talk file of the narrated specialty explainer for the study lesson p99-average.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2027-01-08/p99-average.md --talk samples/specialty-2027-01-08/p99-average.talk.md -->
<!-- Thumbnail: "Average p99: 241" / "Real p99: 758" -->
Title: P99 Latency Explained: Why You Can't Average It
Job: en-2027-01-08-p99-average-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Ten servers each report a p99. The average says 241 milliseconds, and the real p99 of all requests is 758. In another example, the
  average is too high. A small Python script with made-up requests shows why, and what your servers should send in place of a p99.
Bullets:
- What a p99 is, with 1,000 requests in a line
- Why the average hides one sick server, and why weighting doesn't save it
- Histograms, and how wide buckets turn 758 into 886
- A whole day in one number, 167 or 1,189
- Why one page with 100 calls meets the slow 1 percent so often
SummaryVI: Mười server, mỗi server báo một con số p99. Lấy trung bình thì được 241 ms, trong khi p99 thật của toàn bộ request là 758 ms. Ở
  ví dụ khác, trung bình lại cao hơn sự thật. Video dùng một script Python nhỏ với request giả lập để giải thích vì sao không thể lấy trung bình p99, histogram
  sửa được điều gì, bucket quá rộng gây sai số ra sao, và vì sao một trang web gọi 100 lần thì hay gặp phần 1% chậm nhất.
Sources:
- Prometheus, histograms and summaries: https://prometheus.io/docs/practices/histograms/
- Prometheus, histogram_quantile: https://prometheus.io/docs/prometheus/latest/querying/functions/
- Google SRE book, monitoring: https://sre.google/sre-book/monitoring-distributed-systems/
- Amazon CloudWatch, percentiles: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html

## 241 on average, 758 in truth
Short: The average of ten p99s hides a sick server | The dashboard says 241 ms, and the real p99 is 758 ms. | Dashboard báo 241 ms, còn p99 thật là 758 ms.
[chart One service, two answers, in milliseconds | Average of ten p99s = 241 (241) | The real p99 = 758 (758) | source p99.expected]
Host: Ten made-up servers. Each one reports its p99, the time of its slow requests.
Host: You take the average, and it says 241 milliseconds. That looks fine.
Host: The real p99 of the service is 758.
Host: Nobody made a mistake in the math. The average is correct.
Host: It just answers a question that nobody asked.
Host: And it isn't always too low. I'll show you a case where it's too high.
Host: So the repair is not a better formula. The servers have to send something else.

## Number 990 in the line
[points What is a p99? | Take 1,000 requests, and sort them by time | Go to number 990 | 10 requests are slower than this one | source p99-average.md]
Host: First, what is a p99?
Host: Take 1,000 requests, and put them in a line. The fastest one first.
Host: Then walk to number 990. Its time is the p99.
Host: Only 10 requests are slower.
Host: So it tells you where the bad 1 percent begins.
[code p99.py 20-23 hl 23-23 | p99.py: sort, and take one value]
Host: In Python, that's two lines. Sort, and take one value.
Host: Why not simply use the average time?
Host: Because a few very slow requests disappear in it.
Host: Google's book on running services has an example. The average is 100 milliseconds.
Host: And still, 1 percent of the requests could take 5 seconds.
Host: So a p99 is a good idea. The trouble starts when you have ten of them.

## All hundred are in one place
[output p99.expected 1-4 hl 3-3 | Ten servers, three situations]
Host: Here are three fleets, with ten servers each. The requests are made up.
Host: In the first row, everybody is healthy. All the numbers agree: 127.
Host: In the second row, one server is sick. It's ten times slower than the others.
Host: The average goes up a little, from 127 to 241.
Host: The truth jumps to 758.
Host: Why is the gap so big? Count the slow ones.
Host: There are 10,000 requests. So the slowest 1 percent are 100 requests.
Host: Where are they? [pause 5]
[output p99.expected 13-13 | Who has the slow requests?]
Host: All 100 are on the sick server. The other nine have none.
Host: The p99 of the service is decided by one machine.
Host: And the average takes that machine, and divides it by ten.
Host: Each healthy server votes: everything is fine. Nine votes against one.
Host: But slow requests are not a vote.
[output p99.expected 6-11 hl 8-11 | Is that just a lucky example?]
Host: Is that just a lucky number? Let's make the server a little sick, or very sick.
Host: At 2 times slower, it's 140 against 163. You wouldn't notice.
Host: At 20 times, it's 368 against 1,516.
Host: So the worse it gets, the more the average hides.

## Two repairs that look clever
[output p99.expected 1-4 hl 4-4 | The third row: a sick server with almost no traffic]
Host: Now the third row. The sick server is still sick, but it's new.
Host: It gets only 10 requests. The others get 1,000 each.
Host: The users hardly feel it. The real p99 is 132.
Host: But the average says 205. Now it's too high.
Host: So you can't even say: I'll add a bit, to be safe. It misses in both directions.
Host: The first clever repair: weight each p99 by its traffic.
Host: In this row, that looks great. 128, and the truth is 132.
Host: But go back up one row. There, all servers have the same traffic.
Host: So the weights change nothing. It's still 241.
[output p99.expected 1-4 hl 3-4 | The column "highest"]
Host: The second repair: take the highest one.
Host: That's better than it sounds. It can't be too low.
Host: On every server, at most 1 percent of the requests are slower than this.
Host: So it's a good alarm. It says: somebody is sick.
Host: But it doesn't say how many people feel it.
Host: Look at the third row. 910, because of a handful of requests.
Host: And with only 10 requests, a p99 is just the slowest one.

## Send counts, not answers
Short: Add the counts, then read the p99 | Percentiles can't be added. The counts in a histogram can. | Không cộng được percentile, nhưng cộng được số đếm trong histogram.
[flow What each server sends | count per time range -> add the ten lists -> read the p99 once]
Host: So what should a server send? Not its p99. Its counts.
Host: How many requests took 250 to 500 milliseconds? How many took 500 to 1,000?
Host: That's a histogram. And counts have one great property: you can add them.
Host: Ten lists become one list. And then you read the p99, once, at the end.
[code p99.py 30-35 | p99.py: one server counts]
Host: Counting is easy. Find the bucket, and add one.
Host: Every server must use the same buckets, or the sum makes no sense.
[code p99.py 38-45 hl 42-44 | p99.py: read the percentile from the counts]
Host: And to read it, walk through the buckets, until you have seen 99 percent.
Host: Now you know the bucket. But not the exact place inside.
Host: So you draw a straight line from one edge to the other, and take a point on it.
Host: Prometheus does it like this too, for its classic histograms.
[output p99.expected 15-17 hl 16-16 | The same counts, two sets of buckets]
Host: Does it work? With 11 default buckets, it says 886. The truth is 758.
Host: Better than 241. But not great. What happened?
[output p99.expected 28-36 hl 34-35 | The ten lists, added up]
Host: Let's do it by hand. We're looking for request number 9,900.
Host: Up to 500 milliseconds, there are 9,672 requests. That's not enough.
Host: The next bucket has 295 more. So our request is in there.
Host: It's number 228 in this bucket, out of 295.
Host: That's 77 percent of the way. So we go 77 percent from 500 to 1,000.
Host: And we land at 886.
Host: But is number 228 really that far along? Nobody knows.
Host: The bucket only says: 295 requests, somewhere from 500 to 1,000.
Host: The straight line is a guess. Here, most of them were in the lower half.
Host: So with wide buckets, don't trust the last digits. Trust the two edges.
[output p99.expected 15-17 hl 17-17 | Finer buckets, a better answer]
Host: Now with 98 buckets, and each one is 10 percent wider than the one before.
Host: It says 762. And here it can't be off by more than those 10 percent.
Host: You don't have to build that. Prometheus has it, as native histograms.
Host: Its own documentation says: if you can, use those.
Host: And about averaging percentiles, the same page is not polite at all.
Host: It writes "bad" behind the query, in capital letters.

## Ask an easier question
[output p99.expected 38-40 hl 39-40 | A share, not a time]
Host: There's also a way around the whole problem. Turn the question around.
Host: Don't ask: how slow is the slowest 1 percent?
Host: Ask: how many requests take more than 500 milliseconds?
Host: On the healthy servers, 0 percent. On the sick one, 32.8 percent.
Host: Take the average of the ten, and it's 3.28 percent.
Host: Count over all requests, and it's 3.28 percent. The same!
Host: Why does the average work now, and not before?
Host: Because a share is a count, divided by a count. Nothing was thrown away.
Host: One condition: here, every server has the same traffic.
Host: If not, add the slow ones, add all the requests, and divide once.
Host: And if 500 is the edge of a bucket, there's no guess in it at all.
Host: You have to pick the limit first, of course. How slow is too slow, for your users?
Host: But that's a better discussion than the third digit of a p99.

## The quiet night wins
Short: One day of p99s, and the busy hour is gone | 1,380 quiet minutes outvote 60 busy ones, although most requests are in the busy hour. | 1.380 phút yên ắng lấn át 60 phút bận rộn, dù phần lớn request nằm ở giờ bận.
[output p99.expected 19-20 hl 20-20 | One server, one day]
Host: You may say: I only have one server. So I'm safe.
Host: But maybe you average over time. One p99 per minute, and then one number per day.
Host: It's the same mistake, only along the clock.
Host: Here's a day with one bad hour. 60 minutes with 5,000 slow requests each.
Host: The other 1,380 minutes are quiet, with 100 requests each.
Host: The average of the minutes says 167. The real p99 of the day is 1,189.
Host: The night has more minutes. The busy hour has more people.
Host: So check what your dashboard does when you zoom out.
Host: Does it count again? Or does it average the points that it already has?
[points What you can still add up | The number of requests | The sum of all times | The highest value | Not the percentiles | source p99-average.md]
Host: And some numbers are gone for good, if you save the wrong ones.
Host: In CloudWatch, you can send a group of values as a small summary.
Host: Lowest, highest, sum, and how many.
Host: That's cheap. But you can't get a p99 out of these four numbers.
Host: The documentation says it clearly: it needs the raw data points.
Host: There's an exception, when all the values are the same. That won't help you much.

## One page, a hundred calls
[output p99.expected 22-26 hl 24-26 | How many pages meet a slow call?]
Host: Now, is 1 percent worth all this work?
Host: 1 percent of the calls is not 1 percent of the people.
Host: One page often needs many calls behind the scenes. It waits for the last one.
Host: With 10 calls, 10 percent of the pages meet a slow one.
Host: With 100 calls, it's 63 percent.
Host: So on a page like that, the slow case is the normal case.
Host: That sum is only right if the calls are slow independently of each other.
Host: If they get slow together, fewer pages are hit. But those pages are awful.

## What I'd put on the wall
[points My view | One p99 for all requests, from added counts | Next to it: the highest p99 of any server | Never an average of percentiles | Limit: with little traffic, look at the requests | source my own view]
Host: So what would I put on a dashboard? Two lines.
Host: The p99 of all requests, from the added counts. That's what the users feel.
Host: And next to it, the highest p99 of any single server. That's where to look.
Host: If the first is calm, and the second is high, one machine needs help.
Host: I wouldn't show an average of percentiles at all. Not even as a rough idea.
Host: A rough idea is off by a little. Here, you don't know by how much.
Host: There's a limit. With fewer than 100 requests, a p99 is only the slowest one.
Host: Then I'd forget the percentiles, and read the slow requests one by one.
[points What this example leaves out | Smooth, made-up response times | One sick server, not three | Real traffic moves while you measure | source p99.py]
Host: And my servers are very well behaved. Real ones aren't so smooth.
Host: Your numbers will be different. The average can still miss.
Host: You can try it. The script needs only Python, and no packages.
Host: At the top, there are two medians. 40 is healthy, and 400 is sick.
Host: Change the second one, run it again, and watch the two columns move apart.

## Two servers, one question
[points Your turn | Server A: 1,000 requests, p99 is 100 ms | Server B: 1,000 requests, p99 is 300 ms | What is the p99 of both together? | source p99-average.md]
Host: One for you. Two servers, with the same traffic.
Host: One has a p99 of 100, the other one 300. What is it for both together? [pause 8]
Host: If you said 200, that's the average again.
Host: You can't know. It's somewhere from 100 to 300. For more, you need the counts.
Host: The script and the fact check are linked in the description.
Host: And if your dashboard has a line called average p99, now you know what to ask it.
