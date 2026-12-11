# Fact check: d2l unit 2: derivatives, autograd and probability in PyTorch

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-03
Narration: a5931923de36

Source: the study notes notes.en.md and the code and run outputs next to them.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-03): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Every number comes from
the run of the book's PyTorch code on 2026-12-03 (run/*.txt, versions in run/versions.json), from our extra
checks (run/mistakes.txt) and worked numbers of the text (run/worked.txt), or from the notes, which copy those
outputs. Code cards show lines of those files unchanged. The coin cells are random: another run prints other
counts.

- [x] Code card: 2.4-calculus.txt lines 14-24, shown unchanged - source: 2.4-calculus.txt:14
- [x] Code card: 2.4-calculus.txt lines 29-38, shown unchanged - source: 2.4-calculus.txt:29
- [x] Code card: 2.4-calculus.txt lines 78-82, shown unchanged - source: 2.4-calculus.txt:78
- [x] Code card: worked.txt lines 2-6, shown unchanged - source: worked.txt:2
- [x] Code card: mistakes.txt lines 2-10, shown unchanged - source: mistakes.txt:2
- [x] Code card: 2.5-autograd.txt lines 10-23, shown unchanged - source: 2.5-autograd.txt:10
- [x] Code card: 2.5-autograd.txt lines 25-32, shown unchanged - source: 2.5-autograd.txt:25
- [x] Code card: 2.5-autograd.txt lines 34-39, shown unchanged - source: 2.5-autograd.txt:34
- [x] Code card: 2.5-autograd.txt lines 44-49, shown unchanged - source: 2.5-autograd.txt:44
- [x] Code card: 2.5-autograd.txt lines 54-68, shown unchanged - source: 2.5-autograd.txt:54
- [x] Code card: 2.5-autograd.txt lines 73-82, shown unchanged - source: 2.5-autograd.txt:73
- [x] Code card: 2.5-autograd.txt lines 84-91, shown unchanged - source: 2.5-autograd.txt:84
- [x] Code card: mistakes.txt lines 11-19, shown unchanged - source: mistakes.txt:11
- [x] Code card: 2.6-probability.txt lines 14-24, shown unchanged - source: 2.6-probability.txt:14
- [x] Code card: 2.6-probability.txt lines 26-33, shown unchanged - source: 2.6-probability.txt:26
- [x] Code card: worked.txt lines 7-10, shown unchanged - source: worked.txt:7
- [x] Code card: worked.txt lines 11-15, shown unchanged - source: worked.txt:11
- [x] Code card: worked.txt lines 16-20, shown unchanged - source: worked.txt:16
- [x] Code card: mistakes.txt lines 20-27, shown unchanged - source: mistakes.txt:20
- [x] Code card: 2.7-lookup-api.txt lines 17-30, shown unchanged - source: 2.7-lookup-api.txt:17
- [x] Code card: mistakes.txt lines 28-30, shown unchanged - source: mistakes.txt:28
- [x] "Dive into Deep Learning, unit 2" (welcome panel) - source: 2 at notes.en.md:6
- [x] "2.4 Calculus" (welcome panel) - source: 2.4 at notes.en.md:20
- [x] "2.5 Automatic differentiation" (welcome panel) - source: 2.5 at notes.en.md:20
- [x] "2.6 Probability and statistics" (welcome panel) - source: 2.6 at notes.en.md:20
- [x] "2.7 Documentation" (welcome panel) - source: 2.7 at notes.en.md:20
- [x] "Hello, and welcome to unit 2 of my notes on Dive into Deep Learning." (welcome-1) - source: 2 at notes.en.md:6
- [x] "This video covers four sections of chapter 2." (welcome-3) - source: 2 at notes.en.md:8
- [x] "As in unit 1, I ran the book's PyTorch code myself." (welcome-5) - source: 1 at notes.en.md:48
- [x] "Python 3.9.25, torch 2.0.0+cu118, d2l 1.0.3" (welcome panel) - source: 3.9 at notes.en.md:22, 2.0 at notes.en.md:22, 1.0 at notes.en.md:22
- [x] "8 + 13 + 6 + 4 cells, about 19 s" (welcome panel) - source: 8 at notes.en.md:23, 13 at notes.en.md:23, 6 at notes.en.md:23, 4 at notes.en.md:23, 19 at notes.en.md:24
- [x] "2 figures" (welcome panel) - source: 2 at notes.en.md:3
- [x] "Python 3.9, torch 2.0.0 built for CUDA 11.8, and d2l 1.0.3." (welcome-9) - source: 3.9 at notes.en.md:22, 2.0 at notes.en.md:22, 11.8 at notes.en.md:22, 1.0 at notes.en.md:22
- [x] "The four sections had 8, 13, 6 and 4 cells." (welcome-10) - source: 8 at notes.en.md:23, 13 at notes.en.md:23, 6 at notes.en.md:23, 4 at notes.en.md:12
- [x] "They ran in about 19 seconds, and two of them drew a figure." (welcome-11) - source: 19 at notes.en.md:24
- [x] "Let's start with section 2.4, calculus." (2-4-derivatives-1) - source: 2.4 at notes.en.md:6
- [x] "f(x) = 3x² - 4x, and the slope at x = 1" (2-4-derivatives panel) - source: 1 at notes.en.md:67
- [x] "The book's function is f of x equals 3 x squared, minus 4 x." (2-4-derivatives-7) - source: 3 at notes.en.md:82, 4 at notes.en.md:9
- [x] "By hand, its derivative is 6 x minus 4." (2-4-derivatives-8) - source: 6 at notes.en.md:23, 4 at notes.en.md:9
- [x] "So at x equals 1, the slope is exactly 2." (2-4-derivatives-9) - source: 1 at notes.en.md:67, 2 at notes.en.md:67
- [x] "With h equal to 0.1, the estimate is 2.3." (2-4-derivatives-11) - source: 0.1 at notes.en.md:243, 2.3 at notes.en.md:57
- [x] "Then 2.03, then 2.003, and so on." (2-4-derivatives-12) - source: 2.03 at notes.en.md:58, 2.003 at notes.en.md:59
- [x] "The last line, with h equal to 0.00001, printed 2.00003." (2-4-derivatives-13) - source: 0.00001 at notes.en.md:61, 2.00003 at notes.en.md:89
- [x] "In fact, for this function the error is exactly 3 times h." (2-4-derivatives-15) - source: 3 at notes.en.md:82
- [x] "Plot f and its tangent line at x = 1" (the-tangent-line panel) - source: 1 at notes.en.md:67
- [x] "The line has slope 2, and passes through f of 1, which is minus 1." (the-tangent-line-5) - source: 2 at notes.en.md:67, 1 at notes.en.md:67
- [x] "So the line is y equals 2 x minus 3." (the-tangent-line-6) - source: 2 at notes.en.md:67, 3 at notes.en.md:72
- [x] "f(x) and its tangent line at x = 1" (the-tangent-line panel) - source: 1 at notes.en.md:67
- [x] "The dashed line touches the curve at x equals 1, and only there." (the-tangent-line-8) - source: 1 at notes.en.md:67
- [x] "And the gradient of the squared norm of x is simply 2 x." (gradients-and-the-chain-6) - source: 2 at notes.en.md:124
- [x] "A is 1, 2, 3, 4, and x is 1 and minus 1." (gradients-and-the-chain-8) - source: 1 at notes.en.md:67, 2 at notes.en.md:4, 3 at notes.en.md:82, 4 at notes.en.md:7
- [x] "Autograd's gradient and the formula both printed minus 3, minus 3." (gradients-and-the-chain-9) - source: 3 at notes.en.md:82
- [x] "In float64, h of ten to the minus eight gave 2.00000." (common-mistake-1-3) - source: 2.00000 at notes.en.md:88
- [x] "But h of ten to the minus twelve gave 2.00018." (common-mistake-1-4) - source: 2.00018 at notes.en.md:88
- [x] "With h of ten to the minus five, I got 2.00272, not 2.00003." (common-mistake-1-7) - source: 2.00272 at notes.en.md:89, 2.00003 at notes.en.md:89
- [x] "Section 2.5: autograd" (2-5-automatic-differenti panel) - source: 2.5 at notes.en.md:23
- [x] "On to section 2.5, which is about autograd." (2-5-automatic-differenti-1) - source: 2.5 at notes.en.md:23
- [x] "Here x is 0, 1, 2, 3." (2-5-automatic-differenti-7) - source: 0 at notes.en.md:71, 1 at notes.en.md:22, 2 at notes.en.md:295, 3 at notes.en.md:53
- [x] "y is 2 times the dot product of x with itself." (2-5-automatic-differenti-10) - source: 2 at notes.en.md:243
- [x] "That is 2 times 0 plus 1 plus 4 plus 9, which is 28." (2-5-automatic-differenti-11) - source: 2 at notes.en.md:143, 0 at notes.en.md:143, 1 at notes.en.md:196, 4 at notes.en.md:143, 9 at notes.en.md:124, 28 at notes.en.md:118
- [x] "After backward, x dot grad is 0, 4, 8, 12." (2-5-automatic-differenti-13) - source: 0 at notes.en.md:181, 4 at notes.en.md:120, 8 at notes.en.md:120, 12 at notes.en.md:120
- [x] "By hand, the gradient of 2 x transpose x is 4 x." (2-5-automatic-differenti-14) - source: 2 at notes.en.md:48, 4 at notes.en.md:48
- [x] "The gradient is 0, 2, 4, 6: that is 2 x." (zeroing-vectors-and-deta-6) - source: 0 at notes.en.md:124, 2 at notes.en.md:96, 4 at notes.en.md:124, 6 at notes.en.md:23
- [x] "z is u times x. So the gradient of z is just u, not 3 x squared." (zeroing-vectors-and-deta-9) - source: 3 at notes.en.md:185
- [x] "And y itself still has its graph: its gradient is still 2 x." (zeroing-vectors-and-deta-11) - source: 2 at notes.en.md:158
- [x] "This function doubles b until its norm reaches 1000, then picks a branch." (control-flow-and-mistake-2) - source: 1000 at notes.en.md:162
- [x] "The gradient printed 0, 8, 16, 24: twice the true value." (control-flow-and-mistake-8) - source: 0 at notes.en.md:175, 8 at notes.en.md:175, 16 at notes.en.md:175, 24 at notes.en.md:175
- [x] "Section 2.6: probability" (2-6-tossing-coins panel) - source: 2.6 at notes.en.md:20
- [x] "Section 2.6 is probability and statistics." (2-6-tossing-coins-1) - source: 2.6 at notes.en.md:20
- [x] "100 tosses, two ways" (2-6-tossing-coins panel) - source: 100 at notes.en.md:208
- [x] "With plain Python, 100 tosses gave 50 heads and 50 tails." (2-6-tossing-coins-5) - source: 100 at notes.en.md:256, 50 at notes.en.md:211
- [x] "PyTorch's Multinomial does the same in one call: 51 and 49." (2-6-tossing-coins-6) - source: 51 at notes.en.md:214, 49 at notes.en.md:214
- [x] "Dividing by 100 gives frequencies." (2-6-tossing-coins-7) - source: 100 at notes.en.md:205
- [x] "One run gave 0.45 and 0.55." (2-6-tossing-coins-8) - source: 0.45 at notes.en.md:220, 0.55 at notes.en.md:220
- [x] "With 10000 tosses, the frequencies were 0.4999 and 0.5001." (2-6-tossing-coins-9) - source: 10000 at notes.en.md:223, 0.4999 at notes.en.md:221, 0.5001 at notes.en.md:221
- [x] "Much closer to the true value, 0.5." (2-6-tossing-coins-10) - source: 0.5 at notes.en.md:221
- [x] "Running estimates over 10000 tosses" (2-6-tossing-coins panel) - source: 10000 at notes.en.md:223
- [x] "The book then tosses one coin 10000 times, and plots the running estimate." (2-6-tossing-coins-11) - source: 10000 at notes.en.md:223
- [x] "Then they settle on the dashed line at 0.5." (2-6-tossing-coins-13) - source: 0.5 at notes.en.md:224
- [x] "The disease affects 0.0015 of people." (bayes-theorem-7) - source: 0.0015 at notes.en.md:259
- [x] "But it gives a false alarm to 1% of healthy people." (bayes-theorem-9) - source: 1 at notes.en.md:237
- [x] "The chance of a positive test is 0.011485." (bayes-theorem-10) - source: 0.011485 at notes.en.md:238
- [x] "So after one positive test, the chance of being ill is only 0.1306." (bayes-theorem-11) - source: 0.1306 at notes.en.md:258
- [x] "It finds 0.98 of sick people, and has a false alarm rate of 0.03." (bayes-theorem-14) - source: 0.98 at notes.en.md:239, 0.03 at notes.en.md:239
- [x] "If both tests are positive, the chance of being ill is 0.8307." (bayes-theorem-15) - source: 0.8307 at notes.en.md:240
- [x] "An investment returns nothing with 0.5, 2 times with 0.4, and 10 times with 0.1." (expectation-and-mistake-3) - source: 0.5 at notes.en.md:242, 2 at notes.en.md:242, 0.4 at notes.en.md:243, 10 at notes.en.md:243, 0.1 at notes.en.md:243
- [x] "The expected return is 1.8." (expectation-and-mistake-4) - source: 1.8 at notes.en.md:243
- [x] "It printed 8.36." (expectation-and-mistake-6) - source: 8.36 at notes.en.md:244
- [x] "Its square root, the standard deviation, is 2.8914." (expectation-and-mistake-7) - source: 2.8914 at notes.en.md:244
- [x] "I repeated each experiment 1000 times." (expectation-and-mistake-10) - source: 1000 at notes.en.md:248
- [x] "With 10 tosses, the share of heads went from 0 all the way to 1." (expectation-and-mistake-11) - source: 10 at notes.en.md:249, 0 at notes.en.md:249, 1 at notes.en.md:249
- [x] "With 100 tosses, from 0.330 to 0.680." (expectation-and-mistake-12) - source: 100 at notes.en.md:249, 0.330 at notes.en.md:249, 0.680 at notes.en.md:250
- [x] "With 10000 tosses, only from 0.483 to 0.516." (expectation-and-mistake-13) - source: 10000 at notes.en.md:250, 0.483 at notes.en.md:250, 0.516 at notes.en.md:250
- [x] "Section 2.7: read the docs" (2-7-documentation panel) - source: 2.7 at notes.en.md:6
- [x] "Section 2.7 is short: how to look things up." (2-7-documentation-1) - source: 2.7 at notes.en.md:6
- [x] "It returns a tensor filled with the value 1." (2-7-documentation-8) - source: 1 at notes.en.md:283
- [x] "Of the 120 names in torch distributions, 110 do not start with an underscore." (2-7-documentation-10) - source: 120 at notes.en.md:293, 110 at notes.en.md:294
- [x] "And read the docs for the version you installed: here, torch 2.0.0." (2-7-documentation-11) - source: 2.0 at notes.en.md:295
- [x] "Question 1" (self-check-and-recap panel) - source: 1 at notes.en.md:22
- [x] "x = [0, 1, 2, 3]" (self-check-and-recap panel) - source: 0 at notes.en.md:71, 1 at notes.en.md:22, 2 at notes.en.md:3, 3 at notes.en.md:53
- [x] "y = 2 * torch.dot(x, x)" (self-check-and-recap panel) - source: 2 at notes.en.md:118
- [x] "x is 0, 1, 2, 3, and y is 2 times x dot x." (self-check-and-recap-4) - source: 0 at notes.en.md:242, 1 at notes.en.md:67, 2 at notes.en.md:242, 3 at notes.en.md:82
- [x] "Answer: 4 x, which is 0, 4, 8, 12." (self-check-and-recap-6) - source: 4 at notes.en.md:95, 0 at notes.en.md:182, 8 at notes.en.md:182, 12 at notes.en.md:182
- [x] "Question 2" (self-check-and-recap panel) - source: 2 at notes.en.md:3
- [x] "Question 3" (self-check-and-recap panel) - source: 3 at notes.en.md:53
- [x] "Its false alarm rate is 1%" (self-check-and-recap panel) - source: 1 at notes.en.md:258
- [x] "Why is P(ill given positive) only 0.1306?" (self-check-and-recap panel) - source: 0.1306 at notes.en.md:258
- [x] "To sum up unit 2." (self-check-and-recap-15) - source: 2 at notes.en.md:3
- [x] "Next: unit 3" (self-check-and-recap panel) - source: 3 at notes.en.md:317
- [x] "3.1 Linear regression" (self-check-and-recap panel) - source: 3.1 at notes.en.md:317
- [x] "3.2 Object-oriented design" (self-check-and-recap panel) - source: 3.2 at notes.en.md:317
- [x] "3.3 Synthetic regression data" (self-check-and-recap panel) - source: 3.3 at notes.en.md:317
- [x] "Next time, unit 3: our first model, linear regression." (self-check-and-recap-21) - source: 3 at notes.en.md:317
- [x] "See you in unit 3." (self-check-and-recap-24) - source: 3 at notes.en.md:317
