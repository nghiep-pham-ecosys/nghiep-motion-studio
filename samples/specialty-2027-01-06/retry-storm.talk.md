<!-- Talk file of the narrated specialty explainer for the study lesson retry-storm.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2027-01-06/retry-storm.md --talk samples/specialty-2027-01-06/retry-storm.talk.md -->
<!-- Thumbnail: "Database: fixed" / "App: still down" -->
Title: Retry Storm: Why Exponential Backoff Is Not Enough
Job: en-2027-01-06-retry-storm-explainer
Lang: en
Narrator: Nghiep | @host
Hook: In a small Python model, a database stops for 10 seconds, comes back healthy, and the app stays down for good. The retries
  keep it down, and exponential backoff with jitter doesn't change that. The same model shows which two rules do.
Bullets:
- How three tries turn 800 requests a second into 2,400
- Why backoff only moves the load when new clients keep coming
- What jitter is really good at, 112 seconds against 21
- One click, three layers, 27 calls to a dead database
- A retry budget, and a server that skips dead work
SummaryVI: Database dừng 10 giây rồi chạy lại bình thường, nhưng ứng dụng vẫn không sống dậy. Thủ phạm là các lần gọi lại, và
  exponential backoff kèm jitter cũng không cứu được. Video dùng một mô hình Python nhỏ để tính vì sao 800 request mỗi giây thành
  2.400, jitter giúp được lúc nào, và vì sao retry budget hay việc bỏ qua yêu cầu đã hết hạn mới là lối ra.
Sources:
- Amazon Builders' Library, timeouts, retries and backoff: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
- AWS, exponential backoff and jitter: https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
- AWS SDKs, retry behavior: https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html
- Google SRE book, cascading failures: https://sre.google/sre-book/addressing-cascading-failures/
- Marc Brooker, What is backoff for?: https://brooker.co.za/blog/2022/08/11/backoff.html

## The database is fine again
Short: Database fixed, app still down | In a small model, after a 10 second stop, three tries per request keep the app down for good. | Trong một mô hình nhỏ, database chỉ dừng 10 giây, nhưng mỗi request thử ba lần khiến ứng dụng không sống dậy được.
[flow A short stop with a long end | database works -> stops for 10 seconds -> works again, at full speed -> app: still down, 5 minutes later]
Host: A database stops for 10 seconds. Then it's back, at full speed.
Host: 5 minutes later, the app is still down.
Host: Nothing is broken any more. So what keeps it down?
Host: The retries. Every client asks again, and again.
Host: And no, exponential backoff doesn't save you here. Not even with jitter.
Host: Two other rules do. One of them is only a few lines long.
[output retry_storm.expected 1-7 hl 5-7 | Six rules, one stop of 10 seconds]
Host: Here's the whole story in one table, from a small model in Python.
Host: Three tries with backoff and jitter: not healthy in 5 minutes.
Host: Add a budget for retries, and it's healthy after 37 seconds.
Host: Or let the server skip dead work, and it's healthy at once.
Host: Dead work? We'll get to that. It's the key to all of this.

## 800 come in, 2,400 arrive
[points The model | 800 new requests every second | The database can do 1000 a second | A client waits 1 second, then it gives up | It tries 3 times | source retry-storm.md]
Host: The numbers are made up, but simple.
Host: 800 new requests come in every second. The database can do 1,000.
Host: So there's room. A fifth of it is free.
Host: A client waits one second for its answer. Then it tries again.
Host: Three tries in all. That's also the usual number in the AWS SDKs.
Host: Now the database stops. All the requests wait in a queue.
Host: After 10 seconds, that's a long queue. And then the work starts again.
Host: The first request in the queue is 10 seconds old.
Host: The database does the work, and sends the answer. To whom? [pause 3]
Host: Nobody. That client left 9 seconds ago.
[code retry_storm.py 40-48 hl 43-47 | retry_storm.py: the database takes the next request]
Host: That's dead work. It takes exactly as long as real work.
Host: Look at the code. The database takes the next request, whatever its age.
Host: Only if the client is still there, it counts as a good answer.
[points By hand | Nobody gets an answer in time | So everybody uses all 3 tries | 3 x 800 = 2400 calls a second | The database can do 1000 | source retry-storm.md]
Host: And now the trap closes.
Host: Nobody gets an answer in time, so everybody tries three times.
Host: 3 times 800 is 2,400. The database can do 1,000.
Host: So the queue doesn't get shorter. It grows, by 1,400 every second.
Host: And every request in it is too old when its turn comes.
Host: The database is 100 percent busy. And the app gives 0 good answers.
Host: The stop is over. But the retries have become the new problem.

## What if nobody retries?
[output retry_storm.expected 1-3 hl 2-2 | One try, no retry]
Host: Let's take the retries away, just to compare.
Host: Now 800 come in, and 1,000 get done.
Host: The old queue has about 8,000 requests. It shrinks by 200 a second.
Host: After 36 seconds, the app is healthy again. All by itself.
Host: So in this case, no retry is better than three.
Host: That feels wrong, I know. A retry is supposed to help.
Host: And for one lost packet, it does. That's a small, rare error.
Host: An overload is another animal. There, each retry is more of the same.
Host: An article in Amazon's Builders' Library has a good word for it. Retries are selfish.
Host: One client gets a better chance, and the server pays for it.

## Wait longer, arrive anyway
Short: Backoff doesn't remove a single call | With new clients every second, backoff only moves retries to a later second. | Khi khách mới đến liên tục, backoff chỉ dời các lần gọi lại sang giây khác.
[code retry_storm.py 20-25 hl 21-21, 25-25 | retry_storm.py: backoff, and backoff with jitter]
Host: So everybody says: use exponential backoff.
Host: Wait one second before the second try. Then two seconds before the third.
Host: And add jitter, a bit of luck. Wait a random time, up to that value.
Host: Sounds polite. So why is the result still 0? [pause 5]
[flow One second at the database | 800 first tries, 800 second tries, 800 third tries -> 2400 calls -> room for 1000]
Host: Take any second, a minute after the stop.
Host: There are 800 new people. They don't know that anything is wrong.
Host: There are 800 second tries, from people who came a moment ago.
Host: And 800 third tries, from people who came before them.
Host: That's 2,400 again. Backoff moved the calls. It didn't remove one.
Host: Marc Brooker works at AWS, and he has written a lot about this.
Host: He says it in five words: deferring load does not work.
[output retry_storm.expected 13-17 hl 14-15 | How much traffic, and how long a stop?]
Host: How do you get out of this? The three tries must fit into 1,000.
Host: So the new traffic has to fall below 333 a second.
Host: With 300 from the start, the model recovers. With 400, it doesn't.
Host: You'd have to send away more than half of your traffic.
[output retry_storm.expected 13-17 hl 16-17 | A stop of one second, and one of two]
Host: And it doesn't take a big outage to get in.
Host: One second of silence is fine. Two seconds are enough for the trap.
Host: Why two? Because the clients wait for one.
Host: If the queue is longer than their patience, every answer is late.
Host: From then on, the length of the stop doesn't matter any more.

## What jitter is good at
Short: Same clients, 112 seconds or 21 | Without jitter, a crowd comes back in waves, and the server waits in between. | Không có jitter, cả đám quay lại cùng lúc theo từng đợt, còn server thì ngồi chờ.
[output retry_storm.expected 9-11 hl 10-11 | 1,000 clients that fail in the same moment]
Host: So is jitter useless? No. It solves another problem.
Host: Picture 1,000 clients that all fail in the same moment.
Host: Nobody new arrives. The server takes 100 a second, and refuses the others.
Host: With plain backoff, they all wait one second. Then they all come back.
Host: Then two seconds, together. Then four, together.
Host: It's a crowd that moves in step.
Host: It takes 112 seconds until the last one is through.
Host: And the server only works in 10 of them. The rest of the time, it waits.
Host: With jitter, the crowd spreads out. In this run, it takes 21 seconds.
Host: And that's 3,589 calls, in place of 5,500.
Host: Other random numbers give 19 to 28 seconds. Still far from 112.
Host: So keep your jitter. It's good against a crowd.
Host: It just can't help against a stream that never stops.

## One click, 27 calls
[flow Three tries in every layer | one click -> page: 3 tries -> service: 3 tries each -> second service: 3 tries each -> database: 27 calls]
Host: There's a way to make it much worse, and it's easy to do by accident.
Host: Your page calls a service. That calls another one, and that calls the database.
Host: And in each layer, somebody careful has added three tries.
[code retry_storm.py 101-103 hl 103-103 | retry_storm.py: count the calls of one click]
Host: One click, and a dead database. How many calls does it get?
Host: Three, times three, times three. That's 27.
Host: Nobody wrote 27 anywhere. It's not in any config file.
Host: Google's book on reliability has the same sum with four tries. That's 64.
Host: So pick one layer that retries. The others pass the error on.

## If it happens tonight
[points Signs of a retry storm | The server is busy, and good answers are rare | Many more calls than real users | The first error is long gone | It gets better only when the traffic falls | source retry-storm.md]
Host: How would you even notice this? The graphs can fool you.
Host: You see a server at 100 percent, so you think it's too small.
Host: You see a lot of retries, and you think they're a symptom.
Host: Google's book warns about exactly that. The retries may be part of the cause.
Host: So compare two numbers: the calls that arrive, and the real new requests.
Host: If the first one is three times the second, you know who's knocking.
[flow The way out, by hand | let only a part of the traffic in -> the queue gets short -> let the rest in, step by step]
Host: And a bigger server? It would need room for 2,400, not for 800.
Host: So the way out is less traffic. You let only a part of it in.
Host: You wait until the queue is short. Then you open the door again, slowly.
Host: That works. But it's a bad evening, and some users see an error page.
Host: It's nicer to have a rule in the code before that evening.

## Pay for every retry
Short: A retry budget in one minute | Good answers fill an account, and each retry takes money out. Empty means stop. | Mỗi câu trả lời tốt nạp tiền vào tài khoản, mỗi lần gọi lại phải trả tiền, hết tiền thì dừng.
[code retry_storm.py 50-58 hl 53-56 | retry_storm.py: a budget for retries]
Host: Now the two rules that work. The first one is a budget.
Host: Think of a small account. A retry costs 10 tokens.
Host: A good answer pays back one. And the account holds 1,000 at most.
Host: So in the long run, there's one retry for 10 good answers. Not more.
Host: Do the sum. 800 new requests, and at most 80 retries. That's 880.
Host: It fits into 1,000. That's the whole trick.
Host: On a normal day, it's always full. You don't even notice it.
Host: But in an outage, it's empty after 100 retries.
Host: Then the clients fail fast. One try, and an honest error.
Host: And now the queue can shrink. After 37 seconds, all is well.
Host: That's one second more than with no retries at all.
Host: In the model, all clients share one account. In real life, each has its own.
Host: Then it takes a bit longer until all of them are empty.
Host: You don't have to build this. The AWS SDKs have it in their standard mode.
Host: There, it's called a retry quota.
Host: And one thing costs nothing at all: don't retry what can't work.
Host: If the server says your request is malformed, a second try is malformed too.
[code retry_storm.py 40-48 hl 41-42 | retry_storm.py: skip dead work]
Host: The second rule belongs to the server. Look at the age first.
Host: Is the client gone? Then throw the request away, and take the next one.
Host: In the model, the 800 good answers are back right after the restart.
Host: But the model cheats a little here. Throwing away is free.
Host: A real server must know the deadline. So the client has to send it along.

## Which rule would I write first?
[points My view | First the budget, then the backoff | Retry in one layer only | Ask: does this rule remove calls, or move them? | Limit: with a few clients in line, backoff is enough | source my own view]
Host: So here's my view. Write the budget first, and the backoff second.
Host: And for each rule, ask one question. Does it remove calls, or move them?
Host: Backoff and jitter move them. A budget removes them.
Host: There's a limit. If you have ten workers, and each does one job at a time,
Host: then a worker that waits sends nothing new. There, backoff is enough.
Host: And a budget has a price. Some calls fail that one more try would have saved.
[points What the model leaves out | One queue, and it never ends | Every request takes the same time | The traffic is made up | No answer doesn't mean that nothing happened | source retry-storm.md]
Host: And the model is small. Its queue never ends, and that matters.
Host: With room for 1,000 requests, it's one second of work. Then nobody waits too long,
Host: and the app comes back. With room for 1,100, it stays down.
Host: Every request takes the same time, and the traffic is made up.
Host: One more thing, and it's a serious one.
Host: The database did the work for clients who had already left.
Host: If that work was a payment, a retry pays twice.
Host: So a retry also needs a key that says: this is the same request.
Host: I have a video about that. It's the one on REST APIs.

## Four tries, 500 people
[points Your turn | 500 new requests a second | 4 tries each | Nobody gets an answer in time | How many calls a second?]
Host: One for you. 500 new requests a second, and four tries each.
Host: Nobody gets an answer in time. How many calls arrive? [pause 8]
Host: Four times 500. That's 2,000 a second.
Host: And would backoff change that number? No. Only the moment.
Host: The script and the fact check are linked in the description.
Host: And now look at your own code. Count the layers that retry.
