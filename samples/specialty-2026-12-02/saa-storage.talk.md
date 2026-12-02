<!-- Talk file of the specialty explainer for the study lesson saa-storage.md (next to this file). -->
<!-- Build: just explainer samples/specialty-2026-12-02/saa-storage.md --talk samples/specialty-2026-12-02/saa-storage.talk.md -->
Title: Choosing AWS storage: S3, EBS, EFS and FSx, explained
Job: en-2026-12-02-saa-storage-explainer

## Intro {classroom}
Lan: Hello, and welcome to Study notes explained. I'm Lan.
Minh: And I'm Minh. I'm studying for the AWS Solutions Architect Associate exam.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[points Today | Four kinds of storage | The S3 storage classes | EBS volume types | EFS and FSx | A worked example, the traps and a quiz]
Minh: This is lesson 3 of my notes: choosing storage.
Lan: First the four kinds of storage, then the S3 classes.
Minh: Then EBS volume types, and the file systems: EFS and FSx.
Lan: And at the end, one worked example, the traps and a quiz.

## The question {cafe}
[still]
Lan: Minh, you have some data. Where should it live?
Minh: Somewhere fast, safe and cheap.
Lan: Usually you trade them. Fast enough, durable enough, and as cheap as possible.
Minh: How do I decide?
Lan: Read the data first. Who reads it, and how often?
Lan: How fast must it come back? And can you re-create it?
Minh: Then pick the service, and then the class or the volume type.

## Four kinds of storage {desk}
[points Four kinds | **S3:** objects, over an API, from anywhere | **EBS:** a block disk for one instance, in one zone | **Instance store:** a temporary block disk on the host | **EFS and FSx:** shared file systems]
Lan: There are four kinds to know.
Lan: S3 stores objects. You reach them over an API, from anywhere.
Minh: Static files, data lakes, backups and logs.
Lan: Right. EBS is a block disk for one EC2 instance.
Lan: It lives in one Availability Zone, attached to that instance.
Lan: Yes. A self-managed database usually sits on EBS.
Minh: And the instance store?
Lan: Also a block disk, but on the physical host of the instance.
Lan: Its data survives a reboot, but not a stop, a hibernate or a terminate.
Minh: So only for a cache or scratch data.
[card File systems | **EFS:** NFS, many Linux instances, across zones | **FSx for Windows File Server:** SMB and Active Directory | **FSx for Lustre:** HPC and ML, linked to S3]
Lan: Then the shared file systems.
Lan: EFS is NFS, for many Linux instances across Availability Zones.
Minh: And for Windows?
Lan: FSx for Windows File Server. SMB file shares, with Active Directory.
Minh: And FSx for Lustre?
Lan: A high-performance file system for HPC and machine learning.
Lan: It links to an S3 bucket. AWS says it scales to terabytes per second.
Minh: With millions of IOPS and sub-millisecond latencies.

## S3 storage classes {classroom}
[card Durability | Every class in this lesson: 99.999999999% | 11 nines | Classes differ in availability, zones, minimum duration and retrieval]
Minh: S3 has many storage classes. Is one of them less durable?
Lan: No. Every class in this lesson is designed for 11 nines of durability.
Minh: Then what changes?
Lan: Availability, the number of zones, the minimum storage duration, and retrieval.
[points Availability, designed for | Standard: 99.99% | Intelligent-Tiering, Standard-IA, Glacier Instant Retrieval: 99.9% | One Zone-IA: 99.5%, one zone | Durability: 11 nines for each of them]
Lan: Standard is designed for 99.99 percent availability.
Lan: Intelligent-Tiering, Standard-IA and Glacier Instant Retrieval: 99.9 percent.
Minh: And One Zone-IA?
Lan: 99.5 percent, because it keeps the data in only one zone.
Minh: The others use 3 or more zones.
Lan: Right. One Zone-IA does not survive the loss of its zone.
[points Minimum storage duration | Standard and Intelligent-Tiering: none | Standard-IA and One Zone-IA: 30 days | Glacier Instant and Flexible Retrieval: 90 days | Glacier Deep Archive: 180 days]
Minh: What is the minimum storage duration?
Lan: The shortest time you pay for, even if you delete the object earlier.
Lan: Standard and Intelligent-Tiering have none.
Lan: Standard-IA and One Zone-IA: 30 days.
Minh: Glacier Instant and Flexible Retrieval: 90 days.
Lan: And Glacier Deep Archive: 180 days.
[card Retrieval from Glacier | Instant Retrieval: milliseconds | Flexible Retrieval: expedited 1 to 5 minutes, standard 3 to 5 hours, bulk 5 to 12 hours | Deep Archive: standard within 12 hours, bulk within 48 hours]
Minh: And how fast does the data come back?
Lan: Glacier Instant Retrieval: in milliseconds.
Lan: Flexible Retrieval: expedited takes 1 to 5 minutes.
Lan: Standard takes 3 to 5 hours, and bulk 5 to 12 hours.
Minh: And Deep Archive?
Lan: Standard within 12 hours, and bulk within 48 hours.
Lan: And a lifecycle rule moves objects to a cheaper class as they age.

## EBS volume types {desk}
[card gp3: the default SSD | Baseline: 3,000 IOPS and 125 MiB/s | Up to 80,000 IOPS and 2,000 MiB/s | 1 GiB to 64 TiB | IOPS and throughput set apart from size]
Minh: Now EBS. Which volume type is the default?
Lan: gp3, a general purpose SSD.
Lan: It comes with a baseline of 3,000 IOPS and 125 mebibytes per second.
Minh: And if I need more?
Lan: You raise IOPS and throughput on their own, apart from the size.
Lan: Up to 80,000 IOPS and 2,000 mebibytes per second.
Minh: And the size goes from 1 gibibyte to 64 tebibytes.
[points Max IOPS and throughput per volume | **gp3:** 80,000 IOPS, 2,000 MiB/s | **io2:** 256,000 IOPS, 4,000 MiB/s | **st1:** 500 IOPS, 500 MiB/s | **sc1:** 250 IOPS, 250 MiB/s | source AWS EBS volume types page, checked 2026-12-02]
Lan: For critical databases there is io2, with provisioned IOPS.
Lan: Up to 256,000 IOPS, and 4,000 mebibytes per second.
Lan: io2 is also designed for 99.999 percent durability.
Lan: gp3 is designed for 99.8 to 99.9 percent.
Minh: And the hard disk types?
Lan: st1 is throughput optimized, for logs and big data read in sequence.
Lan: Up to 500 mebibytes per second.
Lan: sc1 is the cold one, the cheapest, up to 250 mebibytes per second.
Minh: Can I boot from them?
Lan: No. st1 and sc1 cannot be boot volumes.
[flow Move a disk to another zone | Volume in zone A -> Snapshot -> New volume in zone B]
Minh: And how do I move an EBS volume to another zone?
Lan: Take a snapshot, then create a new volume from it in the target zone.
Lan: You can also copy a snapshot to another Region.

## EFS throughput {cafe}
[card EFS | Throughput modes: Elastic, Provisioned, Bursting | Regional: across several zones | One Zone: cheaper, one zone | Elastic, Regional: read up to 20 to 60 GiBps, write up to 1 to 5 GiBps]
Minh: Does EFS have types too?
Lan: It has three throughput modes: Elastic, Provisioned and Bursting.
Lan: Elastic is the default, and AWS calls it the best practice for most workloads.
Minh: And where is the data?
Lan: A Regional file system keeps it across several Availability Zones.
Lan: A One Zone file system is cheaper and stays in one zone.
Minh: How fast is it?
Lan: Take a Regional file system with Elastic throughput.
Lan: It reads at up to 20 to 60 gibibytes per second.
Lan: And it writes at up to 1 to 5. It depends on the Region.

## Worked example {desk}
[points A photo service | Linux web servers in two zones | A self-managed PostgreSQL database | User photos and thumbnails | A monthly ML training job | Temporary files and old logs]
Lan: Let's design storage for a small photo service.
Minh: It runs on EC2 in two Availability Zones.
Lan: Step 1. The Linux web servers share one folder of settings.
Minh: EFS. Every server mounts the same file system.
Lan: Right. EBS would not work. It sits in one zone, on one instance.
Lan: Step 2. Each server boots from a gp3 volume.
Minh: The baseline of 3,000 IOPS is enough.
Lan: Step 3. A self-managed PostgreSQL database needs steady IOPS and low latency.
Minh: So its data volume is io2.
Lan: Step 4. User photos go to S3 Standard.
Lan: They are viewed often for 30 days, then rarely, but must open at once.
Minh: A lifecycle rule moves them to Standard-IA after 30 days.
Lan: Step 5. The thumbnails can be re-created from the photos.
Minh: One Zone-IA. Cheaper, and losing a zone only means re-creating them.
Lan: Step 6. Once a month, a job trains a model on the photos.
Minh: FSx for Lustre, linked to the bucket, for the length of the job.
Lan: Step 7. The image resizer writes temporary files it can lose.
Minh: The instance store. The fastest disk, and nothing extra to pay.
Lan: Step 8. Old access logs, kept for 7 years, almost never read.
Minh: A retrieval within 2 days is fine, so Glacier Deep Archive.

## The traps {exam}
[card Exam traps | Many Linux instances, one folder: **EFS** | Windows, SMB, AD: **FSx for Windows** | Re-creatable, rare, instant: **One Zone-IA** | Unknown access: **Intelligent-Tiering** | Losable cache, top IOPS: **instance store**]
Lan: Now the traps. I describe a question, and you name the answer.
Minh: Ready.
Lan: Many Linux instances in several zones read and write one folder.
Minh: EFS. Not EBS.
Lan: A Windows file share, with SMB and Active Directory.
Minh: FSx for Windows File Server. EFS is NFS for Linux.
Lan: Data you can re-create, read rarely, cheapest but still instant.
Minh: One Zone-IA.
Lan: Keep for 7 years, and getting it back within 48 hours is fine.
Minh: Glacier Deep Archive.
Lan: An object deleted from Standard-IA after 10 days.
Minh: You still pay for 30 days. That is the minimum duration.
Lan: A cheap st1 volume as a boot volume.
Minh: Not allowed. HDD volumes cannot boot.
Lan: EBS Multi-Attach as a shared folder.
Minh: No. It shares an io1 or io2 volume with up to 16 instances, in one zone.
Lan: And the application must manage the writes. It is not a file system.
Lan: One new thing: AWS now offers gp3 and io2 Multi-AZ volumes, in two zones.
Lan: But to move a disk to another zone, the classic answer is still a snapshot.

## Quiz {exam}
Lan: Now a quiz. Answer aloud in the pause, then listen to Minh.
Lan: Question 1. Photos: often for 30 days, then rarely, but instant. Cheapest? [pause 8]
Minh: S3 Standard, with a lifecycle rule to Standard-IA after 30 days.
Lan: Question 2. Three Linux instances in two zones share one folder. [pause 8]
Minh: Amazon EFS.
Lan: Question 3. A Windows app needs a file share with Active Directory. [pause 8]
Minh: FSx for Windows File Server.
Lan: Question 4. Thumbnails you can re-create, rarely viewed. Which class? [pause 8]
Minh: S3 One Zone-IA.
Lan: Question 5. Records for 10 years, rarely read, back within 2 days. [pause 8]
Minh: Glacier Deep Archive. Bulk retrievals come back within 48 hours.
Lan: Question 6. A MySQL database needs a steady 40,000 IOPS, low latency. [pause 8]
Minh: io2. gp3 can reach that too, but critical and low latency means io2.
Lan: Question 7. ML training on hundreds of TB from S3, very fast. [pause 8]
Minh: FSx for Lustre, linked to the S3 bucket.
Lan: Question 8. An EBS volume must move to another zone. How? [pause 8]
Minh: A snapshot, then a new volume from it in the target zone.
Lan: Question 9. Large logs read in sequence, cheap, not a boot volume. [pause 8]
Minh: st1, Throughput Optimized HDD.
Lan: Question 10. The fastest scratch space, lost when the instance stops. [pause 8]
Minh: The instance store.

## Recap {classroom}
[card Recap | S3: objects; each class here has 11 nines | Pick the class by access, zones and minimum duration | EBS: one disk, one zone; gp3 by default, io2 for critical | EFS for shared Linux folders, FSx for Windows or Lustre | Instance store: fast, but lost on stop]
Lan: Let's recap.
Minh: S3 stores objects, and each class here has 11 nines of durability.
Lan: Pick the class by how often you read, how many zones, and the minimum duration.
Minh: EBS is one disk in one zone. gp3 by default, io2 for critical databases.
Lan: EFS for shared Linux folders. FSx for Windows shares, or Lustre for speed.
Minh: And the instance store is fast, but gone when the instance stops.
Minh: Thanks, Lan. I'm ready for the practice questions.
Lan: Thanks for watching. See you in the next lesson.
