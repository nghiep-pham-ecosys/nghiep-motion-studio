# Lesson 2026-12-29: Shortcut distillation, stages against reflux

The merged work behind this lesson: `psl-shortcut-column` in the lab-to-prod work ledger, pull request 33 of
process-sim-lab, merged 2026-11-25. https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/33

The code was run at commit a29e0a2. The mixture is the binary case of the repository's own tests: two components, half and
half, relative volatility 2, 99 % of each to its own end, feed at its boiling point. The library is a study project. Do
not build a column with it.

## Concept

- Distillation separates two liquids by boiling. Vapour rises, liquid runs down, and they meet on many stages. On an
  equilibrium stage, the vapour that leaves is in balance with the liquid that leaves.
- Reflux is condensed top product that goes back into the column. The reflux ratio R is reflux divided by product.
  More reflux needs fewer stages. https://en.wikipedia.org/wiki/Reflux
- All vapour at the top is reflux plus product, so per mole of product it is R + 1. With a feed at its boiling point and
  constant flows, the bottom has to boil the same amount.
- Two limits. At total reflux the number of stages is smallest (Fenske, 1932). At minimum reflux the column needs infinitely
  many stages (Underwood, 1948). https://archive.nptel.ac.in/content/storage2/courses/103107096/module5/lecture4/lecture4.pdf
  (the years are from https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/shortcut_column.md)
- Between the limits, the library reads Gilliland's chart (1940). The library uses the equation of
  Molokanov and others (1972) for that curve.

## Worked example

`column_demo.py` calls the library. The vapour column is R + 1, in moles per mole of top product.

| R / R_min | R | vapour | stages |
|---|---|---|---|
| 1.05 | 2.04 | 3.04 | 38.0 |
| 1.1 | 2.13 | 3.13 | 34.1 |
| 1.2 | 2.33 | 3.33 | 29.8 |
| 1.5 | 2.91 | 3.91 | 23.6 |
| 3 | 5.82 | 6.82 | 17.0 |

The first row is 5 % above the smallest reflux. So 38 stages or 17 stages give the same products. The short column needs 2.25 times the vapour of the tall one. From 30 to
38 stages (8 more), the vapour falls by only 9 %.

The floor, by hand (Fenske). At the bottom there is 1 mole of the light component for 99 of the heavy one. At the top it is
99 to 1. So the ratio has to grow by 99 x 99 = 9801. With a relative volatility of 2, each stage at total reflux doubles the
ratio. 13 doublings give 8192, which is not enough. 14 give 16384, which is more than enough. The exact answer is
ln 9801 / ln 2 = 13.26.

The wall, by hand. For two components the smallest reflux comes from the point where the operating line touches the
equilibrium curve at the feed. The liquid there is the feed, 0.5. The vapour in balance with it is 2 x 0.5 / (1 + 0.5) =
0.667. The top product is 0.99. R_min = (0.99 - 0.667) / (0.667 - 0.5) = 1.94. The library gets the same number with the
Underwood equation, which also works for more than two components.

Between them (Gilliland): X = (R - R_min) / (R + 1), then Y from the curve, then stages = (N_min + Y) / (1 - Y).

`stage_count.py` was written for this video. It counts the stages one by one (the McCabe-Thiele method, with arithmetic in
place of a drawing) for the same case:

| R / R_min | shortcut | counted |
|---|---|---|
| 3 | 17.0 | 17 |
| 1.5 | 23.6 | 23 |
| 1.2 | 29.8 | 28 |
| 1.05 | 38.0 | 37 |
| 1.01 | 57.7 | 47 |
| 1.001 | 541.7 | 60 |

Away from the wall the shortcut is within 2 stages. At 1.01 (1 % above the
minimum) it says 58 where the count is 47, and at 1.001 (0.1 % above the minimum)
it says 542 where the count is 60. The number of stages does go to infinity at the wall, but much more slowly than the fitted curve says.
At 1.000001 the library stops with an error in place of an answer.

The textbook case in the tests: 40 % benzene, 30 % toluene, 30 % cumene, fed as vapour (Wankat, Separation Process
Engineering, 5th edition, Examples 7-1 and 7-2). N_min is 4.3804, about 4.38 (by hand: ln 931 / ln 4.7619). R_min is 0.6661 against 0.6663
in the book. Benzene to the top is 99.85 % in both. All 32 tests of this unit pass.

## Edge cases

- An equilibrium stage is not a tray. The number of stages is divided by the tray efficiency to get real trays.
  https://en.wikipedia.org/wiki/Theoretical_plate
- The relative volatility is constant here. In a real column it changes with temperature and composition.
- No component may lie between the two key components. The library refuses that case.
- There is no cost in the code. The final number of stages is "an economic balance between the cost of additional trays and
  the cost of using a higher reflux rate" (Theoretical plate, the same page).
- One lecture note gives R as 1.1 to 1.5 times the minimum (NPTEL, linked above). In this example that is between 34.1 and
  23.6 stages, about 34 and 24.
- More vapour also needs a wider column, so fewer stages do not simply mean a cheap column.

## Quiz

1. Why can no column of this case work with 13 stages?
   Answer: 13 doublings give 8192, and the separation needs 9801. That is with all of the vapour sent back as reflux.
2. The shortcut says 542 stages at 1.001 times the minimum reflux. Do you believe it?
   Answer: no. Counting gives 60. The fitted curve is not reliable that close to the wall.
3. 38 stages or 17. Which one is better?
   Answer: the code cannot say. It has no prices for steel or steam.
