"""An excerpt of tools/wait_until.py in lab-to-prod at 3d9cafd, lines 24-33, unchanged. Not meant to run alone."""

def decide(now: dt.datetime, at: dt.time, tz: ZoneInfo, max_wait: dt.timedelta) -> tuple[bool, float, str]:
    """Return (go, seconds to wait, reason) for a run that started at `now` (timezone-aware)."""
    local = now.astimezone(tz)
    target = dt.datetime.combine(local.date(), at, tzinfo=tz)
    wait = dt.timedelta(seconds=round((target - local).total_seconds()))
    if wait <= dt.timedelta(0):
        return True, 0.0, f"started {local:%H:%M} after {at:%H:%M}: go now"
    if wait > max_wait:
        return False, 0.0, f"started {local:%H:%M}, {at:%H:%M} is {wait} away (> {max_wait}): skip, a later run covers it"
    return True, wait.total_seconds(), f"started {local:%H:%M}: wait {wait} until {at:%H:%M}"
