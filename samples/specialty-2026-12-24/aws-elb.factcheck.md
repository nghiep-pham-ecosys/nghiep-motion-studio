# Fact check: ALB vs NLB vs GWLB: which AWS load balancer to choose

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-24
Narration: 7d9ac37a3dfd

Source: the study lesson aws-elb.md.
Check each claim against its source, then tick it.

Note from the draft (2026-12-17; narrated by the owner's clone): nothing is ticked, so the gate's
fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Lines marked "by
hand" hold a claim that the number guard cannot see. Every AWS page below was opened on 2026-12-17.

How it is new: no earlier sample compares the load balancers. AWS WAF and Shield are in the edge video of 2026-12-15 and are
not repeated.

Read these first:

- two_balancers.py is a toy on localhost. No AWS account was used, and nothing in AWS was created or measured. The video says
  that AWS builds its load balancers very differently.
- In the toy, the layer 4 balancer takes the first target in its list; the real NLB uses a flow hash. The video says so.
- Left out on purpose: prices, latency, security groups, PrivateLink details and the Classic Load Balancer.
- Opinion of the author: "If it speaks HTTP, I start with an ALB. I take an NLB only if I can finish this sentence: I need it
  because." The limit is said: docs compared, no prices, no latency.

- [x] Output card: two_balancers.expected lines 1-6 equal a fresh run: layer 4 sends both requests to api-1, layer 7 sends /images/cat to images-1 - source: two_balancers.expected:1
- [x] Code cards: two_balancers.py lines 57-62 and 65-70, shown unchanged - source: two_balancers.py:57
- [x] By hand, an NLB picks a target from the protocol, the source and destination address and port, and for TCP also the sequence number, and keeps the connection on it; an ALB evaluates its rules for each request - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html ("Routes each individual TCP connection to a single target for the life of the connection")
- [x] By hand, a new server behind an NLB gets only new connections - source: the same sentence (it follows from it)
- [x] By hand, all three spread traffic over targets in one or more zones, check their health and skip unhealthy ones, unless all are unhealthy - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html, https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html and https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html ("fails open"), and https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/health-checks.html ("picks a target at random")
- [x] ALB: layer 7, rules on path, host, header, method, query string and source IP - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html and https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html
- [x] By hand, ALB targets are instances, IP addresses or a Lambda function, and only the ALB supports Lambda targets - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-target-groups.html ("Application Load Balancers are the only load balancers that support the lambda target type")
- [x] By hand, the ALB adds the client address in X-Forwarded-For; a client can send the header too, and by default the ALB appends the address at the end - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html (mode "append"; "should be used with caution")
- [x] An ALB needs at least 2 Availability Zones - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html ("it is a requirement that you enable at least two or more Availability Zones")
- [x] NLB: layer 4; TCP, UDP, TLS and QUIC; millions of requests per second; one static IP address per zone, which can be your own Elastic IP address when the NLB is internet-facing - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html
- [x] By hand, an NLB can have an ALB as its target, both in the same VPC and account; it is one way to get a static address and path rules, and Global Accelerator is another - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/application-load-balancer-target.html and https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html ("provides you with static IP addresses")
- [x] By hand, encryption: an ALB with an HTTPS listener decrypts; an NLB decrypts with a TLS listener, and passes encrypted traffic through with a TCP listener on port 443 - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-listeners.html and https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html ("terminate connections and decrypt requests from clients")
- [x] GWLB: layer 3; route tables send traffic to an endpoint, then to the GWLB and an appliance, and back; one flow stays on one appliance - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html
- [x] Cross-zone: 2 targets in zone A, 8 in zone B, 50% of the traffic for each zone; off: 25% and 6.25%; on: 10% each - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html (the example of the page)
- [x] By hand, cross-zone is always on for an ALB at the load balancer level, and off by default for an NLB and a GWLB - source: the same page
- [x] By hand, client address: an NLB instance target sees the client's IPv4 address by default; not by default for IP targets with TCP or TLS, where the target sees the private address of the NLB; it can be turned on in the target group - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html ("Default settings"; for IPv4 clients and targets)
- [x] Idle timeout: ALB 60 seconds by default, for a connection with no data - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html ("before the load balancer closes the connection")
- [x] Idle timeout: NLB 350 seconds by default for TCP, then data gets a reset - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/network-load-balancers.html ("the client receives a TCP RST packet")
- [x] By hand, a report that needs two minutes before its first byte gives the user a 504 behind an ALB with default settings - source: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html (HTTP 504: "the target did not respond before the idle timeout period elapsed")
- [x] The four cases and their answers (ALB; NLB with Elastic IPs; NLB in front of an ALB; GWLB) - source: aws-elb.md (made up; each answer follows from the lines above)
