# Fact check: Choosing AWS storage: S3, EBS, EFS and FSx, explained

Reviewed-by:
Date: 2026-12-02
Narration: 2fc528588da6

Source: the study lesson saa-storage.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-02): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.

AWS figures, checked on 2026-12-02 against these public AWS pages:

- S3 durability (11 nines for every class in the lesson; Reduced Redundancy Storage is lower and not recommended),
  availability (Standard 99.99%; Intelligent-Tiering, Standard-IA and Glacier Instant Retrieval 99.9%; One Zone-IA
  99.5%; Glacier Flexible Retrieval and Deep Archive 99.99% after restore), zones (3 or more; One Zone-IA 1) and
  minimum storage durations (30, 90 and 180 days): https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html
- Glacier retrieval times (Flexible Retrieval: expedited 1-5 minutes, standard 3-5 hours, bulk 5-12 hours; Deep
  Archive: standard within 12 hours, bulk within 48 hours): https://aws.amazon.com/s3/storage-classes/glacier/ and
  https://aws.amazon.com/s3/faqs/
- EBS volume types (gp3: 1 GiB-64 TiB, 80,000 IOPS, 2,000 MiB/s, 99.8-99.9% durability; io2: 4 GiB-64 TiB, 256,000
  IOPS, 4,000 MiB/s, 99.999%, average latency under 500 microseconds; st1 and sc1: 125 GiB-16 TiB, 500 and 250 IOPS,
  500 and 250 MiB/s, not boot volumes; gp3 and io2 Multi-AZ volumes): https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html
- gp3 baseline (3,000 IOPS and 125 MiB/s, included; IOPS and throughput set apart from size): https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html
- EBS Multi-Attach (io1 or io2, up to 16 Nitro-based instances, same Availability Zone): https://aws.amazon.com/ebs/features/
- Snapshot copy to another Region: https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_CopySnapshot.html
- Instance store (kept on reboot, lost on stop, hibernate or terminate): https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html
- EFS throughput modes, Regional and One Zone, Elastic Regional maximums (read 20-60 GiBps, write 1-5 GiBps, by
  Region): https://docs.aws.amazon.com/efs/latest/ug/performance.html; Elastic as the console default and best
  practice for most workloads: https://repost.aws/knowledge-center/efs-choosing-correct-throughput-mode
- FSx for Windows File Server (SMB, Active Directory): https://aws.amazon.com/fsx/windows/features/
- FSx for Lustre (TB/s of throughput, millions of IOPS, sub-millisecond latencies, linked to S3): https://aws.amazon.com/fsx/lustre/faqs/

Changed from the study book: the gp3 maximums are no longer marked "(verify)" (checked above); "125 MB/s" is
125 MiB/s as AWS writes it; the EBS volume table, the EFS throughput figures, the S3 availability column and the
Multi-AZ volume note were added from the pages above. Nothing in the study book had to be dropped.

- [ ] "This is lesson 3 of my notes: choosing storage." (intro-6) - source: 3 at saa-storage.md:1
- [ ] "Every class in this lesson: 99.999999999%" (s3-storage-classes card) - source: 99.999999999 at saa-storage.md:39
- [ ] "11 nines" (s3-storage-classes card) - source: 11 at saa-storage.md:39
- [ ] "No. Every class in this lesson is designed for 11 nines of durability." (s3-storage-classes-3) - source: 11 at saa-storage.md:39
- [ ] "Standard: 99.99%" (s3-storage-classes panel) - source: 99.99 at saa-storage.md:45
- [ ] "Intelligent-Tiering, Standard-IA, Glacier Instant Retrieval: 99.9%" (s3-storage-classes panel) - source: 99.9 at saa-storage.md:49
- [ ] "One Zone-IA: 99.5%, one zone" (s3-storage-classes panel) - source: 99.5 at saa-storage.md:48
- [ ] "Durability: 11 nines for each of them" (s3-storage-classes panel) - source: 11 at saa-storage.md:39
- [ ] "Standard is designed for 99.99 percent availability." (s3-storage-classes-6) - source: 99.99 at saa-storage.md:45
- [ ] "Intelligent-Tiering, Standard-IA and Glacier Instant Retrieval: 99.9 percent." (s3-storage-classes-7) - source: 99.9 at saa-storage.md:49
- [ ] "99.5 percent, because it keeps the data in only one zone." (s3-storage-classes-9) - source: 99.5 at saa-storage.md:48
- [ ] "The others use 3 or more zones." (s3-storage-classes-10) - source: 3 at saa-storage.md:46
- [ ] "Standard-IA and One Zone-IA: 30 days" (s3-storage-classes panel) - source: 30 at saa-storage.md:48
- [ ] "Glacier Instant and Flexible Retrieval: 90 days" (s3-storage-classes panel) - source: 90 at saa-storage.md:49
- [ ] "Glacier Deep Archive: 180 days" (s3-storage-classes panel) - source: 180 at saa-storage.md:51
- [ ] "Standard-IA and One Zone-IA: 30 days." (s3-storage-classes-16) - source: 30 at saa-storage.md:48
- [ ] "Glacier Instant and Flexible Retrieval: 90 days." (s3-storage-classes-17) - source: 90 at saa-storage.md:49
- [ ] "And Glacier Deep Archive: 180 days." (s3-storage-classes-18) - source: 180 at saa-storage.md:51
- [ ] "Flexible Retrieval: expedited 1 to 5 minutes, standard 3 to 5 hours, bulk 5 to 12 hours" (s3-storage-classes card) - source: 1 at saa-storage.md:50, 5 at saa-storage.md:50, 3 at saa-storage.md:50, 12 at saa-storage.md:50
- [ ] "Deep Archive: standard within 12 hours, bulk within 48 hours" (s3-storage-classes card) - source: 12 at saa-storage.md:51, 48 at saa-storage.md:51
- [ ] "Flexible Retrieval: expedited takes 1 to 5 minutes." (s3-storage-classes-21) - source: 1 at saa-storage.md:50, 5 at saa-storage.md:50
- [ ] "Standard takes 3 to 5 hours, and bulk 5 to 12 hours." (s3-storage-classes-22) - source: 3 at saa-storage.md:50, 5 at saa-storage.md:50, 12 at saa-storage.md:50
- [ ] "Standard within 12 hours, and bulk within 48 hours." (s3-storage-classes-24) - source: 12 at saa-storage.md:51, 48 at saa-storage.md:51
- [ ] "Baseline: 3,000 IOPS and 125 MiB/s" (ebs-volume-types card) - source: 3000 at saa-storage.md:70, 125 at saa-storage.md:70
- [ ] "Up to 80,000 IOPS and 2,000 MiB/s" (ebs-volume-types card) - source: 80000 at saa-storage.md:65, 2000 at saa-storage.md:65
- [ ] "1 GiB to 64 TiB" (ebs-volume-types card) - source: 1 at saa-storage.md:65, 64 at saa-storage.md:65
- [ ] "It comes with a baseline of 3,000 IOPS and 125 mebibytes per second." (ebs-volume-types-4) - source: 3000 at saa-storage.md:101, 125 at saa-storage.md:101
- [ ] "Up to 80,000 IOPS and 2,000 mebibytes per second." (ebs-volume-types-7) - source: 80000 at saa-storage.md:65, 2000 at saa-storage.md:65
- [ ] "And the size goes from 1 gibibyte to 64 tebibytes." (ebs-volume-types-8) - source: 1 at saa-storage.md:98, 64 at saa-storage.md:65
- [ ] "gp3: 80,000 IOPS, 2,000 MiB/s" (ebs-volume-types panel) - source: 80000 at saa-storage.md:65, 2000 at saa-storage.md:65
- [ ] "io2: 256,000 IOPS, 4,000 MiB/s" (ebs-volume-types panel) - source: 256000 at saa-storage.md:66, 4000 at saa-storage.md:66
- [ ] "st1: 500 IOPS, 500 MiB/s" (ebs-volume-types panel) - source: 500 at saa-storage.md:67
- [ ] "sc1: 250 IOPS, 250 MiB/s" (ebs-volume-types panel) - source: 250 at saa-storage.md:68
- [ ] "Up to 256,000 IOPS, and 4,000 mebibytes per second." (ebs-volume-types-10) - source: 256000 at saa-storage.md:66, 4000 at saa-storage.md:66
- [ ] "io2 is also designed for 99.999 percent durability." (ebs-volume-types-11) - source: 99.999 at saa-storage.md:66
- [ ] "gp3 is designed for 99.8 to 99.9 percent." (ebs-volume-types-12) - source: 99.8 at saa-storage.md:65, 99.9 at saa-storage.md:46
- [ ] "Up to 500 mebibytes per second." (ebs-volume-types-15) - source: 500 at saa-storage.md:67
- [ ] "sc1 is the cold one, the cheapest, up to 250 mebibytes per second." (ebs-volume-types-16) - source: 250 at saa-storage.md:68
- [ ] "Elastic, Regional: read up to 20 to 60 GiBps, write up to 1 to 5 GiBps" (efs-throughput card) - source: 20 at saa-storage.md:88, 60 at saa-storage.md:88, 1 at saa-storage.md:88, 5 at saa-storage.md:89
- [ ] "It reads at up to 20 to 60 gibibytes per second." (efs-throughput-9) - source: 20 at saa-storage.md:88, 60 at saa-storage.md:88
- [ ] "And it writes at up to 1 to 5. It depends on the Region." (efs-throughput-10) - source: 1 at saa-storage.md:88, 5 at saa-storage.md:89
- [ ] "Step 1. The Linux web servers share one folder of settings." (worked-example-3) - source: 1 at saa-storage.md:98
- [ ] "Step 2. Each server boots from a gp3 volume." (worked-example-9) - source: 2 at saa-storage.md:101
- [ ] "The baseline of 3,000 IOPS is enough." (worked-example-10) - source: 3000 at saa-storage.md:101
- [ ] "Step 3. A self-managed PostgreSQL database needs steady IOPS and low latency." (worked-example-11) - source: 3 at saa-storage.md:103
- [ ] "Step 4. User photos go to S3 Standard." (worked-example-13) - source: 4 at saa-storage.md:105
- [ ] "They are viewed often for 30 days, then rarely, but must open at once." (worked-example-14) - source: 30 at saa-storage.md:136
- [ ] "A lifecycle rule moves them to Standard-IA after 30 days." (worked-example-15) - source: 30 at saa-storage.md:106
- [ ] "Step 5. The thumbnails can be re-created from the photos." (worked-example-16) - source: 5 at saa-storage.md:107
- [ ] "Step 6. Once a month, a job trains a model on the photos." (worked-example-19) - source: 6 at saa-storage.md:109
- [ ] "Step 7. The image resizer writes temporary files it can lose." (worked-example-21) - source: 7 at saa-storage.md:111
- [ ] "Step 8. Old access logs, kept for 7 years, almost never read." (worked-example-24) - source: 8 at saa-storage.md:113, 7 at saa-storage.md:113
- [ ] "A retrieval within 2 days is fine, so Glacier Deep Archive." (worked-example-25) - source: 2 at saa-storage.md:113
- [ ] "Keep for 7 years, and getting it back within 48 hours is fine." (the-traps-12) - source: 7 at saa-storage.md:122, 48 at saa-storage.md:122
- [ ] "An object deleted from Standard-IA after 10 days." (the-traps-14) - source: 10 at saa-storage.md:125
- [ ] "You still pay for 30 days." (the-traps-15) - source: 30 at saa-storage.md:125
- [ ] "No. It shares an io1 or io2 volume with up to 16 instances, in one zone." (the-traps-21) - source: 16 at saa-storage.md:31
- [ ] "Question 1. Photos: often for 30 days, then rarely, but instant." (quiz-3) - source: 1 at saa-storage.md:136, 30 at saa-storage.md:136
- [ ] "S3 Standard, with a lifecycle rule to Standard-IA after 30 days." (quiz-5) - source: 30 at saa-storage.md:137
- [ ] "Question 2. Three Linux instances in two zones share one folder." (quiz-6) - source: 2 at saa-storage.md:139
- [ ] "Question 3. A Windows app needs a file share with Active Directory." (quiz-8) - source: 3 at saa-storage.md:141
- [ ] "Question 4. Thumbnails you can re-create, rarely viewed." (quiz-10) - source: 4 at saa-storage.md:143
- [ ] "Question 5. Records for 10 years, rarely read, back within 2 days." (quiz-13) - source: 5 at saa-storage.md:145, 10 at saa-storage.md:145, 2 at saa-storage.md:113
- [ ] "Bulk retrievals come back within 48 hours." (quiz-15) - source: 48 at saa-storage.md:146
- [ ] "Question 6. A MySQL database needs a steady 40,000 IOPS, low latency." (quiz-16) - source: 6 at saa-storage.md:147, 40000 at saa-storage.md:147
- [ ] "Question 7. ML training on hundreds of TB from S3, very fast." (quiz-19) - source: 7 at saa-storage.md:149
- [ ] "Question 8. An EBS volume must move to another zone." (quiz-21) - source: 8 at saa-storage.md:151
- [ ] "Question 9. Large logs read in sequence, cheap, not a boot volume." (quiz-24) - source: 9 at saa-storage.md:153
- [ ] "Question 10." (quiz-26) - source: 10 at saa-storage.md:125
- [ ] "S3: objects; each class here has 11 nines" (recap card) - source: 11 at saa-storage.md:39
- [ ] "S3 stores objects, and each class here has 11 nines of durability." (recap-2) - source: 11 at saa-storage.md:39
- [ ] By hand: "AWS says it scales to terabytes per second. With millions of IOPS and sub-millisecond latencies." (FSx for Lustre) - source: https://aws.amazon.com/fsx/lustre/faqs/
- [ ] By hand: "Its data survives a reboot, but not a stop, a hibernate or a terminate." (instance store) - source: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html
- [ ] By hand: "It has three throughput modes: Elastic, Provisioned and Bursting." and "Elastic is the default, and AWS calls it the best practice for most workloads." - source: https://repost.aws/knowledge-center/efs-choosing-correct-throughput-mode
- [ ] By hand: "Then the shared file systems. EFS is NFS ... FSx for Windows File Server. SMB file shares, with Active Directory." - source: https://aws.amazon.com/fsx/windows/features/
- [ ] By hand: "One new thing: AWS now offers gp3 and io2 Multi-AZ volumes, in two zones." - source: https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html
- [ ] By hand: "You can also copy a snapshot to another Region." - source: https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_CopySnapshot.html
- [ ] By hand: the quiz answer 6 ("gp3 can reach that too, but critical and low latency means io2") is exam advice from the study book, not an AWS figure; gp3 reaches 80,000 IOPS - source: saa-storage.md (Quiz 6), https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html
