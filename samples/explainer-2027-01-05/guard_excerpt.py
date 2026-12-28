"""Excerpts of src/motion_studio/guard.py in pull request 126, unchanged: first commit (cab16d3) lines 82-84, merged code (527a865) lines 94-95 and 98-103. Not meant to run alone."""

# the first commit
def under_tmp(path: str | os.PathLike, roots: list[Path] | None = None) -> bool:
    resolved = Path(path).expanduser().resolve()
    return any(resolved == root or root in resolved.parents for root in (roots or tmp_roots()))


# after the review
def _inside(path: Path, roots: list[Path]) -> bool:
    return any(path == root or root in path.parents for root in roots)


def under_tmp(path: str | os.PathLike, roots: list[Path] | None = None) -> bool:
    """Whether ``path`` lies under a tmp root, as written (a venv's ``bin/python`` is a link out of the venv) or
    resolved (a link elsewhere that points into /tmp)."""
    roots = tmp_roots() if roots is None else roots
    raw = Path(os.path.abspath(os.path.expanduser(os.fspath(path))))
    return _inside(raw, roots) or _inside(raw.resolve(), roots)
