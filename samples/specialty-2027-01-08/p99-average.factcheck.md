# Fact check: P99 Latency Explained: Why You Can't Average It

Reviewed-by:
Date: 2027-01-08
Narration: 7cb2fea96d9c
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 0ca3977; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line,
ran the script again and computed the numbers with its own code the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson p99-average.md. Every page below was opened on 2026-12-28. `p99.py` was run on the same day with Python 3.12.3, and its output
equals p99.expected.

How it is new: no earlier sample explains percentiles of response times or histograms. The video of 2027-01-07 is about noise in the scores of LLM evals.

Read these first:

- All response times are made up: smooth log-normal curves, with a median of 40 ms (healthy) and 400 ms (sick). There is no random number and no seed. The video says
  that the requests are made up, and shows five sizes of the problem.
- p99 means "nearest rank" here: of 1,000 sorted values, number 990. Other tools interpolate between two values. The difference is small here, and was not measured.
- "It can't be too low" (the highest p99) holds for this definition. It is a short proof, not a run.
- "Can't be off by more than 10 percent" holds for the 98 buckets of the script, inside their range. The resolution of native histograms is a setting.
- "The slow case is the normal case" is about a page with 100 calls, if the calls are slow independently of each other. The video says both.

- [x] Code cards: p99.py lines 20-23, 30-35 and 38-45, shown unchanged - source: p99.py:20
- [x] Output cards: p99.expected lines 1-4, 6-11, 13, 15-17, 19-20, 22-26, 28-36 and 38-40 equal a fresh run - source: p99.expected:1
- [x] p99: of 1,000 sorted requests, number 990; 10 are slower - source: p99.py:20-23 and https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Statistics-definitions.html ("p95 is the 95th percentile and means that 95 percent of the data within the period is lower than this value")
- [x] At an average of 100 ms, 1 percent of the requests could take 5 seconds - source: https://sre.google/sre-book/monitoring-distributed-systems/ ("an average latency of 100 ms at 1,000 requests per second, 1% of requests might easily take 5 seconds")
- [x] All healthy: every number is 127 - source: p99.expected:2
- [x] One sick server with full traffic: average 241, true 758, highest 1,268 - source: p99.expected:3
- [x] The slowest 1 percent are 100 requests, all on the sick server - source: p99.expected:13
- [x] The sick server 2 times slower: 140 against 163; 20 times: 368 against 1,516 - source: p99.expected:8-11
- [x] One sick server with 10 requests: average 205, weighted 128, highest 910, true 132 - source: p99.expected:4
- [x] The highest p99 is never lower than the p99 of all requests - source: arithmetic: on every server at most 1 percent of the requests are slower than the highest p99, so at most 1 percent of all
- [x] With 10 requests, and with any number under 100, the p99 is the slowest one - source: p99.py:23 (the place is 0.99 times the number, rounded up)
- [x] Histogram counts can be added across servers, and the percentile is read from the sum - source: https://prometheus.io/docs/practices/histograms/ ("Using histograms, the aggregation is perfectly possible with the histogram_quantile() function")
- [x] Prometheus draws a straight line inside a bucket of a classic histogram - source: https://prometheus.io/docs/prometheus/latest/querying/functions/#histogram_quantile ("it assumes a uniform distribution of observations within the bucket (also called linear interpolation)")
- [x] The 11 default buckets, 5 ms to 10 s - source: https://pkg.go.dev/github.com/prometheus/client_golang/prometheus ("DefBuckets = []float64{.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5, 10}"), the client for Go
- [x] Default buckets: 886, between 500 and 1,000; fine buckets: 762; true 758 - source: p99.expected:16-17
- [x] By hand: 9,672 up to 500 ms, 295 in the next bucket, number 228 of them, 77 percent of the way, 886 - source: p99.expected:34-35 and arithmetic (9,900 - 9,672 = 228; 228 / 295 = 0.773)
- [x] Most of the 295 requests were in the lower half of the bucket - source: run on 2026-12-28, not stored: 224 of the 295 are at or under 750 ms
- [x] The error is limited by the width of the bucket - source: https://prometheus.io/docs/practices/histograms/ ("Error is limited by the width of the bucket the quantile is located in")
- [x] Prometheus has growing buckets built in as native histograms, and advises them - source: the same page ("Buckets are created dynamically following an exponential bucketing schema"; "If you can, use native histograms")
- [x] The page writes "BAD!" behind the query that averages percentiles - source: the same page ("avg(http_request_duration_seconds{quantile="0.95"}) // BAD!"; "statistically nonsensical values")
- [x] More than 500 ms: 0 percent, 32.8 percent, average 3.28 percent, counted 3.28 percent - source: p99.expected:39-40
- [x] A share with a bucket edge as its limit needs no guess - source: p99.py:30-35 (a bucket holds the exact number of requests up to its edge)
- [x] One day: 1,380 quiet minutes with 100 requests, 60 busy ones with 5,000; average 167, true 1,189 - source: p99.expected:19-20 and p99.py (`server(HEALTHY, 100), server(SICK, 5000)`)
- [x] CloudWatch: from a summary of min, max, sum and count there is no percentile, except when all the values are the same - source: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html ("CloudWatch needs raw data points to calculate percentiles"; "The Min and Max are equal, and Sum is equal to Min multiplied by SampleCount")
- [x] 10 calls: 10 percent of the pages; 100 calls: 63 percent - source: p99.expected:24-26 and arithmetic (1 - 0.99 to the power of 100)
- [x] Many calls for one page make the slow case common - source: https://sre.google/sre-book/monitoring-distributed-systems/ ("the 99th percentile of one backend can easily become the median response of your frontend")
- [x] If the calls get slow together, fewer pages are hit - source: arithmetic: in the extreme case all calls of a page are slow at the same time, and that is 1 page in 100
- [x] Exercise: from 100 and 300 alone, the p99 of both lies from 100 to 300, and is not known - source: arithmetic, the proof above in both directions
- [ ] Opinion of the author: a dashboard needs two lines, the p99 of all requests from added counts and the highest p99 of any server, and never an average of percentiles; the limit is little traffic, where he would read the slow requests one by one - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: "which share is slower than our limit?" is a better discussion than the third digit of a p99 - source: the author; new for this video. Waiting for Nghiep
