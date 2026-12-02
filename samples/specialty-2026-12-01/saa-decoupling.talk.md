<!-- Talk file of the specialty explainer for the study lesson saa-decoupling.md (next to this file). -->
<!-- Build: just explainer samples/specialty-2026-12-01/saa-decoupling.md --talk samples/specialty-2026-12-01/saa-decoupling.talk.md -->
Title: Decoupling on AWS: SQS, SNS and EventBridge, explained
Job: en-2026-12-01-saa-decoupling-explainer

## Intro {classroom}
Lan: Hello, and welcome to Study notes explained. I'm Lan.
Minh: And I'm Minh. Today's notes are for the AWS Solutions Architect Associate exam.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[points Today | The question: what if one part is slow? | Three services: SQS, SNS, EventBridge | The SQS numbers to know | The concepts the exam likes | A worked example: an online shop | The traps, and a quiz]
Minh: This is lesson 2 of the notes, in the domain of resilient architectures.
Lan: Today we answer one question with three services.
Minh: Then the numbers, one small design, the traps, and a quiz.
Lan: Every AWS figure in this video was checked against the AWS documentation.

## The question {cafe}
[still]
Lan: Minh, picture an online shop on its busiest day.
Lan: The website takes orders, and a backend processes them.
Minh: And the backend is slower than the website.
Lan: Right. So what happens when orders arrive faster than the backend can work?
Minh: If the website calls the backend directly, the website waits.
Lan: That is tight coupling. One slow part slows everything.
Lan: When one part of a system is slow or fails,
Lan: how do the other parts keep running?
Lan: The AWS answer is decoupling, with queues and events.
Minh: And three services do most of that work: SQS, SNS and EventBridge.

## SQS, the queue {desk}
[flow A queue between two parts | Website -> SQS queue -> Order workers]
Lan: Let's start with SQS, the Simple Queue Service.
Lan: The website writes each order to a queue and moves on.
Minh: And the workers take orders from the queue when they are ready.
Lan: Right. Consumers pull from the queue. That is the model of SQS.
Minh: So if the workers are slow, the orders just wait in the queue.
Lan: Exactly. SQS buffers the work, so a slow consumer does not slow the producer.
[points SQS: two kinds of queue | **Standard:** at-least-once delivery, best-effort ordering | **FIFO:** strict order, exactly-once processing | FIFO: 300 API calls per second per action | 3,000 messages per second with batches of 10]
Minh: There are two kinds of queue, right?
Lan: Yes. Standard delivers each message at least once.
Lan: It tries to keep the order, but it does not promise it.
Minh: So once in a while, a message comes twice, or out of order.
Lan: FIFO keeps the order, and processes each message exactly once.
Lan: Without batching, a FIFO queue takes 300 API calls per second, per action.
Lan: With batches of 10 messages, that makes 3,000 messages per second.
Minh: And if that is not enough?
Lan: There is a high throughput mode that goes beyond it.
Minh: So when a question says keep the order, no duplicates, I pick FIFO.

## SNS, the fan-out {desk}
[flow Fan-out: one message, many subscribers | Order service -> SNS topic -> Warehouse queue, Accounting queue, Email]
Lan: Now SNS, the Simple Notification Service.
Lan: SNS is publish and subscribe. You publish one message to a topic.
Minh: And every subscriber of the topic gets a copy.
Lan: Right. SNS pushes the message. Nobody has to poll.
Minh: So a new order can reach the warehouse, accounting and the customer at once.
Lan: Yes. That pattern is called fan-out: SNS to several SQS queues.
Lan: Each system then has its own queue, and works at its own pace.
Minh: Why not let three systems read one SQS queue?
Lan: Because each message in a queue goes to only one consumer.
Minh: Ah. So one queue per system, behind one topic.
[card SNS numbers | Message size: 256 KiB by default | A topic can raise it to 1 MiB | Standard topic: up to 12,500,000 subscriptions | FIFO topic: up to 100]
Minh: How big can an SNS message be?
Lan: 256 kibibytes by default.
Lan: A topic can raise that to 1 mebibyte, with its maximum message size setting.
Minh: And how many subscribers?
Lan: A standard topic takes up to 12,500,000 subscriptions.
Lan: A FIFO topic, up to 100.

## EventBridge, the router {classroom}
[points EventBridge | An event bus with **rules** that filter events | Events from AWS services, SaaS apps or a schedule | Filters on the **content** of an event | Up to 5 targets per rule | Schema registry, archive and replay]
Lan: The third service is EventBridge.
Lan: EventBridge is an event bus with rules.
Minh: How is that different from SNS?
Lan: A rule looks at the content of each event, and routes it by that content.
Lan: And the events can come from AWS services, from SaaS apps, or from a schedule.
Lan: For example, an EC2 instance changes its state to stopped. AWS emits an event.
Lan: A rule matches that event, and calls a Lambda function.
Minh: So nobody has to poll EC2.
Lan: Right. And one rule can send the event to up to 5 targets.
Minh: And an account gets 300 rules per event bus by default, in most Regions.
Lan: EventBridge also has a schema registry, and it can archive and replay events.
[card In one line each | SQS buffers work | SNS pushes one message to many | EventBridge routes events by content]
Minh: SQS buffers work. SNS pushes one message to many subscribers.
Minh: EventBridge routes events by their content.

## The SQS numbers {classroom}
[points SQS numbers | Message size: 1 byte to 1 MiB | Retention: 4 days by default, 1 minute to 14 days | Visibility timeout: 30 s by default, up to 12 hours | Delay: up to 15 minutes | Long polling: up to 20 s]
Minh: Before the concepts, which SQS numbers should I know?
Lan: First, the message size. A message can be up to 1 mebibyte.
Minh: I read 256 kilobytes somewhere.
Lan: That was the old limit. AWS raised it from 256 kibibytes to 1 mebibyte.
Lan: The announcement came on 4 August 2025, so older study material says 256.
Minh: And a bigger payload?
Lan: Put it in S3, and send a message that points to it.
Lan: The Extended Client Library does that, for payloads up to 2 gigabytes.
Minh: How long does a message stay in the queue?
Lan: 4 days by default. You can set anything from 1 minute to 14 days.
Minh: And the visibility timeout?
Lan: 30 seconds by default, and up to 12 hours.
Minh: A delay can hold a message back for up to 15 minutes.
Lan: And long polling waits up to 20 seconds.

## The concepts the exam likes {desk}
[points The visibility timeout | A message being processed is hidden from other consumers | Not deleted in time: it shows up again | Then it is processed twice | Long processing: raise the timeout]
Lan: Now a few concepts the exam loves. First, the visibility timeout.
Lan: When a worker receives a message, the message is hidden from the others.
Lan: For the visibility timeout, 30 seconds by default.
Lan: The worker must delete the message before it ends.
Minh: And if the worker is still busy when the timeout ends?
Lan: The message shows up again, and another worker processes it too.
Minh: So the same order is processed twice.
Lan: Yes. If processing is long, raise the timeout.
[points Dead-letter queue and long polling | Fails more than **maxReceiveCount** times: moves to the DLQ | So one bad message does not block the queue | Long polling: wait up to 20 s for a message | Fewer empty receives, lower cost]
Minh: What about a message that always fails?
Lan: That is what a dead-letter queue is for.
Lan: After a set number of failed receives, the message moves to the dead-letter queue.
Minh: The setting is the max receive count.
Lan: Right. The bad message waits there to be looked at, and the queue keeps moving.
Lan: And for a FIFO queue, the dead-letter queue must be a FIFO queue too.
Minh: And long polling?
Lan: A worker can wait up to 20 seconds for a message.
Lan: Fewer empty receives, and a lower bill.
[points Scaling the workers | Metric: ApproximateNumberOfMessagesVisible | Better: the backlog per instance | With target tracking]
Minh: Last one. How do I scale the workers?
Lan: On the queue length: approximate number of messages visible.
Lan: Even better, on the backlog per instance.

## A worked example {desk}
[flow An online shop, decoupled | Website -> Orders queue -> Order workers -> SNS topic -> Warehouse queue, Accounting queue, Email]
Lan: Let's put it all together, in one small online shop.
Minh: The website writes each new order to an SQS queue.
Lan: During a sale, orders pile up in the queue instead of being lost.
Minh: Order workers read the queue at their own pace.
Lan: When an order is accepted, the service publishes one message to an SNS topic.
Minh: The topic fans out to a warehouse queue, an accounting queue and an email.
Lan: Each of them works on its own, and a slow one slows nobody else.
[points The settings | Each worker takes about 2 minutes per message | Visibility timeout: 6 minutes | Dead-letter queue after 3 failed receives | Long polling: wait time seconds = 20 | Scale on the backlog per instance]
Minh: Now the numbers. Each worker takes about 2 minutes per message.
Lan: So the visibility timeout is 6 minutes, well above the processing time.
Minh: A message that fails 3 times moves to the dead-letter queue.
Lan: Workers use long polling, with a wait of 20 seconds.
Minh: And the worker fleet scales on the backlog per instance.
[flow And one event rule | EC2 instance stopped -> EventBridge rule -> Lambda function]
Minh: And separately, an EventBridge rule watches EC2.
Lan: When an instance changes to stopped, the rule calls a Lambda function.

## The traps {exam}
[card Exam traps | Order, no duplicates: **SQS FIFO** | One event, many systems: **SNS fan-out to SQS** | Filter on content, SaaS events: **EventBridge** | Processed twice: **visibility timeout** too short | Keep for 3 weeks: not SQS, 14 days at most | Replay a stream: **Kinesis**, not SQS]
Lan: Now the traps. I describe a question, and you name the answer.
Lan: The question says: keep the order, and no duplicates.
Minh: SQS FIFO, not Standard.
Lan: One event, and several systems that each process it independently.
Minh: SNS fan-out to several SQS queues. Not many consumers on one queue.
Lan: Filter on the content of events, or events from a SaaS app.
Minh: EventBridge.
Lan: Messages are processed twice.
Minh: The visibility timeout is shorter than the processing time.
Lan: Messages must wait in the queue for 3 weeks.
Minh: SQS keeps a message for 14 days at most. Store that work elsewhere.
Lan: And a large data stream that many consumers read again.
Minh: That is Kinesis Data Streams. SQS is for work to be done.

## Quiz {exam}
Lan: Now a quiz. Answer aloud in the pause, then listen to Minh.
Lan: Question 1. Orders spike, the backend is slow, and orders are lost. [pause 8]
Minh: Put an SQS queue between the web tier and the backend, to buffer the load.
Lan: Question 2. A bank must process transactions in order per account. [pause 8]
Minh: SQS FIFO, with the account number as the message group ID.
Lan: Question 3. A new order must reach the warehouse, accounting and email. [pause 8]
Minh: An SNS topic that fans out to 3 SQS queues.
Lan: Question 4. Each message takes 2 minutes, and messages are processed twice. [pause 8]
Minh: The visibility timeout is too short. Maybe it is still the default, 30 seconds.
Minh: Raise it, to 6 minutes for example.
Lan: Question 5. A few bad messages make the workers fail again and again. [pause 8]
Minh: Configure a dead-letter queue, with a max receive count of 3.
Lan: Question 6. Workers keep getting empty responses, and the bill is high. [pause 8]
Minh: Turn on long polling, with a wait time of 20 seconds, the maximum.
Lan: Question 7. Run a Lambda function whenever an EC2 instance stops. [pause 8]
Minh: An EventBridge rule on the EC2 state-change event, with Lambda as target.
Lan: Question 8. A message needs to carry a 2 MB file. [pause 8]
Minh: Store the file in S3, and send the path in the message.
Minh: 2 megabytes is above the 1 mebibyte limit of a message.
Lan: Question 9. Which metric should scale the workers with the waiting work? [pause 8]
Minh: Approximate number of messages visible, or better, the backlog per instance.
Lan: Question 10. Three apps must read the last 7 days of clicks again. [pause 8]
Minh: Kinesis Data Streams. It keeps data for 24 hours by default.
Minh: And up to 365 days. SQS deletes a message once it is processed.

## Recap {classroom}
[card Recap | SQS buffers work | SNS pushes one message to many | EventBridge routes by content | SQS: up to 1 MiB, kept up to 14 days | Visibility timeout above processing time | DLQ for bad messages, long polling for cost]
Lan: Let's recap.
Minh: Decoupling keeps the system running when one part is slow.
Lan: SQS buffers work. SNS pushes one message to many subscribers.
Minh: EventBridge routes events by their content.
Lan: An SQS message is up to 1 mebibyte, and stays at most 14 days.
Lan: Set the visibility timeout above the processing time.
Minh: Use a dead-letter queue for bad messages, and long polling to save cost.
Lan: And for a stream that many apps read again, think Kinesis.
Lan: Thanks for watching. See you in the next lesson.
