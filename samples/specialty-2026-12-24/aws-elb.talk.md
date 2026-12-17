<!-- Talk file of the narrated specialty explainer for the study lesson aws-elb.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-24/aws-elb.md --talk samples/specialty-2026-12-24/aws-elb.talk.md -->
Title: ALB vs NLB vs GWLB: which AWS load balancer to choose
Job: en-2026-12-24-aws-elb-explainer
Lang: en
Narrator: Nghiep | @host
Hook: ALB vs NLB vs GWLB, and which AWS load balancer to choose. Two requests go over one connection through two toy
  balancers, and only the one that reads HTTP can split them between two servers.
Bullets:
- One connection, two requests, and where the second one goes
- What an ALB, an NLB and a GWLB can see, and what each one decides on
- A Python demo on localhost, with its output
- The NLB default that gives some targets 4 times the traffic
- Four cases, and my own default
SummaryVI: ALB, NLB và GWLB khác nhau ở chỗ chúng nhìn thấy gì. ALB đọc từng yêu cầu HTTP, NLB chỉ chọn máy một lần cho
  mỗi kết nối, còn GWLB đưa gói tin qua tường lửa. Video có demo Python chạy trên máy mình, một mặc định của NLB dễ gây
  lệch tải (25% so với 6,25%), và bốn tình huống để chọn.
Sources:
- How Elastic Load Balancing works: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html
- What is an Application Load Balancer: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html
- What is a Network Load Balancer: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html
- What is a Gateway Load Balancer: https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html
- NLB target group attributes: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html
- ALB troubleshooting (HTTP 504): https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html
- AWS Global Accelerator: https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html
- An ALB as the target of an NLB: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/application-load-balancer-target.html

## One connection, two requests
Short: One connection, two requests: where does the second go? | A layer 4 balancer already made its choice; a layer 7 balancer reads the path and chooses again. | Bộ cân bằng tầng 4 đã chọn xong từ đầu, tầng 7 đọc đường dẫn rồi chọn lại.
[flow Where does the second request go? | one connection -> GET /orders/7, GET /images/cat -> load balancer -> api server, image server]
Host: A browser opens one connection to your load balancer.
Host: It asks for an order, and then for an image.
Host: The orders live on one server, and the images on another.
Host: Can the two requests go to two different servers?
Host: With an ALB, yes. With an NLB, by itself, no.
Host: That one difference explains most of the choice.
[output two_balancers.expected 1-6 | two_balancers.py: the real output]
Host: You don't have to believe me. Here is a small demo, and its output.
Host: You can run it yourself. The link is in the description.
Host: It has two toy balancers in Python, on one machine. No AWS account.
Host: The first one works on layer 4. It reads no HTTP.
Host: Both requests were answered by api-1, also the one for the image.
Host: The second one works on layer 7. It reads the path.
Host: So /images/cat was answered by images-1.
Host: AWS builds this very differently. But the limit is the same.

## Why the second request has no choice
Short: Why an NLB can't route by path | It picks a target once, when the connection opens, and then it only copies bytes. | NLB chọn máy đích một lần khi mở kết nối, sau đó chỉ chuyển tiếp dữ liệu.
[code two_balancers.py 57-62 | two_balancers.py: the layer 4 toy]
Host: Look at the layer 4 toy. It's only six lines.
Host: When a client connects, it opens a connection to one of the targets.
Host: After that, it copies bytes in both directions, with pipe.
Host: It never looks at the path. It doesn't even know that this is HTTP.
Host: The toy takes the first target in the list. The real NLB uses a flow hash.
[points What an NLB decides on | Protocol | Address and port of the client | Address and port of the destination | For TCP, also the sequence number | Then: one target for the life of the connection | source AWS docs, How Elastic Load Balancing works]
Host: It takes the protocol, the addresses and the ports.
Host: For TCP, it also takes the sequence number.
Host: From these values, it picks one target.
Host: And the connection stays on that target until it ends.
Host: This has a side effect for long connections.
Host: Add a new server, and it only gets new connections.
[code two_balancers.py 65-70 | two_balancers.py: the layer 7 toy]
Host: Now the layer 7 toy. The important word is "while".
Host: For each request, it reads the head, and takes the path from it.
Host: Then it looks for a rule that matches, and picks the address.
Host: So the choice is made again for every single request.
Host: That's more work per request. In return, the content can decide.

## Three load balancers, three views
Short: ALB, NLB, GWLB: what each one sees | One sees requests, one sees connections, and one sees packets on their way to a firewall. | Một loại thấy yêu cầu HTTP, một loại thấy kết nối, một loại thấy gói tin trên đường tới tường lửa.
[points What all three share | They spread traffic over many targets | They work across Availability Zones | They check the health of each target | They skip unhealthy targets, unless all are unhealthy | source AWS docs, health checks]
Host: First, what is the same for all three?
Host: They spread the traffic over many targets, in one or more zones.
Host: They keep checking the health of each target.
Host: And they skip unhealthy targets, unless all are unhealthy.
Host: So health is not the reason to choose one. The view is.
[points ALB: layer 7, it sees requests | Rules on path, host, header, method, query string, source IP | Targets: instances, IP addresses, or a Lambda function | It adds the client address in X-Forwarded-For | At least 2 Availability Zones | source AWS docs, Application Load Balancers]
Host: The ALB is the application load balancer. It sees HTTP requests.
Host: You write rules on the path, the host, a header, or the method.
Host: A target can be an instance, an IP address, or a Lambda function.
Host: Only the ALB can call a Lambda function.
Host: And it adds a header, X-Forwarded-For, with the address of the client.
Host: You have to give it at least 2 Availability Zones.
[points NLB: layer 4, it sees connections | TCP, UDP, TLS and QUIC | Millions of requests per second | One static IP address per zone | It can have an ALB as its target | source AWS docs, Network Load Balancers]
Host: The NLB is the network load balancer. It sees connections.
Host: So it also works for traffic that is not HTTP, like TCP or UDP.
Host: AWS says that it can handle millions of requests per second.
Host: It has one static IP address per zone.
Host: If it's internet-facing, that can be your own Elastic IP.
Host: And one useful detail: its target can be an ALB.
[points What about encryption? | ALB with HTTPS: it decrypts, because it must read the request | NLB with a TLS listener: it decrypts too | NLB with TCP on port 443: it passes the traffic through, encrypted | source AWS docs, listeners]
Host: What about encryption?
Host: An ALB has to decrypt, because it must read the request.
Host: An NLB gives you the choice. With a TLS listener, it decrypts too.
Host: With a plain TCP listener on port 443, it passes everything through.
Host: Then only your own server can read it.
[flow GWLB: layer 3, it sees packets | traffic -> endpoint -> GWLB -> firewall appliance -> back on its way | source AWS docs, Gateway Load Balancers]
Host: The third one, the gateway load balancer, is a different animal.
Host: It doesn't stand in front of your app. It stands in the path.
Host: Route tables send the traffic to an endpoint, and then to the GWLB.
Host: The GWLB hands it to an appliance, for example a firewall.
Host: Then the traffic comes back, and continues on its way.
Host: All packets of one flow go to the same appliance.
Host: If you don't run such an appliance, you don't need this one.

## Three defaults that surprise
Short: 25% or 6.25%? An NLB default to know | With cross-zone balancing off, the 2 targets in the small zone each get 4 times the traffic. | Tắt cross-zone thì 2 máy ở vùng ít máy nhận gấp 4 lần.
[points The example in the AWS docs | Zone A has 2 targets | Zone B has 8 targets | Each zone gets 50% of the traffic]
Host: Now three defaults that can surprise you. The first one is cross-zone.
Host: This example is from the AWS docs. Zone A has 2 targets.
Host: Zone B has 8 targets. And each zone gets half of the traffic.
[chart Share of the traffic per target, cross-zone off | max 25 | One target in zone A = 25 (25%) | One target in zone B = 6.25 (6.25%) | note With cross-zone on, all 10 targets get 10% each]
Host: With cross-zone off, each zone keeps its own half.
Host: So one target in zone A gets 25% of the traffic.
Host: And one target in zone B gets 6.25%. That is 4 times less.
Host: With cross-zone on, all of them get the same 10%.
Host: For an ALB, it's on at the load balancer level.
Host: For an NLB and a GWLB, it is off by default.
Host: So with an NLB, balance your zones, or turn it on.
[points Who is the client? (NLB) | Instance targets: the client's IPv4 address, by default | IP targets with TCP or TLS: not by default | Then your server sees the address of the NLB | source AWS docs, NLB target group attributes]
Host: The second default is about the client address.
Host: With instance targets, your server sees the client's IPv4 address by default.
Host: With IP targets over TCP, by default it does not.
Host: It sees the private address of the load balancer.
Host: You can turn this on in the target group.
Host: So if every line in your log has the same address, look here first.
Host: Behind an ALB, the same thing is normal. Read X-Forwarded-For there.
Host: But be careful: a client can send that header too.
Host: By default, the ALB adds the address it sees at the end of the list.
[points How long may a connection be quiet? | ALB: 60 seconds by default | NLB with TCP: 350 seconds by default | After that: a 504 from the ALB, a reset from the NLB | Both can be changed | source AWS docs, idle timeouts of ALB and NLB]
Host: The third default is the idle timeout.
Host: An ALB closes a connection that is quiet for 60 seconds.
Host: An NLB forgets a quiet TCP connection after 350 seconds.
Host: If you send data after that, you get a reset.
Host: Think of a report that needs two minutes before the first byte.
Host: Behind an ALB with default settings, the user gets a 504.
Host: So raise the timeout, or better, answer early and do the work later.

## Four cases
Short: ALB or NLB? Four quick cases | A shop, a fixed address, both together, and a firewall in the path. | Cửa hàng web, địa chỉ cố định, cả hai, và tường lửa trên đường đi.
[points Case 1: an online shop | /api and /images go to different services | The path must decide: ALB]
Host: Let's choose. These four cases are made up.
Host: Case one. A shop with an API and images, on different services.
Host: The path has to decide. So that's an ALB.
[points Case 2: a partner with a strict firewall | It allows only fixed IP addresses | The service speaks plain TCP: NLB with Elastic IPs]
Host: Case two. A partner allows only fixed addresses in its firewall.
Host: And the service speaks plain TCP. That's an NLB with Elastic IPs.
[flow Case 3: a fixed address and path rules | partner -> NLB: fixed address -> ALB: path rules -> services]
Host: Case three. The same partner, but now you need path rules too.
Host: One way is to use both: the NLB in front, and the ALB as its target.
Host: Then both have to be in the same VPC and in the same account.
Host: It's not the only way. AWS Global Accelerator also has static addresses.
[points Case 4: a firewall for all traffic | A third-party appliance must see every packet | It has to scale: GWLB]
Host: Case four. All traffic must go through a third-party firewall.
Host: And that firewall has to scale. That's the GWLB.

## My default
Short: My default AWS load balancer | For HTTP I start with an ALB, and I need a reason to take anything else. | Với HTTP mình bắt đầu bằng ALB, muốn chọn loại khác thì phải có lý do.
[points What I take from this | HTTP: I start with an ALB | NLB: only if I can say "I need it because..." | GWLB: only for network appliances | The limit: I compared docs, not prices or latency]
Host: So here is my own default.
Host: If it speaks HTTP, I start with an ALB.
Host: I take an NLB only if I can finish this sentence: I need it because.
Host: Because it's not HTTP. Because my server must decrypt. Or because someone needs a fixed address.
Host: "It's faster" is not enough for me, without a measurement.
Host: And that is also the limit of this video.
Host: I compared the documentation. I did not measure latency or prices.
Host: So before you decide for a real system, look at both.
[points Quick check | An NLB with default settings | 2 targets in zone A, 8 in zone B | Who gets the most traffic?]
Host: One question for you. An NLB has 2 targets in zone A, and 8 in zone B.
Host: With the default settings, who gets the most traffic?
Host: The 2 targets in zone A, with 25% each. Cross-zone is off.
[points One more | A customer needs an address that never changes | The service needs path rules | What is one way to do it?]
Host: And one more. A customer needs an address that never changes.
Host: And your service needs path rules. What is one way to do it?
Host: An NLB with an Elastic IP in front, and an ALB as its target.
Host: The demo and the fact check are linked in the description.
Host: The voice you heard is my own voice, cloned by a local AI model.
