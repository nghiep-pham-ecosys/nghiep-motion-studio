# Lesson 2027-01-07: LLM evals: is 86 % better than 82 %, or the same prompt with more luck?

Track: LLM agents and evaluation, comparing two scores. Our own small Python code, written for this note.

The question of the lesson: **you change a prompt, and the score on 50 test cases goes from 82 % to 86 %. Is the new prompt better?** From these
two numbers alone, nobody can say. Take a prompt that gets each case right with a chance of 82 %, and run it twice: in 35 % of the tries, the second score is at least 4
points higher.

The links were opened on 2026-12-28. All chances come from `eval_noise.py`. It computes them exactly, with no random numbers. No model is called.

## Concept

- **An eval score is a sample.** 50 cases stand for all the questions that users will ask. Other cases, or another run, give another score. The
  paper "Adding Error Bars to Evals" (Evan Miller, 2024) treats evals like experiments, with a standard error next to each score.
  https://arxiv.org/abs/2411.00640
- **A 95 % interval** says which true rates fit a score. For right and wrong answers and a small test, the Wilson method is a good choice.
  https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- **Paired comparison:** both prompts answer the same cases. So look only at the cases that changed. Anthropic's article on the paper recommends
  it: a paired test lets you "eliminate the variance in question difficulty".
  https://www.anthropic.com/research/statistical-approach-to-model-evals
- **The exact test for the changed cases:** if the change does nothing, a changed case is fixed or broken like the toss of a fair coin. This is the exact
  form of McNemar's test. It is two-sided here: "as one-sided by a coin" counts both directions, much better and much worse. https://en.wikipedia.org/wiki/McNemar%27s_test

## Worked example

### The same prompt, twice

50 cases, and 4 points are 2 cases: 41 right is 82 %, 43 right is 86 %. One prompt is right 82 % of the time, on every case. Run it twice. How
often is the second run ahead by at least 2 cases?

The number of right answers moves from run to run: 39 in one run, 44 in the next one is normal.

By hand, with 2 cases only: both right is 0.82 x 0.82 = 67 %, both wrong is 0.18 x 0.18 = 3 %, and one of them right is the rest, 30 %. The script does the same
step 50 times.

| Cases | Chance that the same prompt looks 4 points better |
|---|---|
| 50 | 34.8 % |
| 100 | 25.9 % |
| 200 | 16.4 % |
| 500 | 5.4 % |
| 1,000 | 1.1 % |
| 2,000 | 0.1 % |

It does not depend much on the 82 %. With 50 cases it is 38 % for a prompt that is right half of the time, and 31 % for one at 90 %. With 30 easy cases and 20
hard ones it is 32 %. It falls when the model answers the same way every time: with 40 cases that are always right and 10 that are rarely
right, it is 12 %. With a model that always gives the same answers, it is 0 %. All of this is about running the same cases again. New cases bring their
own luck.

### What a score of 86 % says

| Cases | The true rate can be |
|---|---|
| 50 | 74 % to 93 % |
| 200 | 81 % to 90 % |
| 1,000 | 84 % to 88 % |

For 50 cases, 82 % lies well inside that range.

### The best of ten

Ten prompts, all equal, all at 82 %. Test each on 50 cases, and keep the best score. On average it is 89.9 %. With 3 prompts it is 86.5 %, with 20 it is
91.4 %. Nothing got better, somebody only chose the luckiest run. On new cases, the winner falls back to 82 %. With 30 easy cases and 20 hard ones, the best of
10 has 89.0 %.

### Count what changed

41 right, then 43 right. There are many ways to get there:

| Fixed | Broken | As one-sided by a coin |
|---|---|---|
| 2 | 0 | 50 % |
| 9 | 7 | 80 % |

Both are 2 cases better. In the second one, 16 cases changed, and 7 users who had a right answer now have a wrong one.

When is it more than a coin? The usual line is 5 %.

| Fixed | Broken | As one-sided by a coin |
|---|---|---|
| 5 | 0 | 6.2 % |
| 6 | 0 | 3.1 % |
| 7 | 1 | 7.0 % |
| 8 | 1 | 3.9 % |
| 9 | 2 | 6.5 % |
| 10 | 2 | 3.9 % |

By hand: 6 fixed and 0 broken is 6 times heads. That is 1 in 64, and both directions together 2 in 64: 3.1 %. So: 6 with nothing broken, 8 with one
broken, 10 with two broken.

### If you try ten prompts

The line of 5 % is for one comparison, and it has two sides: at most 2.5 % for "better by luck" and 2.5 % for "worse by luck". With 10 separate
comparisons of prompts that change nothing, the chance that at least one of them passes as better is up to 1 - 0.975^10 = 22 %. (Better or worse: up to
1 - 0.95^10 = 40 %.) So the winner of many tries needs a second test on cases that nobody has used.

### How many cases do you need?

Now the new prompt is really 4 points better. How often do the changed cases pass the 5 % line?

| Cases | It fixes 8 % and breaks 4 % | It fixes 4 % and breaks nothing |
|---|---|---|
| 50 | 5 % | 1 % |
| 200 | 30 % | 81 % |
| 500 | 70 % | 100 % (rounded) |
| 1,000 | 95 % | 100 % (rounded) |

With 50 cases, 4 % is 2 cases, and 2 to 0 is never enough. With 200 cases, 4 % is 8 cases, and 8 to 0 is clear. The same 4 points need many more cases when
the prompt also breaks something.

### Write it down like this

For each case: its number, the old result, the new result. Then four counts: right both times, wrong both times, fixed, broken. An invented example with
50 cases: 34 right both times, 0 wrong both times, 9 fixed, 7 broken. The old score is 34 + 7 = 41, the new score is 34 + 9 = 43.

## Edge cases

- "No proof" does not mean "no difference". With 50 cases, a real step of 4 points is mostly invisible. A small test finds big effects only.
- The model of the coin needs cases that do not depend on each other. 10 questions about one document are not 10 separate cases.
- The numbers for 10 prompts take the runs as separate, too. Prompts that are almost the same fail on the same cases, and then the best of ten is less lucky.
- More runs of the same 50 cases make the answer about these 50 cases better. They do not add new questions.
- A test that must always pass is another thing. The author's simulation library has 25 evaluation cases, with no LLM call, and all 25 pass. That is
  a regression test. One failure is a bug, not noise.
  https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/37
- The grader can be wrong too. If a model gives the marks, its mistakes come on top.

## Quiz

1. A new prompt fixes 7 cases and breaks 1. Is that enough for the 5 % line?
   Answer: no, it is 7.0 %. With 1 broken, it needs 8 fixed.
2. You try 20 prompts on 50 cases, and the best one has 91 %. What do you do next?
   Answer: test the winner once on new cases. The best of 20 equal prompts at 82 % has 91.4 % on average.
