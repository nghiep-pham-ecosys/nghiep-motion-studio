# Lesson 2026-12-08: SAA-C03 lesson 5 — IAM: identities, policies and how AWS decides a request

Track: AWS Certified Solutions Architect – Associate (SAA-C03), exam domain "Design Secure Architectures", 30% of the
scored content, the largest of the four domains.
https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html

The question of the lesson: **is this request allowed, and how do you grant access without long-term access keys?**
An exam question describes who calls (a person, an application, another account, a vendor) and what must or must not
happen; you pick the identity, the policy type and the condition that make it so.

The AWS figures below were checked against the AWS pages linked next to them on 2026-12-08. An exam question may
still use an older figure; when the numbers in a question differ from the AWS page, answer by the idea of the
question.

## Concept

### Who secures what: the shared responsibility model

AWS is responsible for security **of** the cloud: the infrastructure that runs every AWS service. You are responsible
for security **in** the cloud, and what that covers depends on the services you choose.
https://aws.amazon.com/compliance/shared-responsibility-model/

| Layer | EC2 | RDS | Lambda, Fargate |
| --- | --- | --- | --- |
| Hardware, hypervisor | AWS | AWS | AWS |
| Guest operating system patches | **you** | AWS | AWS |
| Database engine patches | you (a database you installed) | AWS, in the maintenance window you choose | — |
| Security groups | you | you | you (when it runs in a VPC) |
| Data, encryption, IAM permissions | you | you | you |

- On EC2 you manage the guest operating system, including updates and security patches.
  https://aws.amazon.com/compliance/shared-responsibility-model/
- On RDS, Amazon RDS maintains the underlying operating system and the database engine version, during the weekly
  maintenance window of the DB instance. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_UpgradeDBInstance.Maintenance.html

AWS secures **the cloud**; you secure **what you put in it**. On EC2 you patch the OS; on RDS, AWS does.

### Four kinds of identity

| Identity | Credentials | Use it for | Remember for the exam |
| --- | --- | --- | --- |
| **Root user** | e-mail and password | the few tasks that need the root user | turn on MFA, delete root access keys, never use it day to day |
| **IAM user** | long-term (password, access keys) | the cases identity federation cannot cover | people should sign in through **IAM Identity Center** |
| **IAM group** | none | users who share the same policies | groups **cannot be nested** and **cannot be a principal** in a policy |
| **IAM role** | **temporary** (from STS) | workloads (EC2, Lambda, an ECS task) and people who assume it | instance profile, execution role, task role; never keys in code |

Sources: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html (a role has no long-term credentials; IAM
users only for cases federation does not support) and https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html
(groups contain only users, and a group cannot be a principal).

People sign in through **Identity Center**; workloads use **roles**; nobody shares credentials.

### Policy types

| Policy type | Attached to | Grants access? | Used in the exam for |
| --- | --- | --- | --- |
| Identity-based | user, group, role | **yes** | what a user or role may do |
| Resource-based | an S3 bucket, a KMS key, an SQS queue, an SNS topic, a Lambda function, a secret | **yes** (can name another account as `Principal`) | cross-account access without assuming a role |
| Permissions boundary | a user or a role | **no**, it only sets a ceiling | let developers create roles that never exceed a ceiling |
| SCP | the root, an OU or an account of an organization | **no**, it limits principals | block Regions or services across many accounts |
| RCP | the root, an OU or an account of an organization | **no**, it limits resources | a data perimeter: only principals of the organization reach S3, KMS, SQS |
| Session policy | one assumed-role session | **no**, it only sets a ceiling | narrow a shared role for one session |

### Three rules that decide a request

1. Every request starts **denied** (an implicit deny). The root user of the account is the exception.
2. An **explicit Deny** in any policy wins over every Allow.
3. Every guardrail (SCP, RCP, permissions boundary, session policy) must allow the action, **and** there must be a
   real Allow: in the same account an Allow in the identity policy **or** the resource policy is enough; **across
   accounts both sides** must allow it.

Sources: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html,
https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html and
https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html

Three more tools that exam questions like:

- **Conditions**: `aws:MultiFactorAuthPresent` (require MFA), `aws:SourceIp`, `aws:SourceVpce`, `aws:RequestedRegion`,
  `aws:PrincipalOrgID`, `aws:SecureTransport`.
- **ABAC**: compare tags, for example `aws:PrincipalTag/project` with `aws:ResourceTag/project`; a new project needs
  no new policy.
- **`iam:PassRole`**: needed to hand a role to a service (launch an EC2 instance with a role). Without it the launch
  fails even when `ec2:RunInstances` is allowed.
  https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html

Everything starts **denied**, an explicit **Deny always wins**, guardrails **only limit**, and cross-account access
needs an Allow **on both sides**.

### Roles and STS

- A role has **two** policies: a **trust policy** (who may assume it) and a **permissions policy** (what the session
  may do). A trust policy cannot use a wildcard `*` as part of an ARN in its `Principal`.
  https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html
- Assuming a role returns temporary credentials (an access key, a secret key and a session token). They expire on
  their own, so there is nothing to rotate.
- Cross-account: create the role in the account that **owns the resource** and trust the other account; the caller
  must also be allowed `sts:AssumeRole`.
- A third party (a SaaS vendor) that assumes a role in your account: require an **external ID** in the trust policy,
  against the **confused deputy** problem. An external ID is 2 to 1,224 characters long.
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html
- Employees, many accounts, one sign-in → **IAM Identity Center** (its own directory, Active Directory, or an external
  IdP through SAML 2.0 and SCIM). https://docs.aws.amazon.com/singlesignon/latest/userguide/manage-your-identity-source-idp.html
  End users of an application → **Cognito**.

### Numbers

All from https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html, except role chaining.

| Limit | Value |
| --- | --- |
| Customer managed policy | at most **6,144** characters each (white space not counted) |
| All inline policies together | user **2,048**, group **5,120**, role **10,240** characters |
| Managed policies attached to a role | **20** by default, up to **25** on request |
| Managed policies attached to a user | **10** by default, up to **20** on request |
| Role trust policy length | **2,048** characters by default, up to **8,192** on request |
| Role session | ask for **900 seconds (15 minutes)** up to the role's maximum, which can be set from **1 to 12 hours**; without `DurationSeconds`, **one hour** |
| Session policy | at most **10** managed policy ARNs; the JSON policy and the ARNs together at most **2,048** characters |
| Role chaining | a session of at most **one hour**, whatever the maximum of each role; asking for more than one hour fails. https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html |

## Worked example

A self-written example: a small analytics company with 20 accounts in AWS Organizations.

1. A reporting application runs on EC2 and reads one S3 bucket. It gets an **IAM role through an instance profile**;
   no access keys sit in its configuration.
2. Developers create roles for their Lambda functions. Every role they create must carry a **permissions boundary**,
   so no new role exceeds the approved permissions.
3. The bucket of raw data lives in a data account. A partner account needs to read it. The **bucket policy** names
   the partner account, and the partner's **identity policy** allows `s3:GetObject` on that bucket: both sides allow.
4. A SaaS monitoring vendor needs read access. The company creates a **cross-account role** that trusts the vendor's
   account, requires an **external ID**, and allows read-only actions.
5. 300 employees already sign in to an external IdP. **IAM Identity Center** connects to it with SAML 2.0 and SCIM,
   and permission sets give each team access to its accounts. No IAM users are created.
6. Terminating EC2 instances must require MFA. A **Deny** statement on `ec2:TerminateInstances` uses the condition
   `BoolIfExists` `aws:MultiFactorAuthPresent` = `false`.
   https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
7. An **SCP** on the organization blocks the Regions the company does not use.

## Edge cases

- "A permissions boundary (or an SCP) allows `s3:*`" grants S3 access to **nobody**. A policy that grants access is
  still needed.
- An Allow in a bucket policy plus an explicit Deny in the identity policy → **denied**.
- Cross-account access with only the bucket policy allowing it → still **AccessDenied**: the caller's identity policy
  must allow it too.
- A bucket policy **cannot name a group**: a group is not a principal.
- **Cognito** is for users of an application; **Identity Center** is for employees. Mixing them up is a classic wrong
  answer.
- "Who patches the database OS on RDS?" → **AWS**. On EC2 → **you**.
- A script that chains roles and asks for a 4-hour session → **fails**: a chained session lasts at most one hour.
- An external ID is **not a secret password**: it proves the vendor acts for the right customer.

## Quiz

1. An application on EC2 reads an S3 bucket with access keys stored in a config file. What should you change?
   Answer: Give the instance an IAM role through an instance profile, and delete the keys from the file.
2. Developers must create roles for Lambda, but no new role may ever exceed an approved set of permissions. What do
   you use?
   Answer: A permissions boundary that every new role must carry.
3. A bucket policy in account A allows account B to read, but a user in B still gets AccessDenied. What is missing?
   Answer: The user's identity policy in account B must allow s3:GetObject on that bucket; cross-account access needs
   an Allow on both sides.
4. A SaaS monitoring vendor needs read access to your account. What is the most secure setup?
   Answer: A cross-account role that trusts the vendor's account, requires an external ID, and allows read-only actions.
5. 300 employees, 20 accounts in AWS Organizations, an existing SAML IdP, one sign-in and no IAM users. What fits?
   Answer: IAM Identity Center connected to the external IdP (SAML 2.0, SCIM for the users), with permission sets.
6. Terminating EC2 instances must require MFA. How do you write the policy?
   Answer: A Deny on ec2:TerminateInstances with the condition BoolIfExists aws:MultiFactorAuthPresent = false.
7. A script assumes role A, then uses A's credentials to assume role B for 14,400 seconds, and the call fails. Why,
   and how do you fix it?
   Answer: Role chaining limits the session to one hour. Ask for 3,600 seconds or less and refresh the credentials, or
   assume role B directly from the original identity with a role maximum of 4 hours or more.
8. A company moves self-managed MySQL from EC2 to RDS. Who patches the OS and the engine afterwards?
   Answer: AWS, during the maintenance window you choose.
9. New projects start every month, each may only touch its own resources, and nobody wants a new policy per project.
   What fits?
   Answer: Attribute-based access control: compare aws:PrincipalTag/project with aws:ResourceTag/project.
10. A user with ec2:RunInstances fails to launch an instance with an instance profile. Which permission is missing?
    Answer: iam:PassRole for that role.
