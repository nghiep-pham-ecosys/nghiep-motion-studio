<!-- Talk file of the specialty explainer for the study lesson saa-databases.md (next to this file). -->
<!-- Build: just explainer samples/specialty-2026-12-04/saa-databases.md --talk samples/specialty-2026-12-04/saa-databases.talk.md -->
Title: Choosing an AWS database: RDS, Aurora, DynamoDB and ElastiCache, explained
Job: en-2026-12-04-saa-databases-explainer

## Intro {classroom}
Lan: Hello, and welcome to Study notes explained. I'm Lan.
Minh: And I'm Minh. I'm studying for the AWS Solutions Architect Associate exam.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[points Today | Four database choices | RDS: Multi-AZ or read replica | Aurora and Global Database | DynamoDB features | ElastiCache, a worked example, the traps and a quiz]
Minh: This is lesson 4 of my notes: choosing a database.
Lan: We go from the four choices to a worked example, the traps and a quiz.

## The question {cafe}
[still]
Lan: Minh, you have some data. Which database should hold it?
Minh: One that is fast, and never goes down.
Lan: Let's be more precise. First, what kind of database does the data need?
Lan: And second, how does it survive the loss of a zone, or a whole Region?
Minh: So I pick the service, then the feature for availability or read scale.

## Four choices {desk}
[points Four choices | **RDS:** SQL on a managed server | **Aurora:** SQL on its own storage layer | **DynamoDB:** key-value and document, serverless | **ElastiCache:** an in-memory cache]
Lan: There are four choices to know.
Lan: RDS is a relational database on a managed server.
Minh: SQL, joins and transactions, on an engine I already know.
Lan: Right. MySQL, PostgreSQL, MariaDB, Oracle, SQL Server or Db2.
Lan: Aurora is also relational, compatible with MySQL or PostgreSQL.
Lan: But it has its own storage layer, with better availability and read scale.
Minh: And DynamoDB?
Lan: NoSQL. Key-value and document, and serverless.
Lan: You read and write by key, at any scale, but there are no joins.
Minh: And ElastiCache is a cache in memory.
Lan: Yes. For data you read again and again, and need fast.

## RDS: Multi-AZ or a read replica {classroom}
[points Multi-AZ or read replica | **Multi-AZ:** high availability, synchronous | **Read replica:** read scale, asynchronous | Multi-AZ DB instance standby: no reads | Read replica: no automatic failover]
Minh: RDS has Multi-AZ and read replicas. Aren't they the same thing?
Lan: No, and the exam loves this. They solve different problems.
Lan: Multi-AZ is for high availability. Replication to the standby is synchronous.
Lan: A read replica is for read scale. Its replication is asynchronous.
Minh: So a read replica can lag behind.
Lan: Right. And in a Multi-AZ DB instance deployment, the standby serves no reads.
Minh: And when the zone fails?
Lan: Multi-AZ fails over automatically. A read replica does not.
Lan: You promote a read replica by hand.
[card Multi-AZ failover | Typically 60 to 120 seconds | RDS points the DNS record at the standby | The application must reconnect]
Minh: How long does a Multi-AZ failover take?
Lan: Typically 60 to 120 seconds.
Lan: RDS changes the DNS record of the instance to point to the standby.
Minh: So the application must open its connections again.
[card Multi-AZ DB cluster | One writer and two readable standbys | In three Availability Zones | The standbys fail over and serve reads]
Lan: There is also a newer option: a Multi-AZ DB cluster.
Lan: One writer and two readable standbys, in three Availability Zones.
Minh: And those standbys serve reads too?
Lan: Yes. They are failover targets, and they also serve reads.

## RDS numbers {desk}
[points Read replicas per DB instance | **Most engines:** up to 15 | **Oracle and SQL Server:** up to 5 | **Db2:** up to 3 | The source needs backup retention turned on]
Minh: How many read replicas can one DB instance have?
Lan: Up to 15 for most engines.
Lan: Oracle and SQL Server: 5. Db2: 3.
Lan: And the source must have backup retention turned on.
[card Backups | Automated backups: kept 1 to 35 days | Point-in-time restore | Longer: copy it to a manual snapshot]
Minh: How long are automated backups kept?
Lan: From 1 to 35 days, and they allow a point-in-time restore.
Minh: And if I need one for longer?
Lan: Copy it. The copy is a manual snapshot, and it does not expire.
[flow RDS Proxy | Many Lambda functions -> RDS Proxy -> A few pooled connections -> RDS]
Minh: What about too many connections?
Lan: That is RDS Proxy. It pools the database connections.
Lan: It suits Lambda functions that open many short connections.

## Aurora {classroom}
[card Aurora storage | 10 GiB segments | Each copied six ways across three zones | Writes go on after losing two copies | Reads go on after losing three]
Minh: Now Aurora. What makes its storage different?
Lan: It splits the data into 10 GiB segments.
Lan: Each segment is copied six ways, across three Availability Zones.
Minh: How many copies can it lose?
Lan: It keeps writing after losing two copies.
Lan: And it keeps reading after losing three. The storage repairs itself.
[points Aurora replicas | One primary and up to 15 Aurora Replicas | They share the primary's storage volume | They are the failover targets | Storage grows up to 128 TiB or 256 TiB]
Minh: And the replicas?
Lan: One primary, and up to 15 Aurora Replicas.
Lan: They use the same storage volume as the primary.
Minh: So a replica can take over quickly.
Lan: Right. They are the failover targets.
Lan: The storage grows by itself, up to 128 or 256 tebibytes, by engine version.
[card Aurora Global Database | One Region writes | Up to 10 secondary Regions read | Replication: typically under one second | Promote a secondary Region: under one minute]
Minh: What if I need more than one Region?
Lan: Aurora Global Database. One Region writes.
Lan: Up to 10 secondary Regions read.
Lan: Replication to them typically takes under one second.
Minh: And if the main Region goes down?
Lan: A secondary Region can be promoted to read and write in under one minute.
Minh: I have seen "up to five" Regions in some questions.
Lan: An older AWS guide still says five. Answer by the idea of the question.

## DynamoDB {desk}
[card DynamoDB items | At most 400 KB, attribute names included | Bigger: keep the object in S3 | Store the S3 location in the item]
Minh: Now DynamoDB. How big can an item be?
Lan: At most 400 kilobytes, and that includes the attribute names.
Minh: And a bigger object?
Lan: Keep it in S3, and store its location in the item.
[points Two capacity modes | **On-demand:** pay per request, the default | For traffic you cannot predict | **Provisioned:** set reads and writes per second | For steady, predictable traffic]
Lan: There are two capacity modes.
Lan: On-demand is pay per request. It is the default.
Minh: Good for traffic I cannot predict.
Lan: Provisioned means you set the reads and writes per second.
Minh: Good for steady, predictable traffic.
[points Four features | **DAX:** milliseconds down to microseconds | **Global tables:** multi-Region, multi-active | **TTL:** deletes expired items, no write throughput | **PITR:** restore to any second, 1 to 35 days]
Lan: Now four features the exam likes. First, DAX.
Lan: An in-memory cache, with an API compatible with DynamoDB.
Lan: It brings eventually consistent reads from milliseconds to microseconds.
Minh: With only small changes to the application.
Lan: Second, global tables. They are multi-Region and multi-active.
Minh: Multi-active means any replica can serve reads and writes.
Lan: Third, TTL. It deletes expired items without consuming write throughput.
Lan: But it typically deletes them within a few days of the expiry time.
Minh: So my queries should filter out expired items.
Lan: Fourth, point-in-time recovery, or PITR.
Lan: You restore to any second within a period you set, from 1 to 35 days.
Minh: Can it go back to before I turned it on?
Lan: No. The earliest restore point is when you turned it on.

## ElastiCache {cafe}
[points Valkey and Redis OSS, or Memcached | **Memcached:** simplest, multithreaded, add and remove nodes | **Valkey or Redis OSS:** sorted sets, hashes, lists | Replication and Multi-AZ failover | Backup and restore]
Minh: ElastiCache has three engines. How do I choose?
Lan: Memcached is the simplest model.
Lan: Large multithreaded nodes, and you add or remove nodes with demand.
Minh: Just for caching objects.
Lan: Valkey or Redis OSS when you need data structures.
Lan: Sorted sets for a leaderboard, hashes, lists.
Lan: They also give replication, Multi-AZ failover, and backup and restore.
Minh: And Memcached has no replication.
[flow Lazy loading | Read the cache -> Miss -> Read the database -> Write the cache]
Lan: Two ways to fill a cache. First, lazy loading.
Lan: On a cache miss, read the database, then write the cache.
Minh: The data in the cache can go stale.
Lan: Second, write-through. Every database write also writes the cache.
Minh: More writes, but the data is never stale.

## Worked example {desk}
[points A small online shop | Customers on three continents | Orders, carts and a catalogue | Product manuals and a live ranking | Login sessions and Lambda functions]
Lan: Let's choose databases for a small online shop.
Minh: Its customers are on three continents.
Lan: Step 1. Orders and payments need SQL and transactions.
Minh: Aurora, with Aurora Replicas in other zones as failover targets.
Lan: Step 2. Far customers need fast reads, and Region recovery under one minute.
Minh: Aurora Global Database, with secondary Regions that read locally.
Lan: Step 3. Carts are read and written by customer ID.
Lan: And traffic jumps during sales nobody can predict.
Minh: DynamoDB, in on-demand mode.
Lan: Step 4. The product catalogue is read far more than it is written.
Minh: DAX in front of it, for microsecond reads.
Lan: Step 5. Product manuals are PDF files of about 2 MB each.
Minh: Too big for a 400 KB item. They go to S3, and the item keeps the location.
Lan: Step 6. A live ranking of the top buyers.
Minh: ElastiCache for Valkey, with a sorted set and Multi-AZ.
Lan: Step 7. Login sessions must disappear after 24 hours.
Minh: TTL on an expiry attribute. And reads filter out expired sessions.

## The traps {exam}
[card Exam traps | Availability: **Multi-AZ**, not a read replica | Heavy reports: **read replica**, not the standby | Microseconds for DynamoDB: **DAX**, not ElastiCache | Leaderboard: **Valkey or Redis OSS**, not Memcached]
Lan: Now the traps. I describe a question, and you name the answer.
Lan: Higher availability, automatic failover when a zone fails.
Minh: Multi-AZ. Not a read replica.
Lan: Heavy reports slow down the main database.
Minh: A read replica. A Multi-AZ instance standby serves no reads.
Lan: Microseconds for DynamoDB, with little code change.
Minh: DAX. With ElastiCache, I would write the caching logic myself.
[flow Encrypt a running RDS instance | Unencrypted instance -> Snapshot -> Encrypted copy -> Restore]
Lan: Encrypt a running RDS instance that is not encrypted.
Minh: I can't turn it on in place.
Minh: I take a snapshot, make an encrypted copy, and restore from the copy.

## Quiz {exam}
Lan: Now a quiz. Answer aloud in the pause, then listen to Minh.
Lan: Question 1. End-of-day reports slow down RDS MySQL. Least change? [pause 8]
Minh: A read replica, with the reports pointed at it.
Lan: Question 2. Fail over to another zone, no committed data lost. [pause 8]
Minh: RDS Multi-AZ, with synchronous replication to a standby.
Lan: Question 3. SQL reads on three continents, recovery under a minute. [pause 8]
Minh: Aurora Global Database.
Lan: Question 4. Carts by user ID, unpredictable spikes, no servers. [pause 8]
Minh: DynamoDB in on-demand mode.
Lan: Question 5. A read-heavy DynamoDB catalogue needs microsecond reads. [pause 8]
Minh: DAX, DynamoDB Accelerator.
Lan: Question 6. Documents of about 2 MB, with metadata in DynamoDB. [pause 8]
Minh: The file goes to S3. The item keeps its location and metadata.
Lan: Question 7. Thousands of Lambda functions: too many connections. [pause 8]
Minh: RDS Proxy, for connection pooling.
Lan: Question 8. A real-time leaderboard with a replica in another zone. [pause 8]
Minh: ElastiCache for Valkey or Redis OSS, sorted sets and Multi-AZ.
Lan: Question 9. Writes in two Regions at once, each one local. [pause 8]
Minh: DynamoDB global tables.
Lan: Question 10. Sessions removed after 24 hours, no extra write cost. [pause 8]
Minh: TTL, with an expiry in epoch seconds, and filter expired items.

## Recap {classroom}
[card Recap | SQL: RDS or Aurora; key access: DynamoDB; repeated reads: ElastiCache | Multi-AZ for availability, read replicas for reads | Aurora: six copies in three zones, Global Database for Regions | DynamoDB: DAX, global tables, TTL, PITR | Leaderboards: Valkey or Redis OSS]
Lan: Let's recap. SQL means RDS or Aurora. Key access means DynamoDB.
Minh: Repeated reads mean ElastiCache. Multi-AZ for availability, replicas for reads.
Lan: Aurora keeps six copies in three zones, and Global Database spans Regions.
Minh: Thanks, Lan. I'm ready for the practice questions.
Lan: Thanks for watching. See you in the next lesson.
