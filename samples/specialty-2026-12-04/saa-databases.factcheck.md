# Fact check: Choosing an AWS database: RDS, Aurora, DynamoDB and ElastiCache, explained

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-03)
Date: 2026-12-04
Narration: 419e0926a526

Source: the study lesson saa-databases.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-03): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.

AWS figures, checked on 2026-12-03 against these public AWS pages:

- RDS read replicas (asynchronous; a Multi-AZ standby replicates synchronously and serves no reads; promote by hand):
  https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
- Multi-AZ failover (typically 60-120 seconds; the DNS record moves to the standby; reconnect):
  https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html
- Multi-AZ DB cluster (one writer, two readable standbys, three Availability Zones):
  https://aws.amazon.com/blogs/database/readable-standby-instances-in-amazon-rds-multi-az-deployments-a-new-high-availability-option/
  (also https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html)
- Read replicas per DB instance (15; Oracle and SQL Server 5; Db2 3; source needs backup retention; the six engines):
  https://docs.aws.amazon.com/cli/latest/reference/rds/create-db-instance-read-replica.html
- Automated backup retention (1 to 35 days; copy to a manual snapshot to keep longer):
  https://repost.aws/knowledge-center/rds-automated-snapshot-retain-longer
- RDS Proxy ("too many connections", Lambda functions with short connections, connection pooling):
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-proxy-planning.html
- Aurora storage (10 GiB segments, six copies across three Availability Zones, writes survive losing two, reads three,
  self-healing): https://docs.aws.amazon.com/rds/latest/auroraextendedcontent/aurora-faq-availability-and-durability.html
- Aurora Replicas (up to 15, same storage volume, failover targets):
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-replicas-adding.html
- Aurora cluster volume (128 TiB or 256 TiB by engine version): https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/CHAP_Limits.html
- Aurora Global Database (up to 10 secondary Regions; primary replicas plus secondary Regions at most 15):
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.configuration.requirements.html;
  the older guide that says "up to five": https://docs.aws.amazon.com/prescriptive-guidance/latest/aurora-replication-options/aurora-global-database.html
- Global Database latency (typically under one second) and promotion (under one minute): https://aws.amazon.com/rds/aurora/features/
- DynamoDB item size (400 KB, attribute names included): https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/CheatSheet.html
- DynamoDB capacity modes (on-demand, the default, pay per request; provisioned for steady, predictable traffic):
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/capacity-mode.html
- DAX (in-memory, API-compatible, eventually consistent reads from milliseconds to microseconds, minimal changes):
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.html
- Global tables (multi-Region, multi-active, any replica reads and writes):
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GlobalTables.html
- TTL (no write throughput, typically within a few days, filter expired items, epoch seconds):
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html
- PITR (per second, recovery period 1 to 35 days, not retroactive): https://aws.amazon.com/blogs/database/backup-strategies-for-amazon-dynamodb/
- ElastiCache engines (Memcached simple and multithreaded, no replication; Valkey and Redis OSS sorted sets, replication,
  automatic failover, backup and restore): https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/SelectEngine.html and
  https://docs.aws.amazon.com/whitepapers/latest/scale-performance-elasticache/memcached-vs.-redis.html
- Lazy loading and write-through: https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html
- Encrypting an unencrypted RDS instance (snapshot, encrypted copy, restore): https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html

Changed from the study book: the provisioned mode's "auto scaling" is left out (not on the page checked); Aurora
Serverless v2 is named "Aurora Serverless", as the AWS page now calls it, and is not in the video; Memcached vs
Valkey/Redis OSS says "backup and restore" for the disk persistence; the Multi-AZ DB cluster, encryption and caching
strategy notes got their own AWS pages; a self-written worked example was added. To stay under 15 minutes the video
leaves out the Aurora Serverless note and step 8 of the worked example, and four traps (Global Database, global
tables, RDS Proxy, leaderboard) are only asked in the quiz. Nothing in the study book had to be dropped for a failed
check.

- [x] "This is lesson 4 of my notes: choosing a database." (intro-6) - source: 4 at saa-databases.md:1
- [x] "Typically 60 to 120 seconds" (rds-multi-az-or-a-read-r card) - source: 60 at saa-databases.md:41, 120 at saa-databases.md:41
- [x] "Typically 60 to 120 seconds." (rds-multi-az-or-a-read-r-17) - source: 60 at saa-databases.md:41, 120 at saa-databases.md:41
- [x] "Most engines: up to 15" (rds-numbers panel) - source: 15 at saa-databases.md:66
- [x] "Oracle and SQL Server: up to 5" (rds-numbers panel) - source: 5 at saa-databases.md:47
- [x] "Db2: up to 3" (rds-numbers panel) - source: 3 at saa-databases.md:47
- [x] "Up to 15 for most engines." (rds-numbers-2) - source: 15 at saa-databases.md:66
- [x] "Oracle and SQL Server: 5. Db2: 3." (rds-numbers-3) - source: 5 at saa-databases.md:47, 3 at saa-databases.md:47
- [x] "Automated backups: kept 1 to 35 days" (rds-numbers card) - source: 1 at saa-databases.md:49, 35 at saa-databases.md:49
- [x] "From 1 to 35 days, and they allow a point-in-time restore." (rds-numbers-6) - source: 1 at saa-databases.md:49, 35 at saa-databases.md:49
- [x] "10 GiB segments" (aurora card) - source: 10 at saa-databases.md:58
- [x] "It splits the data into 10 GiB segments." (aurora-3) - source: 10 at saa-databases.md:58
- [x] "One primary and up to 15 Aurora Replicas" (aurora panel) - source: 15 at saa-databases.md:61
- [x] "Storage grows up to 128 TiB or 256 TiB" (aurora panel) - source: 128 at saa-databases.md:63, 256 at saa-databases.md:63
- [x] "One primary, and up to 15 Aurora Replicas." (aurora-10) - source: 15 at saa-databases.md:61
- [x] "The storage grows by itself, up to 128 or 256 tebibytes, by engine version." (aurora-15) - source: 128 at saa-databases.md:63, 256 at saa-databases.md:63
- [x] "Up to 10 secondary Regions read" (aurora card) - source: 10 at saa-databases.md:65
- [x] "Up to 10 secondary Regions read." (aurora-19) - source: 10 at saa-databases.md:65
- [x] "At most 400 KB, attribute names included" (dynamodb card) - source: 400 at saa-databases.md:80
- [x] "At most 400 kilobytes, and that includes the attribute names." (dynamodb-3) - source: 400 at saa-databases.md:80
- [x] "PITR: restore to any second, 1 to 35 days" (dynamodb panel) - source: 1 at saa-databases.md:93, 35 at saa-databases.md:93
- [x] "You restore to any second within a period you set, from 1 to 35 days." (dynamodb-25) - source: 1 at saa-databases.md:93, 35 at saa-databases.md:93
- [x] "Step 1. Orders and payments need SQL and transactions." (worked-example-3) - source: 1 at saa-databases.md:115
- [x] "Step 2. Far customers need fast reads, and Region recovery under one minute." (worked-example-5) - source: 2 at saa-databases.md:117
- [x] "Step 3. Carts are read and written by customer ID." (worked-example-7) - source: 3 at saa-databases.md:119
- [x] "Step 4. The product catalogue is read far more than it is written." (worked-example-10) - source: 4 at saa-databases.md:121
- [x] "Step 5. Product manuals are PDF files of about 2 MB each." (worked-example-12) - source: 5 at saa-databases.md:123, 2 at saa-databases.md:123
- [x] "Too big for a 400 KB item." (worked-example-13) - source: 400 at saa-databases.md:123
- [x] "Step 6. A live ranking of the top buyers." (worked-example-15) - source: 6 at saa-databases.md:125
- [x] "Step 7. Login sessions must disappear after 24 hours." (worked-example-17) - source: 7 at saa-databases.md:127, 24 at saa-databases.md:127
- [x] "Question 1. End-of-day reports slow down RDS MySQL." (quiz-3) - source: 1 at saa-databases.md:149
- [x] "Question 2. Fail over to another zone, no committed data lost." (quiz-6) - source: 2 at saa-databases.md:151
- [x] "Question 3. SQL reads on three continents, recovery under a minute." (quiz-8) - source: 3 at saa-databases.md:154
- [x] "Question 4. Carts by user ID, unpredictable spikes, no servers." (quiz-10) - source: 4 at saa-databases.md:156
- [x] "Question 5. A read-heavy DynamoDB catalogue needs microsecond reads." (quiz-12) - source: 5 at saa-databases.md:159
- [x] "Question 6. Documents of about 2 MB, with metadata in DynamoDB." (quiz-14) - source: 6 at saa-databases.md:161, 2 at saa-databases.md:161
- [x] "Question 7. Thousands of Lambda functions: too many connections." (quiz-17) - source: 7 at saa-databases.md:163
- [x] "Question 8. A real-time leaderboard with a replica in another zone." (quiz-19) - source: 8 at saa-databases.md:165
- [x] "Question 9. Writes in two Regions at once, each one local." (quiz-21) - source: 9 at saa-databases.md:167
- [x] "Question 10." (quiz-23) - source: 10 at saa-databases.md:58
- [x] "Sessions removed after 24 hours, no extra write cost." (quiz-24) - source: 24 at saa-databases.md:169
