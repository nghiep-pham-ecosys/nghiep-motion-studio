<!-- Talk file of the narrated specialty explainer for the study lesson secret-rotation.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-29/secret-rotation.md --talk samples/specialty-2026-12-29/secret-rotation.talk.md -->
<!-- Thumbnail: "Password rotated" / "App still uses the old one" -->
Title: AWS Secrets Manager vs Parameter Store: Which to Choose
Job: en-2026-12-29-secret-rotation-explainer
Lang: en
Narrator: Nghiep | @host
Hook: AWS Secrets Manager vs Parameter Store. Passwords go to Secrets Manager, because it can rotate them. But the rotation
  can also break your app. The password changes, and the app still tries the old one.
Bullets:
- A failed login after a rotation, replayed in a small offline Python toy
- Why an ECS environment variable keeps the old value until a new task starts
- The fix, one refresh and one retry, and what alternating users change
- Secrets Manager or Parameter Store, rotation, size and price side by side
- Four short cases to test yourself
SummaryVI: Mật khẩu để ở Secrets Manager, vì dịch vụ này tự xoay được; cấu hình thường để ở Parameter Store. Nhưng sau khi xoay,
  app có thể vẫn đăng nhập bằng mật khẩu cũ. Video dựng lại lỗi đó bằng một đoạn Python chạy offline, chỉ cách sửa (đọc lại
  một lần, thử lại một lần), nói về biến môi trường của ECS, so sánh giá đọc ngày 24/12/2026, rồi kết thúc bằng bốn tình huống ngắn.
Sources:
- Parameter Store, with the comparison table: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html
- Rotation strategies: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html
- Managed rotation: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html
- Rotation schedules: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_schedule.html
- Secrets Manager best practices: https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html
- The AWS caching client for Python: https://github.com/aws/aws-secretsmanager-caching-python
- ECS and secrets as environment variables: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html
- Parameter policies: https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-policies.html
- Secrets Manager pricing: https://aws.amazon.com/secrets-manager/pricing/
- Systems Manager pricing: https://aws.amazon.com/systems-manager/pricing/

## Rotated, and locked out
Short: The password changed. The app didn't notice | The rotation worked. The app still tries its old copy. | Xoay mật khẩu thành công, nhưng app vẫn dùng bản cũ.
[output rotation_toy.expected 1-8 hl 5-6 | rotation_toy.py: a cache of 60 minutes]
Host: At minute 20, the database password is rotated. It works perfectly.
Host: At minute 21, the app can't log in any more.
Host: Then, at minute 61, it works again. And nobody fixed anything.
Host: The app had a copy of the old password, and it kept using it.
Host: So here is the short answer to the question in the title.
Host: Passwords go to Secrets Manager, because it can rotate them.
Host: Plain settings go to Parameter Store.
Host: But rotation only helps if your app can live with it.
[points Two questions | Why did the login fail, and how do you fix it? | Which service should hold the password? | A toy that runs offline, not AWS code]
Host: Rotation means that you change a password on a schedule.
Host: You change it in the database, and in the stored secret.
Host: So a leaked password only works for a while.
Host: So first we repair this app. Then we choose the service.
Host: What you see is a small Python toy. It copies the behaviour.
Host: No AWS account was used for it.

## Three copies of one password
[flow Where the old password hides | the secret in AWS -> a cache in the app, an environment variable, an open connection]
Host: Why does the app have a copy at all?
Host: Because asking AWS on every request takes time, and costs money.
Host: So AWS itself recommends a cache.
[points The AWS caching client for Python | Keeps a secret for up to one hour by default | A rotation in between is not seen | Version 1.2.0 can refresh a secret at once | source AWS caching client, README, read 2026-12-24]
Host: The AWS client for Python keeps a secret for up to one hour, by default.
Host: If the password is rotated in that time, the client doesn't see it.
Host: That's not a bug. It's written in the README.
[code rotation_toy.py 30-36 hl 34-35 | rotation_toy.py: the cache]
Host: Here is that idea in the toy. It keeps the value, and the time.
Host: When the copy is older than the limit, it reads the secret again.
Host: Nothing in here knows about a rotation. It only looks at the clock.
Host: So between two reads, the copy can be wrong, and nobody is told.
[output rotation_toy.expected 9-16 hl 13-16 | rotation_toy.py: read once at the start]
Host: The second copy is worse: an environment variable.
Host: The app reads it once, when it starts.
Host: So after the rotation, every login fails. At minute 90 as well.
Host: Waiting doesn't help here.
[points Secrets as environment variables in ECS | The value is set when the container starts | A rotation does not reach a running container | Start a new task, or force a new deployment | The same for both services | source AWS docs, Amazon ECS]
Host: That's how it works in Amazon ECS.
Host: The value goes in when the container starts.
Host: After a rotation, a running container doesn't get the new one.
Host: You need a new task, or a forced new deployment.
Host: And that's true for Secrets Manager and for Parameter Store.
Host: So changing the service won't repair this app.
Host: And one more thing about environment variables.
Host: Every program in the container can read them. Debugging tools too.
[points The third copy | Open database connections are not dropped | New connections need the new password | So the error can come much later | source AWS docs, rotation strategies]
Host: The third copy is a connection that's already open.
Host: The docs say that a rotation doesn't drop it.
Host: So the app may look healthy, until it opens the next connection.
Host: That's why this error likes to show up at a strange time.

## One refresh, one retry
Short: Fix it with one refresh and one retry | When a login fails, read the secret again and try once more. Once, not forever. | Đăng nhập lỗi thì đọc lại secret, thử thêm đúng một lần.
[code rotation_toy.py 43-48 hl 46-48 | rotation_toy.py: the repair]
Host: The repair is small. Try to log in.
Host: If the login is refused, maybe the password was rotated.
Host: So read the secret again, and try one more time.
Host: One time. If that fails too, it's a real error, so let it out.
Host: A loop that retries forever only hides the problem.
Host: And do this only for a refused login, not for a slow network.
[output rotation_toy.expected 17-24 hl 21-21 | rotation_toy.py: the same rotation, repaired]
Host: The same rotation, at minute 20.
Host: At minute 21, there is one refresh, and then a good login.
Host: The user of the app sees nothing.
Host: With the real client, there's a method called refresh secret now.
Host: It waits a few seconds first, so don't call it on every login.
Host: But that wait is useful. The toy hides one short moment.
Host: The database has the new password, and the secret still has the old one.
Host: Refresh right then, and you read the old one again.
Host: So wait a few seconds, and then use your one retry.

## Two users, taking turns
[points Rotation by a Lambda function | Single user: one password changes, the simple default | Alternating users: two users, changed in turn | The second needs a superuser in another secret | source AWS docs, rotation strategies]
Host: There's also a repair on the other side, in the rotation itself.
Host: With a Lambda function, Secrets Manager offers two strategies.
Host: Single user is the simple one. One user, and the password changes.
Host: The docs say it fits most cases. And they suggest a retry.
Host: Alternating users keeps two users, and changes them in turn.
Host: So after a rotation, the old user is still valid.
[output rotation_toy.expected 25-32 hl 29-31 | rotation_toy.py: two alternating users]
Host: Here's the first app again, without any retry.
Host: At minute 21, it logs in with its old copy. And that's fine.
Host: At minute 61 the cache is renewed, and it moves to the second user.
Host: No login failed. But the cache must be shorter than the rotation.
Host: Here it's one hour. And the shortest rotation schedule is every 4 hours.
Host: The price is a superuser password, in one more secret.
[points Managed rotation | No Lambda function to write | For example, the master user of RDS and Aurora | Usually done within one minute | source AWS docs, managed rotation]
Host: For some secrets, you don't need a Lambda function at all.
Host: The master password of RDS or Aurora, for example.
Host: AWS calls that managed rotation.
Host: But your app shouldn't log in as the master user anyway.

## Which drawer for which thing
Short: Secrets Manager or Parameter Store? | Can somebody misuse it? Secrets Manager. Is it just a setting? Parameter Store. | Lộ ra là nguy hiểm: Secrets Manager. Chỉ là cấu hình: Parameter Store.
[points Secrets Manager | For passwords, API keys and tokens | Can rotate them on a schedule | Always encrypted, up to 65,536 bytes | Billed per secret and per call | source AWS docs, read 2026-12-24]
Host: Now we can choose the service.
Host: Secrets Manager is made for things that must stay secret.
Host: Database passwords, API keys, tokens.
Host: It can rotate them, and it always encrypts them.
Host: You pay for each secret, and for the calls.
[points Parameter Store | For settings: URLs, IDs, limits | Credential rotation: None | Encryption is optional: SecureString | Standard tier: free, up to 4 KB each | Advanced tier: billed, up to 8 KB each | source AWS docs, Parameter Store, read 2026-12-24]
Host: Parameter Store is made for settings.
Host: URLs, resource IDs, tuning values.
Host: The AWS table has a row called credential rotation.
Host: For Parameter Store, that row says: None.
Host: It can encrypt a value. That type is called SecureString.
Host: Careful with that one in an exam. It encrypts, but it doesn't rotate.
Host: And even for SecureString, the page sends passwords to Secrets Manager.
Host: An advanced parameter can remind you that a value is old.
Host: But a reminder doesn't change the password.
Host: You could write your own rotation around it, of course.
Host: Then you also own every bug in it.

## What the cache is worth
[output cost_sketch.expected 1-6 hl 3-3 | cost_sketch.py: prices read on 24 December 2026]
Host: What does that cost? These are prices from the AWS pages.
Host: They were read on 24 December, so check your own Region.
Host: Take 2 passwords, and 30 plain settings.
Host: Everything in Secrets Manager: 12 dollars 80 a month, before any calls.
Host: Only the passwords there, and the rest in Parameter Store: 80 cents.
[chart Calls for one secret, dollars per month | Read on every request = 1296 (1,296) | Read once per hour = 0.04 (0.04) | source cost_sketch.expected]
Host: And now look at the calls, for one single secret.
Host: 100 requests per second, and each one reads the secret.
Host: That's 1,296 dollars a month.
Host: Now 10 copies of the app, and each reads it once per hour: 4 cents.
Host: So don't throw away the cache to fix the rotation.
Host: The cache was never the mistake. The missing refresh was.

## Four quick decisions
[points Case 1 and case 2 | An RDS password, new every 30 days, no manual work | 40 URLs and limits, not secret, no extra cost]
Host: Your turn. Four made-up cases. Pause if you like.
Host: One: a database password that changes every 30 days, by itself.
Host: Secrets Manager. It's the one that can rotate a password by itself.
Host: Two: 40 URLs and limits. Not secret, and no extra cost.
Host: Parameter Store, the standard tier.
Host: Secrets Manager would work too, but you'd pay for each one.
[points Case 3 and case 4 | A plain configuration text of 6 KB | An ECS password was rotated, and logins fail]
Host: Three: a plain configuration text of 6 kilobytes.
Host: Too big for the standard tier. The advanced tier takes up to 8.
Host: Four: an ECS service, with the password in an environment variable.
Host: It was rotated, and now the logins fail.
Host: Force a new deployment. That repairs it today.
Host: And then read the secret in the app, with one refresh and one retry.

## Rotate it while somebody watches
[points My default for a small system | Passwords, keys, tokens: Secrets Manager | Plain settings: Parameter Store | Test a rotation while the app is running | The limit: AWS docs and a toy, no real rotation | source my own view]
Host: Here's my default for a small system.
Host: If it could hurt you in the wrong hands, use Secrets Manager.
Host: If it's just a setting, use Parameter Store.
Host: And then rotate the password once, by hand, while the app is running.
Host: Do it on a quiet morning, and watch the logins.
Host: Otherwise, the first real test is the one at night.
Host: The limit: this comes from the AWS docs, and from a toy.
Host: No rotation was run on AWS for this video.
Host: The scripts and the fact check are linked in the description.
Host: So, how many copies of your password are there right now?
