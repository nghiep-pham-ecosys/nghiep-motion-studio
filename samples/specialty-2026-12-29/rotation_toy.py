"""A toy of a password rotation: a database, a secret store and an app that keeps a copy of the secret.

Written for this video; Python 3.12, stdlib only. Run:  python3 rotation_toy.py   (offline; this is not AWS code, and
no AWS account is used). Minutes are made up. The cache of 60 minutes copies the default of the AWS caching client.
"""


class LoginFailed(Exception):
    pass


class Database:
    def __init__(self):
        self.passwords = {"app": "old-1"}

    def login(self, secret):
        user, password = secret
        if self.passwords.get(user) != password:
            raise LoginFailed(user)
        return user


class Cached:
    """Keeps the secret for ttl minutes. ttl=None: read once at the start, like an environment variable."""

    def __init__(self, store, ttl):
        self.store, self.ttl = store, ttl
        self.refresh(0)

    def refresh(self, now):
        self.value, self.read_at = self.store["db"], now

    def get(self, now):
        if self.ttl is not None and now - self.read_at >= self.ttl:
            self.refresh(now)
        return self.value


def connect(db, cache, now):
    return f"ok as {db.login(cache.get(now))}"


def connect_with_retry(db, cache, now):
    try:
        return connect(db, cache, now)
    except LoginFailed:
        cache.refresh(now)  # maybe the password was rotated: read it again
        return f"ok as {db.login(cache.value)}, after 1 refresh"  # a second failure is a real error


def rotate_same_user(db, store):
    db.passwords["app"] = "new-2"
    store["db"] = ("app", "new-2")


def rotate_second_user(db, store):  # the old user stays valid until the next rotation
    db.passwords["app_clone"] = "new-2"
    store["db"] = ("app_clone", "new-2")


def run(title, connect_with, ttl, rotate):
    db, store = Database(), {"db": ("app", "old-1")}
    cache, rotated = Cached(store, ttl), False
    print(title)
    for now in (0, 10, 21, 45, 61, 90):
        if now > 20 and not rotated:
            rotate(db, store)
            rotated = True
            print("  min 20  -- the password is rotated --")
        try:
            result = connect_with(db, cache, now)
        except LoginFailed:
            result = "LOGIN FAILED"
        print(f"  min {now:>2}  {result}")


run("1. cache of 60 min", connect, 60, rotate_same_user)
run("2. read once at the start (environment variable)", connect, None, rotate_same_user)
run("3. cache of 60 min, refresh and retry once", connect_with_retry, 60, rotate_same_user)
run("4. cache of 60 min, two alternating users", connect, 60, rotate_second_user)
