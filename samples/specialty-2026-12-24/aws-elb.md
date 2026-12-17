# Lesson 2026-12-24: ALB, NLB or GWLB, choosing an AWS load balancer

Track: AWS Solutions Architect notes, load balancing. Edge security (AWS WAF and Shield) has its own lesson of 2026-12-15
and is not repeated here.

The question of the lesson: **one client connection carries two requests, /orders/7 and /images/cat. Can they go to two
different servers?** With an Application Load Balancer, yes. With a Network Load Balancer, no. That one difference explains
most of the choice.

Every AWS fact and number was checked on 2026-12-17 on the documentation page linked next to it. The Python demo is a toy
that runs on localhost. It is not how AWS builds its load balancers.

## Concept

### What each one sees

| | Application (ALB) | Network (NLB) | Gateway (GWLB) |
|---|---|---|---|
| Layer | 7, the HTTP request | 4, the connection | 3, every IP packet |
| Decides on | rules: path, host, header, method, query string, source IP | flow hash: protocol, addresses, ports, and for TCP the sequence number | flow hash: 5 values, for the flow |
| Choice is made | per request | per connection | per flow |
| Good for | web apps and APIs | TCP, UDP, TLS, QUIC, fixed IP addresses | firewalls and other network appliances |

- ALB, layer 7, rules in priority order, round robin as the default algorithm.
  https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html
- The six rule conditions.
  https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html
- NLB, layer 4, "millions of requests per second", and "each individual TCP connection is routed to a single target for the
  life of the connection". https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html
- GWLB, layer 3, "listens for all IP packets across all ports", for "firewalls, intrusion detection and prevention systems,
  and deep packet inspection systems". https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html

All of them spread traffic over targets in one or more Availability Zones, check the health of the targets, and skip
unhealthy ones. When all targets are unhealthy, they send traffic anyway: the ALB and the NLB "fail open", and the GWLB
picks a target at random.
https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html,
https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html and
https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/health-checks.html

### ALB details

- Targets: instances, IP addresses, or a Lambda function. Only the ALB can have a Lambda target.
  https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-target-groups.html
- The target sees the address of the load balancer. The client address is in the `X-Forwarded-For` header, which the ALB
  adds by default. https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html
- It needs at least 2 Availability Zones.
  https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

### NLB details

- One static IP address per Availability Zone. For an internet-facing NLB you can use your own Elastic IP addresses.
  The addresses behind the DNS name of a load balancer can otherwise change: the DNS entry has a time to live of 60 seconds
  so that addresses "can be remapped quickly". (Same two pages as above.)
- It can forward to an ALB (target type `alb`). So you get a static address or PrivateLink in front, and path rules behind.
  Both must be in the same VPC and account. It is one way, not the only one: AWS Global Accelerator also gives static IP
  addresses (https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html), and an ALB
  can take its public IPv4 addresses from an IPAM pool (https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html).
  https://docs.aws.amazon.com/elasticloadbalancing/latest/network/application-load-balancer-target.html
- Client IP preservation is on by default for instance targets: the target sees the IPv4 address of the client. It is off
  by default for IP targets with TCP or TLS. Then the target sees the private address of the NLB.
  https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html

- TLS: a TLS listener decrypts on the NLB. A TCP listener on port 443 passes the encrypted traffic through, and the target
  decrypts it. https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-listeners.html

### GWLB details

- It does not stand in front of your app. It stands in the path of the traffic. Route tables send the traffic to a Gateway
  Load Balancer endpoint, from there to the GWLB and an appliance, and then back.
- GWLB and appliances talk GENEVE on port 6081. All packets of one flow go to the same appliance. (GWLB page above.)

## Worked example

`two_balancers.py` (standard library, localhost, no AWS account) starts two targets, api-1 and images-1, and two toy
balancers. The client opens one connection and sends two requests. Real output:

```text
layer 4, reads no HTTP: one connection, two requests
  GET /orders/7    answered by api-1     X-Forwarded-For: no
  GET /images/cat  answered by api-1     X-Forwarded-For: no
layer 7, reads the path: one connection, two requests
  GET /orders/7    answered by api-1     X-Forwarded-For: yes
  GET /images/cat  answered by images-1  X-Forwarded-For: yes
```

The layer 4 balancer picks a target once, when the connection opens, and then copies bytes. The second request has no
choice. The layer 7 balancer reads every request, so the path can decide, and it can add a header.

### The default that surprises: cross-zone

The example of the AWS docs: 2 zones, 2 targets in zone A and 8 targets in zone B. DNS gives each zone 50% of the traffic.

| | Each target in zone A | Each target in zone B |
|---|---|---|
| Cross-zone on | 10% | 10% |
| Cross-zone off | 25% | 6.25% |

With cross-zone off, a target in zone A gets 4 times the traffic of a target in zone B. For the ALB, cross-zone is always on at the load balancer
level (a target group can turn it off). For the NLB and the GWLB it is **off by default**.
https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

### The quiet connection: idle timeouts

| | Default | Range |
|---|---|---|
| ALB, connection idle timeout | 60 seconds | 1 to 4000 seconds |
| NLB, TCP idle timeout | 350 seconds | 60 to 6000 seconds |

When a target behind an ALB does not answer before the idle timeout, the client gets an HTTP 504. An NLB forgets a quiet
connection: the next packet gets a TCP reset. The ALB docs say: send at least 1 byte before the timeout passes, or raise it. The NLB docs say that TCP
keepalive packets restart the timeout.
https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html,
https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html and
https://docs.aws.amazon.com/elasticloadbalancing/latest/network/network-load-balancers.html

### Four cases (made up)

1. An online shop: /api and /images go to different services. → ALB, path rules.
2. A partner's firewall allows only fixed IP addresses, and the service speaks plain TCP. → NLB with Elastic IP addresses.
3. The same partner, but the service needs path rules too. → One way: NLB in front, ALB as its target.
4. All traffic into the network must pass a third-party firewall, and the firewall must scale. → GWLB.

## What I take from this

My default is the ALB for anything that speaks HTTP. I take an NLB only when I can finish the sentence "I need it because":
the traffic is not HTTP, the server itself must decrypt, or someone needs a fixed address. I take a GWLB only
when a network appliance must see the traffic. The limit: this is a rule from the documentation. I did not compare prices or measure latency here.

## Edge cases

- "NLB is faster, so it is better for our API": then who routes by path? Say first what must decide, the request or the
  connection.
- Long-lived connections behind an NLB: a connection stays on its target. New targets get only new connections.
- A server log full of the same private address: behind an ALB read `X-Forwarded-For`; behind an NLB check client IP
  preservation.
- `X-Forwarded-For` can be sent by the client too. By default the ALB appends the address it sees at the end. AWS says to use
  the header with caution.
- The Classic Load Balancer still exists in the docs, next to these three. This lesson leaves it out.

## Quiz

1. One connection, two requests with different paths, and each path has its own service. ALB or NLB?
   Answer: ALB. It chooses for every request. An NLB chooses once per connection.
2. A customer asks for an IP address that never changes, to put in a firewall rule. Which load balancer?
   Answer: NLB, with your own Elastic IP address in each zone. When you need path rules too, one way is an ALB behind it.
3. An NLB has 2 targets in zone A and 8 in zone B, with default settings. Who gets the most traffic?
   Answer: The 2 targets in zone A, 25% each. Cross-zone is off by default.
4. Which load balancer do you use to put firewall appliances into the traffic path?
   Answer: GWLB, with an endpoint and route tables.
