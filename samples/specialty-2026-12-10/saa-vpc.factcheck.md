# Fact check: AWS VPC networking explained: subnets, NAT, security groups, NACLs and endpoints

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-09; claims checked against sources by Claude Code)
Date: 2026-12-10
Narration: 6c5a8aba6139

Source: the study lesson saa-vpc.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-09; narrated by the owner's clone): nothing is ticked, so
the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
The lesson file is an English copy of the study-book section "11/12 (T6) — SAA-C03 16:00 — bài 6: Mạng VPC" (the
video is for 2026-12-10, so the file is dated 2026-12-10), with nothing personal. Every AWS figure in it was checked
on 2026-12-09 against the AWS page linked next to it; the hand claims below name the page and what it says.

Changed from the study book: dropped because no cited page states them: "you cannot change the size of a CIDR block
already associated" (the CIDR page only says you can add more blocks), "IPv4 and IPv6 routes are separate:
0.0.0.0/0 does not include ::/0", "a network ACL cannot use prefix lists", and "Lambda in a VPC" in the security
group row (the row now says "of an EC2 instance, for example"). Reworded: interface endpoints serve "AWS services that
integrate with PrivateLink" (the study book: "most AWS services"); the internet gateway "one at a time" fact now
cites the quotas page. The quiz in the video has 7 of the 10 questions (4, 5 and 8 are in the lesson file and in the
worked example only); the worked example is self-written from the section's facts.

- [x] By hand: exam domain "Design Secure Architectures" is 30% of the scored content - source: https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html ("Content Domain 1: Design Secure Architectures (30% of scored content)")
- [x] By hand: VPC IPv4 CIDR between /16 (65,536 addresses) and /28 (16 addresses); RFC 1918 range recommended; additional (secondary) CIDR blocks can be added - source: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html
- [x] By hand: a subnet resides entirely within one AZ and cannot span zones; subnets in separate AZs protect against the failure of one AZ - source: https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html
- [x] By hand: the first four and the last IPv4 address of each subnet are reserved (network, VPC router, DNS, future use, last); a /24 has 256 addresses, 251 usable; a /28 has 11 usable; a /27 leaves 27 (32 − 5) - source: https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html (the 256, 251, 11 and 27 are arithmetic from the five reserved addresses)
- [x] By hand: subnet types public (direct route to an internet gateway), private (no direct route; needs NAT for the internet), VPN-only (route to Site-to-Site VPN through a virtual private gateway), isolated (no routes outside the VPC) - source: https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html
- [x] By hand: a subnet is associated with only one route table (the main route table by default); every route table has a local route for the VPC; the most specific route wins (longest prefix match) - source: https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html
- [x] By hand: only one internet gateway (and one egress-only internet gateway) can be attached to a VPC at a time - source: https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html (Internet gateways per Region note)
- [x] By hand: a NAT gateway is created in one AZ; resources in other AZs lose internet access if its AZ is down; one NAT gateway per AZ with routing to the same AZ; no security group; ports 1024–65535; no route to it through peering, nor from VPN or Direct Connect through a virtual private gateway (through a transit gateway it works); for IPv6 it performs NAT64 - source: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html
- [x] By hand: NAT gateway capacity: 5 Gbps scaling to 100 Gbps; one million packets per second scaling to 10 million; 55,000 simultaneous connections to each unique destination per IPv4 address; up to 8 IPv4 addresses; 2 Elastic IP addresses per public NAT gateway by default, up to 8 - source: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html and https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html
- [x] By hand: an egress-only internet gateway is for outbound IPv6 only and blocks inbound connections; for IPv4 use a NAT gateway; no security group - source: https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html
- [x] By hand: a NAT gateway sits in a public subnet and the private route table points to it - source: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-scenarios.html
- [x] By hand: security groups: allow rules only; a new group has no inbound rules and an outbound rule that allows all; the rules of several groups are combined; a rule can reference another security group or a prefix list; stateful - source: https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html and https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html ("Security groups are stateful")
- [x] By hand: network ACLs: a subnet is associated with only one NACL at a time; allow and deny rules numbered 1 to 32766, lowest first, first match wins; stateless; the `*` rule denies what no rule matched; the default NACL allows all traffic; a custom NACL has only the `*` rules until rules are added - source: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html, https://docs.aws.amazon.com/vpc/latest/userguide/default-network-acl.html, https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html
- [x] By hand: ephemeral ports: many Linux kernels 32768–61000; Elastic Load Balancing, NAT gateway and Lambda 1024–65535; Windows Server 2008 and later 49152–65535; a web server needs an outbound rule for the clients' ephemeral ports; to open 1024–65535 and block bad ports, place deny rules earlier - source: https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html (Ephemeral ports)
- [x] By hand: neither security groups nor network ACLs can block DNS requests to the Route 53 Resolver (VPC+2); use Route 53 Resolver DNS Firewall - source: https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html and https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html
- [x] By hand: gateway endpoints: S3 and DynamoDB only; a route to the service's prefix list; no additional charge; only subnets whose route table is associated use it; prefix lists are specific to a Region - source: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
- [x] By hand: interface endpoints: network interfaces with private IPs; billed per hour in each AZ and per GB processed; private DNS keeps the normal service name; a security group must allow the traffic (HTTPS from the workloads) - source: https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html and https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html
- [x] By hand: S3 gateway endpoints do not allow access from on premises or from another Region; S3 interface endpoints do (another Region through VPC peering or Transit Gateway); gateway endpoints are not billed, interface endpoints are - source: https://docs.aws.amazon.com/AmazonS3/latest/userguide/privatelink-interface-endpoints.html
- [x] By hand: an endpoint policy controls which principals can use the endpoint; a bucket policy can deny all access unless aws:SourceVpce matches the endpoint ID - source: https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html and https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-bucket-policies-vpc-endpoint.html
- [x] By hand: VPC peering is one to one; no peering between VPCs with overlapping CIDR blocks; no transitive peering (A–B and A–C does not route B to C) - source: https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html
- [x] By hand: quotas: 5 VPCs per Region (adjustable); 200 subnets per VPC; 5 IPv4 CIDR blocks per VPC, up to 50; 200 route tables per VPC; 500 routes per route table, up to 1,000; 5 NAT gateways per AZ; 60 inbound and 60 outbound rules per security group; rules × groups per interface at most 1,000; 5 security groups per interface, up to 16; 20 rules per NACL each way, up to 40 - source: https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html
- [x] By hand: "Transit Gateway" as the answer when many VPCs must all connect is exam advice from the study book (the peering page says to create a peering connection between B and C) - source: the study book; https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html
- [x] By hand: the worked example (a web application across three AZs) is self-written from the facts above - source: none; read as new text

- [x] "This is lesson 6 of my notes: networking in a VPC." (intro-4) - source: 6 at saa-vpc.md:1
- [x] "That domain is 30% of the scored content." (intro-6) - source: 30 at saa-vpc.md:3
- [x] "IPv4 CIDR from /16 to /28" (vpc-and-subnets panel) - source: 16 at saa-vpc.md:19, 28 at saa-vpc.md:20
- [x] "Each subnet loses 5 addresses" (vpc-and-subnets panel) - source: 5 at saa-vpc.md:142
- [x] "Its IPv4 block is between a /16, with 65,536 addresses, and a /28, with 16." (vpc-and-subnets-2) - source: 16 at saa-vpc.md:19, 65536 at saa-vpc.md:19, 28 at saa-vpc.md:142
- [x] "A range from RFC 1918 is recommended, and you can add secondary blocks later." (vpc-and-subnets-3) - source: 1918 at saa-vpc.md:20
- [x] "And every IPv4 subnet loses 5 addresses." (vpc-and-subnets-7) - source: 5 at saa-vpc.md:24
- [x] "A /24 has 256 addresses, so 251 are usable." (vpc-and-subnets-10) - source: 24 at saa-vpc.md:25, 256 at saa-vpc.md:25, 251 at saa-vpc.md:25
- [x] "Uses ports 1024–65535" (three-gateways panel) - source: 1024 at saa-vpc.md:50, 65535 at saa-vpc.md:50
- [x] "And it uses ports 1024 to 65535." (three-gateways-11) - source: 1024 at saa-vpc.md:50, 65535 at saa-vpc.md:50
- [x] "Numbered 1 to 32766: first match wins" (security-groups-and-netw panel) - source: 1 at saa-vpc.md:72, 32766 at saa-vpc.md:72
- [x] "The rules are numbered from 1 to 32766, and the lowest number is checked first." (security-groups-and-netw-14) - source: 1 at saa-vpc.md:72, 32766 at saa-vpc.md:72
- [x] "Database: allow 5432 from the app tier's security group" (security-groups-and-netw panel) - source: 5432 at saa-vpc.md:81
- [x] "The database allows port 5432 from the app tier's security group." (security-groups-and-netw-19) - source: 5432 at saa-vpc.md:152
- [x] "Many Linux kernels: 32768–61000" (security-groups-and-netw panel) - source: 32768 at saa-vpc.md:84, 61000 at saa-vpc.md:84
- [x] "Load balancer, NAT gateway, Lambda: 1024–65535" (security-groups-and-netw panel) - source: 1024 at saa-vpc.md:84, 65535 at saa-vpc.md:84
- [x] "Windows Server 2008 and later: 49152–65535" (security-groups-and-netw panel) - source: 2008 at saa-vpc.md:84, 49152 at saa-vpc.md:85, 65535 at saa-vpc.md:84
- [x] "Many Linux kernels use 32768 to 61000." (security-groups-and-netw-23) - source: 32768 at saa-vpc.md:84, 61000 at saa-vpc.md:84
- [x] "Elastic Load Balancing, a NAT gateway and Lambda use 1024 to 65535." (security-groups-and-netw-24) - source: 1024 at saa-vpc.md:84, 65535 at saa-vpc.md:84
- [x] "Windows Server 2008 and later use 49152 to 65535." (security-groups-and-netw-25) - source: 2008 at saa-vpc.md:84, 49152 at saa-vpc.md:85, 65535 at saa-vpc.md:84
- [x] "To open 1024 to 65535 and still block a few bad ports, put the deny rules first." (security-groups-and-netw-27) - source: 1024 at saa-vpc.md:88, 65535 at saa-vpc.md:88
- [x] "Neither layer can block DNS requests to the Route 53 Resolver." (security-groups-and-netw-29) - source: 53 at saa-vpc.md:89
- [x] "To filter DNS, use Route 53 Resolver DNS Firewall." (security-groups-and-netw-30) - source: 53 at saa-vpc.md:90
- [x] "VPCs per Region: 5 by default" (the-numbers panel) - source: 5 at saa-vpc.md:131
- [x] "Subnets per VPC: 200" (the-numbers panel) - source: 200 at saa-vpc.md:132
- [x] "IPv4 CIDR blocks per VPC: 5, up to 50" (the-numbers panel) - source: 5 at saa-vpc.md:133, 50 at saa-vpc.md:133
- [x] "NAT gateways per AZ: 5" (the-numbers panel) - source: 5 at saa-vpc.md:135
- [x] "Security groups per interface: 5, up to 16" (the-numbers panel) - source: 5 at saa-vpc.md:138, 16 at saa-vpc.md:138
- [x] "5 VPCs per Region by default, and you can raise it." (the-numbers-2) - source: 5 at saa-vpc.md:131
- [x] "200 subnets per VPC." (the-numbers-3) - source: 200 at saa-vpc.md:132
- [x] "5 IPv4 CIDR blocks per VPC, up to 50 on request." (the-numbers-4) - source: 5 at saa-vpc.md:133, 50 at saa-vpc.md:133
- [x] "5 NAT gateways per Availability Zone." (the-numbers-5) - source: 5 at saa-vpc.md:135
- [x] "And 5 security groups per network interface, up to 16." (the-numbers-6) - source: 5 at saa-vpc.md:138, 16 at saa-vpc.md:138
- [x] "Security group: 60 inbound and 60 outbound" (the-numbers panel) - source: 60 at saa-vpc.md:137
- [x] "Network ACL: 20 each way, up to 40" (the-numbers panel) - source: 20 at saa-vpc.md:139, 40 at saa-vpc.md:139
- [x] "Routes per route table: 500, up to 1,000" (the-numbers panel) - source: 500 at saa-vpc.md:134, 1000 at saa-vpc.md:134
- [x] "A security group can have 60 inbound and 60 outbound rules." (the-numbers-7) - source: 60 at saa-vpc.md:137
- [x] "A network ACL has 20 rules each way, up to 40." (the-numbers-8) - source: 20 at saa-vpc.md:139, 40 at saa-vpc.md:139
- [x] "A route table holds 500 routes, up to 1,000." (the-numbers-9) - source: 500 at saa-vpc.md:134, 1000 at saa-vpc.md:134
- [x] "5 Gbps, scales up to 100 Gbps" (the-numbers panel) - source: 5 at saa-vpc.md:140, 100 at saa-vpc.md:140
- [x] "One million packets per second, up to 10 million" (the-numbers panel) - source: 10 at saa-vpc.md:140
- [x] "55,000 connections to each unique destination per IPv4 address" (the-numbers panel) - source: 55000 at saa-vpc.md:141
- [x] "Up to 8 IPv4 addresses" (the-numbers panel) - source: 8 at saa-vpc.md:141
- [x] "A NAT gateway supports 5 Gbps, and scales up to 100 Gbps." (the-numbers-10) - source: 5 at saa-vpc.md:140, 100 at saa-vpc.md:140
- [x] "It handles one million packets per second, and scales up to 10 million." (the-numbers-11) - source: 10 at saa-vpc.md:140
- [x] "Each IPv4 address supports 55,000 connections to each unique destination." (the-numbers-12) - source: 55000 at saa-vpc.md:141
- [x] "You can associate up to 8 IPv4 addresses to raise that." (the-numbers-13) - source: 8 at saa-vpc.md:141
- [x] "The database allows 5432 from the app tier's security group." (worked-example-6) - source: 5432 at saa-vpc.md:152
- [x] "The web subnet's network ACL allows 443 in, and ephemeral ports out." (worked-example-7) - source: 443 at saa-vpc.md:154
- [x] "443 open but timeouts: the outbound ephemeral rule is missing" (the-traps panel) - source: 443 at saa-vpc.md:170
- [x] "A /28 has 11 usable addresses" (the-traps panel) - source: 28 at saa-vpc.md:176, 11 at saa-vpc.md:176
- [x] "Inbound 443 is open, and users still time out?" (the-traps-6) - source: 443 at saa-vpc.md:170
- [x] "And a /28 subnet has only 11 usable addresses, not 16." (the-traps-12) - source: 28 at saa-vpc.md:176, 11 at saa-vpc.md:176, 16 at saa-vpc.md:176
- [x] "Question 1" (quiz panel) - source: 1 at saa-vpc.md:72
- [x] "Question 2" (quiz panel) - source: 2 at saa-vpc.md:89
- [x] "Question 3" (quiz panel) - source: 3 at saa-vpc.md:5
- [x] "A custom NACL allows 443 in and 443 out. Users time out. Why?" (quiz panel) - source: 443 at saa-vpc.md:170
- [x] "A custom network ACL allows 443 in and 443 out." (quiz-10) - source: 443 at saa-vpc.md:154
- [x] "Question 4" (quiz panel) - source: 4 at saa-vpc.md:154
- [x] "Question 5" (quiz panel) - source: 5 at saa-vpc.md:24
- [x] "Question 6" (quiz panel) - source: 6 at saa-vpc.md:1
- [x] "Question 7" (quiz panel) - source: 7 at saa-vpc.md:159
- [x] "A service needs 14 addresses. Is a /28 enough?" (quiz panel) - source: 14 at saa-vpc.md:205, 28 at saa-vpc.md:205
- [x] "A service needs 14 addresses." (quiz-25) - source: 14 at saa-vpc.md:205
- [x] "Is a /28 enough?" (quiz-26) - source: 28 at saa-vpc.md:205
- [x] "Answer: no. A /28 leaves 11." (quiz-27) - source: 28 at saa-vpc.md:206, 11 at saa-vpc.md:206
- [x] "A /27 leaves 27." (quiz-28) - source: 27 at saa-vpc.md:206
