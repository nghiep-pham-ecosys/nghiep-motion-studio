# Lesson 2026-12-10: SAA-C03 lesson 6 — VPC networking: subnets, route tables, NAT, security groups, network ACLs and endpoints

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domain "Design Secure Architectures", 30% of the
scored content.
https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html

The question of the lesson: **which way does this packet go, and which layer lets it through or stops it?** An exam
question describes a network (subnets, gateways, rules) and a symptom (no internet, a timeout, a high bill); you pick
the route, the gateway or the rule that fixes it.

The AWS figures below were checked against the AWS pages linked next to them on 2026-12-09. An exam question may
still use an older figure; when the numbers in a question differ from the AWS page, answer by the idea of the
question.

## Concept

### VPC and subnets

- A **VPC** is a private network in one Region. Its IPv4 CIDR block is between a **/16 (65,536 addresses)** and a
  **/28 (16 addresses)**; a range from RFC 1918 is recommended. You can add secondary CIDR blocks later.
  https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html
- A **subnet** lives entirely in **one Availability Zone** and cannot span zones. To survive the failure of one AZ,
  put subnets in several AZs. https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html
- Every IPv4 subnet loses **5 addresses**: the first four (network, VPC router, DNS, future use) and the last one.
  A /24 subnet leaves 256 − 5 = **251** usable addresses. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html
- The **route** decides the subnet type, not its name:

| Type | Route out | Example of what goes there |
| --- | --- | --- |
| **Public** | a direct route to an **internet gateway** | a load balancer, a NAT gateway |
| **Private** | no route to an internet gateway; reaches the internet through **NAT** | app servers, databases |
| **VPN-only** | a route to a Site-to-Site VPN through a virtual private gateway | servers that only talk to on-premises |
| **Isolated** | no route outside the VPC | resources used only inside the VPC |

Source: https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html

A subnet lives in **one AZ**. It is **public** only because its route table sends traffic to an **internet gateway**.

### Route tables and gateways

- A subnet is associated with **exactly one** route table (the **main route table** if you pick none); one route
  table can serve many subnets. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html
- Every route table has a **local** route for the VPC's CIDR: all subnets in a VPC can reach each other, and blocking
  is the job of security groups and network ACLs.
- When several routes match, the **most specific** one wins (longest prefix match).

| Gateway | Direction | Use it when | Remember for the exam |
| --- | --- | --- | --- |
| **Internet gateway** | out and in | public subnets | only **one** internet gateway attached to a VPC at a time |
| **NAT gateway** | **out only** (private instances start the connection) | private IPv4 instances need patches or outside APIs | lives in **one AZ**; **no security group**; uses ports 1024–65535 |
| **Egress-only internet gateway** | out only, **IPv6** | IPv6 instances need the internet, nothing may connect in | for IPv4 use a NAT gateway; no security group |

Sources: https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html (one internet gateway per VPC) ·
https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html ·
https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html

- A NAT gateway lives in one AZ. If three AZs share one NAT gateway and its AZ goes down, resources in the other AZs
  **lose internet access**. The fix: **one NAT gateway per AZ**, and each private route table points at the NAT gateway
  in its own AZ. https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html
- No detours: traffic from a peered VPC cannot use your NAT gateway to reach the internet, and Site-to-Site VPN or
  Direct Connect through a **virtual private gateway** cannot route to it either (through a transit gateway it can).

Put **one NAT gateway per AZ**, and point each private route table at the NAT gateway in its own AZ.

### Security groups and network ACLs

| | Security group | Network ACL |
| --- | --- | --- |
| Attached to | a network interface (of an EC2 instance, for example) | a **subnet** (each subnet has exactly one) |
| State | **stateful**: the reply is allowed automatically | **stateless**: you must allow the reply yourself |
| Rule types | **allow only** | allow **and deny** |
| Order | all rules are combined, then decided | lowest number first (1–32766), **first match wins**; the final `*` rule denies |
| Default | a new group has **no inbound** rules and allows all outbound | the **default** NACL allows everything; a **custom** NACL has only the `*` rules, so it denies everything until you add rules |
| Rule source | IP, CIDR, prefix list, **another security group** | IP, CIDR |

Sources: https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html ·
https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html ·
https://docs.aws.amazon.com/vpc/latest/userguide/default-network-acl.html ·
https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html

- **Reference a security group**: "allow 5432 from the app tier's security group" stays right when the app tier
  scales, with no IP to edit.
- **Ephemeral ports** (a NACL is stateless, so you must open them): the client picks the range. Many Linux kernels use
  **32768–61000**; Elastic Load Balancing, a NAT gateway and Lambda use **1024–65535**; Windows Server 2008 and later
  use **49152–65535**. A web subnet needs an **outbound** rule for its clients' ephemeral ports; an instance that starts
  a request needs an **inbound** rule for its own ephemeral ports.
  https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html
- To open 1024–65535 and still block a few bad ports: put the **deny** rules **before** the allow rule.
- Neither a security group nor a network ACL can block DNS requests to the Route 53 Resolver (the VPC+2 address). To
  filter DNS, use **Route 53 Resolver DNS Firewall**.

A security group is **stateful and allow-only**; a network ACL is **stateless, numbered, and can deny**.

### VPC endpoints and VPC peering

| | Gateway endpoint | Interface endpoint (PrivateLink) |
| --- | --- | --- |
| Services | **only S3 and DynamoDB** | AWS services that integrate with PrivateLink (S3 and DynamoDB too) |
| How it works | a route in the route table (destination: a **prefix list**) | network interfaces with private IP addresses in your subnets |
| Cost | **no additional charge** | billed **per hour in each AZ** and **per GB** processed |
| From on-premises (VPN, Direct Connect) | **no** | **yes** |
| From another Region | no | yes (through VPC peering or Transit Gateway) |
| Security group | no | yes (allow HTTPS from your workloads) |

Sources: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html ·
https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html ·
https://docs.aws.amazon.com/AmazonS3/latest/userguide/privatelink-interface-endpoints.html ·
https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html

- A gateway endpoint works only for subnets whose route table is associated with it, and only for S3 or DynamoDB in
  the **same Region** (prefix lists are specific to a Region).
- With **private DNS** on an interface endpoint, the normal service name resolves to the endpoint's private IP
  addresses, so the code does not change.
- An **endpoint policy** controls which principals can use the endpoint to reach a service. Pair it with a bucket
  policy that **denies access unless `aws:SourceVpce` matches** your endpoint, and the data is reachable only through
  your network. https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html ·
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-bucket-policies-vpc-endpoint.html
- **VPC peering** is one to one: the CIDR blocks **must not overlap**, each side adds its own routes, and peering is
  **not transitive** (A peered with B and with C does not let B reach C). Many VPCs that must all connect → **Transit
  Gateway**. https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html

S3 or DynamoDB from inside the VPC, cheapest → **gateway endpoint**. From on-premises or another Region → **interface
endpoint**.

### Numbers

All from https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html, except the last three rows.

| Limit | Value |
| --- | --- |
| VPCs per Region | **5** by default (adjustable) |
| Subnets per VPC | **200** |
| IPv4 CIDR blocks per VPC | **5**, up to **50** on request |
| Route tables per VPC | **200**; routes per route table **500**, up to **1,000** |
| NAT gateways per AZ | **5** |
| Elastic IP addresses per public NAT gateway | **2**, up to **8** on request |
| Security group rules | **60** inbound and **60** outbound per group; rules per group × groups per interface at most **1,000** |
| Security groups per network interface | **5** by default, up to **16** |
| Network ACL rules | **20** inbound and **20** outbound, up to **40** each way |
| NAT gateway bandwidth | **5 Gbps**, scales up to **100 Gbps**; **one million** packets per second, scales up to **10 million**. https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html |
| NAT gateway connections | **55,000** simultaneous connections to **each unique destination** (IP, port and protocol) per IPv4 address; up to **8** IPv4 addresses. https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html |
| VPC and subnet size (IPv4) | **/16 to /28**; each subnet loses **5** addresses. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html |

## Worked example

A self-written example: a web application in one VPC, across three AZs.

1. Each AZ has a **public subnet** (a load balancer and a NAT gateway) and a **private subnet** (app servers and the
   database). The public route table sends 0.0.0.0/0 to the **internet gateway**.
2. The app servers need patches from the internet, and nothing on the internet may connect to them. Each private route
   table sends 0.0.0.0/0 to the **NAT gateway in its own AZ**, so one AZ failure does not cut the other two off.
3. The database's **security group** allows port 5432 with the **app tier's security group** as the source. When the
   app tier scales out, nothing changes.
4. The web subnet's **custom network ACL** allows 443 inbound and the clients' **ephemeral ports** outbound
   (1024–65535). One attacking IP range gets a **deny rule numbered before** the allow rules.
5. A nightly batch job uploads terabytes to S3 in the same Region. An **S3 gateway endpoint** on the private route
   tables takes that traffic off the NAT gateway, with no additional charge for the endpoint.
6. The bucket policy **denies every request unless `aws:SourceVpce`** is the company's endpoint ID.
7. An on-premises application must read the same bucket over Direct Connect: it uses an **S3 interface endpoint**,
   because a gateway endpoint does not work from on-premises.

## Edge cases

- A subnet named "private" whose route table sends 0.0.0.0/0 to an internet gateway is still **public**.
- One NAT gateway for three AZs is a **single point of failure**. The right answer is one NAT gateway per AZ.
- A NAT gateway takes **no security group**. Filter its traffic with the instances' security groups and the
  subnet's network ACL.
- A NAT gateway gives **IPv4** instances outbound internet access (for IPv6 it only does NAT64 to IPv4 destinations).
  An **IPv6** instance that needs outbound-only internet uses an **egress-only internet gateway**.
- A custom NACL allows 443 inbound and users still time out → the **outbound ephemeral port** rule is missing.
- "Block a bad IP range" → a **NACL deny** rule (a security group has no deny).
- High NAT gateway charges for traffic to S3 in the same Region → an S3 **gateway endpoint**.
- "Private access to S3 from on-premises" → an **interface endpoint**; a gateway endpoint does not work over VPN or
  Direct Connect.
- Peering is **not transitive**, and it does not work when CIDR blocks overlap.
- A /28 subnet has only **11** usable addresses (16 − 5), not 16.

## Quiz

1. EC2 instances in a private subnet must download patches from the internet, but nothing on the internet may start a
   connection to them. What do you build?
   Answer: A NAT gateway in a public subnet, and a route 0.0.0.0/0 from the private route table to the NAT gateway.
2. A three-AZ design uses one NAT gateway in AZ-a. AZ-a fails and private instances in AZ-b and AZ-c lose internet
   access. How do you fix it?
   Answer: One NAT gateway per AZ; each private route table points at the NAT gateway in its own AZ.
3. A web subnet has a custom network ACL: inbound allows 443 from 0.0.0.0/0, outbound allows only 443. Users time out.
   What is missing?
   Answer: An outbound rule for the clients' ephemeral ports (in practice 1024–65535). A network ACL is stateless.
4. You must block one attacking IP range for a whole subnet and keep the other allow rules. What do you use, and where
   does the rule go?
   Answer: A network ACL deny rule, numbered lower than the allow rules: the first match wins.
5. The database may accept port 5432 only from the app servers, which scale in and out. How do you write the rule?
   Answer: In the database's security group, allow 5432 with the app tier's security group as the source.
6. A batch job in a private subnet uploads terabytes to S3 in the same Region each month, and NAT gateway charges are
   high. What is the cheapest fix?
   Answer: An S3 gateway endpoint on the private route tables; there is no additional charge for it.
7. On-premises applications connect to the VPC over Direct Connect and must reach S3 privately, without the internet.
   Which endpoint type fits?
   Answer: An S3 interface endpoint; a gateway endpoint does not work from on-premises.
8. A bucket must be reachable only through the company's VPC endpoint, even for callers with valid credentials. How?
   Answer: A bucket policy that denies every request unless aws:SourceVpce matches the endpoint ID, plus an endpoint
   policy.
9. VPC A is peered with B and with C. Instances in B cannot reach instances in C. Why, and what do you do?
   Answer: Peering is not transitive. Create a B–C peering connection, or use Transit Gateway for many VPCs.
10. A service needs 14 IP addresses in one subnet, and an engineer plans a /28. Is it enough? If not, what size?
    Answer: No: a /28 leaves 16 − 5 = 11 usable addresses. Use a /27, which leaves 32 − 5 = 27.
