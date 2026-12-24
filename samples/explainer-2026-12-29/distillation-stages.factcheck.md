# Fact check: Distillation Column Design in Python: Stages vs Reflux

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-29
Narration: da8b8c42f8a8
Re-checked: 2026-12-24 independent agent (every claim and the narration, against process-sim-lab at a29e0a2, the lecture notes and the example output)

Draft of 2026-12-24. An independent agent compared the claims with their sources on 2026-12-24 and ticked the ones they support.
The opinions and the lines without a source were ticked on 2026-12-24, after the approval of Nghiep.

Source: the study lesson distillation-stages.md, built from the merged work `psl-shortcut-column` (process-sim-lab pull
request 33, merged 2026-11-25; no lab-to-prod post used it). The video is narrated by the cloned voice of the author.

Runs on 2026-12-24 with the local clone of process-sim-lab at a29e0a2: `column_demo.py`, `stage_count.py`,
`curve_points.py` (each output equals its stored file) and the 32 tests of tests/test_shortcut_column.py (all pass). The
pictures curve.png and walls.png are drawn by curve.typ from curve_points.csv.

Read these first:

- NEW, and in no post, pull request or test: near the minimum reflux the shortcut is far off. At 1.001 times R_min the library
  returns 541.7 stages, and a stage-by-stage count gives 60. Found on 2026-12-24 while this script was written. It is a
  limit of the fitted Gilliland curve, not a coding error: the library follows its equation. No issue was opened for it.
- The count (`stage_count.py`) uses the same assumptions as the shortcut and works for two components only. It gives whole
  stages; the shortcut does not round.
- "Boils 2.25 times as much" is (R + 1) of both columns, per mole of top product. It holds for constant flows and a feed at
  its boiling point. It is not a steam bill.
- Not opened for this check: the books of Wankat and of Seader, and the papers of Fenske, Underwood, Gilliland and Molokanov.
  The printed values 0.6663 and 0.9985 are from the notes in the repository's test file.
- Drift between sources: the NPTEL lecture prints 117.0 in the Gilliland equation, and the library has 117.2. The video
  does not read the constant aloud.
- "My code" and "my tests" cover work that was done with a coding agent.

- [x] Code cards: column_excerpt.py lines 3-16 and 18-24, unchanged from the library - source: column_excerpt.py:3 equals shortcut_column.py lines 187-200, column_excerpt.py:18 equals lines 213-217 and 109, at a29e0a2
- [x] Code card: test_excerpt.py lines 3-10, unchanged from the tests - source: test_excerpt.py:3 equals tests/test_shortcut_column.py lines 133-140 at a29e0a2
- [x] Code card: stage_count.py lines 19-31, shown unchanged - source: stage_count.py:19
- [x] Output cards: column_demo.expected lines 1-7, 13 and 15-18, and stage_count.expected lines 1-7, equal a fresh run - source: column_demo.expected:1 and stage_count.expected:1
- [x] Pictures: the curve and the three points (38, 24 and 17 stages) - source: curve_points.csv and column_demo.expected:3-7
- [x] 38 stages at 1.05 times the smallest reflux, 34 at 1.1, 30 at 1.2, 24 at 1.5, 17 at 3 times (rounded) - source: column_demo.expected:3-7
- [x] 17 stages in place of 38 need 2.25 times the vapour; the vapour goes from 3.04 to 6.82 - source: column_demo.expected:9 and column_demo.expected:3-7
- [x] The 8 stages from 30 to 38 save only 9 percent - source: column_demo.expected:11
- [x] By hand, the vapour at the top is reflux plus product, so R + 1 per mole of product - source: https://archive.nptel.ac.in/content/storage2/courses/103103035/module5/lec7.pdf (page 2, "V1 = LD + D")
- [x] Reflux is condensed top product that goes back into the column; more reflux needs fewer stages - source: https://en.wikipedia.org/wiki/Reflux ("for a given desired separation, the more reflux is provided, the fewer theoretical plates are required")
- [x] How a column works: boiled at the bottom, cooled at the top, vapour up, liquid down - source: https://en.wikipedia.org/wiki/Continuous_distillation ("heating with a reboiler at the bottom of a column and cooling by condensed reflux at the top")
- [x] The floor is at total reflux (no product); Fenske, 1932 - source: https://en.wikipedia.org/wiki/Fenske_equation ("derived in 1932"; "the minimum number of theoretical plates required at total reflux")
- [x] By hand, 99 x 99 = 9801, 13 doublings are 8192, 14 are 16384, and ln 9801 / ln 2 = 13.26 - source: arithmetic; column_demo.expected:1 and tests/test_shortcut_column.py (N_min = 2 ln 99 / ln 2 = 13.2587)
- [x] At the minimum reflux a column needs infinitely many stages - source: https://archive.nptel.ac.in/content/storage2/courses/103107096/module5/lecture4/lecture4.pdf ("a column cannot operate under this condition because of the requirement of infinite stages")
- [x] By hand, the smallest reflux is (0.99 - 0.667) / (0.667 - 0.5) = 1.94, at the pinch at the feed - source: tests/test_shortcut_column.py, notes ("R_min = (x_D - y*) / (y* - x*) = (0.99 - 2/3) / (1/6) = 1.94") and column_demo.expected:1
- [x] The Underwood equation finds one number between the two volatilities; the code halves the range until it is found - source: column_excerpt.py:6-15 and the NPTEL lecture above (Underwood equation)
- [x] The Underwood equation also works for more than two components - source: the NPTEL lecture above (multicomponent column) and column_demo.expected:15-18
- [x] Gilliland's chart is from 1940, and the last line of the card is a later equation for that chart - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/shortcut_column.md (Sources: Gilliland 1940, Molokanov et al. 1972)
- [x] The shortcut against the count: 17 and 17, 23.6 and 23, 29.8 and 28, 38 and 37; 58 against 47 at 1.01 times; 542 against 60 at 1.001 times - source: stage_count.expected:2-7
- [x] The counting method is McCabe-Thiele - source: https://en.wikipedia.org/wiki/McCabe%E2%80%93Thiele_method
- [x] The count grows without end near the wall, but slowly - source: stage_count.expected:5-7 and the NPTEL lecture above; counted on 2026-12-24 and not shown: 74 at 1.0001, 87 at 1.00001 and 100 at 1.000001 times
- [x] The tests compare the curve with another fit of the same chart, and no test compares it with a stage-by-stage count - source: tests/test_shortcut_column.py (GillilandTest.test_close_to_eduljee_fit, for X from 0.01 to 0.9; at 1.001 times the minimum X is 0.00066) at a29e0a2
- [x] Even closer (1.000001 times), the library stops with an error; at 542 it gives no warning - source: column_demo.expected:13 and stage_count.expected:7
- [x] Textbook case: 4.38 stages; smallest reflux 0.6661 against 0.6663 printed; benzene 99.85 percent in both - source: column_demo.expected:15-18 and evals/cases/11-shortcut-column.json (Wankat, 5th ed., Examples 7-1 and 7-2)
- [x] A stage is not a tray, and a real tray usually does less than one stage: real trays are stages divided by the tray efficiency - source: https://en.wikipedia.org/wiki/Theoretical_plate ("divided by the tray efficiency, E, to determine the actual number of trays")
- [x] The final number is a balance between more trays and more reflux - source: https://en.wikipedia.org/wiki/Theoretical_plate ("an economic balance between the cost of additional trays and the cost of using a higher reflux rate")
- [x] More vapour needs a wider column - source: https://en.wikipedia.org/wiki/Souders%E2%80%93Brown_equation (the highest vapour speed; "used for the same purpose in designing trayed fractionating columns")
- [x] The limits: constant volatility, no component between the two keys, no prices - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/shortcut_column.md (Assumptions; "The keys must be adjacent")
- [x] One lecture note takes 1.1 to 1.5 times the minimum reflux; here that is 34 to 24 stages - source: the NPTEL lecture above ("R = (1.1 – 1.5) Rmin") and column_demo.expected:4-6
- [x] Opinion of the author: show the curve, not one number, and write down why you picked the point - source: the author; close to his approved view in the video of 2026-12-25 ("print both widths"). Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: near an edge, check a fitted formula with a slower method - source: the author; it follows from stage_count.expected:6-7. Approved by Nghiep on 2026-12-24
