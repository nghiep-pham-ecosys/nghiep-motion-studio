"""Check a JSON web token in seven steps based on the Cognito docs. Written for this video; Python 3.12, stdlib only.

Run:  python3 check_token.py   (offline: no AWS account, no network; every token is made up here)

One difference from Cognito: Cognito signs with RS256, an RSA key pair. You check with the public key whose kid
matches, from https://cognito-idp.<Region>.amazonaws.com/<userPoolId>/.well-known/jwks.json. The standard library has
no RSA, so this demo signs with HS256 and one shared secret. The steps after the signature are the same.
"""
import base64
import hashlib
import hmac
import json

SECRET = b"demo-secret-not-for-real-use"
POOL = "https://cognito-idp.us-east-1.amazonaws.com/us-east-1_EXAMPLE"
CLIENT = "example-app-client"
NOW = 1_798_000_000  # a fixed clock, so that the output never changes


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def make(claims, alg="HS256"):
    head = b64(json.dumps({"alg": alg, "kid": "demo-key"}).encode())
    body = b64(json.dumps(claims).encode())
    sig = b64(hmac.new(SECRET, f"{head}.{body}".encode(), hashlib.sha256).digest()) if alg == "HS256" else ""
    return f"{head}.{body}.{sig}"


def check(token, want="access"):
    parts = token.split(".")
    if len(parts) != 3:
        return "REJECT: not three parts"
    head, body, sig = parts
    if json.loads(unb64(head)).get("alg") != "HS256":  # Cognito: RS256, with the key of the same kid
        return "REJECT: unexpected alg"
    good = b64(hmac.new(SECRET, f"{head}.{body}".encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, good):
        return "REJECT: bad signature"
    c = json.loads(unb64(body))
    if c["exp"] <= NOW:
        return f"REJECT: expired {NOW - c['exp']} s ago"
    if c.get("aud", c.get("client_id")) != CLIENT:  # ID token: aud; access token: client_id
        return "REJECT: another app client"
    if c["iss"] != POOL:
        return "REJECT: another issuer"
    if c["token_use"] != want:
        return f"REJECT: token_use is {c['token_use']}, not {want}"
    return f"ACCEPT: sub {c['sub']}, scope {c.get('scope', '-')}"


access = {"sub": "user-1", "iss": POOL, "client_id": CLIENT, "token_use": "access", "scope": "orders/read",
          "iat": NOW - 600, "exp": NOW + 3000}
good = make(access)
head, body, sig = good.split(".")
forged = head + "." + b64(json.dumps({**access, "sub": "user-2"}).encode()) + "." + sig
cases = {
    "a valid access token": good,
    "the same, payload edited to user-2": forged,
    "expired (60 min, 10 min ago)": make({**access, "iat": NOW - 4200, "exp": NOW - 600}),
    "for another app client": make({**access, "client_id": "other-app"}),
    "from another user pool": make({**access, "iss": POOL.replace("EXAMPLE", "OTHER")}),
    "an ID token, sent as access": make({k: v for k, v in access.items() if k not in ("client_id", "scope")}
                                        | {"token_use": "id", "aud": CLIENT}),
    "alg none, no signature": make(access, alg="none"),
}
print("the payload of the valid token, decoded (no key is needed to read it):")
for key, value in json.loads(unb64(body)).items():
    print(f"  {key:<10}{value}")
for name, token in cases.items():
    print(f"{name:<38}{check(token)}")
