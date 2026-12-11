<!-- Talk file of the narrated specialty explainer for the study lesson saa-hybrid.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-13/saa-hybrid.md --talk samples/specialty-2026-12-13/saa-hybrid.talk.md -->
Title: AWS hybrid networking explained: Site-to-Site VPN, Direct Connect, Transit Gateway and PrivateLink
Job: en-2026-12-13-saa-hybrid-explainer
Lang: en
Narrator: Nghiep | @host

## Intro
[points Today | Site-to-Site VPN | Direct Connect | Transit Gateway | PrivateLink for your own service, and Client VPN | The numbers, a worked example, the traps and a quiz]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm studying for the AWS Solutions Architect Associate exam.
Host: This is lesson 7 of my notes: hybrid connectivity.
Host: It belongs to the domain "Design Secure Architectures".
Host: That domain is 30% of the scored content.
Host: Every AWS figure here was checked against the AWS page that the notes link.
[points The question of the lesson | Which path joins the data centre and the VPCs? | Is that path encrypted? | What happens when one path fails?]
Host: The question of the lesson has three parts.
Host: Which path joins a data centre and many VPCs?
Host: Is that path encrypted?
Host: And what happens when one path fails?
Host: Lesson 6 covered VPC endpoints for AWS services, and VPC peering.
Host: Today is about the paths from on-premises, and the hub between networks.

## Site-to-Site VPN
[points Site-to-Site VPN | IPsec between your device and AWS | 2 tunnels per connection | Both can be used at the same time]
Host: Let's start with the quickest path: a Site-to-Site VPN.
Host: It is an IPsec VPN between your customer gateway device and AWS.
Host: Each tunnel is an encrypted link between your network and AWS.
Host: Each connection has 2 tunnels.
Host: You can use both at the same time, for high availability.
[points The AWS side | Virtual private gateway: one VPC at a time | Transit gateway: many VPCs and on-premises | One VPN to many VPCs: a transit gateway]
Host: On the AWS side, the VPN ends on one of two things.
Host: A virtual private gateway is attached to one VPC at a time.
Host: A transit gateway is a hub for many VPCs and on-premises networks.
Host: So one VPN connection that must reach many VPCs needs a transit gateway.
[points Tunnel bandwidth | Standard: up to 1.25 Gbps, 140,000 packets per second | Large bandwidth: up to 5 Gbps, 400,000 packets per second | Large: only on a transit gateway or Cloud WAN]
Host: How fast is one tunnel?
Host: A standard tunnel carries up to 1.25 Gbps.
Host: And up to 140,000 packets per second.
Host: A large bandwidth tunnel carries up to 5 Gbps.
Host: But only on a transit gateway, or on Cloud WAN.
[points More than one tunnel | Many tunnels on a transit gateway | ECMP spreads the traffic | ECMP needs dynamic routing: BGP | Static routes: no ECMP]
Host: Need more, still over the internet? Use many tunnels.
Host: Put the VPN connections on a transit gateway, and turn on ECMP.
Host: ECMP spreads the traffic over tunnels of equal cost.
Host: But it needs dynamic routing, which means BGP.
Host: A VPN with static routes cannot use ECMP.
[points Accelerated VPN | Through AWS Global Accelerator | To the nearest AWS edge location | Only on a transit gateway | Cannot be switched on later]
Host: One more option: accelerated VPN.
Host: The traffic goes through AWS Global Accelerator.
Host: It enters at the AWS edge location closest to your device.
Host: That avoids disruptions on the public internet.
Host: It works only on a transit gateway, not a virtual private gateway.
Host: And you cannot turn it on or off for an existing connection.
Host: A last detail: the VPN's MTU is at most 1446 bytes, with no jumbo frames.

## Direct Connect
[points Direct Connect | A private physical connection | To a Direct Connect location | Dedicated: your own port | Hosted: provisioned by a Partner]
Host: The second path is Direct Connect.
Host: It is a private, physical Ethernet connection to a Direct Connect location.
Host: It is a dedicated network connection, not a VPN tunnel.
Host: There are two kinds.
Host: A dedicated connection is a port for one customer, which you request yourself.
Host: A hosted connection is provisioned for you by a Direct Connect Partner.
[points Dedicated connection | 1, 10, 100 or 400 Gbps | The speed cannot change later | The provider needs the LOA-CFA for the cross connect]
Host: A dedicated port runs at 1, 10, 100 or 400 Gbps.
Host: You cannot change its speed after the request. You create a new connection.
Host: After the request, AWS gives you a letter called the LOA-CFA.
Host: Your network provider needs it to order the cross connect.
Host: That is why Direct Connect is not the answer for "this week".
[points Hosted connection | 50 Mbps to 25 Gbps | Only the Partner changes the speed | Traffic over the rate is dropped | 1 virtual interface]
Host: A hosted connection runs from 50 Mbps to 25 Gbps.
Host: Only the Partner can change its speed.
Host: AWS polices the rate. Traffic over the rate is dropped.
Host: And a hosted connection has only 1 virtual interface.
[points Virtual interfaces | Private VIF: a VPC, private IPs | Public VIF: AWS public services, public IPs | Transit VIF: transit gateways, through a Direct Connect gateway]
Host: A virtual interface, or VIF, is chosen by where the traffic goes.
Host: A private VIF reaches a VPC, with private IP addresses.
Host: A public VIF reaches AWS public services, with public IP addresses.
Host: A transit VIF reaches transit gateways, through a Direct Connect gateway.
[points Direct Connect gateway | A global resource | One connection, VPCs in any Region | Except the China Regions | Its gateways do not talk to each other through it]
Host: The Direct Connect gateway is a global resource.
Host: With it, one connection reaches VPCs in any Region, except the China Regions.
Host: But the gateways associated with it cannot send traffic to each other through it.
Host: It is a path to on-premises, not a hub between VPCs.

## Encryption and resiliency
[points Encryption on the link to AWS | Direct Connect is private, not an encrypted tunnel | MACsec: layer 2, dedicated 10, 100 or 400 Gbps | Only 256-bit keys; not on hosted | Or a Site-to-Site VPN over Direct Connect]
Host: Now the most common trap. Is Direct Connect encrypted?
Host: It is private. But private is not the same as encrypted.
Host: For encryption on the link to AWS, you have two options.
Host: The first is MACsec. It encrypts at layer 2, from your router to the AWS device.
Host: It works on 10, 100 and 400 Gbps dedicated connections, at selected locations.
Host: It uses only 256-bit keys, and it costs nothing extra.
Host: But it is not available on hosted connections.
Host: The second option is a Site-to-Site VPN over Direct Connect.
Host: That is IPsec from end to end, and it works on a hosted connection too.
[points Resiliency models | Maximum: 99.99% SLA, separate devices, more than one location | High: 99.9% SLA, two connections to multiple locations | Development and test: one location]
Host: What happens when one path fails? The Resiliency Toolkit has three models.
Host: Maximum resiliency gives an SLA of 99.99%.
Host: It uses separate connections, on separate devices, in more than one location.
Host: High resiliency gives an SLA of 99.9%.
Host: It uses two single connections, to multiple locations.
Host: Development and test uses separate devices in one location.
Host: It does not survive the loss of that location.
Host: And one connection on its own is a single point of failure.

## Transit Gateway
[flow Transit Gateway: one hub | VPC A, VPC B, VPC C -> transit gateway -> VPN, Direct Connect gateway]
Host: Now the hub: Transit Gateway.
Host: It is a Regional virtual router, for traffic between VPCs and on-premises.
Host: It routes at layer 3, and it scales with the traffic.
Host: You attach VPCs, VPN connections and Direct Connect gateways.
Host: And you can peer it with other transit gateways.
Host: Every attachment meets at one hub.
Host: So VPCs A, B and C reach each other without a mesh of peerings.
Host: Each VPC attachment needs at least one subnet in each Availability Zone it uses.
[points Route tables keep networks apart | Dev and prod: no route to each other | Both: a route to shared services | Shared services: routes to both]
Host: Transit gateway route tables keep networks apart.
Host: Say dev and prod VPCs are attached to the same transit gateway.
Host: Give them a route table with routes only to the shared services VPC.
Host: The shared services VPC gets routes to both.
Host: Dev and prod never see each other, but both reach the shared services.
[points Peering and sharing | Same or other Region, same or other account | Add a static route to the peering attachment | Between Regions: AES-256 encryption | Share with other accounts: AWS RAM]
Host: Transit gateways can peer, in the same Region or in another one.
Host: In your account, or in another account.
Host: You add a static route that points to the peering attachment.
Host: Traffic between Regions is encrypted with AES-256.
Host: And you share a transit gateway with other accounts through AWS RAM.
Host: One more number: the MTU is 8500 bytes between VPCs, but 1500 bytes over VPN.

## PrivateLink and Client VPN
[flow Share your own service | consumer VPC -> interface endpoint -> endpoint service -> Network Load Balancer -> your service]
Host: Now, sharing one service of your own with other VPCs.
Host: That is a PrivateLink endpoint service.
Host: The provider puts the service behind a Network Load Balancer.
Host: Then it creates an endpoint service, and allows specific principals.
Host: The consumer creates an interface endpoint in its own VPC.
Host: The consumer reaches that one service, not the provider's network.
Host: Make the service available in at least two Availability Zones.
[points Endpoint service details | A private DNS name: consumers keep the usual name | Cross-Region access: vpce:AllowMultiRegion | 10 Gbps per AZ, scaling to 100 Gbps]
Host: The provider can add a private DNS name, so consumers keep the usual name.
Host: A service can also be offered in other Regions, with cross-Region access.
Host: Each VPC endpoint carries 10 Gbps per Availability Zone.
Host: And it scales automatically up to 100 Gbps.
[points Client VPN | A managed VPN for individual users | OpenVPN-based client, TLS | Active Directory, mutual certificates or SAML single sign-on | A server certificate in ACM]
Host: Last path: Client VPN. It is for people, not data centres.
Host: It is a managed VPN with an OpenVPN-based client, over TLS.
Host: Users sign in with Active Directory, with certificates, or with SAML single sign-on.
Host: Every Client VPN endpoint needs a server certificate in AWS Certificate Manager.

## The numbers
[points VPN and Direct Connect quotas | VPN connections: 50 per Region, 10 per virtual private gateway | Customer gateways: 50 per Region | Dedicated VIFs: 50 private or public, plus 4 transit, 51 in total | Per Direct Connect gateway: 20 virtual private gateways, 6 transit gateways]
Host: A few numbers from the quotas pages.
Host: 50 VPN connections per Region, and 10 per virtual private gateway.
Host: 50 customer gateways per Region. You can raise all three.
Host: A dedicated connection takes 50 private or public VIFs.
Host: Plus up to 4 transit VIFs, 51 in total.
Host: A Direct Connect gateway takes 20 virtual private gateways, and 6 transit gateways.
[points Transit Gateway quotas | 5 transit gateways per account | 5,000 attachments per transit gateway | 10,000 routes in total | Up to 100 Gbps per VPC attachment per AZ, each direction]
Host: 5 transit gateways per account, and 5,000 attachments on each.
Host: 10,000 routes in total, across all route tables of one transit gateway.
Host: And up to 100 Gbps per VPC attachment, per Availability Zone, in each direction.

## Worked example
[flow One data centre and 12 VPCs in two Regions | data centre -> VPN now, Direct Connect later -> transit gateway in each Region -> 12 VPCs]
Host: Now a worked example I wrote: one data centre and 12 VPCs in two Regions.
Host: Week 1. The data centre needs a link now, about 200 Mbps, encrypted.
Host: A Site-to-Site VPN to a transit gateway is quick to set up.
Host: 200 Mbps is well under the 1.25 Gbps of one tunnel.
Host: The VPCs attach to one transit gateway per Region, and the two peer.
Host: Two route tables keep dev and prod apart. Both reach shared services.
[points Month 3 | Dedicated 10 Gbps ports, two locations: maximum resiliency | A transit VIF to a Direct Connect gateway, for both Regions | MACsec on the ports | The VPN stays as a backup]
Host: Month 3. Traffic grows, and the company orders Direct Connect.
Host: Dedicated 10 Gbps ports, on separate devices, in two locations.
Host: That is the maximum resiliency model.
Host: A transit VIF goes to a Direct Connect gateway, which serves both Regions.
Host: The auditors want encryption on the link, so MACsec goes on the ports.
Host: And the VPN stays as a backup path.
Host: A partner must call one internal API: a PrivateLink endpoint service.
Host: And remote staff sign in through Client VPN, with SAML.

## The traps
[points Exam traps | "Direct Connect is private, so it is encrypted": wrong | MACsec on a hosted connection: not supported | "Needed this week": VPN | One connection: a single point of failure | Static routes: no ECMP | Accelerated VPN on a virtual private gateway: no]
Host: Now the traps.
Host: Direct Connect is private, so it is encrypted? Wrong.
Host: MACsec on a hosted connection? Not supported. Use a VPN over Direct Connect.
Host: Needed this week? That is a VPN, not Direct Connect.
Host: One Direct Connect connection is a single point of failure.
Host: A VPN with static routes cannot use ECMP.
Host: Accelerated VPN on a virtual private gateway? Not supported.
Host: One connection to VPCs in another Region? A Direct Connect gateway.
Host: One API for hundreds of customer VPCs? PrivateLink, not peering.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | A data centre link this week, about 200 Mbps, encrypted. What do you use?]
Host: Question one. A data centre link this week, about 200 Mbps, encrypted.
Host: Answer: a Site-to-Site VPN. It is quick, IPsec, with 2 tunnels.
[points Question 2 | A 99.99% SLA for hybrid connectivity. How do you order Direct Connect?]
Host: Question two. A workload needs a 99.99% SLA. How do you order Direct Connect?
Host: Answer: separate connections, on separate devices, in more than one location.
[points Question 3 | A 1 Gbps hosted connection must be encrypted. What do you do?]
Host: Question three. A 1 Gbps hosted connection must be encrypted.
Host: Answer: a Site-to-Site VPN over Direct Connect. MACsec is not on hosted.
[points Question 4 | Forty VPCs in several accounts, plus on-premises. The peering mesh is unmanageable.]
Host: Question four. Forty VPCs in several accounts, plus on-premises.
Host: Answer: a transit gateway, shared with AWS RAM.
[points Question 5 | A VPN tops out at about 1.25 Gbps. You need more, over the internet.]
Host: Question five. A VPN tops out at about 1.25 Gbps. You need more.
Host: Answer: VPNs on a transit gateway with BGP and ECMP, or a large bandwidth tunnel.
[points Question 6 | One API for hundreds of customer VPCs, without exposing your VPC.]
Host: Question six. One API, for hundreds of customer VPCs.
Host: Answer: a PrivateLink endpoint service behind a Network Load Balancer.
[points Question 7 | Dev and prod share a transit gateway. Keep them apart; both reach shared services.]
Host: Question seven. Dev and prod share a transit gateway, and must stay apart.
Host: Answer: separate transit gateway route tables.
[points Question 8 | One Direct Connect in us-east-1. Now reach VPCs in eu-west-1.]
Host: Question eight. One Direct Connect connection, and VPCs in another Region.
Host: Answer: a Direct Connect gateway.

## Recap
[points Recap | Quick and encrypted: Site-to-Site VPN, 2 tunnels | Steady and fast: Direct Connect, private but not encrypted | 99.99%: separate devices, more than one location | Many VPCs: Transit Gateway with its route tables | One service: PrivateLink; people: Client VPN]
Host: Let's recap.
Host: Quick and encrypted: a Site-to-Site VPN, with 2 tunnels.
Host: Steady and fast: Direct Connect. Private, but not encrypted on its own.
Host: For 99.99%, use separate devices in more than one location.
Host: Many VPCs and on-premises: Transit Gateway, with its route tables.
Host: One service to share: PrivateLink. People: Client VPN.
Host: Thanks for watching Study notes explained. See you next time.
