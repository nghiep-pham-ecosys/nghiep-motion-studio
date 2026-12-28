# Lesson 2027-01-06: A database stops for 10 seconds, and the retries keep the app down

Track: cloud reliability notes, retries. Our own small Python model, written for this note.

The question of the lesson: **the database is healthy again. Why does the app stay down?** Because every request now arrives up to three times, and the
database works for clients who have already left.

The links were opened on 2026-12-28. All counts come from `retry_storm.py`, with made-up traffic.

## Concept

- **Retry:** the client did not get an answer in time, so it sends the same request again. That helps against short, rare errors. Under overload it adds
  load. An article in the Amazon Builders' Library calls retries "selfish".
  https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
- **Exponential backoff:** wait before each retry, and double the wait: 1, 2, 4, 8 seconds, up to a cap.
- **Jitter:** make the wait random, so that clients that failed together do not come back together. "Full jitter" is a random time between 0
  and the backoff. https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
- **Retry budget:** retries are paid from a small account that good answers fill. An empty account means no retry. The AWS SDKs call it
  retry quota, a token bucket, in their standard mode. https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html
- Google's SRE book: if a backend spends a lot of its time on requests that will fail anyway, "the retries themselves may be keeping the backend in an
  overloaded mode". https://sre.google/sre-book/addressing-cascading-failures/

## Worked example

### Ten seconds, and then five minutes

800 new requests arrive every second. The database can do 1,000 a second, one after the other. So 20 percent of it is free. A client waits 1
second for its answer. The database stops for 10 seconds, starts again, and works at full speed. We watch for 5 more minutes.

| Rule | Healthy after | Calls per second, minute 5 | Good answers per second, minute 5 |
|---|---|---|---|
| one try, no retry | 36 s | 800 | 800 |
| 3 tries, at once | not in 5 min | 2,400 | 0 |
| 3 tries, backoff | not in 5 min | 2,400 | 0 |
| 3 tries, backoff + jitter | not in 5 min | 2,400 | 0 |
| the same + retry budget | 37 s | 800 | 800 |
| the same + skip dead work | 0 s | 800 | 800 |

"Healthy" means: from then on, every second has its 800 good answers (1 percent slack). A few requests can still fail in the first seconds.

### By hand

When the database is back, the first request in the queue is 10 seconds old, and its client left 9 seconds ago. Nobody gets an answer in time, so every
client tries 3 times. 3 x 800 = 2,400 calls a second reach a database that can do 1,000. The queue grows by 1,400
every second. A request that is taken from the queue is older than 1 second, so its client is gone. The database is 100 percent busy, and nobody
gets an answer in time.

Without retries, 800 arrive and 1,000 are done. The queue of the stop is about 10 x 800 = 8,000 requests. It shrinks by 200 a second. After about 36
seconds it is short enough.

The queue is what closes the trap. In this model it has no limit. With a limit of 1,000 requests, which is 1 second of work, the app is healthy 1
second after the restart, also with 3 tries and jitter. With a limit of 1,100 it stays down. So a short queue is a third way out.

The way out with 3 tries: 3 times the new traffic must fit into 1,000, so it must fall under 333 a second. In the model, 300 a second recover after 66
seconds, and 400 do not recover in 5 minutes. Both have that traffic from the start. If 800 fall to 300 only one minute after the restart, the
long queue still needs almost 18 minutes more. A stop of 1 second does no harm at 800 a second. A stop of 2 seconds is enough for the same trap.

### Why waiting longer does not help here

With backoff, the second try comes 1 second later, and the third one 2 seconds after that. But new clients arrive all the time. Each second gets the
first tries of now, the second tries of a moment ago and the third tries of a bit earlier: 800 + 800 + 800. Backoff moves the calls. It
does not remove any. Marc Brooker of AWS wrote it in one sentence: "deferring load does not work". https://brooker.co.za/blog/2022/08/11/backoff.html

### Where jitter does help

1,000 clients fail in the same moment, and nobody new arrives. The server takes 100 a second and refuses the rest at once. Every client
tries until it gets through. The waits are 1, 2, 4, 8, 16 and then 20 seconds.

| Wait | Calls | Last one done | Seconds with work |
|---|---|---|---|
| backoff | 5,500 | 112 s | 10 s |
| backoff + jitter | 3,589 | 21 s | 21 s |

Without jitter they all come back together, 10 times. In between, the server has nothing to do for 102 of 112 seconds.

The row with jitter is one run. With 200 other seeds the last client is done after 19 to 28 seconds, and some of these seconds are empty.

### Signs, and the way out

The SRE book warns that a high retry rate "may be confused as a symptom instead of a compounding cause". Compare the calls that arrive with the real new
requests. Here the first number is 3 times the second. More servers help only if they have room for 2,400 a second, not for 800. The other way
is less traffic: let a part in, wait until the queue is short, and let the rest in step by step. The book says the same: reduce the load a lot, until
the retries stop and the backends are stable.

See "Drop Traffic" in that chapter: let only a small part through, then slowly raise the load. Some users see errors in that time.

### One click, 27 calls

A page calls a service, the service calls another one, and that one calls the database. Each layer tries 3 times. One click makes 3 x 3 x 3 = 27 calls to a dead
database. The SRE book has the same sum with 4 attempts: 64.

### Two repairs

- **Retry budget:** a retry costs 10 tokens, a good answer pays back 1, and the account holds 1,000. So in the long run there is at most one
  retry for 10 good answers: 800 + 80 = 880 calls a second, which fits into 1,000. In
  the outage the account is empty after 100 retries. Then clients give up after one try, and the queue can shrink.
- **Skip dead work:** the database looks at the age of a request first. If the client is gone, it throws the request away. In the model this costs no time.

## Edge cases

- The model has one queue without an end, one speed and one timeout. A real queue has a limit. It helps only if it is short: see "By hand".
- All clients share one retry account in the model. In the AWS SDKs each client has its own. With 50 accounts the app needs 61 seconds in place
  of 37, because more retries are paid before all accounts are empty.
- Permanent errors, such as a malformed request, never succeed on a retry. The SRE book says: do not retry them.
- The model throws dead requests away for free. A real server needs a deadline in the request for this.
- With a few clients that work one after the other, backoff does reduce the load, because a waiting client sends nothing new.
- A budget gives up on some calls that a retry could have saved.
- A late answer does not mean that nothing happened. The database did the work for a client who had left. So a retry of a payment needs a
  key against double work, as in the video on REST APIs of 2026-12-16.
- The AWS SDKs use 3 attempts by default in standard mode: 1 request and 2 retries (4 attempts for DynamoDB). The budget starts with 500
  tokens. The page describes
  the behavior of 2026, which still has to be switched on; the older one has other waits and costs.

## Quiz

1. 500 new requests a second, 4 tries each, and nobody gets an answer in time. How many calls reach the database?
   Answer: 4 x 500 = 2,000 a second.
2. Why does backoff not help when new clients arrive all the time?
   Answer: it moves the retries to a later second, and that second has its own new requests.
3. Where do you allow retries when three services call each other?
   Answer: in one layer. In all three, one click can become 27 calls.
