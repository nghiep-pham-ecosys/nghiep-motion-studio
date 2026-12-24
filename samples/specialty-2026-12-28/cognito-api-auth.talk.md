<!-- Talk file of the narrated specialty explainer for the study lesson cognito-api-auth.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-28/cognito-api-auth.md --talk samples/specialty-2026-12-28/cognito-api-auth.talk.md -->
<!-- Thumbnail: "Anyone can read it" / "Only the signature counts" -->
Title: Cognito User Pool vs Identity Pool, and API Gateway Auth
Job: en-2026-12-28-cognito-api-auth-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Cognito user pool vs identity pool, and which API Gateway authorizer to use. Anybody can decode the token that your
  API receives. Change one name in it, and the only thing that notices is the signature.
Bullets:
- What is inside a Cognito token, decoded without any key
- Seven checks based on the AWS docs, in Python, offline
- User pool or identity pool: who you are, or what you may touch in AWS
- Cognito, JWT, IAM or Lambda authorizer, and a cache trap that returns 403
- Why an API key is not a security control
SummaryVI: Cognito user pool trả lời "người dùng là ai", identity pool trả lời "được làm gì trên AWS". Video giải mã một token
  không cần khoá, sửa một chữ trong đó rồi cho thấy chỉ chữ ký phát hiện ra. Có code Python chạy offline, dựa trên các
  bước kiểm token trong tài liệu AWS, cách chọn authorizer cho API Gateway, một bẫy cache trả về 403, và vì sao API key không phải là bảo mật.
Sources:
- Verifying JSON web tokens (Cognito): https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html
- Token expiration (Cognito): https://docs.aws.amazon.com/help-panel/cognito/latest/console/hp-token-expiration.html
- Identity pools: https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-identity.html
- IAM roles for identity pools: https://docs.aws.amazon.com/cognito/latest/developerguide/iam-roles.html
- Cognito user pool authorizer: https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-integrate-with-cognito.html
- JWT authorizer of an HTTP API: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html
- JWT authorizer of a REST API: https://docs.aws.amazon.com/apigateway/latest/developerguide/rest-api-jwt-authorizer.html
- Lambda authorizers: https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-use-lambda-authorizer.html
- CreateAuthorizer (REST API reference): https://docs.aws.amazon.com/apigateway/latest/api/API_CreateAuthorizer.html
- Usage plans and API keys: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html
- S3 presigned upload URLs: https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html

## Anyone can read this token
Short: Anyone can read your login token | A Cognito access token can be decoded without any key. Only the signature shows a change. | Access token của Cognito ai cũng giải mã được. Chỉ chữ ký cho biết nó bị sửa.
[output check_token.expected 1-8 hl 2-2 | check_token.py: a token, decoded without a key]
Host: Short answer first. The user pool says who you are.
Host: The identity pool gives AWS credentials.
Host: And API Gateway checks the token for you.
Host: This is the inside of a login token, like the ones Cognito gives your app.
Host: I did not need any key to read it. Nobody does.
Host: Here is the user, the user pool that issued it, and the app client.
Host: It says it is an access token, with one scope, and when it expires.
Host: Now, what stops a user from changing user-1 into user-2?
Host: Only one thing: the signature.
Host: In this video we check a token with steps from the AWS docs, in Python, offline.
Host: And then we see which part of AWS can do that check for you.
[points The plan | Read a token | Break it in seven ways | User pool or identity pool | Pick an authorizer | Two traps]
Host: At the end, I'll tell you when I would write a check like this myself.
Host: The short answer is: almost never.

## Change one name
[output check_token.expected 9-10 hl 10-10 | check_token.py: the token, and the same token with user-2]
Host: So let's try it. The first line is the real token: accepted.
Host: The second one is the same token, but I changed the user to user-2.
Host: I kept the old signature. The check says: bad signature.
[flow What a signature binds | header + payload -> signed with the private key of the user pool -> anyone can check with the public key]
Host: A token has three parts, with a dot between them.
Host: A header, a payload, and a signature over the first two.
Host: Change one letter in the payload, and the signature does not match any more.
Host: Cognito signs with RS256. That is RSA with SHA-256.
Host: The private key stays inside Cognito.
Host: The public keys are on a web page of your user pool, the JWKS.
Host: The header names the key with a field called kid.
Host: One honest note about my demo. Python's standard library has no RSA.
Host: So my demo signs with HS256 and one shared secret.
Host: The idea is the same. The key handling is not.

## Seven reasons to say no
[code check_token.py 39-54 hl 45-53 | check_token.py: seven checks, based on the docs]
Host: Here is the whole check. It is based on the Cognito docs.
Host: First, three parts. Then the algorithm in the header.
Host: Then the signature. Only after that do I trust anything in the payload.
Host: Then the expiry time. That one needs no network call at all.
Host: Then the app client. An ID token carries it as aud. An access token as client_id.
Host: Then the issuer: it must be my user pool, and not another one.
Host: And then token_use: is this an access token, or an ID token?
[output check_token.expected 9-15 hl 11-15 | check_token.py: seven tokens, one accepted]
Host: Seven tokens, and only the first one gets in.
Host: An expired one: rejected, ten minutes too late.
Host: By default, Cognito access and ID tokens live for 60 minutes.
Host: You can set from 5 minutes to 1 day.
Host: A token for another app client: rejected.
Host: A token from another user pool: rejected.
Host: An ID token, sent where I want an access token: rejected.
Host: And the old trick, alg none, with no signature at all: rejected.
[points What the offline check cannot see | A token can be revoked before it expires | For example, after a sign-out | Signature and expiry checks cannot detect that | source AWS docs, verifying JSON web tokens]
Host: There is one thing that this check cannot see.
Host: A token can be revoked, for example when the user signs out.
Host: The docs say it plainly. Offline checks can't detect revocation.
Host: If that matters to you, keep token lifetimes short, or ask Cognito.

## Who you are, and what you may touch
Short: User pool vs identity pool in one line | User pool: who you are. Identity pool: what you may do in AWS. | User pool: bạn là ai. Identity pool: bạn được làm gì trên AWS.
[points Cognito user pool | Sign-up, sign-in, MFA, password rules | Google, Facebook, Amazon, Apple, SAML or OIDC | Gives back tokens: ID and access (JWTs), and refresh | No AWS credentials | source AWS docs, user pools]
Host: So far, we have talked about the user pool.
Host: It is the directory of your users. Sign-up, sign-in, MFA, passwords.
Host: Users can also sign in with Google, Apple, or a company login.
Host: It gives back three tokens: ID, access, and refresh.
Host: ID and access tokens are JWTs. The refresh token is encrypted, so you can't read it.
Host: And it gives no AWS credentials. That is the key point.
[points Cognito identity pool | Takes a token, gives temporary AWS credentials | Through an IAM role | Guests can get their own narrow role | source AWS docs, identity pools]
Host: The identity pool is the other half.
Host: It takes a token, and exchanges it for temporary AWS credentials.
Host: Those come through an IAM role.
Host: Even a guest who has not signed in can get a very narrow role.
Host: You need it when the app talks to S3 or DynamoDB directly.
[code prefix_policy.json 1-10 hl 7-7 | An example role policy: one S3 prefix per user]
Host: And here is a nice trick. In the role policy, use this variable.
Host: Then each user can only touch the S3 prefix with their own identity ID.
Host: Careful: that ID comes from the identity pool.
Host: It is not the sub of the user pool token.
Host: So: user pool, who you are. Identity pool, what you may touch in AWS.

## Let API Gateway check it
[points Which authorizer? | Cognito users, REST API: Cognito user pool authorizer | Any OIDC provider, HTTP API or REST API: JWT authorizer | AWS roles and services: IAM, signed with SigV4 | Your own token or logic: Lambda authorizer | source AWS docs, API Gateway]
Host: Now, who should run the check from my script? Not your code.
Host: API Gateway has authorizers that do it for you.
Host: A REST API with Cognito users: the Cognito user pool authorizer. No code.
Host: The ID token lets you decide on claims. The access token on scopes.
Host: An HTTP API, with Cognito or any other OIDC provider: the JWT authorizer.
Host: It checks the key, the issuer, the audience, the times and the scopes.
Host: Callers that are AWS roles or services: IAM authorization, with signed requests.
Host: And anything custom: a Lambda authorizer.
[points The JWT authorizer of an HTTP API | Only RSA-based algorithms | Caches the public key for up to two hours | Cannot tell an access token from an ID token | So: require scopes on the route, unless you need ID tokens | source AWS docs, JWT authorizers]
Host: Two notes on the JWT authorizer of an HTTP API.
Host: It caches the public keys for up to two hours.
Host: So when you rotate keys, keep the old and the new key valid for a while.
Host: And it can't tell an access token from an ID token.
Host: AWS says: require scopes on your routes, unless you need ID tokens.
[points New in the REST API reference | Authorizer types: TOKEN, REQUEST, COGNITO_USER_POOLS, JWT | A REST API can have a JWT authorizer too | It has other limits: more algorithms, keys cached for up to 1 hour | Older exam questions may say HTTP API only | source API Gateway API reference, CreateAuthorizer]
Host: And one thing has changed in the docs.
Host: The REST API reference now lists a JWT type too.
Host: That one has its own limits, so read its page.
Host: So "JWT authorizer means HTTP API" is no longer the whole story.
Host: Exam questions may be older than that page. Read the question carefully.

## The cache that says 403
[points The Lambda authorizer of a REST API | TOKEN: one bearer token | REQUEST: headers, query string, stage variables, context | It returns an IAM policy | source AWS docs, Lambda authorizers]
Host: The Lambda authorizer is the flexible one. Let's take a REST API.
Host: The TOKEN type reads one token. The REQUEST type reads headers, the query string and more.
Host: Your function returns an IAM policy, and API Gateway applies it.
Host: For speed, API Gateway caches that policy. By default for 300 seconds.
Host: At most for one hour. Zero turns the cache off.
[output auth_cache.expected 1-6 hl 3-4 | auth_cache.py: a policy for one method, cached]
Host: Here is the trap, in a small toy.
Host: The function returns a policy for the method that was called. GET orders.
Host: Ten seconds later, the same token calls GET profile.
Host: In the toy, the token is the cache key. So the cached policy answers.
Host: And that policy does not allow GET profile. 403.
[output auth_cache.expected 7-18 hl 12-12 | auth_cache.py: two ways out]
Host: The docs say: make your policy apply to all resources and methods of the API.
Host: With a policy for the whole API, every call gets a 200. Two runs of the function.
Host: Or turn the cache off. That works too, but the function runs on every call.

## An API key is not a lock
[points API keys and usage plans | For throttling and quotas per customer: best effort, no hard limit | Not for authentication or authorization | One key works for every API in its usage plan | source AWS docs, usage plans]
Host: One more trap, and it is easy to miss.
Host: API Gateway has API keys. They feel like a password. They are not.
Host: AWS says: don't use API keys for authentication or authorization.
Host: A key for one API in a usage plan works for every API in that plan.
Host: Use them to count and slow down customers: best effort, not a hard limit.
Host: Use an authorizer to decide who gets in.

## Four apps, four answers
[points App 1 | Sign-up, sign-in, MFA, and sign in with Google | Answer: a Cognito user pool]
Host: Let's put it together with four made-up apps.
Host: App one needs sign-up, sign-in, MFA and Google. That's a user pool.
[points App 2 | Upload photos from the phone straight to S3 | No long-term keys in the app | Answer: an identity pool, one prefix per user]
Host: App two uploads photos from the phone straight to S3, with no keys in the app.
Host: That's an identity pool, with the policy variable for one prefix per user.
Host: A presigned URL from your backend is another good answer.
[points App 3 and App 4 | A REST API, users with Cognito tokens: Cognito authorizer | A partner token, plus a header and the source IP: Lambda authorizer, REQUEST type | With the cache on: token, header and source IP in the cache key]
Host: App three is a REST API, and the users have Cognito tokens.
Host: The Cognito user pool authorizer. No code at all.
Host: App four is a partner with its own token format.
Host: And the decision depends on a header and the source IP.
Host: That one needs a Lambda authorizer of the REQUEST type.
Host: With the cache on, put the token, the header and the IP in the cache key.
Host: If not, a cached yes could be used again from another IP.
Host: And return a policy for the whole API.

## Don't write it yourself
Short: Don't write your own JWT check | API Gateway has authorizers that check Cognito tokens with no code. Write a Lambda only for what they can't read. | API Gateway có sẵn authorizer kiểm token Cognito, không cần viết code.
[points My view | Don't write your own token check | Take the Cognito or JWT authorizer | Write a Lambda only for what they can't read | The limit: docs and a toy, no latency or cost measured | source my study notes, lesson 9]
Host: So here is my view, from my study notes.
Host: Don't write your own token check, when a built-in authorizer does it.
Host: The one in this video is only there to show the steps.
Host: It already has seven ways to say no.
Host: And it leaves out the key lookup, key rotation and revocation.
Host: I would write a Lambda authorizer only when the others can't read what I need.
Host: The limit: this comes from the documentation, and from toys.
Host: Latency and cost were not measured. Check both before a real system.

## Your turn
[points Quick check | A Lambda authorizer, cache TTL 300 seconds, the token is the cache key | It allows only GET /orders | Same token, GET /profile, 10 seconds later? | Answer: 403]
Host: One question for you. The cache TTL is 300 seconds. The token is the cache key.
Host: The policy allows only GET orders.
Host: The same token calls GET profile, 10 seconds later. What does it get?
Host: A 403. The cached policy answers, and the function never runs.
Host: The demo code and the fact check are linked in the description.
