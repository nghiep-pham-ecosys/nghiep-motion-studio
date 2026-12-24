# Lesson 2026-12-29: Secrets Manager or Parameter Store, and the app that keeps the old password

Track: AWS Solutions Architect notes, lesson 10, where applications keep secrets (exam domain "Design Secure
Architectures"). User sign-in and API tokens were lesson 9, on 2026-12-28.

The question of the lesson: **a database password was rotated last night. Why does the app still log in with the old
one, and which AWS service should hold that password?**

Every AWS fact and price was read on 2026-12-24 on the page linked next to it. The Python scripts are toys that run
offline. They are not AWS code, and no AWS account was used.

## Concept

### Why the app keeps the old password

- An app rarely asks for its secret on every request. It keeps a copy. AWS recommends this: "To use your secrets most
  efficiently, we recommend you use one of the following supported Secrets Manager caching components".
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html
- The AWS caching client for Python refreshes a secret every hour by default. In the code, each interval is a random time
  between half of that and all of it, so a copy lives for up to one hour.
  "Within that window `get_secret_string()`
  returns the cached value without calling Secrets Manager, so a secret rotated in the meantime will not be picked up
  until the interval elapses." Version 1.2.0 has `refresh_secret_now()`, which reads the secret again at once. It
  "blocks for a few seconds", so call it after a failed login, not before every login.
  https://github.com/aws/aws-secretsmanager-caching-python and https://pypi.org/project/aws-secretsmanager-caching/
- An ECS environment variable is a copy too. "Sensitive data is injected into your container when the container is
  initially started. If the secret is subsequently updated or rotated, the container will not receive the updated value
  automatically." It needs a new task, or "Force new deployment" on the service. The pages for Secrets Manager and for
  Parameter Store say the same.
  https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html and
  https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-ssm-paramstore.html
- "When the secret rotates, open database connections are not dropped." New connections need the new password. So the
  failure may show up only when the app opens its next connection.
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html

### Two ways to rotate a database password

The same page, for rotation by a Lambda function:

- Single user: one user, one password. The simplest one, "appropriate for most use cases". There is a short time between
  the change in the database and the change in the secret, so AWS asks for "an appropriate retry strategy".
- Alternating users: two users in one secret. Each rotation changes the password of the other user. "After rotation, both
  user and user_clone credentials are valid." It needs the credentials of a superuser in another secret. For
  applications that need high availability.

Managed rotation needs no Lambda function: for example the master user of RDS and Aurora. It "typically completes within
one minute". https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html
On a schedule, a secret can rotate as often as every 4 hours. You can also start a rotation by hand.
https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_schedule.html

### Which service

https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html

| | Secrets Manager | Parameter Store |
|---|---|---|
| Use for | "Credentials or any other secrets" | "Static configuration" |
| Credential rotation | automatic, with native database integrations | "None" |
| Encryption | always, with KMS | optional, with the type SecureString |
| Cost | per secret per month and per API call | standard tier free, advanced tier billed |
| Size of one value | 65,536 bytes | 4 KB standard, 8 KB advanced |

- The AWS page is clear, even about SecureString: "For secrets such as database credentials, API keys, or tokens, we
  recommend AWS Secrets Manager".
- "None" means that Parameter Store has no rotation of its own. An advanced parameter can send a reminder when it has not
  changed for some time (NoChangeNotification). It does not change the password.
  https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-policies.html
- The size of a secret: https://docs.aws.amazon.com/secretsmanager/latest/userguide/reference_limits.html

## Worked example

`rotation_toy.py` (standard library, offline) has a database, a secret store and an app with a copy of the secret. The
password is rotated at minute 20.

1. A cache of 60 minutes. The logins at minutes 21 and 45 fail. At minute 61 the cache has expired and the login works
   again. Nobody fixed anything.
2. Read once at the start, like an environment variable. Every login after minute 20 fails, also at minute 90.
3. A cache of 60 minutes, and after a failed login one refresh and one retry. No failed login reaches the user. If the
   second try fails too, it is a real error.
4. A cache of 60 minutes and two alternating users. The old user stays valid, so the plain app never fails. After the
   cache expires it logs in as app_clone.

Case 4 works because the cache (60 minutes) is shorter than the time between two rotations (at least 4 hours on a schedule).

`cost_sketch.py` uses (prices read on 24 December 2026) the list prices in the examples of the two pricing pages: $0.40 per secret per month and $0.05 per
10,000 calls for Secrets Manager; standard parameters have no additional charge.
https://aws.amazon.com/secrets-manager/pricing/ and https://aws.amazon.com/systems-manager/pricing/

- 2 passwords and 30 plain settings: all 32 in Secrets Manager cost $12.80 a month (12 dollars 80). 2 there and 30 as
  standard parameters cost $0.80 (80 cents).
- One secret read on every request, 100 per second: 259,200,000 calls and $1,296 a month (30 days). 10 copies of the app
  that each read it once per hour: 7,200 calls and $0.04. So the cache is not the mistake. The missing refresh is.

### Four cases (made up)

1. The password of an RDS database, rotated every 30 days with no manual work. → Secrets Manager.
2. 40 endpoint URLs and feature limits, not secret, no extra cost. → Parameter Store, standard tier.
3. A plain configuration text of 6 KB. → Parameter Store, advanced tier: more than 4 KB, less than 8 KB.
4. An ECS service gets a password as an environment variable. It was rotated, and logins fail. → Force a new deployment
   now. Later, read the secret in the app and refresh it after a failed login.

## What I take from this

A default for a small system: passwords, keys and tokens in Secrets Manager; plain settings in Parameter Store. And test
the rotation with the app running before you trust it. The limit: this comes from the AWS pages and from a toy. No
rotation was run on AWS for this lesson.

## Edge cases

- Do not retry forever. A loop only hides a real problem. One refresh and one retry.
- With the single user strategy there is a short moment when the database has the new password and the secret still holds the
  old one. A refresh at that moment reads the old password again. So wait a few seconds before the retry. The toy does not
  show this moment.
- Refresh only after a login error. A slow network or a full database is not a reason to read the secret again.
- Containers that hold the secret as an environment variable also show it to every program and debugging tool in the
  container (the ECS page above).
- Older exam questions may ask about SecureString for passwords. It encrypts, but it does not rotate.
- KMS and Lambda costs are not in the cost sketch.

## Quiz

1. The password was rotated at minute 20 and the cache lasts 60 minutes. The app fails, and later works again. Why?
   Answer: the cached copy expired, and the next read returned the new password.
2. A secret is an environment variable of an ECS task. The secret is rotated. When does the task see the new value?
   Answer: never. A new task does.
3. Which of the two services can rotate a database password on a schedule?
   Answer: Secrets Manager. For Parameter Store, the AWS table says "None".
4. An app must not fail a single login during a rotation. Which strategy helps, and what does it need?
   Answer: alternating users. It needs a superuser in another secret, and a cache that is shorter than the rotation period.
