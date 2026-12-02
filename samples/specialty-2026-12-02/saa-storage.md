# Lesson 2026-12-02: SAA-C03 lesson 3 — Choosing storage: S3, EBS, EFS and FSx

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domains "Design High-Performing Architectures" and
"Design Cost-Optimized Architectures".

The question of the lesson: **where should this data live so that it is fast enough, durable enough and as cheap as
possible?** An exam question describes the data (who reads it, how often, how fast, can it be re-created) and you
pick the storage service, and then the class or volume type.

The AWS figures below were checked against the AWS pages linked next to them on 2026-12-02.

## Concept

### Four kinds of storage

| Service | Kind | Attached to | Use it for |
| --- | --- | --- | --- |
| **S3** | object | reached over an API (HTTP), from anywhere | static files, data lakes, backups, logs |
| **EBS** | block | **one** EC2 instance, in **one** Availability Zone (Multi-Attach on io1 or io2 is the exception) | the disk of a server, a self-managed database |
| **Instance store** | block, **temporary** | the physical host of the EC2 instance | cache, scratch data; lost when the instance stops or terminates |
| **EFS** | file (NFS) | many Linux instances, across Availability Zones | a shared folder for Linux |
| **FSx for Windows File Server** | file (SMB) | Windows, Microsoft Active Directory | a Windows file share |
| **FSx for Lustre** | high-performance file | HPC and ML; links to an S3 bucket | processing large data sets very fast |

S3 stores **objects**, EBS is a **disk** for one instance, EFS is a **shared file system** for many Linux instances.

Sources:

- Instance store (data lost on stop, hibernate or terminate; kept on reboot):
  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html
- EBS Multi-Attach (an io1 or io2 volume on up to 16 Nitro-based instances in the same Availability Zone):
  https://aws.amazon.com/ebs/features/
- FSx for Windows File Server (SMB, Active Directory): https://aws.amazon.com/fsx/windows/features/
- FSx for Lustre (links to an S3 bucket; scales to TB/s of throughput and millions of IOPS, sub-millisecond
  latencies): https://aws.amazon.com/fsx/lustre/faqs/

### S3 storage classes

Every storage class in this lesson is designed for 11 nines of durability (99.999999999%); only the old Reduced
Redundancy Storage, which AWS no longer recommends, is lower. They differ in availability, in how many
Availability Zones hold the data, in the minimum storage duration and in how fast you get the data back.

| Class | Access | Availability (designed for) | Zones | Minimum storage duration | Retrieval |
| --- | --- | --- | --- | --- | --- |
| Standard | frequent | 99.99% | 3 or more | none | milliseconds |
| Intelligent-Tiering | unknown or changing | 99.9% | 3 or more | none | milliseconds (the optional archive tiers are slower) |
| Standard-IA | about once a month, must be fast | 99.9% | 3 or more | 30 days | milliseconds, with a retrieval fee |
| One Zone-IA | infrequent, can be re-created | 99.5% | 1 | 30 days | milliseconds; **one Availability Zone** |
| Glacier Instant Retrieval | about once a quarter | 99.9% | 3 or more | 90 days | milliseconds |
| Glacier Flexible Retrieval | about once a year | 99.99% after restore | 3 or more | 90 days | expedited 1 to 5 minutes, standard 3 to 5 hours, bulk 5 to 12 hours |
| Glacier Deep Archive | less than once a year | 99.99% after restore | 3 or more | 180 days | standard within 12 hours, bulk within 48 hours |

A **lifecycle rule** moves objects to a cheaper class as they age, or deletes them.

Sources:

- Durability, availability, zones and minimum durations:
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html
- Glacier retrieval times: https://aws.amazon.com/s3/storage-classes/glacier/ and https://aws.amazon.com/s3/faqs/

### EBS: choosing a volume type

| Type | Kind | Max IOPS | Max throughput | Size | Durability | Boot volume |
| --- | --- | --- | --- | --- | --- | --- |
| **gp3** | SSD, the default | 80,000 | 2,000 MiB/s | 1 GiB to 64 TiB | 99.8% to 99.9% | yes |
| **io2** | SSD, provisioned IOPS | 256,000 | 4,000 MiB/s | 4 GiB to 64 TiB | 99.999% | yes |
| **st1** | HDD, throughput optimized | 500 | 500 MiB/s | 125 GiB to 16 TiB | 99.8% to 99.9% | **no** |
| **sc1** | HDD, cold, the cheapest | 250 | 250 MiB/s | 125 GiB to 16 TiB | 99.8% to 99.9% | **no** |

- **gp3** gives a baseline of 3,000 IOPS and 125 MiB/s with the price of the storage. You raise IOPS and throughput
  **independently** of the size.
- **io2** is for critical databases that need sustained IOPS and low latency (an average under 500 microseconds).
- **st1** is for logs and big data read in sequence; **sc1** is for cold data at the lowest cost. HDD volumes cannot
  be boot volumes.
- An EBS **snapshot** is stored by AWS and can be copied to another Region. To get a disk in another Availability
  Zone, create a new volume from the snapshot there.

Sources:

- Volume types and limits: https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html
- gp3 baseline and maximums: https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html
- Copying snapshots: https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_CopySnapshot.html

### EFS throughput

EFS has three throughput modes: **Elastic** (the console default and, per AWS, the best practice for most workloads; it scales automatically), **Provisioned** and
**Bursting**. A Regional file system stores data across several Availability Zones; a One Zone file system is cheaper
and stays in one. With Elastic throughput, a Regional file system reads at up to 20 to 60 GiBps and writes at up to 1
to 5 GiBps, depending on the Region.

Sources: https://docs.aws.amazon.com/efs/latest/ug/performance.html and
https://repost.aws/knowledge-center/efs-choosing-correct-throughput-mode

## Worked example

A self-written example: a small photo service. It runs on EC2 in two Availability Zones and stores user photos.

1. The web servers are Linux, in two Availability Zones, and must share one folder of settings and templates.
   **EFS** (NFS, Regional): every server mounts the same file system. An EBS volume would not work: it sits in one
   Availability Zone, attached to one instance.
2. Each server boots from a **gp3** volume. The baseline of 3,000 IOPS and 125 MiB/s is enough, and it comes with
   the price of the storage.
3. The service keeps a self-managed PostgreSQL database on one EC2 instance. It needs steady, high IOPS and low
   latency, so its data volume is **io2**.
4. User photos go to **S3 Standard**. They are viewed often in the first 30 days, then rarely, but a user who opens
   an old photo expects it at once. A **lifecycle rule** moves them to **Standard-IA** after 30 days.
5. The thumbnails can be re-created from the photos at any time. They go to **S3 One Zone-IA**: cheaper, and losing
   one Availability Zone only means re-creating them.
6. Once a month a job trains a model on hundreds of TB of photos. **FSx for Lustre**, linked to the S3 bucket, gives
   the training instances a very fast file system for the length of the job.
7. The image resizer writes temporary files it can lose. They go to the **instance store** of the resizer instances:
   the fastest disk, and nothing to pay for beyond the instance.
8. Old access logs must be kept for 7 years and are almost never read; a retrieval within 2 days is fine. A
   lifecycle rule moves them to **Glacier Deep Archive**.

## Edge cases

- "Many Linux EC2 instances in several Availability Zones read and write one folder" → **EFS**, not EBS.
- "A Windows file share with SMB and Active Directory" → **FSx for Windows File Server**, not EFS (EFS is NFS for
  Linux).
- "Data that can be re-created, read rarely, the cheapest option that is still instant" → **One Zone-IA**.
- "Keep for 7 years for compliance; getting it back within 48 hours is fine" → **Glacier Deep Archive**.
- "Access pattern unknown or changing" → **Intelligent-Tiering**.
- "A temporary cache, losing it is fine, the highest IOPS" → **instance store**.
- An object deleted from Standard-IA after 10 days is still charged for 30 days; Glacier Instant Retrieval and
  Flexible Retrieval charge for 90 days, Deep Archive for 180.
- st1 and sc1 cannot be boot volumes, however cheap they are.
- EBS Multi-Attach shares one io1 or io2 volume, but only within one Availability Zone, and the application must
  manage concurrent writes. It is not a shared file system.
- AWS now also offers gp3 and io2 **Multi-AZ volumes**, written to two Availability Zones (source:
  https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html). To move a disk to another Availability
  Zone, the classic answer is still a snapshot and a new volume.

## Quiz

1. User photos are viewed often for 30 days, then rarely, but must still open at once. What is the cheapest design?
   Answer: S3 Standard with a lifecycle rule to Standard-IA after 30 days (or Glacier Instant Retrieval if they are
   read about once a quarter).
2. Three Linux EC2 instances in two Availability Zones need one shared configuration folder. Which service?
   Answer: Amazon EFS (NFS, a Regional file system across Availability Zones).
3. A .NET application on Windows needs a file share with permissions from Active Directory. Which service?
   Answer: Amazon FSx for Windows File Server.
4. Thumbnails can be re-created from the original images and are rarely viewed. Which S3 class?
   Answer: S3 One Zone-IA.
5. Records must be kept for 10 years, almost nobody reads them, and a retrieval within 2 days is fine. Which class?
   Answer: S3 Glacier Deep Archive (bulk retrievals return data within 48 hours).
6. A self-managed MySQL database needs a steady 40,000 IOPS with low latency. Which EBS volume type?
   Answer: io2. gp3 can also be provisioned to that many IOPS, but "critical, low latency" points to io2 on the exam.
7. An ML job reads hundreds of TB from S3 and needs a very fast file system while it trains. Which service?
   Answer: Amazon FSx for Lustre, linked to the S3 bucket.
8. An EBS volume must move to another Availability Zone. How?
   Answer: Take a snapshot, then create a new volume from the snapshot in the target Availability Zone.
9. Large logs are read in sequence; the volume must be cheap and is not a boot volume. Which EBS type?
   Answer: st1 (Throughput Optimized HDD).
10. A compute job needs the fastest scratch space and can lose it when the instance stops. What do you use?
    Answer: The instance store.
