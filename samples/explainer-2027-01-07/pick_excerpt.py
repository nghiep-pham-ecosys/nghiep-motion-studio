"""Excerpts of `pick` in src/motion_studio/shorts.py, unchanged but for the indent: before pull request 148 (a521ba0~1)
line 372, merged code (a521ba0) lines 387-389 and 398-400. Not meant to run alone."""

# before: compare with the clip just before
total = value + score + (bonus if key and key != jkey else 0)

# after: carry the titles that are already used
for used, (total, chain) in pool.items():
    new = key is not None and key not in used
    _keep(out[i], used | {key} if new else used, (total + score + (bonus if new else 0), (i, *chain)))

# after: forget a title that can't come back
while expired < len(expiry) and expiry[expired][0] < w.start_frame:
    gone.add(expiry[expired][1])
    expired += 1
