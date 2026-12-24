# Lesson 2026-12-28: Cognito user pool or identity pool, and which API Gateway authorizer

Track: AWS Solutions Architect notes, lesson 9, identity for applications (exam domain "Design Secure Architectures").
IAM for people and roles has its own lesson of 2026-12-08, edge security its own lesson of 2026-12-15. They are not
repeated here.

The question of the lesson: **a phone app sends a token to your API. What exactly must the API check before it trusts
it, and who does that check for you?** The token is an access or ID token, a JSON web token (JWT). Anybody can decode it
and read it. Only the signature tells you that nobody changed it.

Every AWS fact and number was checked on 2026-12-22 on the documentation page linked next to it, and again on
2026-12-24, when the refresh token, the REST API JWT authorizer, the cache key and the best-effort limits were added.
The Python demos are toys that run offline. They are not AWS code.

## Concept

### User pool and identity pool

| | User pool | Identity pool |
|---|---|---|
| Answers | who is the user (authentication) | what may the user do in AWS (authorization) |
| Gives back | ID and access token (JWTs), and an opaque refresh token | temporary AWS credentials, through an IAM role |
| Typical use | sign-in for an app; tokens for API Gateway or an ALB | an app that calls S3 or DynamoDB directly |
| Guests, not signed in | no | yes, with their own narrow role |

- A user pool handles sign-up, sign-in, MFA and password rules. Users can also sign in with Google, Facebook, Amazon,
  Apple, or any SAML or OIDC provider. https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools.html
- Token lifetimes are set per app client. Access and ID tokens: 5 minutes to 1 day, 60 minutes by default. Refresh
  tokens: 60 minutes to 3,650 days, 30 days by default, and longer than the other two.
  https://docs.aws.amazon.com/help-panel/cognito/latest/console/hp-token-expiration.html
- Only the ID and access tokens are JWTs that you can read. Refresh tokens "are encrypted, opaque to user pools users
  and administrators".
  https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-with-identity-providers.html
- An identity pool "is a directory of federated identities that you can exchange for AWS credentials". It gives
  temporary credentials to signed-in users and to guests.
  https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-identity.html
- One prefix per user: in the role policy, use `${cognito-identity.amazonaws.com:sub}`, for example in
  `arn:aws:s3:::bucket/${cognito-identity.amazonaws.com:sub}/*`. This value is the identity ID in the identity pool,
  "not the sub value from the user's original identity provider".
  https://docs.aws.amazon.com/cognito/latest/developerguide/iam-roles.html

### What a token check must do

The Cognito docs list the steps.
https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html

1. Three parts, separated by dots: header, payload, signature. Header and payload are base64url-encoded JSON.
2. The signature. Cognito signs with RS256, an RSA signature with SHA-256. The `kid` in the header names the key. The
   public keys are at `https://cognito-idp.<Region>.amazonaws.com/<userPoolId>/.well-known/jwks.json`.
3. `exp`: the token has not expired. It can be checked offline.
4. `aud` in an ID token, `client_id` in an access token: the app client ID.
5. `iss`: your user pool, for example `https://cognito-idp.us-east-1.amazonaws.com/<userpoolID>`.
6. `token_use`: `access` or `id`, whichever your API accepts.
7. Revocation: a signed, unexpired token can still be revoked, for example after a sign-out. "Offline signature and
   expiration checks can't detect revocation on their own."

In Node.js, AWS recommends the `aws-jwt-verify` library for these checks (same page).

### API Gateway authorizers

| Caller | Choose |
|---|---|
| Users of a Cognito user pool, REST API | Cognito user pool authorizer (`COGNITO_USER_POOLS`) |
| Any OIDC or OAuth 2.0 provider, HTTP API (or REST API, see below) | JWT authorizer |
| AWS services, roles, other accounts | IAM authorization, requests signed with SigV4 |
| Your own token format, or a decision on headers or IP | Lambda authorizer |

- Cognito user pool authorizer: the client sends the ID token or the access token, usually in the `Authorization`
  header. "The identity token is used to authorize API calls based on identity claims of the signed-in user. The access
  token is used to authorize API calls based on the custom scopes."
  https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-integrate-with-cognito.html
- JWT authorizer of an HTTP API: API Gateway checks `kid`, `iss`, `aud` or `client_id`, `exp`, `nbf`, `iat` and the
  scopes of the route. Only RSA-based algorithms are supported. It caches the public key for up to two hours. AWS
  recommends route scopes, unless your API needs ID tokens, because "there is no standard mechanism to differentiate JWT
  access tokens from other types of JWTs, such as OpenID Connect ID tokens".
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html
- New in the REST API reference: the authorizer types are TOKEN, REQUEST, COGNITO_USER_POOLS and JWT, "a native JWT
  authorizer". So a REST API can also have a JWT authorizer now. Its limits differ from the HTTP API type: it
  accepts RS256, RS384 and RS512 and also ES256, ES384 and ES512, and caches keys for up to 1 hour.
  https://docs.aws.amazon.com/apigateway/latest/developerguide/rest-api-jwt-authorizer.html and
  https://docs.aws.amazon.com/apigateway/latest/developerguide/rest-api-jwt-authorizer-keys.html
  Exam questions written earlier may still pair the JWT
  authorizer with HTTP APIs only. https://docs.aws.amazon.com/apigateway/latest/api/API_CreateAuthorizer.html
- Lambda authorizer of a REST API: two types. TOKEN reads one bearer token; REQUEST reads headers, query string
  parameters, `stageVariables` and `$context` variables. The function "returns an IAM policy as the output".
  https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-use-lambda-authorizer.html An HTTP API
  differs: its Lambda authorizer may also return a Boolean, and caching is on only when you set a TTL.
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-lambda-authorizer.html
- Authorizer cache of a REST API: `authorizerResultTtlInSeconds`, 300 by default, at most 3600 (1 hour), 0 turns it off;
  "not supported for JWT authorizers" (API_CreateAuthorizer, above). With caching on, "Ensure that your policy is
  applicable to all resources and methods across your API" (the Lambda authorizer page, above). For the REQUEST type,
  the cache key is built from the identity sources. So everything that the decision reads (a header, the source IP)
  belongs in them; otherwise a cached allow can be used again for a request with other values. This last step is a
  conclusion from the page, not a quote.
- API keys: "Don't use API keys for authentication or authorization to control access to your APIs." A valid key for
  one API in a usage plan works for all APIs in that plan. Throttling and quotas of a usage plan "are not hard limits,
  and are applied on a best-effort basis".
  https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html

## Worked example

`check_token.py` (standard library, offline) makes seven tokens and checks them in seven steps based on the Cognito
docs. It adds an explicit check of `alg`, and leaves out the `kid` lookup, key rotation and revocation. It signs with
HS256 and one shared secret, because the standard library has no RSA. Cognito uses RS256 and a public key from its JWKS.
Real output, without the decoded payload:

```text
a valid access token                  ACCEPT: sub user-1, scope orders/read
the same, payload edited to user-2    REJECT: bad signature
expired (60 min, 10 min ago)          REJECT: expired 600 s ago
for another app client                REJECT: another app client
from another user pool                REJECT: another issuer
an ID token, sent as access           REJECT: token_use is id, not access
alg none, no signature                REJECT: unexpected alg
```

The payload of the valid token is printed first. No key is needed to read it.

`auth_cache.py` is a toy of the authorizer cache; its cache key is the token. A Lambda authorizer that allows only the
method that was called gives a 403 for GET /profile 10 seconds later, because the same token finds the cached policy. A
policy for the whole API, `.../prod/*`, gives 200 to all four calls, with 2 runs of the function. TTL 0 also works, with
4 runs: one per call.

### Four cases (made up)

1. A phone app needs sign-up, sign-in, MFA and "Sign in with Google". → Cognito user pool.
2. Signed-in users upload photos straight from the phone to S3, with no long-term keys in the app. → Identity pool (or a
   presigned URL from your backend,
   https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html), with
   `${cognito-identity.amazonaws.com:sub}` in the policy.
3. A REST API, and the users already have Cognito tokens. → Cognito user pool authorizer, no code.
4. A partner sends a token in its own format, and the decision also depends on a header and the source IP. → Lambda
   authorizer of type REQUEST. If caching is on: the token, the header and the source IP in the cache key (the identity
   sources), and a policy for the whole API.

## What I take from this

Do not write your own token check when a built-in authorizer does it. The one here only shows the steps. In front of
a real API, I would take the Cognito authorizer or the JWT authorizer, and write a Lambda authorizer only when the
decision needs something they cannot read. The limit: this is a rule from the documentation and a toy. I did not
measure latency or cost. This opinion comes from the study notes of lesson 9 ("writing a Lambda authorizer to check
Cognito tokens is extra work").

## Edge cases

- A user pool alone gives no AWS credentials. To call S3 from the device, add an identity pool or a presigned URL.
- An API key proves nothing about the user. It is for usage plans: throttling and quotas, as a best effort.
- IAM Identity Center is for employees who sign in to AWS accounts, not for the customers of an app.
- A token that passes every check can still be revoked. If your app must honor a sign-out at once, an offline check is
  not enough.
- The ID token and the access token look alike to a generic JWT check. Check `token_use`, or require scopes.

## Quiz

1. A user pool or an identity pool: which one gives temporary AWS credentials?
   Answer: the identity pool.
2. Anybody can decode a JWT. What stops a user from changing the `sub` inside it?
   Answer: the signature. Any change breaks it.
3. A Lambda authorizer with a cache TTL of 300 s returns a policy only for GET /orders. The token is the cache key.
   What happens when the same token calls GET /profile 10 seconds later?
   Answer: 403. The token is the cache key, so the cached policy is used, and it does not allow that method.
4. Is an API key a security control?
   Answer: no. It is for usage plans. Use an authorizer to decide who may call.
