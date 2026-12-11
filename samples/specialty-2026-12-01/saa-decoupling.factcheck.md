# Fact check: Decoupling on AWS: SQS, SNS and EventBridge, explained

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-01
Narration: 5ed5074f2609

Source: the study lesson saa-decoupling.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-02): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The lesson is the study book's
SAA-C03 lesson 2 (27/11), in English; it replaces the 27/11 pilot's figures with figures checked today.

AWS figures, checked on 2026-12-02 against these public AWS pages:

- SQS message size (1 byte to 1 MiB; Extended Client Library payloads up to 2 GB), retention (4 days by default,
  60 seconds to 14 days), visibility timeout (30 s by default, 0 s to 12 hours), message timer (up to 15 minutes),
  FIFO throughput (300 transactions per second per API action per partition without high throughput mode; 3,000
  messages per second with batches of 10): https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html
- SQS delay queue (up to 15 minutes) and long polling wait time (20 s at most): https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-queues.html
- The 1 MiB limit came on 4 August 2025, up from 256 KiB: https://aws.amazon.com/about-aws/whats-new/2025/08/amazon-sqs-max-payload-size-1mib/
- Standard queues: at-least-once delivery, best-effort ordering; FIFO: exactly-once processing, strict order:
  https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-queue-types.html
- The dead-letter queue of a FIFO queue must also be a FIFO queue (redrivePolicy, maxReceiveCount):
  https://docs.aws.amazon.com/cdk/api/v2/docs/aws-cdk-lib.aws_sqs.CfnQueue.html
- SNS message size (256 KiB by default, up to 1 MiB with MaximumMessageSize) and subscriptions (12,500,000 per
  standard topic, 100 per FIFO topic): https://docs.aws.amazon.com/general/latest/gr/sns.html
- EventBridge (the event bus that routes with rules and targets, "Custom Event Bus - Classic"): 5 targets per rule;
  300 rules per event bus by default (100 in af-south-1 and eu-south-1): https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-quota.html
- Kinesis Data Streams retention (24 hours by default, up to 365 days): https://docs.aws.amazon.com/streams/latest/dev/kinesis-extended-retention.html

Dropped because the AWS pages disagree today: the EventBridge event size (the CLI v1 reference says 256 KB per
request, the current API reference says 1 MB), so the video names no EventBridge size.
The lines marked "by hand" hold numbers the voice says in words (the number guard does not see them).

- [x] By hand: "Without batching ... 300 API calls per second, per action": AWS states it per partition of a FIFO queue, in the default (not high throughput) mode - source: quotas-messages.html above

- [x] "This is lesson 2 of the notes, in the domain of resilient architectures." (intro-6) - source: 2 at saa-decoupling.md:1
- [x] "FIFO: 300 API calls per second per action" (sqs-the-queue panel) - source: 300 at saa-decoupling.md:16
- [x] "3,000 messages per second with batches of 10" (sqs-the-queue panel) - source: 3000 at saa-decoupling.md:16, 10 at saa-decoupling.md:16
- [x] "Without batching, a FIFO queue takes 300 API calls per second, per action." (sqs-the-queue-16) - source: 300 at saa-decoupling.md:16
- [x] "With batches of 10 messages, that makes 3,000 messages per second." (sqs-the-queue-17) - source: 10 at saa-decoupling.md:16, 3000 at saa-decoupling.md:16
- [x] "Message size: 256 KiB by default" (sns-the-fan-out card) - source: 256 at saa-decoupling.md:37
- [x] "A topic can raise it to 1 MiB" (sns-the-fan-out card) - source: 1 at saa-decoupling.md:25
- [x] "Standard topic: up to 12,500,000 subscriptions" (sns-the-fan-out card) - source: 12500000 at saa-decoupling.md:39
- [x] "FIFO topic: up to 100" (sns-the-fan-out card) - source: 100 at saa-decoupling.md:39
- [x] "256 kibibytes by default." (sns-the-fan-out-17) - source: 256 at saa-decoupling.md:37
- [x] "A topic can raise that to 1 mebibyte, with its maximum message size setting." (sns-the-fan-out-18) - source: 1 at saa-decoupling.md:25
- [x] "A standard topic takes up to 12,500,000 subscriptions." (sns-the-fan-out-20) - source: 12500000 at saa-decoupling.md:39
- [x] "A FIFO topic, up to 100." (sns-the-fan-out-21) - source: 100 at saa-decoupling.md:39
- [x] "Up to 5 targets per rule" (eventbridge-the-router panel) - source: 5 at saa-decoupling.md:18
- [x] "And one rule can send the event to up to 5 targets." (eventbridge-the-router-11) - source: 5 at saa-decoupling.md:18
- [x] "And an account gets 300 rules per event bus by default, in most Regions." (eventbridge-the-router-12) - source: 300 at saa-decoupling.md:41
- [x] "Message size: 1 byte to 1 MiB" (the-sqs-numbers panel) - source: 1 at saa-decoupling.md:25
- [x] "Retention: 4 days by default, 1 minute to 14 days" (the-sqs-numbers panel) - source: 4 at saa-decoupling.md:28, 1 at saa-decoupling.md:28, 14 at saa-decoupling.md:28
- [x] "Visibility timeout: 30 s by default, up to 12 hours" (the-sqs-numbers panel) - source: 30 at saa-decoupling.md:29, 12 at saa-decoupling.md:29
- [x] "Delay: up to 15 minutes" (the-sqs-numbers panel) - source: 15 at saa-decoupling.md:30
- [x] "Long polling: up to 20 s" (the-sqs-numbers panel) - source: 20 at saa-decoupling.md:31
- [x] "A message can be up to 1 mebibyte." (the-sqs-numbers-3) - source: 1 at saa-decoupling.md:25
- [x] "I read 256 kilobytes somewhere." (the-sqs-numbers-4) - source: 256 at saa-decoupling.md:25
- [x] "AWS raised it from 256 kibibytes to 1 mebibyte." (the-sqs-numbers-6) - source: 256 at saa-decoupling.md:25, 1 at saa-decoupling.md:25
- [x] "The announcement came on 4 August 2025, so older study material says 256." (the-sqs-numbers-7) - source: 4 at saa-decoupling.md:25, 2025 at saa-decoupling.md:25, 256 at saa-decoupling.md:25
- [x] "The Extended Client Library does that, for payloads up to 2 gigabytes." (the-sqs-numbers-10) - source: 2 at saa-decoupling.md:99
- [x] "4 days by default." (the-sqs-numbers-12) - source: 4 at saa-decoupling.md:28
- [x] "You can set anything from 1 minute to 14 days." (the-sqs-numbers-13) - source: 1 at saa-decoupling.md:28, 14 at saa-decoupling.md:28
- [x] "30 seconds by default, and up to 12 hours." (the-sqs-numbers-15) - source: 30 at saa-decoupling.md:29, 12 at saa-decoupling.md:29
- [x] "A delay can hold a message back for up to 15 minutes." (the-sqs-numbers-16) - source: 15 at saa-decoupling.md:30
- [x] "And long polling waits up to 20 seconds." (the-sqs-numbers-17) - source: 20 at saa-decoupling.md:31
- [x] "For the visibility timeout, 30 seconds by default." (the-concepts-the-exam-li-4) - source: 30 at saa-decoupling.md:90
- [x] "Long polling: wait up to 20 s for a message" (the-concepts-the-exam-li panel) - source: 20 at saa-decoupling.md:64
- [x] "A worker can wait up to 20 seconds for a message." (the-concepts-the-exam-li-19) - source: 20 at saa-decoupling.md:31
- [x] "Each worker takes about 2 minutes per message" (a-worked-example panel) - source: 2 at saa-decoupling.md:60
- [x] "Visibility timeout: 6 minutes" (a-worked-example panel) - source: 6 at saa-decoupling.md:60
- [x] "Dead-letter queue after 3 failed receives" (a-worked-example panel) - source: 3 at saa-decoupling.md:62
- [x] "Long polling: wait time seconds = 20" (a-worked-example panel) - source: 20 at saa-decoupling.md:31
- [x] "Each worker takes about 2 minutes per message." (a-worked-example-9) - source: 2 at saa-decoupling.md:60
- [x] "So the visibility timeout is 6 minutes, well above the processing time." (a-worked-example-10) - source: 6 at saa-decoupling.md:91
- [x] "A message that fails 3 times moves to the dead-letter queue." (a-worked-example-11) - source: 3 at saa-decoupling.md:62
- [x] "Workers use long polling, with a wait of 20 seconds." (a-worked-example-12) - source: 20 at saa-decoupling.md:64
- [x] "Keep for 3 weeks: not SQS, 14 days at most" (the-traps card) - source: 3 at saa-decoupling.md:76, 14 at saa-decoupling.md:76
- [x] "Messages must wait in the queue for 3 weeks." (the-traps-12) - source: 3 at saa-decoupling.md:76
- [x] "SQS keeps a message for 14 days at most." (the-traps-13) - source: 14 at saa-decoupling.md:76
- [x] "Question 1. Orders spike, the backend is slow, and orders are lost." (quiz-3) - source: 1 at saa-decoupling.md:82
- [x] "Question 2. A bank must process transactions in order per account." (quiz-5) - source: 2 at saa-decoupling.md:85
- [x] "Question 3. A new order must reach the warehouse, accounting and email." (quiz-7) - source: 3 at saa-decoupling.md:87
- [x] "An SNS topic that fans out to 3 SQS queues." (quiz-8) - source: 3 at saa-decoupling.md:88
- [x] "Question 4. Each message takes 2 minutes, and messages are processed twice." (quiz-9) - source: 4 at saa-decoupling.md:89, 2 at saa-decoupling.md:89
- [x] "Maybe it is still the default, 30 seconds." (quiz-11) - source: 30 at saa-decoupling.md:90
- [x] "Raise it, to 6 minutes for example." (quiz-12) - source: 6 at saa-decoupling.md:91
- [x] "Question 5. A few bad messages make the workers fail again and again." (quiz-13) - source: 5 at saa-decoupling.md:92
- [x] "Configure a dead-letter queue, with a max receive count of 3." (quiz-14) - source: 3 at saa-decoupling.md:93
- [x] "Question 6. Workers keep getting empty responses, and the bill is high." (quiz-15) - source: 6 at saa-decoupling.md:94
- [x] "Turn on long polling, with a wait time of 20 seconds, the maximum." (quiz-16) - source: 20 at saa-decoupling.md:95
- [x] "Question 7. Run a Lambda function whenever an EC2 instance stops." (quiz-17) - source: 7 at saa-decoupling.md:96
- [x] "Question 8. A message needs to carry a 2 MB file." (quiz-19) - source: 8 at saa-decoupling.md:98, 2 at saa-decoupling.md:98
- [x] "2 megabytes is above the 1 mebibyte limit of a message." (quiz-21) - source: 2 at saa-decoupling.md:99, 1 at saa-decoupling.md:100
- [x] "Question 9. Which metric should scale the workers with the waiting work?" (quiz-22) - source: 9 at saa-decoupling.md:101
- [x] "Question 10." (quiz-24) - source: 10 at saa-decoupling.md:16
- [x] "Three apps must read the last 7 days of clicks again." (quiz-25) - source: 7 at saa-decoupling.md:103
- [x] "It keeps data for 24 hours by default." (quiz-27) - source: 24 at saa-decoupling.md:104
- [x] "And up to 365 days." (quiz-28) - source: 365 at saa-decoupling.md:104
- [x] "SQS: up to 1 MiB, kept up to 14 days" (recap card) - source: 1 at saa-decoupling.md:25, 14 at saa-decoupling.md:76
- [x] "An SQS message is up to 1 mebibyte, and stays at most 14 days." (recap-6) - source: 1 at saa-decoupling.md:25, 14 at saa-decoupling.md:76
