"""Who asks for a package, and does their range allow the version you want? Written for this video; Python 3.12,
stdlib only.

Run:  python3 why_blocked.py
lock_excerpt.json: the packages that ask for css-what, svgo and fast-xml-parser in the blog of lab-to-prod (at
ce2a0e0, pull request 94) and for semver in its video renderer (at 134e4ef, pull request 92), trimmed from the two
package-lock.json files. Only caret ranges (^) and exact versions are handled, which is all these entries use.
"""
import json
from pathlib import Path


def version(text):
    return tuple(int(part) for part in text.split("."))


def allows(rng, wanted):
    """npm caret rule: ^1.2.3 allows >=1.2.3 <2.0.0, ^0.3.0 allows >=0.3.0 <0.4.0; no caret means exactly."""
    if not rng.startswith("^"):
        return version(rng) == version(wanted)
    low = version(rng[1:])
    first = next((i for i, n in enumerate(low) if n), len(low) - 1)  # the left-most non-zero part may not change
    return version(wanted) >= low and version(wanted)[:first + 1] == low[:first + 1]


lock = json.loads(Path(__file__).with_name("lock_excerpt.json").read_text())
blog = next(v for k, v in lock.items() if k.startswith("blog/"))
render = next(v for k, v in lock.items() if k.startswith("render/"))


def report(packages, name, wanted, label):
    print(f"{name} {packages['node_modules/' + name]['version']} is installed; {label} {wanted}")
    for path, entry in packages.items():
        rng = entry.get("asks", {}).get(name)
        if rng:
            print(f"  {path.removeprefix('node_modules/'):<34}{entry['version']:<9}asks {rng:<8}"
                  f"-> allows {wanted}? {'yes' if allows(rng, wanted) else 'NO'}")


print("blog, pull request 94")
report(blog, "fast-xml-parser", "5.12.1", "the patch moved it to")
report(blog, "css-what", "8.1.0", "the fix is in")
report(blog, "svgo", "4.1.0", "the newest is")
print()
print("video renderer, pull request 92: the override says ^7.8.6 for every semver")
report(render, "semver", "7.8.6", "the override installs")
