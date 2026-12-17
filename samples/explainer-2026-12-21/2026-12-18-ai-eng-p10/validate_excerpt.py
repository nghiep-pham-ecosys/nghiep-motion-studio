"""An excerpt of tools/validate.py in lab-to-prod at ce2a0e0, lines 207-223, unchanged. Not meant to run alone."""

def check_work_refs(value, d: dt.date, ledger: dict[str, dict], rep: Report, where: Path | str,
                    what: str) -> list[str]:
    """Check the `work:` of one calendar item or post and return its ids."""
    ids = work_ids(value)
    if ids is None:
        if value is not None:
            rep.error(where, f"{what}: work must be a ledger id or a list of ids")
        elif needs_work(d):
            rep.error(where, f"{what}: from {WORK_FROM_WEEK} every item needs work: <id> from content/work.yaml")
        return []
    for wid in ids:
        entry = ledger.get(wid)
        if entry is None:
            rep.error(where, f"{what}: work {wid!r} is not in content/work.yaml")
        elif isinstance(entry.get("merged"), dt.date) and entry["merged"] > d:
            rep.error(where, f"{what}: work {wid!r} was merged on {entry['merged']}, after {d}")
    return ids
