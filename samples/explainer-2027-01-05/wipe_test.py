"""Which of these paths die when the tmp folder is emptied? Four checks answer, and then the folder is emptied.

Written for this video. Run from the root of nghiep-motion-studio (commit e48be01):  PYTHONPATH=src python3 wipe_test.py
Python 3.12 on Linux. Nothing touches the real /tmp folder's other files: two new folders stand in for /tmp and for home.
"""
import os
import shutil
import tempfile
import venv
from pathlib import Path

from motion_studio import guard


def inside(path, tmp):
    return path == tmp or tmp in path.parents


def by_text(path, tmp):
    return str(path).startswith(str(tmp))


def resolved(path, tmp):
    return inside(path.resolve(), tmp)


def merged(path, tmp):
    return guard.under_tmp(path, [tmp])  # the code of pull request 126


def places(path):
    """Every place that the path goes through, one step at a time, links included."""
    todo, here, links = list(reversed(path.parts)), Path("/"), 0
    while todo:
        part = todo.pop()
        here = here.parent if part == ".." else here / part
        yield here
        if here.is_symlink():
            links += 1
            if links > 40:
                raise OSError(f"too many links: {path}")
            todo += reversed(Path(os.readlink(here)).parts)
            here = here.parent


def every_step(path, tmp):
    return any(inside(place, tmp) for place in places(path))


def build(tmp, home):
    """Six paths: files, a real venv, and links in both directions."""
    old = tmp.with_name(tmp.name + "-old")  # a neighbour: the same first letters, another folder
    for folder in (tmp / "job", home / "job", old):
        folder.mkdir()
    for file in (tmp / "job/scenes.json", home / "job/scenes.json", old / "scenes.json"):
        file.write_text("{}")
    venv.create(tmp / "venv", symlinks=True, with_pip=False)
    (home / "link.json").symlink_to(tmp / "job/scenes.json")
    (home / "venv").symlink_to(tmp / "venv")
    return {
        "tmp/job/scenes.json": tmp / "job/scenes.json",
        "tmp/venv/bin/python": tmp / "venv/bin/python",
        "home/link.json": home / "link.json",
        "home/venv/bin/python": home / "venv/bin/python",
        "tmp-old/scenes.json": old / "scenes.json",
        "home/job/scenes.json": home / "job/scenes.json",
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as parent:
        tmp, home = Path(parent).resolve() / "tmp", Path(parent).resolve() / "home"
        tmp.mkdir()
        home.mkdir()
        paths = build(tmp, home)
        checks = (by_text, resolved, merged, every_step)
        answers = {name: [check(path, tmp) for check in checks] for name, path in paths.items()}
        assert all(path.exists() for path in paths.values())
        for item in list(tmp.iterdir()):  # what a restart does: the folder stays, its content goes
            shutil.rmtree(item)
        print(f"{'path':<22}" + "".join(f"{check.__name__:>11}" for check in checks) + f"{'after':>8}")
        wrong = [0] * len(checks)
        for name, path in paths.items():
            gone = not path.exists()
            wrong = [count + (said != gone) for count, said in zip(wrong, answers[name])]
            cells = "".join(f"{'in tmp' if said else '-':>11}" for said in answers[name])
            print(f"{name:<22}{cells}{'gone' if gone else 'there':>8}")
        print(f"{'wrong answers':<22}" + "".join(f"{count:>11}" for count in wrong))
