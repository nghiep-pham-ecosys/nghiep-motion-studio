# Lesson 2027-01-08: The average of ten p99s says 241 ms, and the real p99 is 758 ms

Track: cloud and operations notes, monitoring. Our own small Python code, written for this note.

The question of the lesson: **ten servers report their p99. What is the p99 of the whole service?** Not the average of the ten. That number can be
too low and too high, and the ten p99s alone can't tell you which.

The links were opened on 2026-12-28. All numbers come from `p99.py`. The requests are made up, and there are no random numbers in it: each server gets
an even spread of 1,000 response times.

## Concept

- **p99:** 99 percent of the requests are at most this slow, 1 percent are slower. Sort 1,000 response times, and take number 990.
- **Why not the average response time:** a few very slow requests hide in it. Google's SRE book: at an average of 100 ms, "1% of requests might easily take 5
  seconds". https://sre.google/sre-book/monitoring-distributed-systems/
- **Averaging percentiles:** the documentation of Prometheus calls the result "statistically nonsensical".
  https://prometheus.io/docs/practices/histograms/
- **Histogram:** count how many requests fall into each time range. Counts of ten servers can be added, and the p99 is read from the sum.

## Worked example

### Ten servers, one of them sick

A healthy server has a median of 40 ms. The sick one has 400 ms. All numbers are in milliseconds.

| Fleet | average of the p99s | weighted by traffic | highest | true p99 |
|---|---|---|---|---|
| all healthy | 127 | 127 | 127 | 127 |
| one sick, full traffic | 241 | 241 | 1268 | 758 |
| one sick, 10 requests | 205 | 128 | 910 | 132 |

- Full traffic: 10,000 requests, so the slowest 1 percent are 100 requests. All 100 are on the sick server. The average splits that problem by ten.
- 10 requests: the sick server is new, and gets almost no traffic. Its p99 is just the slowest of 10. Now the average is too high.
- Weighted by traffic: no help in the second row, because all servers have the same traffic there. In the third row it lands near the truth.
- The highest p99 is never lower than the true one: on every server at most 1 percent of the requests are slower than it. So it is a safe alarm, but not
  the p99 of the service.

### Not a lucky choice

The sick server at full traffic, from 1 to 20 times slower:

| Slower by | average | true |
|---|---|---|
| 1 | 127 | 127 |
| 2 | 140 | 163 |
| 5 | 178 | 379 |
| 10 | 241 | 758 |
| 20 | 368 | 1516 |

### Add the counts

Each server counts its requests in buckets, for example 250 to 500 ms, and 500 to 1000 ms. Add the ten lists, and look for the bucket with request
number 9,900.

| Buckets | the p99 is between | read as | true |
|---|---|---|---|
| 11 default buckets | 500 and 1000 | 886 | 758 |
| 98 fine buckets | 718 and 790 | 762 | 758 |

The 11 edges are the default ones of the Prometheus client for Go, 5 ms to 10 s. Inside a bucket, the true value is unknown. So a straight line is drawn
from the lower to the upper edge. https://prometheus.io/docs/prometheus/latest/querying/functions/#histogram_quantile

By hand, with the default buckets: up to 500 ms there are 9,672 requests. The next bucket has 295, so request number 9,900 is in there. It is number 228 of
the 295. 228 / 295 is 77 percent of the way from 500 to 1000, and that gives 886.

With edges that grow by 10 percent each, the answer and the truth lie in the same bucket, so they are at most 10 percent apart. Prometheus advises native
histograms, which make such growing buckets by themselves.

### A question that can be added up

"Which share of the requests takes more than 500 ms?" The healthy servers have 0 percent, the sick one has 32.8 percent. The average is 3.28 percent, and the
count over all requests is 3.28 percent too. A share is a count divided by a count, so it can be combined (weighted by traffic, if the traffic is not
equal). With 500 ms as a bucket edge, the answer has no guess in it.

### A day is made of minutes

1,380 quiet minutes with 100 requests each, and 60 busy minutes with 5,000 slow requests each. The average of all minutes says 167. The true p99 of
the day is 1189. The quiet time has more minutes, and the busy hour has more requests.

### One page, many calls

Each call is slow 1 time in 100. A page that needs 10 calls waits for at least one slow call in 10 percent of the cases. With 50 calls it is 39 percent,
with 100 calls 63 percent. The SRE book: "the 99th percentile of one backend can easily become the median response of your frontend". The sum holds if the
calls are slow independently of each other.

## Edge cases

- In CloudWatch you can publish four numbers for a group of values: Min, Max, Sum and SampleCount (a statistic set). From these, it gives you no percentile, except
  when all the values are the same. "CloudWatch needs raw data points to calculate percentiles."
  https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html
- With fewer than 100 requests, the p99 is simply the slowest request.
- Buckets must have the same edges on every server, or the counts can't be added.
- The curves are smooth and made up. Real traffic has more than one hump, and the numbers will differ. That an average of percentiles can miss does not
  depend on it.
- If all servers are equally fast, the average of the p99s is right. That is also when nobody needs it.

## Quiz

1. Server A has 1,000 requests and a p99 of 100 ms. Server B has 1,000 requests and a p99 of 300 ms. What is the p99 of both together?
   Answer: you can't know. 200 is only the average of the two. The answer is between 100 and 300 ms. You need the counts.
2. Why is the highest p99 never too low?
   Answer: on every server, at most 1 percent of the requests are slower than it. So it's at most 1 percent of all requests.
3. Which three numbers can you combine across servers without a mistake?
   Answer: the number of requests, the sum of the times, and the maximum. The average time comes from the first two.
