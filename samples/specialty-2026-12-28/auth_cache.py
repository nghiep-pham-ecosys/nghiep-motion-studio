"""A toy of API Gateway's authorizer cache, to show one trap of Lambda authorizers. Written for this video;
Python 3.12, stdlib only. Run:  python3 auth_cache.py   (offline; this is not AWS code)

With caching on, API Gateway keeps the policy that the authorizer returned, per token, for the TTL (default 300 s), and
does not call the function again. The AWS docs: "Ensure that your policy is applicable to all resources and methods
across your API." Policy matching here is simplified: a trailing * matches anything after it.
"""
API = "arn:aws:execute-api:us-east-1:123456789012:a1b2c3/prod"


def narrow(method_arn):  # allows only the method that was called first
    return method_arn


def wide(method_arn):  # allows every method of the API for this caller
    return API + "/*"


def run(label, authorizer, ttl=300):
    cache, calls = {}, 0
    print(f"{label}, TTL {ttl} s")
    for t, verb, path in [(0, "GET", "/orders"), (10, "GET", "/profile"), (20, "POST", "/orders"),
                          (400, "GET", "/profile")]:
        arn, token = f"{API}/{verb}{path}", "token-of-user-1"
        hit = token in cache and t - cache[token][0] < ttl
        if not hit:
            calls += 1
            cache[token] = (t, authorizer(arn))
        allowed = cache[token][1]
        ok = arn == allowed or (allowed.endswith("*") and arn.startswith(allowed[:-1]))
        print(f"  t={t:>3} s  {verb:<4} {path:<9} {'cached' if hit else 'Lambda'}  {'200' if ok else '403'}")
    print(f"  the Lambda function ran {calls} times")


run("a policy for the called method only", narrow)
run("a policy for the whole API", wide)
run("a policy for the called method only", narrow, ttl=0)
