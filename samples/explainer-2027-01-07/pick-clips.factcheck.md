# Fact check: Dynamic Programming State: The Bug That Counted Twice

Reviewed-by:
Date: 2027-01-07
Narration: 577bf098e1e0
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit db06825; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every factual line and
ran the script again the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson pick-clips.md, built from the merged pull request 148 of nghiep-motion-studio (merged 2026-12-24). `pick_clips.py` was run on
2026-12-28 with Python 3.12.3, and its output equals pick_clips.expected.

How it is new: no earlier video and no lab-to-prod post used this pull request, and no earlier video explains dynamic programming. The pull
request repairs the bug. The video adds a second repair that fails, and shows why.

Read these first:

- `pick_clips.py` is a small model, not the real code. The points (100 for a title, up to 30 for a cut) are rounder than in the real code, which pays
  121 for a title at 3 clips. The first timeline is the one of the test in pull request 148 (A, none, A or C).
- The 280, 180 and 260 points are from that model, not from the tool. The description says so since the second check.
- The rates (one in 7, one in 20) belong to these random timelines, with 4 to 10 clips and 3 titles. With 10 titles they are about 5 % and 2 %. With sets of
  2 clips, both wrong rules are never wrong. With titles that never repeat, too.
- "The obvious repair" was never in the repository. It is an example made for this video. The narration does not say that anybody merged it.
- The old code differs in 340 of 3,000 cases. That is not "340 worse sets": 298 have a worse score, 42 are ties in another order. The video says so.
- The issue has another number, 29 of 3,000: a valid set was there, and the next step refused the video. It is a different count of a different run.
- A review found the bug, and a coding agent wrote the repair (the commit names it). The narration says "a review found this" and "the merged code".

- [x] Code cards: pick_clips.py lines 41-54, 22-24, 33-38 and 57-63, shown unchanged - source: pick_clips.py:22
- [x] Code cards: pick_excerpt.py lines 5, 8-10 and 13-15 equal shorts.py line 372 at a521ba0~1 and lines 398-400 and 387-389 at a521ba0, without the indent - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/148 (compared by script)
- [x] Output cards: pick_clips.expected lines 1-5, 7-11, 13-19 and 21-27 equal a fresh run - source: pick_clips.expected:1
- [x] First timeline: the search says 280, its set is worth 180, the best set is worth 260 - source: pick_clips.expected:2-5
- [x] The tool cuts clips that don't overlap, and each title counts once per set - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/148 ("each title counts once per set") and docs/spec.md
- [x] A start at a chapter gives more points than a start at a sentence, and titles win over marks - source: src/motion_studio/shorts.py ("count, then Shorts, then marks"; `RANK`)
- [x] Three nice cuts give at most 90, less than one title - source: arithmetic, 3 x 30
- [x] 40 clips: 9,880 ways to take 3, and 3,838,380 ways to take 6, before the overlaps are taken out - source: arithmetic, 40 over 3 and 40 over 6
- [x] Dynamic programming keeps the best partial answer for each state, and needs optimal substructure - source: https://en.wikipedia.org/wiki/Optimal_substructure ("an optimal solution can be constructed from optimal solutions of its subproblems")
- [x] The old line pays the bonus when the title differs from the title of the clip just before - source: pick_excerpt.py:5
- [x] A test with two neighbours was there before, and passed - source: tests/test_shorts.py at a521ba0~1 (`test_a_long_titled_chapter_counts_its_short_once`)
- [x] A review found the bug; the next step refused the video; 29 of 3,000 random cases - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/137 ("Follow-up of #133 (review round 2)"; "29 of 3,000 random cases in a brute-force check")
- [x] Second timeline: with the whole chain in the score, the search still picks A, none, A with 180; the best set is B, none, A with 260 - source: pick_clips.expected:7-11
- [x] After two clips: A and none has 150, B and none has 130 - source: arithmetic, 30 + 20 + 100 and 10 + 20 + 100
- [x] State augmentation: add a state variable, and the state space gets bigger - source: https://en.wikipedia.org/wiki/Bellman_equation ("introducing new state variables (state augmentation)"; "a higher dimensional state space")
- [x] The merged code carries the used titles with each chain - source: pick_excerpt.py:8-10
- [x] 2,000 random timelines, seed 1: the neighbour rule is wrong in 283 (one in 7), the whole chain in 95 (one in 21), with titles in 0; the seeds 2 to 5 are close - source: pick_clips.expected:15-19
- [x] Pull request 148: 3,000 cases against every set, 0 differences, 340 with the old code - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/148 ("0 differences; the old code differs in 340")
- [x] Of the 340 sets, 298 have a worse score - source: both versions run again on 2026-12-28 on the cases of the test, seed 137 (not stored; the count of 340 came out the same; the second agent ran it again: 340, 298 worse, none better)
- [x] The test fails when repeated titles, clips without a title or ties happen 20 times or less - source: tests/test_shorts.py at a521ba0 (`all(v > 20 for v in seen.values())`)
- [x] 2 titles: 9 chains against 13; 10 titles: 65 against 22,505 - source: pick_clips.expected:23-27
- [x] One more title can double the work - source: arithmetic, each title is in the group or not; the limit of 6 clips slows the growth
- [x] A title leaves the state when no later clip can have it, and a normal video keeps few groups - source: pick_excerpt.py:13-15 and src/motion_studio/shorts.py ("so a normal video (each title in one stretch) keeps few groups")
- [x] 60 minutes with unique titles: 0.05 s; 22 titles that all repeat, 6 clips: more than 100 s; known limit; real videos are far from that - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/148 ("took more than 100 s"; "0.05 s at 6 Shorts") and the last comment of issue 137. Not measured again
- [x] If titles can't repeat, the neighbour rule is enough - source: pick_excerpt.py:5 (without repeats, the clip before never has the same title, and every title is new)
- [x] Quiz: "never twice in a row" needs the last step size; "at most 2 times in all" needs a count for each size - source: reasoning, given in pick-clips.md
- [ ] Opinion of the author: before he trusts a search that keeps only the best, he wants one sentence that says what the state forgets, and a slow version that tries everything in the tests; the limit is that this covers only small cases and only the rule that was written down - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: the second bug is worse than the first, because every number is right and only the answer is wrong - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: if you own the input, forbidding repeated titles may be the better repair - source: the author; new for this video, issue 137 names the option. Waiting for Nghiep
