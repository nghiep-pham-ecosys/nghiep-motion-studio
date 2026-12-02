# Lesson 2026-12-01: SAA-C03 lesson 2 — Decoupling with SQS, SNS and EventBridge

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domain "Design Resilient Architectures".

The question of the lesson: **when one part of a system is slow or fails, how do the other parts keep running?**
The AWS answer is decoupling, with queues and events.

Every AWS figure below was checked on 2026-12-02 against the AWS page named next to it.

## Concept

### Three services

| Service | Model | Use it when | Remember for the exam |
| --- | --- | --- | --- |
| **SQS** | a queue; consumers **pull** (poll) | buffering load, processing later, not losing work when a consumer dies | Standard: at-least-once delivery, best-effort ordering; FIFO: strict order, exactly-once processing, 300 API calls per second per action, 3,000 messages per second with batches of 10 |
| **SNS** | publish/subscribe; SNS **pushes** | one message to many places (email, SMS, Lambda, SQS) | **Fan-out:** SNS to several SQS queues, so each system processes on its own |
| **EventBridge** | an event bus with **rules** that filter events | reacting to the content of an event, events from AWS services or SaaS apps, schedules | Filtering on content, up to 5 targets per rule, schema registry, archive and replay |

In one line each: SQS **buffers** work, so a slow consumer does not slow the producer. SNS **pushes** one message to
many subscribers. EventBridge **routes** events by their content.

### SQS figures (https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html)

- **Message size:** 1 byte to 1 MiB. AWS raised it from 256 KiB to 1 MiB on 4 August 2025, so older study material
  says 256 KB. Bigger payloads go to S3 and the message carries a pointer (the Extended Client Library, payloads up
  to 2 GB).
- **Retention:** 4 days by default, from 1 minute up to 14 days.
- **Visibility timeout:** 30 seconds by default, from 0 seconds up to 12 hours.
- **Message timer and delay queue:** 0 seconds by default, up to 15 minutes.
- **Long polling:** `WaitTimeSeconds` up to 20 seconds.
- **FIFO throughput:** 300 transactions per second per API action without batching; 3,000 messages per second with
  batching (300 calls, each with a batch of 10). High throughput mode goes beyond that.

### SNS and EventBridge figures

- **SNS message size** (https://docs.aws.amazon.com/general/latest/gr/sns.html): 256 KiB by default; a topic can raise
  it to 1 MiB with its `MaximumMessageSize` attribute.
- **SNS subscriptions** (same page): a standard topic takes up to 12,500,000 subscriptions, a FIFO topic up to 100.
- **EventBridge rules** (https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-quota.html, the event bus that
  routes with rules and targets): up to 5 targets per rule; 300 rules per event bus by default in most Regions.

### Concepts the exam likes

- **Visibility timeout:** a message being processed is hidden from other consumers; if it is not deleted before the
  timeout ends, it shows up again and is processed twice. Long processing: raise the timeout.
- **Dead-letter queue (DLQ):** a message received more than `maxReceiveCount` times moves to the DLQ to be looked at
  later, so it does not block the queue. The DLQ of a FIFO queue must also be a FIFO queue.
- **Long polling:** fewer empty receives, lower cost.
- **Auto Scaling on queue length:** the metric `ApproximateNumberOfMessagesVisible`, or better a backlog per instance.

## Worked example

A self-written example: the order flow of a small online shop.

1. The web front end writes each new order to an **SQS** queue. During a sale, orders pile up in the queue instead of
   being lost, and the order workers read them at their own pace.
2. When an order is accepted, the order service publishes one message to an **SNS** topic. The topic fans out to a
   warehouse queue, an accounting queue and an email subscription, and each one works on its own.
3. Each worker takes about 2 minutes per message, so the queue's visibility timeout is 6 minutes. Without that, a
   message would show up again while it is still being processed.
4. A message that fails 3 times moves to a **dead-letter queue** (`maxReceiveCount` = 3), so one bad order never
   blocks the others.
5. Workers receive with long polling (`WaitTimeSeconds` = 20), so idle workers do not pay for empty receives.
6. The worker fleet scales on the backlog per instance, computed from `ApproximateNumberOfMessagesVisible`.
7. Separately, an **EventBridge** rule matches the EC2 event "instance state changed to stopped" and invokes a Lambda
   function that records it.

## Edge cases

- "Keep the order, no duplicates" → **SQS FIFO**, not Standard.
- "One event, several systems that process it independently" → **SNS fan-out to several SQS queues**, not several
  consumers reading one SQS queue (each message goes to only one consumer).
- "Filter on content, events from SaaS apps or AWS services" → **EventBridge**.
- "Messages are processed twice" → the visibility timeout is shorter than the processing time.
- "Messages must wait in the queue for 3 weeks" → SQS keeps a message for 14 days at most; store the work elsewhere.
- Kinesis Data Streams is for large **data streams** that can be read again by many consumers at once; SQS is for
  **work to be done**.

## Quiz

1. A web shop gets a sudden spike of orders, the backend is slow, and orders are lost under load. What is the cheapest
   way not to lose them?
   Answer: Put an SQS queue between the web tier and the backend to buffer the load; the backend reads at its own pace.
2. A banking system must process transactions in order for each account, with no duplicates. What do you use?
   Answer: SQS FIFO, with the account number as the MessageGroupId (order within each group, no duplicates).
3. A new order must go at the same time to the warehouse, to accounting and to the customer by email. Which design?
   Answer: An SNS topic that fans out to 3 SQS queues (or SQS queues plus an email subscription).
4. A worker takes 2 minutes per message, but messages are processed twice. Why, and how do you fix it?
   Answer: The visibility timeout is shorter than 2 minutes (the default is 30 seconds), so the message shows up again
   for another worker. Raise the visibility timeout (to 6 minutes, for example) or extend it while processing.
5. A few badly formatted messages make the workers fail again and again and block the other messages. What do you do?
   Answer: Configure a dead-letter queue with a maxReceiveCount (3, for example).
6. SQS costs are high because workers call ReceiveMessage all the time and get empty responses. How do you fix it?
   Answer: Turn on long polling (WaitTimeSeconds = 20, the maximum).
7. You want to run a Lambda function whenever an EC2 instance changes to stopped. Which service?
   Answer: An EventBridge rule that matches the EC2 state-change event and targets the Lambda function.
8. A message needs to carry a 2 MB file. What is the right way?
   Answer: Store the file in S3 and send an SQS message with its path (the SQS Extended Client Library); 2 MB is above
   the 1 MiB message limit.
9. The number of EC2 workers must grow and shrink with the work waiting. Which metric do you use?
   Answer: ApproximateNumberOfMessagesVisible (better: the backlog per instance) with target tracking.
10. Three different analytics apps must read the last 7 days of a click stream again. SQS or Kinesis?
    Answer: Kinesis Data Streams: it keeps data for 24 hours by default and up to 365 days
    (https://docs.aws.amazon.com/streams/latest/dev/kinesis-extended-retention.html), and many consumers read it again
    independently; SQS deletes a message once it is processed.
