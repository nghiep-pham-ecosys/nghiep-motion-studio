<!-- Talk file of the narrated specialty explainer for the study lesson eval-noise.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2027-01-07/eval-noise.md --talk samples/specialty-2027-01-07/eval-noise.talk.md -->
<!-- Thumbnail: "82% to 86%" / "Nothing changed" -->
Title: LLM Evals: Is 86% Really Better Than 82%?
Job: en-2027-01-07-eval-noise-explainer
Lang: en
Narrator: Nghiep | @host
Hook: One prompt that gets each case right with a chance of 82 percent, 50 test cases, two runs. In 35 percent of all tries, the second
  run looks at least 4 points better, and nobody changed a word. The script computes that exactly, and shows what to count in place of the score.
Bullets:
- How often the same prompt beats itself, from 50 to 2,000 cases
- What a score of 86 percent on 50 cases really says
- Ten equal prompts, and a winner with 90 percent
- Fixed and broken cases, the count that a score hides
- The 6, 8, 10 rule, worked out with a coin, and how many cases you need
SummaryVI: Cùng một prompt, mỗi case đúng với xác suất 82%, 50 test case, chạy hai lần. Có 35% khả năng lần sau trông tốt hơn ít nhất 4 điểm, dù không ai sửa gì.
  Video tính chính xác bằng Python vì sao điểm eval dao động như vậy, vì sao chọn prompt tốt nhất trong mười cái dễ bị lừa, và
  cách đếm số case được sửa, số case bị hỏng để biết thay đổi có thật hay không.
Sources:
- Adding Error Bars to Evals (Evan Miller, 2024): https://arxiv.org/abs/2411.00640
- Anthropic, a statistical approach to model evaluations: https://www.anthropic.com/research/statistical-approach-to-model-evals
- NIST handbook, confidence intervals for a proportion: https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- McNemar's test: https://en.wikipedia.org/wiki/McNemar%27s_test

## The prompt that beat itself
Short: The same prompt, 4 points better | Run it twice on 50 cases, and in 35 percent of the tries it beats itself by 4 points or more. | Chạy hai lần trên 50 case, có 35% khả năng nó tự thắng chính nó từ 4 điểm trở lên.
[points Is the new prompt better? | Old prompt: 82 % of 50 cases | New prompt: 86 % of 50 cases | One prompt, run twice: at least 4 points better in 35 % of the tries | source eval-noise.md]
Host: Your prompt had 82 percent. You change it, and now it has 86.
Host: Is the new one better?
Host: From these two numbers, nobody can say.
Host: Take one prompt that gets each case right with a chance of 82 percent.
Host: Run it twice on 50 cases.
Host: The second run can look 4 points better, or more, and nobody changed a word.
Host: How often? In 35 percent of all tries.
Host: So on 50 cases, a step of 4 points is no proof of anything.
Host: There's a better thing to count. You can even do it by hand.

## Four points are two cases
[points 50 cases | 41 right: 82 % | 43 right: 86 % | The difference: 2 cases | source eval-noise.md]
Host: First, make the numbers small again.
Host: 82 percent of 50 is 41 right answers. 86 percent is 43.
Host: So we're talking about 2 cases. That's all.
Host: A percent sign makes 2 cases look like a result.
Host: Now think of a prompt that is right 82 percent of the time.
Host: It doesn't get 41 every time. Sometimes it's 39, sometimes 44.
Host: A model can answer the same question in two ways.
Host: And other questions would give another score anyway.
[code eval_noise.py 10-15 hl 13-14 | eval_noise.py: the chance of every score]
Host: You can compute that. Start with only 2 cases.
Host: Both right: 0.82 times 0.82. That's 67 percent.
Host: Both wrong is 3 percent. And one of the two is the rest, 30.
Host: So the same prompt can show 100 percent, or 50, or nothing at all.
Host: This function does the same step 50 times. It takes the cases one by one.
Host: A case is right, or it's wrong. After 50 cases, it knows the chance of every score.
Host: There are no random numbers in here, so there's no lucky run.
[code eval_noise.py 18-21 hl 21-21 | eval_noise.py: the same prompt, twice]
Host: Then it takes two runs, and looks at every pair of scores.
Host: It adds up the pairs where the second one leads by 2 cases or more.
[output eval_noise.expected 1-8 hl 3-3 | One prompt at 82 %, run twice]
Host: 34.8 percent, with 50 cases.
Host: So do you just need more cases? Yes, but look how many.
Host: With 200 cases, it still happens 16 percent of the time.
Host: With 500, it's about 5 percent. With 1,000, about 1.
Host: But 1,000 cases with a known answer are a lot of work.

## Is 82 a lucky number?
[output eval_noise.expected 10-15 hl 11-13 | Other prompts, 50 cases]
Host: Maybe that's only true for 82 percent? I'd ask that, too.
Host: For a prompt that's right half of the time, it's 38 percent.
Host: For a very good one, at 90, it's 31.
[output eval_noise.expected 10-15 hl 14-15 | Easy and hard cases]
Host: Real cases are not all the same. Some are easy, some are hard.
Host: With 30 easy ones and 20 hard ones, it's 32 percent.
Host: The last line is different. There, 40 cases are always right.
Host: Only 10 can move at all. And the chance falls to 12 percent.
Host: And if a model gives the same answers every time, the chance is zero.
Host: So it depends on one thing. How often does your model change its mind?
Host: You can find out. Run the old prompt twice, before you touch it.
[output eval_noise.expected 17-20 hl 18-18 | What 86 % can mean]
Host: And here's another way to see it.
Host: You measured 86 percent, on 50 cases. What's the true rate?
Host: Anything from 74 to 93 percent fits. That's the usual 95 percent interval.
Host: 82 is right in the middle of that. Nothing in your data says no to it.
Host: With 200 cases, it's 81 to 90. So 82 still fits, just.
Host: Only with 1,000 cases does the range get narrow: 84 to 88.
Host: The method is called Wilson, and it's a good one for small tests.
Host: But two ranges side by side are a weak tool. We can do better.

## Ten prompts, one winner
Short: Ten equal prompts, and one wins with 90 % | Keep the best score of ten, and you keep the luck. | Giữ điểm cao nhất trong mười lần thử là giữ lại may mắn.
[points A normal afternoon | You try 10 prompts | You test each one on the same 50 cases | You keep the best score | source eval-noise.md]
Host: It gets worse. Because who tries only one new prompt?
Host: You try ten in an afternoon, and you keep the best.
Host: Let's say none of them helps. All ten are at 82 percent.
Host: What score does the winner show? Take a guess. [pause 5]
[chart The best score of equal prompts, in % | max 91.4 | 1 prompt = 82 (82.0) | Best of 3 = 86.5 (86.5) | Best of 10 = 89.9 (89.9) | Best of 20 = 91.4 (91.4) | source eval_noise.expected]
Host: With one prompt, 82. That's the truth.
Host: With 3 prompts, the best one shows 86.5 on average.
Host: That's our 86 from the beginning. And nothing got better.
Host: With 10, it's 89.9. With 20, over 91.
Host: Nobody lied here. Somebody just kept the luckiest run.
Host: With easy and hard cases, the best of 10 is at 89. That's hardly better.
Host: And next week, on real questions, it's back at 82.
Host: The repair is simple. Keep some cases that you never look at.
Host: Choose the winner on the first set, and test it once on the second.
Host: Once. If you go back and choose again, those cases are used up.
Host: It's like an exam. If you've seen the questions, your mark says nothing.

## Fixed, and broken
Short: Don't compare scores, count cases | Two fixed and none broken, or nine fixed and seven broken. The score is the same. | Sửa được 2 và không hỏng case nào, hay sửa được 9 nhưng hỏng 7, điểm số vẫn y như nhau.
[points Same score, two stories | 2 fixed, 0 broken | 9 fixed, 7 broken | Both: from 41 to 43 | source eval-noise.md]
Host: So what should you do with your 50 cases? Throw them away? No.
Host: Both prompts answered the same questions. Use that.
Host: Put the two runs side by side, and look only at the cases that changed.
Host: Wrong before, right now: that's fixed. Right before, wrong now: that's broken.
Host: From 41 to 43, that can be 2 fixed, and nothing broken.
Host: Or it's 9 fixed, and 7 broken.
[points Four counts, one example | Right both times: 34 | Wrong both times: 0 | Fixed: 9 | Broken: 7 | Old score 34 + 7, new score 34 + 9 | source eval-noise.md, an invented example]
Host: Write it down as four counts. Here's an example that I made up.
Host: 34 cases are right both times. They tell you nothing about the change.
Host: The old score is 34 plus 7. The new one is 34 plus 9.
Host: So the whole story is in the last two counts.
Host: The score is the same. But I'd never call it the same change.
Host: In the second one, 7 cases had a right answer, and now they don't.
[code eval_noise.py 40-43 hl 43-43 | eval_noise.py: could it be a coin?]
Host: Now the test. Say that your change does nothing.
Host: Then each changed case is like a coin. Heads is fixed, tails is broken.
Host: How often is a coin this one-sided?
[output eval_noise.expected 29-37 hl 30-31 | Fixed against broken]
Host: 2 fixed and 0 broken: 50 percent. That's 2 times the same side.
Host: 9 against 7: 80 percent. A coin does that all day.
Host: The idea has a name, by the way. It's the exact form of McNemar's test.
Host: And Anthropic recommends the same thing for evals: compare in pairs.

## Six, eight, ten
[output eval_noise.expected 29-37 hl 32-33 | Nothing broken]
Host: So how many do you need? Let's take the usual line, 5 percent.
Host: 5 fixed and nothing broken: 6.2. Not yet.
Host: 6 fixed and nothing broken: 3.1. Now it's hard to blame the coin.
[points By hand: 6 fixed, 0 broken | 6 times heads: 1 in 64 | 6 times tails: 1 in 64 | Together: 2 in 64, that's 3.1 % | source eval-noise.md]
Host: You can check that by hand. 6 times heads is 1 in 64.
Host: 6 times tails would surprise you just as much. So 2 in 64, that's 3.1 percent.
[output eval_noise.expected 29-37 hl 34-37 | One broken, two broken]
Host: If one case is broken, you need 8 fixed ones.
Host: With two broken, you need 10.
Host: 6, 8, 10. You can keep that in your head.
Host: And notice what isn't in there: the number of cases.
Host: 50 or 500, only the ones that changed count.
Host: A bigger test helps because more cases can change.
[points One warning | The 5 % line is for one comparison | 10 prompts that change nothing: 10 chances to be lucky | At least one looks better by luck: up to 22 % of the time | source eval-noise.md]
Host: One warning. 5 percent is the line for one comparison.
Host: If you compare 10 prompts, you toss the coin ten times over.
Host: Half of the 5 percent is for prompts that look worse. The other half is for the lucky ones.
Host: That's 2.5 percent for each prompt. With ten of them, it's up to 22 percent.
Host: So the second set of cases stays important. Also with this test.

## Now it really is better
Short: How many test cases do you need? | It depends on what the new prompt breaks, not only on what it fixes. | Cần bao nhiêu test case? Còn tuỳ prompt mới làm hỏng bao nhiêu.
[points Two good prompts, both 4 points better | The first fixes 8 % and breaks 4 % | The second fixes 4 % and breaks nothing | How often would you notice? | source eval-noise.md]
Host: Let's turn it around. This time, the new prompt really is better.
Host: By 4 points. And there are two ways to do that.
Host: The first prompt fixes 8 percent of all cases, and breaks 4.
Host: The second one fixes only 4 percent. But it breaks nothing.
Host: Which one is easier to see? [pause 4]
[output eval_noise.expected 39-44 hl 41-41 | How often the count shows it]
Host: With 50 cases, neither. 5 percent of the time, and 1 percent.
Host: That's easy to explain. 4 percent of 50 is 2 cases.
Host: And 2 to 0 is never enough, even if it's true.
[output eval_noise.expected 39-44 hl 42-42 | 200 cases]
Host: With 200 cases, look what happens.
Host: You notice the first prompt 30 percent of the time.
Host: The second one, 81 percent. It's the same 4 points.
Host: But 4 percent of 200 is 8 cases. And 8 to 0 is hard to miss.
Host: For the first prompt, even 500 cases only get you to 70 percent.
Host: So a change that breaks nothing isn't only nicer for your users.
Host: It's also much cheaper to prove.
Host: And that changes how I'd write a prompt. Small steps, one thing at a time.
Host: If a step breaks something, you see which one it was.

## What I'd do with your 86
[points My view | First, run the old prompt twice | Then count fixed and broken, not points | Under the 6, 8, 10 line: write "no difference seen" | Limit: that's not the same as "no difference" | source my own view]
Host: So here's what I'd do with your 86 percent.
Host: Run the old prompt twice, to see how much it moves by itself.
Host: Then count fixed and broken, and read the broken ones. Every single one.
Host: A broken case tells you more than any score.
Host: If it's under the 6, 8, 10 line, I'd write: no difference seen.
Host: Not: 4 points better.
Host: That has a limit, and it's a big one. Not seen isn't the same as not there.
Host: 50 cases can't show you a small step. Only a big one.
Host: So if the new prompt is shorter, or cheaper, take it. You don't need a proof for that.
Host: But don't put the 4 points on a slide.
[points Where the coin is wrong | 10 questions about one document are not 10 cases | More runs don't bring new questions | The grader makes mistakes, too | source eval-noise.md]
Host: The coin has its own limits. It thinks that every case stands alone.
Host: 10 questions about the same document often fail together.
Host: That's more like one case, not 10.
Host: And if a model gives the marks, the grader can be wrong, too.
Host: So before I trust a broken case, I'd open it, and read both answers.
[points Not every test is a sample | My simulation library: 25 evaluation cases | No LLM call | 25 of 25 pass | One failure is a bug, not noise | source process-sim-lab, pull request 37]
Host: And not every test is about luck.
Host: My simulation library has 25 evaluation cases. No model is called there.
Host: All 25 pass. And if one fails tomorrow, I won't toss a coin.
Host: That's a bug.

## Seven to one
[points Your turn | The new prompt fixes 7 cases | It breaks 1 | Is that enough for the 5 % line?]
Host: One for you. A new prompt fixes 7 cases, and it breaks 1.
Host: Is that enough? [pause 6]
Host: Almost. It's 7 percent, so it's over the line.
Host: With one broken case, you need 8.
Host: So find more cases, before you find more prompts.
Host: The script and the fact check are linked in the description.
Host: Take your last two runs, and count. How many were fixed, and how many broken?
