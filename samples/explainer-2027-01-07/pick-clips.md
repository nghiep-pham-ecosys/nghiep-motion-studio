# Lesson 2027-01-07: Dynamic programming: the state must know everything that a later choice can still change

The merged work behind this lesson: pull request 148 of nghiep-motion-studio, "count each short title once per set in the shorts pick",
merged 2026-12-24. https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/148 , issue
https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/137

`pick_clips.py` was written for this video on 2026-12-28. It is a small model of that bug: three searches that differ only in what they
score and what they remember, and a fourth one that tries every set. The links were opened on 2026-12-28.

## Concept

- **The job:** the tool cuts a few short clips from one long video. Clips must not overlap. A title belongs to a clip, and each title counts
  once per set. More titles are better than nicer cuts.
- **Dynamic programming (DP):** build the answer step by step, and keep only the best partial answer for each state. It needs optimal
  substructure: "an optimal solution can be constructed from optimal solutions of its subproblems".
  https://en.wikipedia.org/wiki/Optimal_substructure
- **State:** what the search remembers about a partial answer. If a later choice depends on something that is not in the state, the search
  throws away partial answers that it still needs. The repair is called state augmentation: put the missing fact into the state. The price
  is a bigger state space. https://en.wikipedia.org/wiki/Bellman_equation

## Worked example

### 280 points, worth 180

Four clips, up to 3 in a set. Each different title is worth 100 points. That is more than three clips can bring together (3 x 30 = 90), so a title
always wins, and not 10 or 30 points, which a nice cut could beat.

| Clip | Title | Points |
|---|---|---|
| 0 to 50 | A | 30 |
| 50 to 100 | none | 20 |
| 100 to 150 | A | 30 |
| 103 to 150 | C | 10 |

The search takes the first three. It thinks: 80 points for the clips, and 200 for two titles. That's 280. But there is only one title, so the set
is worth 180. The set with A, none, C is worth 60 + 200 = 260.

The old code compared a title only with the clip just before. Between the two A clips there is one without a title, so the second A looks new.
This is the timeline of the test in pull request 148, with rounder points. The issue counted 29 of 3,000 random cases in which the next step then
refused the video, although a valid set was there.

### Why not try all sets?

With 40 possible clips there are 9,880 ways to take 3 of them, and 3,838,380 ways to take 6. Most of these overlap, but you only know that after
you look. The search keeps one chain per last clip, so there are 40 chains to extend.

### The obvious repair is wrong too

Look at the whole chain and count every title once. The score is right now. But the search still keeps one chain for each last clip.

| Clip | Title | Points |
|---|---|---|
| 0 to 50 | A | 30 |
| 3 to 50 | B | 10 |
| 50 to 100 | none | 20 |
| 100 to 150 | A | 30 |

After two clips: A and none has 150 points, B and none has 130. The search keeps the 150. Then only A is left, and A is used already: 180. The
other chain would get 60 + 200 = 260, but it was thrown away.

So the titles that are used belong in the state. Two chains with the same last clip and different titles are two different states.

### Check it against every set

2,000 random timelines, five times. How often is the set not the best one?

| Seed | neighbour | whole chain | with titles |
|---|---|---|---|
| 1 | 283 | 95 | 0 |
| 2 | 314 | 125 | 0 |
| 3 | 330 | 114 | 0 |
| 4 | 319 | 113 | 0 |
| 5 | 329 | 106 | 0 |

The neighbour rule is wrong in 14 to 17 % of the timelines, the whole chain in 5 to 6 %. The pull request has the same kind of test for the real
code: 3,000 random timelines against every set. The merged code differs in 0 of them, the old code in 340.
Run again on 2026-12-28, 298 of these 340 sets have a worse score; the other 42 are equally good sets in another order. With the seeds 1 to 5 in
place of 137, the old code differs in 333 to 359.

The test also counts what the random cases contain: a set with a repeated title, a clip without a title, a tie. If one of them happens 20 times
or less, the test fails. So it can't be green because the cases were too kind.

### What the memory costs

6 clips, and every title comes back 7 times:

| Titles | one chain per clip | with titles |
|---|---|---|
| 2 | 9 | 13 |
| 4 | 23 | 149 |
| 6 | 37 | 1,029 |
| 8 | 51 | 5,490 |
| 10 | 65 | 22,505 |

The real code has a trick against this: when no later clip can have a title, that title leaves the state. In a normal video a title stays in one
chapter, so only a few groups are left: a 60 minute video with unique titles takes 0.05 seconds for 6 clips. The bad case is known and written
down: 60 minutes, 22 titles that all come back, 6 clips, more than 100 seconds. There are 74,613 ways to choose 6 titles out of 22.

## Edge cases

- 2,000 random cases are not a proof. They have at most 10 clips. For more, the check that tries everything gets too slow.
- The check follows the rule in the text. If the rule itself is wrong, both agree, and both are wrong.
- Another repair is to forbid the same title twice in the input. Then the neighbour rule is enough, because no title can come back. The issue names
  this way too. The pull request keeps repeated titles, because the text of a video may have them.

## Quiz

1. You climb a stair with steps of 1, 2 or 3, and you may not use the same step size twice in a row. What does the state need?
   Answer: the stair where you are, and the last step size.
2. Now each step size may be used at most 2 times in all. What does the state need?
   Answer: the stair, and how often each size was used. The last step alone is not enough.
