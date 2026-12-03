# Lesson 2026-12-04: SAA-C03 lesson 4 — Choosing a database: RDS, Aurora, DynamoDB and ElastiCache

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domains "Design High-Performing Architectures" and
"Design Resilient Architectures".

The question of the lesson: **what kind of database does this data need, and how does it survive the loss of an
Availability Zone or a whole Region?** An exam question describes the data (SQL or key access, how much traffic, how
many Regions, how fast) and you pick the service, then the feature that gives high availability or read scale.

The AWS figures below were checked against the AWS pages linked next to them on 2026-12-03. An exam question may
still use an older figure; when the numbers in a question differ from the AWS page, answer by the idea of the
question.

## Concept

### Four choices

| Service | Kind | Use it when | Remember for the exam |
| --- | --- | --- | --- |
| **RDS** | relational (SQL), a managed server | the application needs SQL, joins and transactions on a familiar engine (MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Db2) | high availability = **Multi-AZ**; read scale = **read replicas** |
| **Aurora** | relational, MySQL- or PostgreSQL-compatible, its own storage layer | SQL with better availability, read scale and multi-Region options than RDS | 6 copies of the storage; replicas share it; **Global Database** |
| **DynamoDB** | NoSQL key-value and document, serverless | access by key, very large or unpredictable traffic, no joins | items up to 400 KB; **DAX**, **global tables**, **TTL**, **PITR** |
| **ElastiCache** | in-memory cache (Valkey, Redis OSS, Memcached) | take read load off a database, sessions, leaderboards | Valkey and Redis OSS replicate and fail over; Memcached does not |

Choose **RDS or Aurora** when you need SQL and transactions, **DynamoDB** when you read and write by key at any scale,
and **ElastiCache** when you read the same data again and again and need it fast.

Source for the RDS engines: https://docs.aws.amazon.com/cli/latest/reference/rds/create-db-instance-read-replica.html

### RDS: Multi-AZ is not a read replica

| | Multi-AZ (standby) | Read replica |
| --- | --- | --- |
| Purpose | **high availability** | **read scale** |
| Replication | **synchronous** | **asynchronous** (it can lag) |
| Serves reads? | **no** (a Multi-AZ DB instance deployment) | yes |
| When the zone fails | automatic failover | no automatic failover; you promote it by hand |

Source: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html

- A Multi-AZ failover typically takes **60–120 seconds**. RDS changes the DNS record of the DB instance to point to
  the standby, so the application must re-establish its connections.
  https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html
- A **Multi-AZ DB cluster** (the newer option) has one writer and **two readable standbys** in three Availability
  Zones; the standbys are failover targets and also serve reads.
  https://aws.amazon.com/blogs/database/readable-standby-instances-in-amazon-rds-multi-az-deployments-a-new-high-availability-option/
- Read replicas: up to **15** per DB instance; **Oracle and SQL Server 5**, **Db2 3**. The source must have backup
  retention turned on. https://docs.aws.amazon.com/cli/latest/reference/rds/create-db-instance-read-replica.html
- Automated backups are kept for **1 to 35 days** and allow a point-in-time restore. To keep one longer, copy it: the
  copy is a manual snapshot, which does not expire.
  https://repost.aws/knowledge-center/rds-automated-snapshot-retain-longer
- **RDS Proxy** pools database connections. It suits a database with "too many connections" errors, and Lambda
  functions that open many short connections.
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-proxy-planning.html

### Aurora

- The storage is split into 10 GiB segments, each copied **six ways across three Availability Zones**. Aurora keeps
  writing after losing **two** copies and keeps reading after losing **three**; the storage repairs itself.
  https://docs.aws.amazon.com/rds/latest/auroraextendedcontent/aurora-faq-availability-and-durability.html
- One primary and up to **15 Aurora Replicas**, which use the same storage volume as the primary and are the failover
  targets. https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-replicas-adding.html
- The storage grows by itself, up to **128 TiB** or **256 TiB**, depending on the engine version.
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/CHAP_Limits.html
- **Aurora Global Database**: one Region writes, up to **10 secondary Regions** read. The Aurora Replicas of the primary
  cluster and the secondary Regions together count at most 15.
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.configuration.requirements.html
  An older AWS guide still says "up to five" (https://docs.aws.amazon.com/prescriptive-guidance/latest/aurora-replication-options/aurora-global-database.html),
  so an exam question may use 5.
- Global Database replicates to the other Regions with a typical latency of **under one second**; a secondary Region
  can be promoted to full read and write in **under one minute**. https://aws.amazon.com/rds/aurora/features/
- **Aurora Serverless**: the capacity adjusts automatically with the load; it suits SQL workloads that rise and fall
  in ways you cannot predict. https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html

Aurora keeps **six copies** of your data across **three Availability Zones**, and its replicas **share** that storage,
so a replica can take over quickly.

### DynamoDB

- An item is at most **400 KB**, attribute names included. For anything larger, keep the object in S3 and store its
  location in the item. https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/CheatSheet.html
- Two capacity modes: **on-demand** (pay per request; the default, for traffic you cannot predict) and
  **provisioned** (you set reads and writes per second; for steady, predictable traffic).
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/capacity-mode.html
- **DAX**: an in-memory cache with an API compatible with DynamoDB. It brings eventually consistent reads from
  single-digit **milliseconds** down to **microseconds**, with only minimal changes to the application.
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.html
- **Global tables**: multi-Region and **multi-active**; any replica can serve reads and writes.
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GlobalTables.html
- **TTL**: deletes expired items **without consuming write throughput**, typically within a few days of the expiry
  time, so filter expired items out of queries and scans. The expiry is a Number in Unix epoch time, in seconds.
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html
- **PITR**: restore to any second within a recovery period you set between **1 and 35 days**. It is not
  retroactive: the earliest restore point is the time you turned it on.
  https://aws.amazon.com/blogs/database/backup-strategies-for-amazon-dynamodb/

### ElastiCache: Valkey and Redis OSS, or Memcached

| You need | Choose |
| --- | --- |
| the simplest model, large multithreaded nodes, adding and removing nodes with demand, caching objects | **Memcached** |
| data structures (sorted sets for a leaderboard, hashes, lists), replication, Multi-AZ failover, backup and restore | **Valkey or Redis OSS** |

Sources: https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/SelectEngine.html and
https://docs.aws.amazon.com/whitepapers/latest/scale-performance-elasticache/memcached-vs.-redis.html

Two ways to fill a cache that exam questions like: **lazy loading** (on a cache miss, read the database, then write
the cache; the data can go stale) and **write-through** (every database write also writes the cache; more writes,
but the data is never stale). https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html

## Worked example

A self-written example: a small online shop with customers on three continents.

1. Orders and payments need SQL and transactions. They go to **Aurora**, with **Aurora Replicas** in other
   Availability Zones as failover targets.
2. Customers far from the main Region need fast reads, and the business wants Region recovery in under one minute.
   **Aurora Global Database** adds secondary Regions that read locally.
3. Shopping carts are read and written by customer ID, and traffic jumps during sales nobody can predict. They go to
   **DynamoDB** in **on-demand** mode.
4. The product catalogue lives in DynamoDB and is read far more than it is written. **DAX** in front of it gives
   microsecond reads with minimal code changes.
5. Product manuals are PDF files of about 2 MB each: too big for a 400 KB item. They go to **S3**, and the catalogue
   item keeps the S3 location.
6. A game page shows a live ranking of top buyers. **ElastiCache for Valkey** (or Redis OSS) with a **sorted set**,
   with Multi-AZ turned on.
7. Login sessions sit in DynamoDB and must disappear after 24 hours. **TTL** on an expiry attribute deletes them
   without consuming write throughput; reads filter out sessions that expired but are not deleted yet.
8. Order-processing Lambda functions open many short connections. **RDS Proxy** pools them.

## Edge cases

- "Higher **availability**, automatic failover when a zone fails" → **Multi-AZ**, not a read replica.
- "Heavy reports slow down the main database" → a **read replica**, not the Multi-AZ standby (a Multi-AZ DB instance
  standby does not serve reads).
- "Low-latency reads in several Regions, Region recovery under a minute, SQL" → **Aurora Global Database**.
  "Writes in several Regions at the same time" → **DynamoDB global tables**.
- "Microseconds for DynamoDB with little code change" → **DAX**, not ElastiCache (with ElastiCache you write the
  caching logic yourself).
- "Lambda functions exhaust the RDS connections" → **RDS Proxy**.
- "Encrypt a running, unencrypted RDS instance" → you cannot turn it on in place. Take a snapshot, make an
  **encrypted copy** of it, then restore from the copy.
  https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html
- "A ranked leaderboard" → **ElastiCache for Valkey or Redis OSS** (sorted sets), not Memcached.
- PITR in DynamoDB does not go back to before it was turned on.

## Quiz

1. A web application runs on RDS MySQL. End-of-day reports slow down customer queries. What is the least-change fix?
   Answer: A read replica; point the reports at the replica.
2. The database must fail over automatically to another Availability Zone without losing committed transactions.
   What do you use?
   Answer: RDS Multi-AZ (synchronous replication to a standby).
3. A SQL application needs low-latency reads on three continents and Region recovery in under a minute. What fits?
   Answer: Aurora Global Database.
4. Shopping carts are read by user ID, traffic spikes unpredictably, and no servers should be managed. Which service
   and capacity mode?
   Answer: DynamoDB in on-demand mode.
5. A read-heavy DynamoDB product catalogue needs microsecond reads with minimal code change. What do you add?
   Answer: DAX (DynamoDB Accelerator).
6. Each document is about 2 MB and must be stored with its metadata in DynamoDB. What is the right design?
   Answer: Store the file in S3 and keep its S3 location and metadata in the item (items are at most 400 KB).
7. Thousands of concurrent Lambda functions cause "too many connections" errors on RDS. What fixes it?
   Answer: RDS Proxy, for connection pooling.
8. A game needs a real-time leaderboard with a replica in another Availability Zone. What do you use?
   Answer: ElastiCache for Valkey or Redis OSS, with sorted sets and Multi-AZ.
9. The application must accept writes in two Regions at the same time, each reading and writing locally. What fits?
   Answer: DynamoDB global tables (multi-active).
10. Session items in DynamoDB must be removed after 24 hours without extra write cost. What do you configure?
    Answer: TTL, with an expiry attribute in epoch seconds set to the creation time plus 24 hours; filter expired
    items in queries, because the deletion can take a few days.
