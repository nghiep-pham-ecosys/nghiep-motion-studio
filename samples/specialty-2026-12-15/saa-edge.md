# Lesson 2026-12-15: SAA-C03 lesson 8 — protecting the edge: AWS WAF, Shield, Firewall Manager and CloudFront access control

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domain "Design Secure Architectures", 30% of the
scored content. Task 1.2 names AWS Shield and AWS WAF.
https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html ·
https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03-domain1.html

The question of the lesson: **where is an attack from the internet stopped, by which service, and how do you make sure
nobody walks around that service?** Lesson 7 covered the private paths into AWS; this lesson covers the public door.

The AWS facts and figures below were checked against the AWS pages linked next to them on 2026-12-15. An exam question
may still use an older figure or an older feature; when they differ, answer by the idea of the question.

## Concept

### AWS WAF: a firewall for web requests

- AWS WAF inspects HTTP and HTTPS requests (layer 7). You write a **web ACL**, a list of rules, and associate it with
  a resource. The resource forwards each request to AWS WAF, and a rule can **allow**, **block**, **count**, or ask for
  a **CAPTCHA** or a silent browser **challenge**. The console now calls a web ACL a "protection pack".
  https://docs.aws.amazon.com/waf/latest/developerguide/how-aws-waf-works.html
- It protects: **CloudFront** distributions, **Application Load Balancers**, **API Gateway REST APIs**, **AppSync**
  GraphQL APIs, **Cognito** user pools, **App Runner** services, **Verified Access** instances, and a few newer types
  such as Amplify Hosting. A **Network Load Balancer** and a plain **EC2** instance are not on that list.
  https://docs.aws.amazon.com/waf/latest/developerguide/how-aws-waf-works-resources.html
- The web ACL lives in the Region of the resource. For CloudFront it is always **US East (N. Virginia)**. One resource
  has only one web ACL; one web ACL can protect many resources. (same page)
- Rules can look for **SQL injection** and **cross-site scripting (XSS)**, or match the **country** of the request.
  **AWS Managed Rules** are ready-made rule groups, for example the core rule set and the SQL database group.
  https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-sqli-match.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-xss-match.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-geo-match.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-list.html
- A **rate-based rule** counts requests, for example per IP address, over an evaluation window of **60, 120, 300 or
  600 seconds**. The default is **300**. The lowest limit is **10** requests. Over the limit, the rule's action applies.
  It is not a precise limiter: AWS WAF works near the limit, not exactly at it.
  https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-high-level-settings.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-caveats.html

Layer 7 filtering in front of a Network Load Balancer → put **CloudFront** or an **Application Load Balancer** in the
path, and attach AWS WAF there.

### AWS Shield: protection against DDoS

- A DDoS attack floods a target with traffic from many compromised systems. Shield looks at three layers: network
  (layer 3), transport (layer 4, for example a TCP SYN flood) and application (layer 7, for example a flood of web
  requests). https://docs.aws.amazon.com/waf/latest/developerguide/ddos-overview.html
- **Shield Standard** is automatic and has no extra charge for every AWS customer. It defends against the most common
  network and transport layer attacks. https://docs.aws.amazon.com/waf/latest/developerguide/ddos-standard-summary.html
- **Shield Advanced** is a paid subscription: one monthly fee for all accounts under one consolidated bill, plus usage
  fees for data transferred out. https://docs.aws.amazon.com/waf/latest/developerguide/ddos-advanced-summary-deciding.html
- It protects **CloudFront**, **Route 53** hosted zones, **Global Accelerator** standard accelerators, **Elastic IP**
  addresses (and the EC2 instances or Network Load Balancers behind them), **Application Load Balancers** and
  **Classic Load Balancers**. Only the resources you add are protected; it does not protect the others by itself.
  https://docs.aws.amazon.com/waf/latest/developerguide/ddos-protections-by-resource-type.html
- What the fee buys: the **Shield Response Team (SRT)** at any time during an attack; **real-time metrics and reports**
  on attacks; **cost protection** as service credits for attack-driven scaling; and the standard **AWS WAF fees** for the
  protected resources, up to **1,500 WCUs** per web ACL. To use the SRT you also need the **Business or Enterprise
  Support** plan. https://docs.aws.amazon.com/waf/latest/developerguide/ddos-advanced-summary-capabilities.html
- Credits can be spent only on Shield Advanced usage, and they have conditions: the resource was protected **before** the attack, and a protected CloudFront distribution or
  ALB had a web ACL with a **rate-based rule in Block mode**.
  https://docs.aws.amazon.com/waf/latest/developerguide/ddos-request-service-credit.html
- Layer 7 attacks: the older **automatic mitigation** adds a rule group of **150 WCUs** to your web ACL. Since
  **March 26, 2026** the **Anti-DDoS managed rule group** of AWS WAF is the default solution and replaces it; existing
  customers can keep the older one. https://docs.aws.amazon.com/waf/latest/developerguide/ddos-automatic-app-layer-response.html

"DDoS" alone in a question → Shield Standard is already there. Response team, cost protection or detailed visibility →
**Shield Advanced**.

### Firewall Manager: one policy for the whole organization

- **AWS Firewall Manager** applies protections across accounts and resources from one place: AWS WAF, Shield Advanced,
  VPC security groups and network ACLs, Network Firewall, and Route 53 Resolver DNS Firewall. **New accounts** and new
  resources in scope get the policy automatically. https://docs.aws.amazon.com/waf/latest/developerguide/fms-chapter.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/working-with-policies.html
- It needs three things: **AWS Organizations with all features**, a **Firewall Manager administrator account**, and
  **AWS Config** in every member account, in each Region with resources to protect.
  https://docs.aws.amazon.com/waf/latest/developerguide/join-aws-orgs.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/fms-prereq.html ·
  https://docs.aws.amazon.com/waf/latest/developerguide/enable-config.html
- **AWS Network Firewall** is a different service: a managed firewall and intrusion prevention service for traffic in
  and out of your **VPC**. https://docs.aws.amazon.com/network-firewall/latest/developerguide/what-is-aws-network-firewall.html

### CloudFront: nobody walks around the edge

- **S3 origin → origin access control (OAC)**: only your distribution can read the private bucket. OAC replaces the
  older OAI and supports **SSE-KMS**. An S3 **website endpoint** cannot use OAC; it is a custom origin.
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html
- **Internet-facing ALB origin → a secret custom header**: CloudFront adds the header, and the load balancer forwards
  only requests that have it; everything else gets a 403. Treat the header like a password. You can also limit the
  security group to the **CloudFront managed prefix list**. A third way: an **internal** ALB in a private subnet, with
  CloudFront **VPC origins**.
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/restrict-access-to-load-balancer.html ·
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/LocationsOfEdgeServers.html
- **Countries**: CloudFront **geographic restrictions** allow or deny a list of countries for the **whole
  distribution**. An AWS WAF geo match rule does it as one rule among others.
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/georestrictions.html
- **Private content**: a **signed URL** for one file; **signed cookies** for many files, or when the URLs must not
  change. Sign with a **trusted key group**.
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-choosing-signed-urls-cookies.html ·
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-trusted-signers.html
- An **S3 presigned URL** goes straight to S3, not through CloudFront. It gives time-limited access to one object for
  one HTTP method, with the permissions of the person or role that created it.
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html

| You need | Choose |
| --- | --- |
| Block SQL injection, XSS or a request flood | **AWS WAF** |
| Basic DDoS protection | **Shield Standard**, already on |
| A response team and credits for attack costs | **Shield Advanced** |
| The same WAF rules in every account, new ones too | **Firewall Manager** |
| Filter traffic in and out of a VPC | **Network Firewall** |
| A private S3 bucket behind CloudFront | **OAC** |
| One private file / many private files | **signed URL** / **signed cookies** |

## Worked example

A self-written example: an online shop with a members' video area. All its numbers are invented.

1. The shop runs on an internet-facing ALB. Images and videos sit in a private S3 bucket. **CloudFront** goes in front
   of both, so there is one public door.
2. A **web ACL** on the CloudFront distribution holds the core rule set and the SQL database rule group.
3. A bot tries passwords on the login page. A **rate-based rule** limited to the login path blocks an IP address above
   100 requests in 300 seconds.
4. The S3 origin uses **OAC**, so the bucket answers only to the distribution.
5. The ALB forwards only requests with the **secret header**, and its security group allows only the **CloudFront
   prefix list**. A direct call to the ALB fails.
6. Members watch HLS videos, which are many small files: **signed cookies**.
7. The company grows to 50 accounts. **Firewall Manager** gives every account the same WAF policy.
8. Management wants expert help during an attack: **Shield Advanced**, with the resources added before any attack.

## Edge cases

- "Attach AWS WAF to the Network Load Balancer" → not possible. Use CloudFront or an ALB.
- "We need DDoS protection, so buy Shield Advanced" → Shield Standard already covers the common attacks for free.
- "GuardDuty blocks the attack" → GuardDuty **detects** threats. AWS WAF **blocks** web requests.
  https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html
- "OAC for an ALB" → the S3 page is about S3 origins. For an ALB, use the secret header, the prefix list or VPC origins.
- A WAF on CloudFront does not help when users can call the **ALB directly**.
- Shield Advanced is on, but the resource was never added → that resource is not protected.
- Different country rules for different parts of one site → geographic restrictions cover the whole distribution; use
  an AWS WAF rule or separate distributions.

## Quiz

1. A shop behind an Application Load Balancer is hit by SQL injection. Where do you block it, and with what?
   Answer: AWS WAF: a web ACL on the load balancer, with the SQL database managed rule group.
2. An API on a Network Load Balancer needs layer 7 filtering. What do you change?
   Answer: Put CloudFront or an Application Load Balancer in front, and attach AWS WAF there.
3. One IP address sends thousands of requests to the login page. Which rule?
   Answer: A rate-based rule in AWS WAF.
4. A company wants AWS experts to help during a DDoS attack, and credits for the extra cost. What do you choose?
   Answer: Shield Advanced. The response team also needs Business or Enterprise Support.
5. Fifty accounts must have the same WAF rules, and new accounts must get them automatically.
   Answer: Firewall Manager, with AWS Organizations (all features) and AWS Config.
6. A private S3 bucket is served through CloudFront, and nobody may read it directly.
   Answer: Origin access control, and a bucket policy that allows only the distribution.
7. Users call the public load balancer directly, to skip the WAF on CloudFront.
   Answer: A secret header that CloudFront adds, and the CloudFront managed prefix list in the security group.
8. A members' area has hundreds of HLS video files, and the URLs must not change.
   Answer: CloudFront signed cookies.
