# Fact check: AWS Secrets Manager vs Parameter Store: Which to Choose

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-29
Narration: e4ca5b9e90cb
Re-checked: 2026-12-24 independent agent (every claim and the narration, against the AWS pages, the README and code of the caching client, and the example output)

Draft of 2026-12-24. An independent agent compared the claims with their sources on 2026-12-24 and ticked the ones they support.
The opinions and the lines without a source were ticked on 2026-12-24, after the approval of Nghiep.

Source: the study lesson secret-rotation.md (AWS Solutions Architect notes, lesson 10). The video is narrated by the cloned
voice of the author. Every page below was opened on 2026-12-24; the quotes are from that day.

How it is new: no earlier sample compares the two services or shows a rotation.

Read these first:

- rotation_toy.py is a toy that runs offline. No AWS account was used, and no rotation was run. The video says both. The
  minutes are made up; only the cache time of 60 minutes copies a default of AWS.
- The toy does not show the short moment in which the database already has the new password and the secret does not. The
  video says so.
- Drift between two AWS sources: the user guide says that the Python cache "does not include cache invalidation", and the
  README of the library (version 1.2.0 on PyPI, uploaded 2026-09-23) documents `refresh_secret_now()`. The video follows
  the README and names the version. The method was not run.
- Prices: the pricing page loads its price table with a script, so $0.40 and $0.05 are read from its worked examples. They
  can differ per Region. KMS and Lambda costs are left out. Read both pricing pages again just before publishing.
- The lesson 10 of the study book was not written yet on 2026-12-24. It should use the same facts.

- [x] Output cards: rotation_toy.expected lines 1-32 equal a fresh run - source: rotation_toy.expected:1
- [x] Code cards: rotation_toy.py lines 30-36 and 43-48, shown unchanged - source: rotation_toy.py:30 and rotation_toy.py:43
- [x] Output card: cost_sketch.expected lines 1-6 equal a fresh run - source: cost_sketch.expected:1
- [x] The toy, run 1: rotated at minute 20, refused at 21 and 45, fine again at 61 - source: rotation_toy.expected:1-8
- [x] The toy, run 2 (read once at the start): refused at 21, 45, 61 and 90 - source: rotation_toy.expected:9-16
- [x] The toy, run 3 (one refresh, one retry): no failed login - source: rotation_toy.expected:17-24
- [x] The toy, run 4 (alternating users, no retry): no failed login, second user from minute 61 - source: rotation_toy.expected:25-32
- [x] Rotation changes the credentials in the secret and in the database, on a schedule - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html ("you update the credentials in both the secret and the database or service")
- [x] By hand, a leaked password only works for a while when it is rotated - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html ("If you don't change your secrets for a long period of time, the secrets become more likely to be compromised"); the rest is a conclusion. With alternating users the old one stays valid until a later rotation
- [x] AWS recommends a cache; reading from AWS each time is slower and costs money - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html ("Use caching to retrieve secrets") and https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_cache-python.html ("Retrieving a cached secret is faster"; "there is a cost for calling Secrets Manager APIs")
- [x] The AWS client for Python keeps a secret for up to one hour by default and does not see a rotation in between - source: https://github.com/aws/aws-secretsmanager-caching-python (README: "1 hour by default"; "a secret rotated in the meantime will not be picked up until the interval elapses"; cache/items.py picks each interval between half of the hour and the hour)
- [x] Version 1.2.0 can refresh a secret at once; the call waits a few seconds first - source: https://pypi.org/project/aws-secretsmanager-caching/ and the README ("fetches the secret from Secrets Manager immediately"; "blocks for a few seconds before it retrieves the secret")
- [x] ECS sets the value when the container starts; a rotation does not reach it; a new task or a forced deployment is needed - source: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html ("the container will not receive the updated value automatically"; "Force new deployment")
- [x] The same is true for Parameter Store in ECS - source: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-ssm-paramstore.html (the same words)
- [x] Programs and debugging tools in the container can read the environment variables - source: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html ("Applications that run on the container and container logs and debugging tools have access to the environment variables")
- [x] A rotation does not drop open connections; new connections use the new password - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html ("open database connections are not dropped"); that the error can come later is a conclusion
- [x] There is a short moment with the new password in the database and the old one in the secret; AWS suggests a retry - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html ("a short period of time between when the password in the database changes and when the secret is updated"; "an appropriate retry strategy")
- [x] Two strategies with a Lambda function; single user fits most cases - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html ("appropriate for most use cases")
- [x] Alternating users: both users are valid after a rotation; it needs a superuser in another secret - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html ("After rotation, both user and user_clone credentials are valid"; "you must provide the credentials for a superuser in another secret")
- [x] The cache must be shorter than the time between rotations - source: a conclusion from rotation_toy.expected:25-32 and the page above, not a quote
- [x] The shortest rotation schedule is every 4 hours (a rotation started by hand can come sooner) - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_schedule.html ("as often as every four hours")
- [x] Managed rotation: no Lambda function, for example the master user of RDS and Aurora, usually within one minute; an app should not use the master user - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html ("typically completes within one minute"; "rather than using the master user")
- [x] Secrets Manager is for credentials, rotates them, and is billed per secret and per call; always encrypted - source: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html (comparison table: "Automatic, with native database integrations"; "AWS KMS encryption at rest"; "Billed per secret per month and per API call")
- [x] One secret holds up to 65,536 bytes - source: https://docs.aws.amazon.com/secretsmanager/latest/userguide/reference_limits.html ("65,536 Bytes")
- [x] Parameter Store is for static configuration; credential rotation "None"; encryption optional with SecureString - source: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html (comparison table)
- [x] Standard tier free with 4 KB values, advanced tier billed with 8 KB values - source: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html ("Standard tier free; advanced tier and higher throughput billed"; "Maximum value size 4 KB, 8 KB")
- [x] The page sends passwords to Secrets Manager, also in the text about SecureString - source: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html ("For secrets such as database credentials, API keys, or tokens, we recommend AWS Secrets Manager")
- [x] An advanced parameter can send a reminder that a value did not change; it does not change the value - source: https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-policies.html (NoChangeNotification)
- [x] 32 secrets cost 12.80 dollars a month before any calls; 2 secrets and 30 standard parameters cost 80 cents - source: cost_sketch.expected:2-3, https://aws.amazon.com/secrets-manager/pricing/ ("$0.40 / secret / month") and https://aws.amazon.com/systems-manager/pricing/ (Standard: "No additional charge")
- [x] 100 reads a second cost 1,296 dollars a month; 10 copies with one read an hour cost 4 cents (the real caching client may call more often than once an hour) - source: cost_sketch.expected:5-6 and https://aws.amazon.com/secrets-manager/pricing/ ("$0.05/10,000 calls")
- [x] The four cases and their answers - source: secret-rotation.md, "Four cases" (made up; each answer follows from the lines above)
- [x] Opinion of the author: a default for a small system, secrets in Secrets Manager and plain settings in Parameter Store - source: the author; it follows the AWS recommendation above. Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: rotate once by hand while the app is running, and watch the logins - source: the author; written for this lesson. Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: one refresh and one retry, never a loop - source: the author; the retry follows the AWS page on rotation strategies, the number is a choice. Approved by Nghiep on 2026-12-24
