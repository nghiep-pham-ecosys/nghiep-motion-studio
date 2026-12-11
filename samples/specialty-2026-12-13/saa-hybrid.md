# Lesson 2026-12-13: SAA-C03 lesson 7 — hybrid connectivity: Site-to-Site VPN, Direct Connect, Transit Gateway, PrivateLink and Client VPN

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domain "Design Secure Architectures", 30% of the
scored content.
https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html

The question of the lesson: **which path joins a data centre and many VPCs, is that path encrypted, and what happens
when one path fails?** Lesson 6 covered VPC endpoints for AWS services and VPC peering; this lesson covers the paths
from on-premises (VPN, Direct Connect, Client VPN), the hub that joins many networks (Transit Gateway), and sharing
your own service with PrivateLink.

The AWS figures below were checked against the AWS pages linked next to them on 2026-12-11. An exam question may
still use an older figure; when the numbers in a question differ from the AWS page, answer by the idea of the
question.

## Concept

### Site-to-Site VPN

- An **IPsec** VPN between your customer gateway device and AWS. Each connection has **2 tunnels**, which you can use
  at the same time for high availability. https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html
- The AWS side is a **virtual private gateway** (attached to **one VPC** at a time) or a **transit gateway** (a hub for
  many VPCs and on-premises networks). One VPN connection to many VPCs → a transit gateway.
  https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html
- Bandwidth: a standard tunnel carries **up to 1.25 Gbps** and **up to 140,000** packets per second; a **large
  bandwidth tunnel** carries **up to 5 Gbps** and **400,000** packets per second, only on a transit gateway or Cloud
  WAN. For more over the internet: many tunnels on a transit gateway with **ECMP**, which needs **dynamic routing**
  (BGP); ECMP does not work with static routes. https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html ·
  https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNRoutingTypes.html (dynamic routing uses BGP route advertisements)
- **Accelerated VPN** sends the traffic through AWS Global Accelerator to the AWS edge location closest to your
  customer gateway device. Only on a VPN attached to a **transit gateway** (a virtual private gateway does not support
  it), and you cannot turn it on or off for an existing connection.
  https://docs.aws.amazon.com/vpn/latest/s2svpn/accelerated-vpn.html
- The MTU is at most **1446 bytes** (MSS **1406** bytes); no jumbo frames, no Path MTU Discovery.
  https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html

A Site-to-Site VPN connection has **two tunnels**. More than one tunnel's bandwidth over the internet → **transit
gateway + BGP + ECMP**, or a large bandwidth tunnel.

### Direct Connect

- A private physical Ethernet connection to a Direct Connect location. Two kinds: **dedicated** (one customer's port,
  requested in the console, the CLI or the API) and **hosted** (provisioned for you by a Direct Connect Partner).
  https://docs.aws.amazon.com/directconnect/latest/UserGuide/WorkingWithConnections.html

| Kind | Speeds | Remember for the exam |
| --- | --- | --- |
| **Dedicated** | **1, 10, 100 or 400 Gbps** | the port speed cannot change after the request: create a new connection; the network provider needs the **LOA-CFA** to order the cross connect |
| **Hosted** | **50 Mbps to 25 Gbps** (through a Partner) | only the Partner changes the speed; AWS **polices** traffic, so traffic over the rate is dropped; **1** virtual interface |

Sources: https://docs.aws.amazon.com/directconnect/latest/UserGuide/dedicated_connection.html ·
https://docs.aws.amazon.com/directconnect/latest/UserGuide/hosted_connection.html ·
https://docs.aws.amazon.com/directconnect/latest/UserGuide/limits.html

- A **virtual interface** (VIF) is chosen by where the traffic goes: a **private VIF** reaches a VPC with private IP
  addresses; a **public VIF** reaches AWS public services with public IP addresses; a **transit VIF** reaches transit
  gateways through a **Direct Connect gateway**, on any dedicated or hosted connection of any speed.
  https://docs.aws.amazon.com/directconnect/latest/UserGuide/WorkingWithVirtualInterfaces.html
- A **Direct Connect gateway** is a **global** resource: one connection reaches VPCs in **any Region**, except the AWS
  China Regions. The gateways associated with it cannot send traffic to each other through it (the one exception is
  a supernet advertised across the VPCs). https://docs.aws.amazon.com/directconnect/latest/UserGuide/direct-connect-gateways-intro.html
- Encryption on the link to AWS has two options:
  - **MACsec**: layer 2, point to point between your router and the Direct Connect device; on **10, 100 and 400 Gbps
    dedicated** connections at selected points of presence; only **256-bit** keys; **not** on hosted connections; no
    additional charge. https://docs.aws.amazon.com/directconnect/latest/UserGuide/MACsec.html
  - **A Site-to-Site VPN over Direct Connect** (IPsec end to end), for example a private IP VPN over a transit VIF.
    https://docs.aws.amazon.com/vpn/latest/s2svpn/private-ip-dx.html ·
    https://docs.aws.amazon.com/whitepapers/latest/aws-vpc-connectivity-options/aws-direct-connect-site-to-site-vpn.html
- **Resiliency** (the Resiliency Toolkit): **Maximum resiliency**, for an SLA of **99.99%**: separate connections on
  separate devices in **more than one location**. **High resiliency**, for an SLA of **99.9%**: two single connections
  to multiple locations. **Development and test**: separate connections on separate devices in **one location**; it
  does not survive the loss of that location.
  https://docs.aws.amazon.com/directconnect/latest/UserGuide/resiliency_toolkit.html

Direct Connect is a **private** link. For encryption on it → **MACsec** on a supported dedicated port, or a **VPN over
Direct Connect**.

### Transit Gateway

- A **Regional virtual router** for traffic between VPCs and on-premises networks. It scales with the traffic and
  routes at layer 3. Attachments: VPCs, VPN connections, Direct Connect gateways, Connect attachments and peerings
  with other transit gateways. https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html
- Every attachment meets at **one hub**, so VPCs A, B and C reach each other without a mesh of one-to-one peerings. A
  VPC attachment needs at least **one subnet in each Availability Zone** it uses.
- **Transit gateway route tables** keep networks apart: in the "isolated routers with a shared service" example, the
  isolated VPCs cannot reach each other, but all of them reach the shared services.
- **Peering**: transit gateways in the same Region or in different Regions, in your account or another account; add a
  **static route** that points to the peering attachment. Traffic between Regions is encrypted with **AES-256**.
  https://docs.aws.amazon.com/vpc/latest/tgw/tgw-peering.html
- MTU: **8500 bytes** between VPCs, Direct Connect, Connect and peering attachments; **1500 bytes** over VPN.
  https://docs.aws.amazon.com/vpc/latest/tgw/transit-gateway-quotas.html
- Share a transit gateway with other accounts with **AWS RAM**.
  https://docs.aws.amazon.com/vpc/latest/tgw/tgw-transit-gateways.html

Many VPCs plus on-premises, with **transitive** routing → **Transit Gateway**. Keep dev and prod apart with **separate
transit gateway route tables**.

### PrivateLink for your own service, and Client VPN

- **Endpoint service**: the provider puts the service behind a **Network Load Balancer**, creates an endpoint service
  with it and grants permission to specific principals; the consumer creates an **interface endpoint** in their own
  VPC. The consumer reaches that service, not the provider's network. Make the service available in **at least two
  Availability Zones**. https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-share-your-services.html ·
  https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html
- The provider can associate a **private DNS name**, so consumers keep calling the usual name. A service can also be
  offered in other **Regions** (cross-Region access, with the `vpce:AllowMultiRegion` permission).
- Bandwidth of each VPC endpoint: **10 Gbps per Availability Zone**, scaling automatically up to **100 Gbps**.
  https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-limits-endpoints.html
- **Client VPN**: a managed VPN for **individual users**, with an **OpenVPN**-based client and TLS connections.
  Authentication: **Active Directory**, **mutual** (certificates) or **SAML federated** (single sign-on), or mutual
  combined with a user-based method. Every endpoint needs a **server certificate in AWS Certificate Manager**.
  https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/what-is.html ·
  https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/client-authentication.html

| You need | Choose |
| --- | --- |
| A data centre link this week, encrypted, moderate traffic | **Site-to-Site VPN** |
| High bandwidth, steady latency, long term | **Direct Connect** |
| Direct Connect, and encryption is required | **MACsec** (dedicated 10/100/400 Gbps) or a **VPN over Direct Connect** |
| One Direct Connect connection to VPCs in many Regions | **Direct Connect gateway** |
| Many VPCs plus on-premises, transitive routing | **Transit Gateway** |
| One service for many VPCs or customers | **PrivateLink endpoint service** (Network Load Balancer) |
| Remote staff into the VPC with single sign-on | **Client VPN** (SAML) |

### Numbers

| Limit | Value | Source |
| --- | --- | --- |
| Tunnels per Site-to-Site VPN connection | **2** | https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html |
| VPN tunnel bandwidth, standard / large | **1.25 Gbps** / **5 Gbps** | https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html |
| VPN connections per Region / per virtual private gateway | **50** / **10** (adjustable) | as above |
| Customer gateways per Region | **50** (adjustable) | as above |
| VPN MTU | **1446 bytes** | as above |
| Dedicated port speeds | **1, 10, 100, 400 Gbps** | https://docs.aws.amazon.com/directconnect/latest/UserGuide/dedicated_connection.html |
| Hosted speeds | **50 Mbps to 25 Gbps** | https://docs.aws.amazon.com/directconnect/latest/UserGuide/hosted_connection.html |
| VIFs per dedicated connection | **50** private or public, plus up to **4** transit, **51** in total; hosted: **1** | https://docs.aws.amazon.com/directconnect/latest/UserGuide/limits.html |
| Virtual private gateways / transit gateways per Direct Connect gateway | **20** / **6** | as above |
| Dedicated connections per LAG | **4** below 100G, **2** at 100G | as above |
| SLA by resiliency model | **99.99%** (maximum), **99.9%** (high) | https://docs.aws.amazon.com/directconnect/latest/UserGuide/resiliency_toolkit.html |
| Transit gateways per account / attachments per transit gateway | **5** / **5,000** (adjustable) | https://docs.aws.amazon.com/vpc/latest/tgw/transit-gateway-quotas.html |
| Routes across all route tables of one transit gateway | **10,000** | as above |
| Bandwidth per VPC attachment per Availability Zone | **up to 100 Gbps** each direction | as above |
| VPC endpoint bandwidth | **10 Gbps** per Availability Zone, scaling to **100 Gbps** | https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-limits-endpoints.html |
| Interface and Gateway Load Balancer endpoints per VPC | **50** (adjustable) | as above |

## Worked example

A self-written example: a company with one data centre and 12 VPCs in two Regions.

1. Week 1: the data centre needs a link now, at about 200 Mbps, encrypted. A **Site-to-Site VPN** to a transit gateway
   is quick to set up: IPsec, 2 tunnels, and 200 Mbps is well under the 1.25 Gbps of one tunnel.
2. The VPCs attach to one **transit gateway** per Region. Two route tables keep dev and prod apart; both reach a
   shared services VPC. The two transit gateways **peer**, with a static route to the peering attachment.
3. Month 3: traffic grows and the company orders **Direct Connect**: dedicated 10 Gbps ports, separate connections on
   separate devices in **two locations** (maximum resiliency, the 99.99% SLA model).
4. A **transit VIF** goes to a **Direct Connect gateway**, which is associated with both transit gateways, so one set
   of connections reaches both Regions. The VPN stays as a backup path.
5. The auditors require encryption on the link to AWS: **MACsec** on the 10 Gbps dedicated ports (256-bit keys).
6. A partner company must call one internal API without seeing the rest of the network: a **PrivateLink endpoint
   service** behind a Network Load Balancer in two Availability Zones; the partner creates an interface endpoint.
7. Remote staff sign in with the company's SAML identity provider through **Client VPN**.

## Edge cases

- "Direct Connect is private, so it is encrypted" → wrong. When the question asks for encryption in transit, add
  MACsec or a VPN over Direct Connect.
- MACsec on a **hosted** connection → not supported. Hosted and encrypted → a VPN over Direct Connect.
- "Needed this week" → **VPN**. Direct Connect needs a port request, the LOA-CFA, and a cross connect ordered by your
  network provider.
- One Direct Connect connection is a **single point of failure**. "99.99%" → separate connections on separate devices
  in **more than one location**.
- A VPN with **static routes** cannot use ECMP. To add up the bandwidth of many tunnels, use **BGP** on a **transit
  gateway**.
- Accelerated VPN on a **virtual private gateway** → not supported; only on a transit gateway.
- A virtual private gateway attaches to **one VPC**. One Direct Connect connection to VPCs in another Region → a
  **Direct Connect gateway**, not a new connection.
- VPC peering is not transitive; a transit gateway routes between all its attachments.
- One API for hundreds of customer VPCs without exposing your VPC → **PrivateLink**, not peering or a transit
  gateway.

## Quiz

1. A company must connect its data centre to a VPC this week. Traffic is about 200 Mbps and must be encrypted. What do
   you use?
   Answer: A Site-to-Site VPN: quick to set up, IPsec, 2 tunnels; 200 Mbps is under one tunnel's 1.25 Gbps.
2. A financial workload needs hybrid connectivity with a 99.99% SLA. How do you order Direct Connect?
   Answer: The maximum resiliency model: separate connections on separate devices in more than one location.
3. You have a 10 Gbps dedicated Direct Connect connection. Auditors require layer 2 encryption on the link to AWS. What
   do you do?
   Answer: Turn on MACsec (at a location that supports it; 256-bit keys).
4. You have a 1 Gbps hosted connection from a partner and must encrypt traffic to the VPC. What do you do?
   Answer: Run a Site-to-Site VPN over the Direct Connect connection; MACsec is not available on hosted connections.
5. Forty VPCs in several accounts must talk to each other and to on-premises. The peering mesh is unmanageable. What
   design?
   Answer: A transit gateway shared with AWS RAM; on-premises attaches with a VPN, or a Direct Connect gateway with a
   transit VIF.
6. A VPN over the internet tops out at about 1.25 Gbps. You need more, still over the internet. How?
   Answer: Several VPN connections on a transit gateway with BGP and ECMP, or a large bandwidth tunnel of up to 5 Gbps.
7. A SaaS company wants to expose one API to hundreds of customer VPCs without exposing the rest of its VPC. What do
   you use?
   Answer: A PrivateLink endpoint service behind a Network Load Balancer; each customer creates an interface endpoint.
8. Remote employees need access to VPC resources and must sign in with the company's SAML identity provider. What do
   you use?
   Answer: AWS Client VPN with SAML federated authentication.
9. Dev and prod VPCs are attached to the same transit gateway. They must not reach each other, but both must reach a
   shared services VPC. How?
   Answer: Separate transit gateway route tables: dev and prod have routes only to the shared services VPC, which has
   routes to both.
10. You have one Direct Connect connection in us-east-1 and now need to reach VPCs in eu-west-1 over the same
    connection. How?
    Answer: A Direct Connect gateway: attach the VIF to it, then associate the virtual private gateway (or transit
    gateway) in eu-west-1.
