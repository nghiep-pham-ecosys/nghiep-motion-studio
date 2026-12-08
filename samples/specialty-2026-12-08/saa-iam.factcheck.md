# Fact check: AWS IAM explained: identities, policies and how a request is decided

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-08)
Date: 2026-12-08
Narration: 868c4b13d8ec

Source: the study lesson saa-iam.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-08): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The lesson file is an English
copy of the study-book section (lesson 5, IAM), with nothing personal; every AWS figure in it was checked on
2026-12-08 against these public AWS pages:

- Exam domain weight (Design Secure Architectures 30 %, the largest of four):
  https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html
- Shared responsibility (security of / in the cloud; EC2 guest OS updates and security patches are the customer's):
  https://aws.amazon.com/compliance/shared-responsibility-model/
- RDS maintains the underlying OS and the database engine version in the weekly maintenance window (not on the page
  the study book names, which does not mention RDS):
  https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html
- Quotas (managed policy 6,144; inline 2,048 / 5,120 / 10,240; managed policies per role 20 up to 25, per user 10 up
  to 20; trust policy 2,048 up to 8,192; session 900 s to the role maximum of 1-12 hours, one hour without
  DurationSeconds; session policy 10 ARNs and 2,048 characters; external ID 2-1,224 characters):
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html
- Roles (no long-term credentials; trust and permissions policy; no wildcard as part of an ARN in the trust policy
  principal; role chaining at most one hour, more than one hour fails):
  https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html
- Groups (cannot be nested; cannot be a principal): https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html
- Evaluation (implicit deny except the root user; explicit deny wins; SCP, RCP, boundary and session policy must
  allow; same account: identity or resource policy; cross-account: both evaluations must allow):
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html,
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html,
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html
- iam:PassRole to hand a role to a service: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html
- MFA condition (Deny with BoolIfExists aws:MultiFactorAuthPresent false):
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
- Identity Center with an external IdP through SAML 2.0 and SCIM:
  https://docs.aws.amazon.com/singlesignon/latest/userguide/manage-your-identity-source-idp.html

Not checked today and kept only as exam practice without a figure: the RCP data-perimeter use, ABAC with
aws:PrincipalTag / aws:ResourceTag, and Cognito for application users. The worked example and the quiz are
self-written scenarios (300 employees, 20 accounts, 14,400 seconds). The lines marked "by hand" hold numbers the
voice says in words (the number guard does not see them) or a number the guard matched to a line with another
meaning.

- [x] "This is lesson 5 of my notes: IAM." (intro-6) - source: 5 at saa-iam.md:1
- [x] "That domain is 30% of the scored content, the largest of the four." (intro-8) - source: 30 at saa-iam.md:3
- [x] "2 to 1,224 characters" (roles-and-sts card) - source: 2 at saa-iam.md:99, 1224 at saa-iam.md:99
- [x] "An external ID is 2 to 1,224 characters long." (roles-and-sts-14) - source: 2 at saa-iam.md:99, 1224 at saa-iam.md:99
- [x] "It connects an external IdP through SAML 2.0 and SCIM." (roles-and-sts-19) - source: 2.0 at saa-iam.md:132
- [x] "Customer managed policy: 6,144 characters" (the-numbers card) - source: 6144 at saa-iam.md:111
- [x] "Inline policies: user 2,048, group 5,120, role 10,240" (the-numbers card) - source: 2048 at saa-iam.md:112, 5120 at saa-iam.md:112, 10240 at saa-iam.md:112
- [x] "A customer managed policy holds at most 6,144 characters." (the-numbers-2) - source: 6144 at saa-iam.md:111
- [x] "All inline policies together: 2,048 for a user, 5,120 for a group." (the-numbers-3) - source: 2048 at saa-iam.md:112, 5120 at saa-iam.md:112
- [x] "And 10,240 for a role." (the-numbers-4) - source: 10240 at saa-iam.md:112
- [x] "Managed policies per role: 20, up to 25" (the-numbers card) - source: 20 at saa-iam.md:113, 25 at saa-iam.md:113
- [x] "Managed policies per user: 10, up to 20" (the-numbers card) - source: 10 at saa-iam.md:114, 20 at saa-iam.md:114
- [x] "Role trust policy: 2,048, up to 8,192 characters" (the-numbers card) - source: 2048 at saa-iam.md:115, 8192 at saa-iam.md:115
- [x] "20 by default, and up to 25 on request." (the-numbers-7) - source: 20 at saa-iam.md:113, 25 at saa-iam.md:113
- [x] "A user takes 10 by default, and up to 20." (the-numbers-8) - source: 10 at saa-iam.md:114, 20 at saa-iam.md:114
- [x] "A role trust policy is 2,048 characters by default, up to 8,192." (the-numbers-9) - source: 2048 at saa-iam.md:115, 8192 at saa-iam.md:115
- [x] "From 900 seconds (15 minutes) to the role's maximum" (the-numbers card) - source: 900 at saa-iam.md:116, 15 at saa-iam.md:116
- [x] "The maximum: 1 to 12 hours" (the-numbers card) - source: 1 at saa-iam.md:116, 12 at saa-iam.md:116
- [x] "Session policy: 10 ARNs, 2,048 characters" (the-numbers card) - source: 10 at saa-iam.md:117, 2048 at saa-iam.md:117
- [x] "You can ask for 900 seconds, that is 15 minutes, up to the role's maximum." (the-numbers-11) - source: 900 at saa-iam.md:116, 15 at saa-iam.md:116
- [x] "The maximum can be set from 1 to 12 hours." (the-numbers-12) - source: 1 at saa-iam.md:116, 12 at saa-iam.md:116
- [x] "A session policy takes at most 10 managed policy ARNs, and 2,048 characters." (the-numbers-15) - source: 10 at saa-iam.md:117, 2048 at saa-iam.md:117
- [x] "20 accounts in AWS Organizations" (worked-example panel) - source: 20 at saa-iam.md:122
- [x] "A small analytics company with 20 accounts." (worked-example-2) - source: 20 at saa-iam.md:122
- [x] "Question 1. An app on EC2 reads S3 with keys in a config file." (quiz-3) - source: 1 at saa-iam.md:155
- [x] "Question 2. New Lambda roles must never exceed approved permissions." (quiz-6) - source: 2 at saa-iam.md:157
- [x] "Question 3. A bucket policy allows account B, but B gets AccessDenied." (quiz-8) - source: 3 at saa-iam.md:160
- [x] "Question 4. A SaaS vendor needs read access to your account." (quiz-10) - source: 4 at saa-iam.md:163
- [x] "Question 5. 300 employees, 20 accounts, a SAML IdP, no IAM users." (quiz-12) - source: 5 at saa-iam.md:165, 300 at saa-iam.md:165, 20 at saa-iam.md:165
- [x] "Question 6. Terminating EC2 instances must require MFA." (quiz-14) - source: 6 at saa-iam.md:134
- [x] "Question 7. A chained role asks for 14,400 seconds and fails." (quiz-16) - source: 7 at saa-iam.md:169, 14400 at saa-iam.md:169
- [x] "Ask for 3,600 seconds or less." (quiz-19) - source: 3600 at saa-iam.md:171
- [x] "Question 8. Self-managed MySQL moves from EC2 to RDS." (quiz-20) - source: 8 at saa-iam.md:173
- [x] "Question 9. Each new project touches only its own resources." (quiz-23) - source: 9 at saa-iam.md:175
- [x] "Question 10." (quiz-25) - source: 10 at saa-iam.md:114
- [x] By hand: "the largest of the four" domains (30, 26, 24 and 20 %) - source: https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html
- [x] By hand: without DurationSeconds the session lasts one hour - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html (Role session duration)
- [x] By hand: a chained role session lasts at most one hour, whatever each role allows; asking for more fails - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html (Role chaining)
- [x] By hand: "Question 1" to "Question 10" are quiz numbers, not figures (the guard matched them to other lines) - source: saa-iam.md (Quiz)
- [x] By hand: "SAML 2.0" is the protocol version - source: https://docs.aws.amazon.com/singlesignon/latest/userguide/manage-your-identity-source-idp.html
- [x] By hand: on RDS, AWS maintains the operating system and the engine in the weekly maintenance window - source: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html
- [x] By hand: groups cannot be nested and cannot be a principal in a policy - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html
- [x] By hand: every request starts denied, except the root user; an explicit Deny wins over every Allow - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html
- [x] By hand: cross-account requests need an Allow on both sides; AWS evaluates both accounts - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html
- [x] By hand: without iam:PassRole a user cannot hand a role to EC2 - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html
- [x] By hand: Deny with BoolIfExists aws:MultiFactorAuthPresent false requires MFA - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
