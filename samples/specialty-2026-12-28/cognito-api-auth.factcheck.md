# Fact check: Cognito User Pool vs Identity Pool, and API Gateway Auth

Reviewed-by: Nghiep Pham (approved 2026-12-24, the opinion lines included; independent agents checked the script against its sources the same day, and the errors they found were fixed first)
Re-checked: 2026-12-24 independent agents (every claim and the narration), then Claude Code (the claims reworded in pull request 150, against the AWS pages)
Date: 2026-12-28
Narration: 6e1a0a17c005

Draft of 2026-12-22. The claims were ticked on 2026-12-24, after the approval.
Corrected on 2026-12-24 after a fact check against the sources; the quotes marked 2026-12-24 come from it.

Source: the study lesson cognito-api-auth.md (AWS Solutions Architect notes, lesson 9). The video is narrated by the cloned
voice of the author. Every AWS page below was opened on 2026-12-22; the quotes are from that day unless they are
marked 2026-12-24.

How it is new: the IAM lesson of 2026-12-08 names Cognito in one line ("users of an application"), and the edge lesson of
2026-12-15 does not cover it. No earlier sample checks a token or compares the authorizers.

Read these first:

- check_token.py and auth_cache.py are toys that run offline. No AWS account was used, and nothing in AWS was created
  or measured. The video says both.
- check_token.py signs with HS256 and a shared secret. Cognito signs with RS256 and a key pair, and the video says so
  twice. The seven checks are based on the Cognito page, not a copy of its list: the script adds an explicit check of
  alg and leaves out the kid lookup, key rotation and revocation, and the video says so.
- In auth_cache.py the policy match is simplified (a trailing * only). The cache key is one token; API Gateway builds it
  from the identity sources. The video says that the token is the cache key in the toy and in the closing question.
- For app 4, "put the token, the header and the IP in the cache key" is a conclusion from the Lambda authorizer page, not
  a quote.
- Drift found on 2026-12-22: the study notes pair the JWT authorizer with HTTP APIs only. The REST API reference now lists
  a JWT type too. The video says this and tells exam takers to read the question carefully.
- Opinion of the author: "Don't write your own token check when a built-in authorizer does it." It comes from the study
  notes of lesson 9 ("writing a Lambda authorizer to check Cognito tokens is extra work"), which Claude Code wrote for
  the author on 2026-12-21. Opinion: approved by Nghiep on 2026-12-24.

- [x] Output card: check_token.expected lines 1-15 equal a fresh run; the payload is read with no key - source: check_token.expected:1
- [x] Code cards: check_token.py lines 39-54 and prefix_policy.json lines 1-10, shown unchanged - source: check_token.py:39
- [x] Output cards: auth_cache.expected lines 1-18 equal a fresh run - source: auth_cache.expected:1
- [x] A token has three parts with dots; header and payload are base64url-encoded JSON and can be decoded and read - source: https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html ("JSON web tokens (JWTs) can be decoded, read, and modified easily"; "The header and payload are base64url-encoded JSON")
- [x] Cognito signs with RS256, an RSA signature with SHA-256; kid names the key; public keys at the jwks.json of the user pool - source: the same page ("Amazon Cognito signs tokens with an alg of RS256"; ".well-known/jwks.json")
- [x] By hand, the private key stays inside Cognito - source: the same page ("a 2048-bit RSA private signing key held by your user pool")
- [x] The checks: signature, exp (offline, no network call), aud in an ID token or client_id in an access token, iss, token_use - source: the same page ("you can check expiration offline"; "The aud claim in an ID token and the client_id claim in an access token must match the app client ID"; "Check the token_use claim")
- [x] A signed, unexpired token can be revoked, for example at sign-out; offline checks can't detect it - source: the same page ("Offline signature and expiration checks can't detect revocation on their own")
- [x] "Keep token lifetimes short, or ask Cognito" as the way out of revocation - source: https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html ("If your application must honor revocation before a token expires, verify the token's status against Amazon Cognito—for example, with an authorized API request—or keep access token lifetimes short")
- [x] Access and ID tokens: 5 minutes to 1 day, 60 minutes by default; refresh tokens 60 minutes to 3,650 days, 30 days by default - source: https://docs.aws.amazon.com/help-panel/cognito/latest/console/hp-token-expiration.html
- [x] By hand, "alg none" is an old trick: a token that claims to have no signature - source: https://www.rfc-editor.org/rfc/rfc8725.txt ("The algorithm can be changed to "none" by an attacker, and some libraries would trust this value", 2026-12-24); the demo only shows that it is rejected
- [x] User pool: sign-up, sign-in, MFA and password rules; Google, Facebook, Amazon and Apple, or any SAML or OIDC provider - source: https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools.html ("supports sign-in with Google, Facebook, Amazon, and Apple through OAuth 2.0") and https://docs.aws.amazon.com/cognito/latest/developerguide/managing-users-passwords.html (password rules, 2026-12-24)
- [x] By hand, a user pool gives ID, access and refresh tokens and no AWS credentials; the ID and access tokens are JWTs, the refresh token is encrypted and can't be read - source: https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-with-identity-providers.html (refresh tokens "are encrypted, opaque to user pools users and administrators, and can only be read by your user pool", 2026-12-24) and https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-identity.html (credentials come from the identity pool)
- [x] Identity pool: exchanges a token for temporary AWS credentials through an IAM role; guests can get their own role - source: https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-identity.html ("generate temporary AWS credentials for the users of your app, whether they've signed in or you haven't identified them yet")
- [x] The policy variable `${cognito-identity.amazonaws.com:sub}` is the identity ID in the identity pool, not the sub of the original provider - source: https://docs.aws.amazon.com/cognito/latest/developerguide/iam-roles.html ("This value isn't the sub value from the user's original identity provider")
- [x] Cognito user pool authorizer for a REST API, no code; the ID token for claims, the access token for scopes - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-integrate-with-cognito.html
- [x] JWT authorizer of an HTTP API: checks kid, iss, aud or client_id, exp, nbf, iat and scopes; only RSA-based algorithms; caches the public key for up to two hours, so during a key rotation both the old and the new key should stay valid for a grace period; cannot tell access tokens from ID tokens, so AWS recommends route scopes, unless the API needs ID tokens; the video names these as facts of an HTTP API - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html ("allow a grace period when you rotate keys, during which both the old and new keys are valid")
- [x] By hand, IAM authorization: callers sign requests with SigV4 - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/permissions.html ("API Gateway supports Signature Version 4a (SigV4a) and Signature Version 4 (SigV4)")
- [x] The REST API reference lists the authorizer types TOKEN, REQUEST, COGNITO_USER_POOLS and JWT ("a native JWT authorizer") - source: https://docs.aws.amazon.com/apigateway/latest/api/API_CreateAuthorizer.html
- [x] The JWT authorizer of a REST API has other limits: RS256/384/512 and ES256/384/512, keys cached for up to 1 hour - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/rest-api-jwt-authorizer.html and https://docs.aws.amazon.com/apigateway/latest/developerguide/rest-api-jwt-authorizer-keys.html ("for up to 1 hour"; both 2026-12-24)
- [x] Lambda authorizer of a REST API: TOKEN reads one bearer token; REQUEST reads headers, query string parameters, stageVariables and $context; the function returns an IAM policy - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-use-lambda-authorizer.html
- [x] Authorizer cache of a REST API: 300 seconds by default, at most 3600 (one hour), 0 turns it off - source: https://docs.aws.amazon.com/apigateway/latest/api/API_CreateAuthorizer.html ("the default value is 300. The maximum value is 3600, or 1 hour")
- [x] With caching on, the function is not called again for the same cache key, and the policy must apply to all resources and methods of the API - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-use-lambda-authorizer.html ("Ensure that your policy is applicable to all resources and methods across your API")
- [x] The toy: a policy for one method gives 403 to GET /profile 10 s later; a policy for the whole API gives 200 with 2 runs; TTL 0 gives 200 with 4 runs - source: auth_cache.expected:1-18
- [x] API keys are not for authentication or authorization; one key works for all APIs in its usage plan; throttling and quotas are best effort, not a hard limit - source: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html ("Don't use API keys for authentication or authorization"; "are not hard limits, and are applied on a best-effort basis", 2026-12-24)
- [x] The four apps and their answers (user pool; identity pool or presigned URL; Cognito authorizer; REQUEST Lambda authorizer with the token, the header and the source IP in the cache key and a policy for the whole API) - source: cognito-api-auth.md (made up; each answer follows from the lines above), https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html (presigned URL) and https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-use-lambda-authorizer.html (the cache key comes from the identity sources; that a cached allow could be used from another IP is a conclusion, not a quote; AWS allows context variables as identity sources, but no AWS page read on 2026-12-24 names the source IP as an example)
- [x] Opinion of the author: don't write your own token check when a built-in authorizer does it; a Lambda authorizer only when the others can't read what is needed; the limit: docs and toys, no latency or cost measured - source: the study notes of lesson 9 (private). Opinion: approved by Nghiep on 2026-12-24
