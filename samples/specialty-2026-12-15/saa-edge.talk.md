<!-- Talk file of the narrated specialty explainer for the study lesson saa-edge.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-15/saa-edge.md --talk samples/specialty-2026-12-15/saa-edge.talk.md -->
Title: AWS edge security explained: WAF, Shield, Firewall Manager and CloudFront access control
Job: en-2026-12-15-saa-edge-explainer
Lang: en
Narrator: Nghiep | @host
Hook: A web ACL cannot sit in front of a Network Load Balancer, and that one fact answers many SAA-C03 questions
  about stopping web attacks. These are my study notes on protecting the edge of an AWS application.
Bullets:
- AWS WAF: where a web ACL can attach, rules, and rate-based rules (60, 120, 300 or 600 s windows)
- Shield Standard and Shield Advanced: what the paid tier adds, and the 2026 change to layer 7 mitigation
- Firewall Manager: one policy for every account in an organization
- CloudFront access control: OAC, a secret origin header, signed URLs and signed cookies, geo restrictions
- A worked example and the exam traps
SummaryVI: Ghi chú ôn SAA-C03 bài 8 của tôi: bảo vệ biên với AWS WAF, Shield, Firewall Manager và kiểm soát truy cập
  CloudFront. Web ACL không gắn được vào NLB; GuardDuty chỉ phát hiện, WAF mới chặn. Cuối video có ví dụ và các bẫy
  hay gặp trong đề.
Links:
- Lesson notes and fact check: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/tree/main/samples/specialty-2026-12-15
- Previous lesson, hybrid connectivity: https://www.youtube.com/watch?v=yXbRzi3DmeE
Sources:
- How AWS WAF works: https://docs.aws.amazon.com/waf/latest/developerguide/how-aws-waf-works.html
- Rate-based rule settings: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-high-level-settings.html
- Shield Advanced overview: https://docs.aws.amazon.com/waf/latest/developerguide/ddos-advanced-summary.html
- Restricting access to an S3 origin (OAC): https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html
- SAA-C03 exam guide: https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html

## Intro
[points Today | AWS WAF | Shield Standard and Shield Advanced | Firewall Manager | Access control in CloudFront | A worked example, the traps and a quiz]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm studying for the AWS Solutions Architect Associate exam.
Host: This is lesson 8 of my notes: protecting the edge.
Host: It belongs to the domain "Design Secure Architectures".
Host: That domain is 30% of the scored content.
Host: Every AWS figure here was checked against the AWS page that the notes link.
[points The question of the lesson | Where is an attack from the internet stopped? | By which service? | Can anyone walk around it?]
Host: The question of the lesson has three parts.
Host: Where is an attack from the internet stopped?
Host: By which service?
Host: And how do you make sure nobody walks around that service?
Host: Lesson 7 was about private paths into AWS. Today is about the public door.

## AWS WAF
Short: AWS WAF: where a web ACL can attach | A web ACL protects CloudFront or an ALB, never an NLB. | AWS WAF: web ACL gắn vào đâu?
[flow One request | user -> CloudFront or ALB -> AWS WAF checks the rules -> allow, block, count or challenge]
Host: Let's start with AWS WAF, the web application firewall.
Host: It inspects web requests, so it works at layer 7.
Host: You write a web ACL, which is a list of rules.
Host: Then you associate it with a resource, such as a load balancer.
Host: The resource sends each request to WAF before it answers.
Host: A rule can allow it, block it, count it, or ask for a CAPTCHA.
[points What AWS WAF protects | CloudFront and Application Load Balancers | API Gateway REST APIs and AppSync | Cognito, App Runner and Verified Access | Not on the list: Network Load Balancer, plain EC2]
Host: Which resources can have a web ACL?
Host: CloudFront distributions, and Application Load Balancers.
Host: API Gateway REST APIs, and AppSync.
Host: Cognito user pools, App Runner, Verified Access, and a few newer types.
Host: A Network Load Balancer is not on the list.
Host: And a plain EC2 instance is not on it either.
Host: So if an NLB needs layer 7 filtering, change the path.
Host: Put CloudFront or an Application Load Balancer in it, and attach WAF there.
[points Where the web ACL lives | In the same Region as the resource | For CloudFront: US East (N. Virginia) | One web ACL per resource | One web ACL can protect many resources]
Host: A web ACL lives in the same Region as its resource.
Host: For CloudFront, that is always US East, North Virginia.
Host: And each resource has only one web ACL.
[points Rules | SQL injection and cross-site scripting | The country of the request | AWS Managed Rules: ready-made groups | Rate-based rules: too many requests]
Host: What can the rules look for?
Host: SQL injection, and cross-site scripting.
Host: The country that a request comes from.
Host: You don't have to write them all. AWS Managed Rules are ready-made groups.
Host: There is a core rule set, and a group for SQL databases.
[points Rate-based rule | Counts requests, for example per IP address | Window: 60, 120, 300 or 600 seconds | Default: 300 seconds | Lowest limit: 10 requests | Near the limit, not exactly at it]
Host: And then there is the rate-based rule.
Host: It counts requests, for example for each IP address.
Host: The window is 60, 120, 300 or 600 seconds. The default is 300.
Host: The lowest limit you can set is 10 requests.
Host: Over the limit, the rule blocks, or asks for a CAPTCHA.
Host: It acts near the limit, not exactly at it. It is not a precise counter.

## Shield
Short: Shield Standard or Shield Advanced? | Shield Standard is always on; Advanced adds a response team and credits. | Shield Standard hay Shield Advanced?
[points A DDoS attack | Many systems flood one target | Layer 3: fill the network | Layer 4: for example, a TCP SYN flood | Layer 7: a flood of web requests]
Host: Next, Shield. It protects against DDoS attacks.
Host: In a DDoS attack, many compromised systems flood one target.
Host: The flood can fill the network. That is layer 3.
Host: It can abuse a protocol, like a TCP SYN flood. That is layer 4.
Host: Or it can be a flood of normal-looking web requests. That is layer 7.
[points Shield Standard | Automatic for every AWS customer | No extra charge | The most common attacks at layers 3 and 4]
Host: Shield Standard is automatic, for every AWS customer.
Host: It has no extra charge, and there is nothing to turn on.
Host: It defends against the most common attacks at layers 3 and 4.
[points Shield Advanced: what the fee buys | The Shield Response Team, at any time | Visibility into attacks | Credits for costs caused by an attack | Standard WAF fees, up to 1,500 WCUs]
Host: Shield Advanced is a paid subscription.
Host: One monthly fee covers all accounts under one consolidated bill.
Host: You also pay for the data transferred out.
Host: What do you get? First, the Shield Response Team, at any time.
Host: They are engineers who help you during an attack.
Host: Second, a detailed view of each attack.
Host: Third, cost protection: credits when an attack makes your resources scale.
Host: And fourth, the standard WAF fees for the resources you protect.
Host: That covers web ACLs of up to 1,500 capacity units.
[points The small print | The response team needs Business or Enterprise Support | Only resources you add are protected | Credits: protected before the attack | Credits: a rate-based rule in Block mode on CloudFront or ALB]
Host: Now the small print, because the exam likes it.
Host: To use the response team, you also need Business or Enterprise Support.
Host: Shield Advanced protects only the resources that you add.
Host: And credits are only for resources protected before the attack.
Host: CloudFront and ALB also need a rate-based rule that blocks.
[points What you can add | CloudFront and Route 53 hosted zones | Global Accelerator | Application and Classic Load Balancers | Elastic IPs: EC2 and Network Load Balancers]
Host: You can add CloudFront, Route 53 hosted zones and Global Accelerator.
Host: You can add Application and Classic Load Balancers.
Host: And Elastic IP addresses. That is how EC2 and NLBs are covered.
[points Layer 7, old and new | Older: automatic mitigation, a rule group of 150 WCUs | Since March 26, 2026: the Anti-DDoS managed rule group | Existing customers can keep the older one]
Host: One thing changed in 2026, for attacks at layer 7.
Host: The older feature is called automatic mitigation.
Host: It adds a rule group of 150 capacity units to your web ACL.
Host: Since March 26, 2026, a new WAF rule group is the default.
Host: It is called the Anti-DDoS managed rule group.
Host: Older exam questions may still describe the old feature.

## Firewall Manager
[flow One policy for every account | administrator account -> Firewall Manager policy -> every account in scope, new accounts too]
Host: Now imagine many accounts, and one set of rules.
Host: That is the job of Firewall Manager.
Host: You write a policy once, in an administrator account.
Host: It applies to the accounts in scope, and to new accounts automatically.
[points Firewall Manager | WAF rules and Shield Advanced | Security groups and network ACLs | Network Firewall and DNS Firewall | Needs: Organizations with all features | Needs: an administrator account, and AWS Config]
Host: A policy can carry WAF rules, or Shield Advanced.
Host: Or security groups, network ACLs, Network Firewall and DNS Firewall.
Host: It needs three things first.
Host: AWS Organizations, with all features turned on.
Host: A Firewall Manager administrator account.
Host: And AWS Config, in every member account.
Host: Don't mix it up with Network Firewall.
Host: Network Firewall filters the traffic in and out of a VPC.
Host: Firewall Manager only manages the policies.

## CloudFront access control
Short: Close the back door behind CloudFront | OAC for an S3 origin, a secret header for an ALB origin. | Đóng cửa sau phía sau CloudFront.
[points Nobody walks around the edge | S3 origin: origin access control, OAC | ALB origin: a secret header | Plus the CloudFront prefix list | Or an internal ALB with VPC origins]
Host: You have a WAF on CloudFront. Can someone walk around it?
Host: Yes, if they can reach the origin directly.
Host: So close the back door.
[flow S3 behind CloudFront | user -> CloudFront -> OAC signs the request -> private S3 bucket]
Host: If the origin is S3, use origin access control, or OAC.
Host: Then only your distribution can read the private bucket.
Host: OAC replaces the older OAI, and it supports SSE-KMS.
Host: One exception: an S3 website endpoint cannot use OAC.
[flow A public ALB behind CloudFront | user -> CloudFront adds a secret header -> ALB checks the header -> app]
Host: If the origin is a public load balancer, use a secret header.
Host: CloudFront adds the header to each request.
Host: The load balancer forwards only requests that have it.
Host: A direct call has no header, so it gets a 403.
Host: Treat that header like a password.
Host: You can also open the security group only to CloudFront's prefix list.
Host: Or make the load balancer internal, and use CloudFront VPC origins.
[points Who may see the content | Geographic restrictions: countries, whole distribution | Signed URL: one file | Signed cookies: many files, same URLs | S3 presigned URL: straight to S3]
Host: Next: who may see the content?
Host: Geographic restrictions allow or deny a list of countries.
Host: They cover the whole distribution.
Host: For one private file, use a signed URL.
Host: For many files, use signed cookies. The URLs don't change.
Host: An S3 presigned URL is something else.
Host: It goes straight to S3, for one object, and for a limited time.

## Worked example
[flow An online shop with member videos | users -> CloudFront with WAF -> public ALB, private S3 bucket]
Host: Now a worked example I wrote: an online shop with member videos.
Host: CloudFront goes in front of the load balancer and the bucket.
Host: So there is one public door.
Host: The web ACL on it holds the core rule set, and the SQL database group.
Host: A bot tries passwords on the login page.
Host: A rate-based rule blocks an IP above 100 requests in 300 seconds.
[points Close the back doors | S3: OAC | ALB: secret header and prefix list | Member videos: signed cookies | 50 accounts: Firewall Manager | Expert help: Shield Advanced, before an attack]
Host: The bucket uses OAC. The load balancer checks the secret header.
Host: Videos are many small files, so members get signed cookies.
Host: Later the company has 50 accounts. Firewall Manager keeps the rules the same.
Host: And management wants expert help during an attack.
Host: That is Shield Advanced, with the resources added before the attack.

## The traps
Short: Five SAA-C03 traps about edge security | WAF on an NLB, Shield Standard, GuardDuty and two more. | Năm bẫy SAA-C03 về bảo vệ biên.
[points Exam traps | WAF on a Network Load Balancer: not possible | "DDoS" alone: Shield Standard is already on | GuardDuty detects; WAF blocks | OAC is for S3, not for an ALB | WAF on CloudFront, but an open ALB: a back door]
Host: Now the traps.
Host: WAF on a Network Load Balancer? Not possible.
Host: The question only says DDoS? Shield Standard is already on.
Host: GuardDuty blocks the attack? No. GuardDuty detects, and WAF blocks.
Host: OAC for a load balancer? No. Use the header or the prefix list.
Host: WAF on CloudFront, but the load balancer is open? That is a back door.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | An API on a Network Load Balancer needs layer 7 filtering. What do you change?]
Host: Question one. An API on an NLB needs layer 7 filtering.
Host: Answer: CloudFront or an ALB in front, with WAF attached there.
[points Question 2 | One IP address sends thousands of requests to the login page. Which rule?]
Host: Question two. One IP sends thousands of requests to the login page.
Host: Answer: a rate-based rule in AWS WAF.
[points Question 3 | The company wants AWS experts during an attack, and credits for the extra cost.]
Host: Question three. AWS experts during an attack, and credits for the cost.
Host: Answer: Shield Advanced, with Business or Enterprise Support for the team.
[points Question 4 | Fifty accounts need the same WAF rules. New accounts must get them automatically.]
Host: Question four. Fifty accounts need the same WAF rules, and new ones too.
Host: Answer: Firewall Manager, with Organizations and AWS Config.
[points Question 5 | Users call the public ALB directly, to skip the WAF on CloudFront.]
Host: Question five. Users call the load balancer directly, to skip the WAF.
Host: Answer: a secret header from CloudFront, and the CloudFront prefix list.
[points Question 6 | Hundreds of HLS video files for members. The URLs must not change.]
Host: Question six. Hundreds of HLS video files, and the URLs must not change.
Host: Answer: CloudFront signed cookies.

## Recap
[points Recap | WAF: layer 7, on CloudFront or an ALB, not on an NLB | Shield Standard: free and always on | Shield Advanced: response team, credits, visibility | Firewall Manager: one policy, every account | OAC for S3, a secret header for an ALB]
Host: Let's recap.
Host: WAF filters web requests, on CloudFront or an ALB, never on an NLB.
Host: Shield Standard is free, and always on.
Host: Shield Advanced adds the response team, credits and visibility.
Host: Firewall Manager gives every account the same policy.
Host: And close the back door: OAC for S3, a secret header for a load balancer.
Host: Thanks for watching Study notes explained. See you next time.
