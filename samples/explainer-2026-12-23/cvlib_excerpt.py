"""Excerpts of tools/cv/_cvlib.py in ecosys at 8bb4c74 (before the fix), unchanged: lines 31-32, 79-91 and 123-125. Not meant to run alone."""

ID_RX = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
NUMBER_RX = re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)*\+?(?![A-Za-z])")


def _numbers(node, owner, out, path):
    if isinstance(node, dict):
        owner = node.get("id", owner) if isinstance(node.get("id"), str) else owner
        for k, v in node.items():
            if k == "id":
                continue
            _numbers(v, owner, out, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _numbers(v, owner, out, f"{path}[{i}]")
    elif isinstance(node, (str, int, float)) and not isinstance(node, bool):
        for m in NUMBER_RX.finditer(str(node)):
            out.append((owner, m.group(0), path))


# inside check(profile):
    for owner, num, path in numbers(profile):
        if owner is None:
            errors.append(f"{path}: number {num} is not inside a fact with an id")
