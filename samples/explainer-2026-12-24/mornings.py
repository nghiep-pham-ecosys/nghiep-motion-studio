"""How often did a scheduled run wait for 08:15? Written for this video; Python 3.12, stdlib only.

Run:  python mornings.py
runs.csv: start and end of every scheduled run of publish.yml in lab-to-prod, 17 Nov to 17 Dec 2026, from
  gh run list --workflow publish.yml --event schedule --json createdAt,updatedAt
A morning is "ok" when a run started before 08:15 local time (UTC+7) and ended at 08:15: it waited for the slot.
"""
import csv
import datetime as dt
from pathlib import Path

LOCAL = dt.timezone(dt.timedelta(hours=7))
SLOT = dt.time(8, 15)
runs = [[dt.datetime.fromisoformat(t).astimezone(LOCAL) for t in (r["started_utc"], r["ended_utc"])]
        for r in csv.DictReader(Path(__file__).with_name("runs.csv").open())]


def morning(day):
    ended = [e for s, e in runs if s.date() == day and s.time() < SLOT and (e.hour, e.minute) == (8, 15)]
    return "ok" if ended else "late"


first, last = dt.date(2026, 11, 18), dt.date(2026, 12, 17)  # the first morning after the fix, and today
days = [first + dt.timedelta(n) for n in range((last - first).days + 1)]
days = [d for d in days if d.weekday() < 6]  # Monday to Saturday, as in the cron
print("week of   Mon   Tue   Wed   Thu   Fri   Sat")
for monday in sorted({d - dt.timedelta(d.weekday()) for d in days}):
    week = [monday + dt.timedelta(n) for n in range(6)]
    print(f"{monday:%d %b} ", "".join(f"{morning(d) if d in days else '-':>6}" for d in week))
ok = sum(morning(d) == "ok" for d in days)
print(f"{len(days)} mornings: {ok} ok, {len(days) - ok} late")
for d in days:
    if morning(d) == "late":
        after = min(s for s, e in runs if s.date() == d and s.time() > dt.time(1, 30))
        print(f"  {d:%a %d %b}: first run after the night started at {after:%H:%M}")
