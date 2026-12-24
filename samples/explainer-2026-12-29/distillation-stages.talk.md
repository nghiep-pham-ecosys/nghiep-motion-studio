<!-- Talk file of the narrated explainer for distillation-stages.md (next to this file): ledger entry psl-shortcut-column. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-29/distillation-stages.md --talk samples/explainer-2026-12-29/distillation-stages.talk.md -->
<!-- Thumbnail: "38 stages or 17?" / "Pay in steam" -->
Title: Distillation Column Design in Python: Stages vs Reflux
Job: en-2026-12-29-distillation-stages-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Distillation column design in Python. The same separation works with 38 stages or with 17, but the short column has to
  boil 2.25 times as much. One curve shows the whole choice, and near its edge the shortcut method goes badly wrong.
Bullets:
- One curve, stages against reflux, and the two limits around it
- Fenske by hand, count how often a ratio must double
- Minimum reflux by hand, then with the Underwood equation in Python
- The shortcut against a count stage by stage, 542 stages or 60
- What the code leaves out, tray efficiency, changing volatility and every price
SummaryVI: Thiết kế tháp chưng cất bằng Python. Cùng một yêu cầu tách, tháp 38 bậc hay 17 bậc đều được, nhưng tháp thấp phải đun
  sôi gấp 2,25 lần. Video đi từ một đường cong, tính tay hai giới hạn (Fenske và hồi lưu tối thiểu), đọc code, rồi đếm từng
  bậc để kiểm lại. Sát giới hạn, công thức tắt báo 542 bậc, còn đếm thật chỉ ra 60.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/33
- The unit page: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/shortcut_column.md
Sources:
- Fenske, Underwood and Gilliland, lecture notes (NPTEL): https://archive.nptel.ac.in/content/storage2/courses/103107096/module5/lecture4/lecture4.pdf
- Fenske equation: https://en.wikipedia.org/wiki/Fenske_equation
- Reflux: https://en.wikipedia.org/wiki/Reflux
- Theoretical plate and tray efficiency: https://en.wikipedia.org/wiki/Theoretical_plate

## Tall, or thirsty
Short: 38 stages or 17? Same product | The short column works too. It just boils more than twice as much, every day. | Tháp thấp vẫn chạy được, chỉ là phải đun sôi hơn gấp đôi mỗi ngày.
[image curve.png | One separation, many columns | source curve.typ, drawn from column data]
Host: Every point on this curve is a column that does the same job.
Host: This one has 38 stages. This one has only 17.
Host: Same feed, same products, same purity.
Host: So why not always build the short one?
Host: Because it has to boil 2.25 times as much liquid, all day long.
Host: You pay for height once. You pay for steam every day.
[flow How a column works | boil at the bottom -> vapour rises, liquid falls -> they meet on every stage -> cool at the top]
Host: If you've never seen a column, picture a tall steel tower.
Host: You boil the bottom, and you cool the top.
Host: Vapour climbs up, liquid runs down, and they meet on every stage.
Host: The vapour picks up the liquid that boils easily.
Host: The liquid keeps the one that doesn't.
Host: So with every stage, the vapour gets a bit purer.
[points What moves along the curve | Up: more stages, a taller column | Right: more reflux, more boiling | Same feed and same products everywhere]
Host: Reflux is top product that you condense, and send back down.
Host: It washes the rising vapour, so each stage does more work.
Host: But everything you send back must be boiled again.
Host: We'll find the two edges of this curve by hand.
Host: Then we'll catch my own code giving a very wrong answer.

## A floor and a wall
[image walls.png | The curve cannot leave this corner | source curve.typ, drawn from column data]
Host: The curve lives between two limits.
Host: At the bottom there is a floor: 13.26 stages.
Host: However much you boil, you never get below it.
Host: On the left there is a wall: a reflux ratio of 1.94.
Host: Below that, no number of stages is enough.
[points The example | Two liquids, half and half | Relative volatility: 2 | 99 % of each one goes to its own end | Feed at its boiling point | source distillation-stages.md]
Host: The example has two liquids, mixed half and half.
Host: 99 percent of the light one should leave at the top.
Host: And 99 percent of the heavy one at the bottom.
Host: The relative volatility is 2. That number says how easy the job is.
Host: Both limits are old results, and you can do them on paper.

## Count the doublings
Short: Why 13 stages are never enough | One stage doubles a ratio. The job needs a factor of 9801. Count the doublings. | Mỗi bậc nhân đôi một tỉ lệ, mà bài toán cần gấp 9801 lần.
[flow From the bottom to the top | bottom: 1 light to 99 heavy -> grow by 99 x 99 = 9801 -> top: 99 light to 1 heavy]
Host: First the floor. This is the Fenske equation, from 1932.
Host: But you don't need the equation. You can count.
Host: At the bottom, there is 1 light molecule for 99 heavy ones.
Host: At the top, it's the other way round: 99 to 1.
Host: So the ratio has to grow by 99 times 99. That's 9801.
[points One stage, with everything sent back | Volatility 2: each stage doubles the ratio | 13 doublings: 8192, not enough | 14 doublings: 16384, more than enough | Exact: ln 9801 / ln 2 = 13.26]
Host: And one stage? With a volatility of 2, it doubles the ratio.
Host: So how many times must you double to reach 9801?
Host: 13 times gives 8192. Not enough.
Host: 14 times gives 16384. More than enough.
Host: The exact answer is 13.26, and that's the floor.
Host: It holds only if you send everything back, and take no product.
Host: So it's a limit, not a design.

## The pinch at the feed
[points Smallest reflux, by hand | Liquid at the feed: 0.5 | Vapour in balance with it: 0.667 | Top product: 0.99 | R_min = (0.99 - 0.667) / (0.667 - 0.5) = 1.94]
Host: Now the wall on the left. Here we send back as little as we can.
Host: The trouble starts at the feed.
Host: The liquid there is half light, so 0.5.
Host: The vapour in balance with it is 0.667.
Host: The top product should be 0.99.
Host: Divide the two gaps, and you get 1.94.
Host: At that reflux, the stages near the feed stop making progress.
Host: Liquid and vapour are already in balance there.
Host: And when two things are in balance, nothing moves between them.
Host: Each new stage changes less than the one before.
Host: Engineers call that a pinch. You'd need infinitely many stages.
[code column_excerpt.py 3-16 hl 8-14 | process-sim-lab: the Underwood root (excerpt)]
Host: That shortcut on paper works for two liquids.
Host: For more, there is the Underwood equation, and that's what my code solves.
Host: It looks for one number, between the two volatilities.
Host: On one side the sum is too low, on the other side too high.
Host: So the code cuts the range in half, again and again.
Host: The last line turns that number into the smallest reflux.
[code test_excerpt.py 3-10 hl 5-7 | The test compares it with the hand calculation]
Host: And the test holds the paper result against the code.
Host: The floor in the first line, and 1.94 here. Both match.

## Reading between the limits
[code column_excerpt.py 18-24 hl 22-24 | process-sim-lab: Gilliland's curve (excerpt)]
Host: So we know the edges. What about the space between them?
Host: This method has no theory for that. It has a chart.
Host: Gilliland published it in 1940.
Host: One curve, that takes you from reflux to stages.
Host: The last line here is a later equation, fitted to that curve.
Host: X says how far you are from the wall.
Host: Y says how far you are from the floor.
Host: You choose the reflux, the code works out X, and reads Y.
Host: One more line turns Y into a number of stages.
Host: Please remember one word: fitted.
[output column_demo.expected 1-7 hl 3-7 | column_demo.py: the same job, five times]
Host: This is what comes out.
Host: 5 percent above the smallest reflux, you need 38 stages.
Host: At 1.5 times the minimum, about 24.
Host: At 3 times, 17.
Host: Now look at the column called vapour.
Host: That is what you condense, and boil, for each mole of product.
Host: It goes from 3.04 to 6.82.
[chart Vapour per mole of product | 38 stages = 3.04 (3.04) | 30 stages = 3.33 (3.33) | 24 stages = 3.91 (3.91) | 17 stages = 6.82 (6.82) | source column_demo.expected]
Host: Read it from the top. From 38 stages to 30, you boil a bit more.
Host: The 8 extra stages save only 9 percent.
Host: But from 24 to 17, the bill jumps.
Host: So the middle of the curve is where the choice is interesting.

## Too close to the wall
Short: My code said 542 stages. The count says 60 | A fitted curve is fine in the middle and badly wrong at the edge. | Công thức khớp tốt ở giữa, nhưng sai nặng ở sát mép.
[output stage_count.expected 1-7 hl 7-7 | stage_count.py: the shortcut, and a count stage by stage]
Host: Now the promised wrong answer.
Host: Go very close to the wall, 0.1 percent above the minimum.
Host: The shortcut says 542 stages.
Host: Is that true? For two liquids, we can check.
[code stage_count.py 19-31 hl 24-25 | stage_count.py: one stage at a time]
Host: This loop walks down the column, one stage at a time.
Host: Vapour in, liquid out, one more stage, until the bottom is pure enough.
Host: It's the classic McCabe-Thiele drawing, done with arithmetic.
[output stage_count.expected 1-7 hl 2-5 | stage_count.py: good in the middle, wrong at the edge]
Host: Away from the wall, the shortcut is good.
Host: 17 and 17. 23.6 and 23. 29.8 and 28. 38 and 37.
Host: 1 percent above the minimum, it starts to drift: 58 against 47.
Host: And at the edge, the count is 60, and not 542.
Host: The wall is real. The count does grow without end.
Host: It just grows far more slowly than the fitted curve says.
Host: Would anybody build a column there? No.
Host: But imagine a program that searches for the least steam.
Host: It walks straight to that wall, and believes the 542.
Host: My tests did not catch this. They compare two fits of the same chart.
Host: No test compares the chart with a count, stage by stage.
[output column_demo.expected 13-13 | column_demo.py: even closer, and the library refuses]
Host: Even closer, and the library stops with an error.
Host: That's honest. But the 542 came out with no warning at all.

## A case from a textbook
[output column_demo.expected 15-18 hl 16-17 | column_demo.py: three components, from a textbook]
Host: One more check, with numbers that are not mine.
Host: Benzene, toluene and cumene, from a textbook by Wankat.
Host: The fewest stages: 4.38, the same as by hand.
Host: The smallest reflux: 0.6661, and the book prints 0.6663.
Host: The book rounds on the way, so that's close enough for me.
Host: And benzene goes to the top at 99.85 percent, in both.

## No price tag anywhere
[points What this code leaves out | A stage is not a tray: divide by the tray efficiency | The volatility is constant | No component between the two that you separate | No prices, so no cheapest column | source distillation-stages.md]
Host: So which column is the best one?
Host: My code can't tell you, and that's a real limit.
Host: There is no price in it. Not for steel, and not for steam.
Host: The real answer is a balance. More trays cost money once.
Host: More reflux costs money for as long as the plant runs.
Host: These are also ideal stages. A real tray usually does less.
Host: So 24 stages can easily mean more than 24 trays.
Host: And the volatility is constant here. In a real column, it moves.
Host: And more vapour needs a wider column. So short isn't simply cheap.
Host: One lecture note says: take 1.1 to 1.5 times the minimum reflux.
Host: In this example, that's between 34 and 24 stages.
Host: That's a place to start, not a proof.
[points My view | Show the curve, not one number | Write down why you picked the point | Near the edge, count the stages | source my own view]
Host: Here is what I'd do. Don't report one column. Show the curve.
Host: One number hides the choice. The curve puts it on the table.
Host: You see where one more stage still helps, and where it doesn't.
Host: Then somebody who knows the prices can pick a point.
Host: And near an edge, check a fitted formula with a slower method.

## Pick your point
[image curve.png | Which column would you build? | source curve.typ, drawn from column data]
Host: So, back to the curve. Cheap steel, or cheap steam?
Host: It's a study project, so please don't build a column with it.
Host: But you can run it, and put in your own mixture.
Host: The code, the hand calculation and the fact check are linked below.
Host: Which point would you pick, and what would change your mind?
