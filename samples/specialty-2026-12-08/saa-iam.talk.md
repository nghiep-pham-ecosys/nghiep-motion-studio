<!-- Talk file of the specialty explainer for the study lesson saa-iam.md (next to this file). -->
<!-- Build: just explainer samples/specialty-2026-12-08/saa-iam.md --talk samples/specialty-2026-12-08/saa-iam.talk.md -->
Title: AWS IAM explained: identities, policies and how a request is decided
Job: en-2026-12-08-saa-iam-explainer

## Intro {classroom}
Lan: Hello, and welcome to Study notes explained. I'm Lan.
Minh: And I'm Minh. I'm studying for the AWS Solutions Architect Associate exam.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[points Today | Who secures what | Four kinds of identity | Policy types | Three rules that decide a request | Roles, STS and the numbers, a worked example, the traps and a quiz]
Minh: This is lesson 5 of my notes: IAM.
Lan: It opens the domain "Design Secure Architectures".
Lan: That domain is 30% of the scored content, the largest of the four.

## The question {cafe}
[still]
Lan: Minh, an application calls AWS. How does AWS decide if the call is allowed?
Minh: It checks the access key, I guess.
Lan: The key says who is calling. The policies decide what that caller may do.
Lan: So two questions today. Is this request allowed?
Lan: And how do you grant access without long-term access keys?

## Who secures what {desk}
[points Shared responsibility | **AWS:** security of the cloud | **You:** security in the cloud | Where the line sits depends on the service]
Lan: First, the shared responsibility model.
Lan: AWS is responsible for security of the cloud.
Lan: That is the infrastructure that runs every AWS service.
Minh: And I am responsible for security in the cloud.
Lan: Right. And what that covers depends on the services you choose.
[card Who patches the operating system? | **EC2:** you, guest OS updates and security patches | **RDS:** AWS, OS and engine | In the maintenance window you choose | Data, encryption, IAM: always you]
Minh: So who patches the operating system?
Lan: On EC2, you manage the guest operating system, with its security patches.
Lan: On RDS, AWS maintains the operating system and the database engine.
Minh: When?
Lan: During the weekly maintenance window of the DB instance.
Minh: But data, encryption and IAM permissions are always mine.

## Four kinds of identity {classroom}
[points Four kinds of identity | **Root user:** e-mail and password, MFA, no access keys | **IAM user:** long-term credentials | **IAM group:** users who share policies | **IAM role:** temporary credentials from STS]
Lan: There are four kinds of identity to know.
Lan: The root user signs in with an e-mail and a password.
Minh: And I should not use it every day.
Lan: Right. Turn on MFA, delete its access keys, and keep it for the few tasks that need it.
Lan: An IAM user has long-term credentials: a password or access keys.
Minh: When do I still need one?
Lan: Only in the cases identity federation cannot cover.
Lan: People should sign in through IAM Identity Center instead.
Minh: And a group?
Lan: A group collects users who share the same policies.
Lan: Two exam facts. Groups cannot be nested. And a group cannot be a principal in a policy.
Minh: And a role?
Lan: A role has no long-term credentials. It gives temporary ones, from STS.
Lan: Workloads use roles: an instance profile on EC2, an execution role for Lambda.

## Policy types {desk}
[points Policies that grant | **Identity-based:** on a user, group or role | **Resource-based:** on a bucket, key, queue, topic, function or secret | A resource policy can name another account]
Lan: Now the policy types. Two of them grant access.
Lan: An identity-based policy sits on a user, a group or a role.
Lan: A resource-based policy sits on the resource itself.
Lan: For example an S3 bucket, a KMS key, or a queue.
Minh: And it can name another account as the principal.
Lan: Yes. That gives cross-account access without assuming a role.
[points Policies that only limit | **Permissions boundary:** a ceiling for a user or role | **SCP:** limits principals in an organization | **RCP:** limits resources in an organization | **Session policy:** a ceiling for one session]
Lan: Four more policy types never grant anything. They only limit.
Lan: A permissions boundary sets a ceiling for a user or a role.
Minh: So developers can create roles that never pass the ceiling.
Lan: An SCP limits the principals of the accounts in an organization.
Lan: An RCP limits the resources. That builds a data perimeter.
Minh: And a session policy narrows a shared role for one session.

## How a request is decided {classroom}
[flow How AWS decides a request | Start: implicit deny -> Any explicit Deny? -> Every guardrail allows? -> A real Allow? -> Allowed]
Lan: Here are the three rules that decide every request.
Lan: First, every request starts denied. That is an implicit deny.
Minh: Except for the root user of the account.
Lan: Right. Second, an explicit Deny in any policy wins over every Allow.
Lan: Third, every guardrail must allow the action.
Lan: SCP, RCP, permissions boundary and session policy.
Minh: And then?
Lan: There must also be a real Allow.
[card Same account or cross-account | **Same account:** an Allow in the identity policy or the resource policy | **Cross-account:** an Allow on both sides | AWS evaluates both accounts]
Lan: In the same account, one Allow is enough.
Lan: Either in the identity policy, or in the resource policy.
Minh: And across accounts?
Lan: Both sides must allow it. AWS evaluates both accounts.
Lan: The request is allowed only if both evaluations allow it.

## Three more tools {desk}
[points Three tools exam questions like | **Conditions:** MFA, source IP, Region, organization ID | **ABAC:** compare a principal tag with a resource tag | **iam:PassRole:** hand a role to a service]
Minh: What else shows up in exam questions?
Lan: Conditions. For example, aws:MultiFactorAuthPresent requires MFA.
Lan: Others check the source IP, the Region, or the organization ID.
Minh: And ABAC?
Lan: Attribute-based access control. It compares tags.
Lan: The project tag of the caller must match the project tag of the resource.
Minh: So a new project needs no new policy.
Lan: Exactly. And the third tool is iam:PassRole.
Lan: You need it to hand a role to a service, like launching EC2 with a role.
Minh: Without it, the launch fails, even with ec2:RunInstances allowed.

## Roles and STS {cafe}
[points A role has two policies | **Trust policy:** who may assume it | **Permissions policy:** what the session may do | No wildcard as part of an ARN in the trust principal]
Lan: A role has two policies.
Lan: The trust policy says who may assume it.
Lan: The permissions policy says what the session may do.
Minh: Can the trust policy use a wildcard?
Lan: Not as part of an ARN in its principal.
Lan: Assuming a role returns an access key, a secret key and a session token.
Minh: And they expire on their own, so there is nothing to rotate.
[flow Cross-account role | Caller account: allow sts:AssumeRole -> Resource account: role trusts the caller -> Temporary credentials -> Access the resource]
Lan: For cross-account access, create the role in the account that owns the resource.
Lan: It trusts the other account. And the caller must be allowed sts:AssumeRole.
[card A SaaS vendor in your account | A cross-account role that trusts the vendor | Require an external ID | It stops the confused deputy problem | 2 to 1,224 characters]
Minh: What if a SaaS vendor needs access?
Lan: The same cross-account role, plus an external ID in the trust policy.
Lan: It stops the confused deputy problem. An external ID is 2 to 1,224 characters long.
Lan: It is not a secret password. It proves the vendor acts for the right customer.
Minh: And for employees with many accounts?
Lan: IAM Identity Center. It connects an external IdP through SAML 2.0 and SCIM.
Minh: And the end users of my application?
Lan: Those go to Cognito.

## The numbers {desk}
[card Policy sizes | Customer managed policy: 6,144 characters | Inline policies: user 2,048, group 5,120, role 10,240 | White space is not counted]
Minh: Which numbers should I know?
Lan: A customer managed policy holds at most 6,144 characters.
Lan: All inline policies together: 2,048 for a user, 5,120 for a group.
Lan: And 10,240 for a role. White space is not counted.
[card Attachments and trust | Managed policies per role: 20, up to 25 | Managed policies per user: 10, up to 20 | Role trust policy: 2,048, up to 8,192 characters]
Minh: How many managed policies can a role carry?
Lan: 20 by default, and up to 25 on request.
Lan: A user takes 10 by default, and up to 20.
Lan: A role trust policy is 2,048 characters by default, up to 8,192.
[card Sessions | From 900 seconds (15 minutes) to the role's maximum | The maximum: 1 to 12 hours | No DurationSeconds: one hour | Session policy: 10 ARNs, 2,048 characters | Role chaining: at most one hour]
Minh: And how long does a role session last?
Lan: You can ask for 900 seconds, that is 15 minutes, up to the role's maximum.
Lan: The maximum can be set from 1 to 12 hours.
Minh: And if I don't ask?
Lan: Without DurationSeconds, the session lasts one hour.
Lan: A session policy takes at most 10 managed policy ARNs, and 2,048 characters.
Minh: And role chaining?
Lan: A chained session lasts at most one hour, whatever each role allows.
Lan: Ask for more, and the call fails.

## Worked example {classroom}
[points A small analytics company | 20 accounts in AWS Organizations | A partner account reads a bucket | A SaaS vendor needs read access | An SCP blocks unused Regions]
Lan: Let's put it together. A small analytics company with 20 accounts.
Lan: A partner account needs to read the raw data bucket.
Minh: The bucket policy names the partner. The partner's identity policy allows the read.
Lan: Both sides allow. A SaaS monitoring vendor needs read access.
Minh: A cross-account role with an external ID, and read-only actions.
Lan: And an SCP blocks the Regions the company does not use.

## The traps {exam}
[card Exam traps | A boundary or SCP that allows s3:* grants **nothing** | Bucket Allow + identity Deny: **denied** | Cross-account, bucket policy only: **AccessDenied** | A group is **not a principal** | Cognito for app users, Identity Center for employees]
Lan: Now the traps.
Lan: A permissions boundary or an SCP that allows s3:* grants access to nobody.
Minh: A policy that grants access is still needed.
Lan: An Allow in a bucket policy plus an explicit Deny in the identity policy?
Minh: Denied. A Deny always wins.
Lan: Cross-account, and only the bucket policy allows it?
Minh: Still AccessDenied. The caller's identity policy must allow it too.
Lan: A bucket policy cannot name a group. A group is not a principal.
Minh: And Cognito is for app users. Identity Center is for employees.

## Quiz {exam}
Lan: Now a quiz. Answer aloud in the pause, then listen to Minh.
Lan: Question 1. An app on EC2 reads S3 with keys in a config file. [pause 8]
Minh: An IAM role through an instance profile. Delete the keys.
Lan: Question 2. New Lambda roles must never exceed approved permissions. [pause 8]
Minh: A permissions boundary on every new role.
Lan: Question 3. A bucket policy allows account B, but B gets AccessDenied. [pause 8]
Minh: The user's identity policy in B must allow it too.
Lan: Question 4. A SaaS vendor needs read access to your account. [pause 8]
Minh: A cross-account role with an external ID, read-only.
Lan: Question 5. 300 employees, 20 accounts, a SAML IdP, no IAM users. [pause 8]
Minh: IAM Identity Center, connected to the IdP, with permission sets.
Lan: Question 6. Terminating EC2 instances must require MFA. [pause 8]
Minh: A Deny with BoolIfExists aws:MultiFactorAuthPresent equal to false.
Lan: Question 7. A chained role asks for 14,400 seconds and fails. Why? [pause 8]
Minh: Chaining caps the session at one hour. Ask for 3,600 seconds or less.
Lan: Question 8. Self-managed MySQL moves from EC2 to RDS. Who patches? [pause 8]
Minh: AWS, in the maintenance window you choose.
Lan: Question 9. Each new project touches only its own resources. [pause 8]
Minh: ABAC: compare the principal's project tag with the resource's.
Lan: Question 10. RunInstances is allowed, but a launch with a role fails. [pause 8]
Minh: iam:PassRole for that role.

## Recap {classroom}
[card Recap | AWS secures the cloud, you secure what is in it | People: Identity Center; workloads: roles | Start denied, a Deny wins, guardrails only limit | Cross-account: an Allow on both sides | Chained sessions: at most one hour]
Lan: Let's recap. AWS secures the cloud. You secure what you put in it.
Minh: People sign in through Identity Center. Workloads use roles.
Lan: Every request starts denied, and an explicit Deny always wins.
Minh: Guardrails only limit, and cross-account access needs an Allow on both sides.
Minh: Thanks, Lan. I'm ready for the practice questions.
Lan: Thanks for watching. See you in the next lesson.
