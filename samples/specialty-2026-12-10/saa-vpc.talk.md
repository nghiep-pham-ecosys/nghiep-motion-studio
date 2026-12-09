<!-- Talk file of the narrated specialty explainer for the study lesson saa-vpc.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-10/saa-vpc.md --talk samples/specialty-2026-12-10/saa-vpc.talk.md -->
Title: AWS VPC networking explained: subnets, NAT, security groups, NACLs and endpoints
Job: en-2026-12-10-saa-vpc-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[points Today | VPC and subnets | Route tables and gateways | Security groups and network ACLs | VPC endpoints and peering | The numbers, a worked example, the traps and a quiz]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm studying for the AWS Solutions Architect Associate exam.
Host: This is lesson 6 of my notes: networking in a VPC.
Host: It belongs to the domain "Design Secure Architectures".
Host: That domain is 30% of the scored content.
Host: Every AWS figure here was checked against the AWS page that the notes link.
[points The question of the lesson | Which way does this packet go? | Which layer lets it through, or stops it?]
Host: The question of the lesson has two parts.
Host: Which way does this packet go?
Host: And which layer lets it through, or stops it?
Host: An exam question describes a network and a symptom.
Host: No internet. A timeout. A bill that is too high.
Host: You pick the route, the gateway or the rule that fixes it.

## VPC and subnets
[points VPC and subnets | A VPC: a private network in one Region | IPv4 CIDR from /16 to /28 | A subnet lives in one AZ | Each subnet loses 5 addresses]
Host: A VPC is a private network in one Region.
Host: Its IPv4 block is between a /16, with 65,536 addresses, and a /28, with 16.
Host: A range from RFC 1918 is recommended, and you can add secondary blocks later.
Host: A subnet lives entirely in one Availability Zone. It cannot span zones.
Host: So to survive the failure of one AZ, put subnets in several AZs.
Host: And every IPv4 subnet loses 5 addresses.
Host: The first four: the network, the VPC router, DNS and one for future use.
Host: And the last one.
Host: A /24 has 256 addresses, so 251 are usable.
[points Four kinds of subnet | **Public:** a route to an internet gateway | **Private:** no such route; out through NAT | **VPN-only:** a route to a Site-to-Site VPN | **Isolated:** no route outside the VPC]
Host: Here is the first idea to remember. The route decides the subnet type.
Host: A public subnet has a direct route to an internet gateway.
Host: A private subnet has no such route. It reaches the internet through NAT.
Host: A VPN-only subnet has a route to a Site-to-Site VPN.
Host: And an isolated subnet has no route outside the VPC at all.
Host: The name of the subnet does not matter. Only its route table does.

## Route tables
[points Route tables | Each subnet: exactly one route table | None chosen: the main route table | Every table has a local route for the VPC | Several matches: the most specific wins]
Host: Each subnet is associated with exactly one route table.
Host: If you pick none, it uses the main route table.
Host: One route table can serve many subnets.
Host: Every route table has a local route for the VPC's own range.
Host: So all subnets in a VPC can reach each other.
Host: Blocking traffic is the job of security groups and network ACLs, not routes.
Host: And when several routes match, the most specific one wins.
Host: That is called longest prefix match.

## Three gateways
[points Three gateways | **Internet gateway:** out and in, for public subnets | **NAT gateway:** out only, for private IPv4 instances | **Egress-only internet gateway:** out only, for IPv6]
Host: Three gateways take traffic out of a VPC.
Host: An internet gateway works both ways, for public subnets.
Host: Only one internet gateway can be attached to a VPC at a time.
Host: A NAT gateway works out only. Private instances start the connection.
Host: Nothing on the internet can start one to them.
Host: An egress-only internet gateway does the same, but for IPv6.
Host: For IPv4, you use a NAT gateway instead.
[points NAT gateway facts | Lives in one AZ | No security group | Uses ports 1024–65535 | One per AZ for resilience]
Host: A NAT gateway lives in one Availability Zone.
Host: You cannot attach a security group to it.
Host: And it uses ports 1024 to 65535.
Host: Now the classic trap.
Host: Three AZs share one NAT gateway, and its AZ goes down.
Host: The private instances in the other two AZs lose internet access.
Host: The fix is one NAT gateway per AZ.
Host: Each private route table points at the NAT gateway in its own AZ.
[points No detours | A peered VPC cannot use your NAT gateway to reach the internet | VPN or Direct Connect through a virtual private gateway cannot route to it | Through a transit gateway it can]
Host: And there are no detours.
Host: A peered VPC cannot use your NAT gateway to reach the internet.
Host: VPN or Direct Connect through a virtual private gateway cannot route to it either.
Host: Through a transit gateway, it can.

## Security groups and network ACLs
[points Security group | On a network interface | Stateful: the reply is allowed | Allow rules only | New group: no inbound, all outbound | A rule may reference another security group]
Host: Now the two layers that let traffic through or stop it.
Host: A security group is attached to a network interface.
Host: It is stateful. If a request is allowed in, the reply is allowed out.
Host: It has allow rules only. There is no deny.
Host: A new group has no inbound rules, and allows all outbound traffic.
Host: And a rule's source can be another security group.
[points Network ACL | On a subnet: exactly one each | Stateless: allow the reply yourself | Allow and deny rules | Numbered 1 to 32766: first match wins | The final rule denies the rest]
Host: A network ACL is attached to a subnet. Each subnet has exactly one.
Host: It is stateless. You must allow the reply yourself.
Host: It has allow rules and deny rules.
Host: The rules are numbered from 1 to 32766, and the lowest number is checked first.
Host: The first match wins, and a final rule denies everything else.
Host: The default network ACL allows everything.
Host: A custom one starts with only that final rule, so it denies everything.
[points Reference a security group | Database: allow 5432 from the app tier's security group | The app tier scales: nothing to edit]
Host: A useful pattern: reference a security group.
Host: The database allows port 5432 from the app tier's security group.
Host: When the app tier scales out, there is no IP address to edit.
[points Ephemeral ports | The client picks the range | Many Linux kernels: 32768–61000 | Load balancer, NAT gateway, Lambda: 1024–65535 | Windows Server 2008 and later: 49152–65535]
Host: Because a network ACL is stateless, you must open ephemeral ports.
Host: The client picks the range.
Host: Many Linux kernels use 32768 to 61000.
Host: Elastic Load Balancing, a NAT gateway and Lambda use 1024 to 65535.
Host: Windows Server 2008 and later use 49152 to 65535.
Host: A web subnet needs an outbound rule for its clients' ephemeral ports.
Host: To open 1024 to 65535 and still block a few bad ports, put the deny rules first.
Host: One more fact. Neither layer can block DNS requests to the Route 53 Resolver.
Host: To filter DNS, use Route 53 Resolver DNS Firewall.

## Endpoints and peering
[points Gateway endpoint | Only S3 and DynamoDB | A route to a prefix list | No additional charge | Not from on-premises, not from another Region]
Host: Now, how do private instances reach S3 without the internet?
Host: With a VPC endpoint. There are two kinds.
Host: A gateway endpoint serves only S3 and DynamoDB.
Host: It is a route in your route table, to a prefix list of the service.
Host: There is no additional charge for it.
Host: But it does not work from on-premises, or from another Region.
Host: Prefix lists are specific to a Region.
[points Interface endpoint (PrivateLink) | Network interfaces with private IPs in your subnets | Billed per hour in each AZ and per GB | Works from on-premises and from another Region | A security group of its own]
Host: An interface endpoint uses PrivateLink.
Host: It places network interfaces in your subnets, each with a private IP address.
Host: It is billed per hour in each AZ, and per GB processed.
Host: It works from on-premises.
Host: And from another Region, through peering or Transit Gateway.
Host: It has a security group of its own.
Host: Turn on private DNS, and the normal service name resolves to the endpoint.
Host: So the code does not change.
[points Lock a bucket to your network | Endpoint policy: who can use the endpoint | Bucket policy: deny unless aws:SourceVpce matches]
Host: To lock a bucket to your network, combine two policies.
Host: An endpoint policy controls who can use the endpoint.
Host: And the bucket policy denies every request,
Host: unless aws:SourceVpce matches your endpoint.
[points VPC peering | One to one | CIDR blocks must not overlap | Not transitive | Many VPCs: Transit Gateway]
Host: Last, VPC peering. It connects two VPCs, one to one.
Host: Their CIDR blocks must not overlap.
Host: And peering is not transitive.
Host: If A is peered with B and with C, B still cannot reach C through A.
Host: When many VPCs must all connect, use Transit Gateway.

## The numbers
[points Quotas | VPCs per Region: 5 by default | Subnets per VPC: 200 | IPv4 CIDR blocks per VPC: 5, up to 50 | NAT gateways per AZ: 5 | Security groups per interface: 5, up to 16]
Host: A few numbers from the quotas page.
Host: 5 VPCs per Region by default, and you can raise it.
Host: 200 subnets per VPC.
Host: 5 IPv4 CIDR blocks per VPC, up to 50 on request.
Host: 5 NAT gateways per Availability Zone.
Host: And 5 security groups per network interface, up to 16.
[points Rules | Security group: 60 inbound and 60 outbound | Network ACL: 20 each way, up to 40 | Routes per route table: 500, up to 1,000]
Host: A security group can have 60 inbound and 60 outbound rules.
Host: A network ACL has 20 rules each way, up to 40.
Host: A route table holds 500 routes, up to 1,000.
[points NAT gateway capacity | 5 Gbps, scales up to 100 Gbps | One million packets per second, up to 10 million | 55,000 connections to each unique destination per IPv4 address | Up to 8 IPv4 addresses]
Host: A NAT gateway supports 5 Gbps, and scales up to 100 Gbps.
Host: It handles one million packets per second, and scales up to 10 million.
Host: Each IPv4 address supports 55,000 connections to each unique destination.
Host: You can associate up to 8 IPv4 addresses to raise that.

## Worked example
[flow A web app in three AZs | internet gateway -> public subnet: load balancer and NAT -> private subnet: app servers -> database]
Host: Now a worked example I wrote: a web application across three AZs.
Host: Each AZ has a public subnet, with a load balancer and a NAT gateway.
Host: And a private subnet, with the app servers and the database.
Host: The app servers need patches. Each private route table uses the NAT gateway in its AZ.
Host: The database allows 5432 from the app tier's security group.
Host: The web subnet's network ACL allows 443 in, and ephemeral ports out.
Host: One attacking IP range gets a deny rule, numbered before the allow rules.
[points The S3 part | Nightly uploads to S3: a gateway endpoint takes them off the NAT gateway | The bucket denies requests unless aws:SourceVpce matches | On-premises reads over Direct Connect: an interface endpoint]
Host: A nightly job uploads terabytes to S3 in the same Region.
Host: A gateway endpoint takes that traffic off the NAT gateway.
Host: The bucket policy denies requests that skip the company's endpoint.
Host: And an on-premises application reads the bucket over Direct Connect.
Host: That needs an interface endpoint. A gateway endpoint does not work from on-premises.

## The traps
[points Exam traps | A "private" subnet with a route to an internet gateway is public | One NAT gateway for three AZs: a single point of failure | A NAT gateway takes no security group | 443 open but timeouts: the outbound ephemeral rule is missing | A /28 has 11 usable addresses]
Host: Now the traps.
Host: A subnet named private, with a route to an internet gateway, is still public.
Host: One NAT gateway for three AZs is a single point of failure.
Host: A NAT gateway takes no security group. Filter with instance groups and the subnet's ACL.
Host: Inbound 443 is open, and users still time out? The outbound ephemeral rule is missing.
Host: To block a bad IP range, use a network ACL deny. A security group cannot deny.
Host: An IPv6 instance that needs outbound-only internet access?
Host: It uses an egress-only internet gateway.
Host: And a /28 subnet has only 11 usable addresses, not 16.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | Private instances need patches; nothing may connect in. What do you build?]
Host: Question one. Private instances need patches, and nothing may connect in.
Host: Answer: a NAT gateway in a public subnet, and a default route to it.
[points Question 2 | Three AZs share one NAT gateway in AZ-a. AZ-a fails. The fix?]
Host: Question two. Three AZs share one NAT gateway, and its AZ fails.
Host: Answer: one NAT gateway per AZ, each used by the private route table in its AZ.
[points Question 3 | A custom NACL allows 443 in and 443 out. Users time out. Why?]
Host: Question three. A custom network ACL allows 443 in and 443 out. Users time out.
Host: Answer: there is no outbound rule for the clients' ephemeral ports.
[points Question 4 | High NAT charges for uploads to S3 in the same Region. The cheapest fix?]
Host: Question four. High NAT gateway charges for uploads to S3 in the same Region.
Host: Answer: an S3 gateway endpoint. There is no additional charge for it.
[points Question 5 | On-premises apps must reach S3 privately over Direct Connect. Which endpoint?]
Host: Question five. On-premises apps must reach S3 privately, over Direct Connect.
Host: Answer: an S3 interface endpoint.
[points Question 6 | A is peered with B and with C. B cannot reach C. Why?]
Host: Question six. A is peered with B and with C. B cannot reach C.
Host: Answer: peering is not transitive. Peer B with C, or use Transit Gateway.
[points Question 7 | A service needs 14 addresses. Is a /28 enough?]
Host: Question seven. A service needs 14 addresses. Is a /28 enough?
Host: Answer: no. A /28 leaves 11. A /27 leaves 27.

## Recap
[points Recap | The route decides public or private | One NAT gateway per AZ | Security group: stateful and allow-only | Network ACL: stateless and numbered; it can deny | S3 from the VPC: gateway endpoint; from on-premises: interface endpoint]
Host: Let's recap.
Host: The route decides whether a subnet is public or private.
Host: Put one NAT gateway in each AZ.
Host: A security group is stateful and allow-only.
Host: A network ACL is stateless and numbered, and it can deny.
Host: S3 from inside the VPC: a gateway endpoint. From on-premises: an interface endpoint.
Host: Thanks for watching Study notes explained. See you next time.
