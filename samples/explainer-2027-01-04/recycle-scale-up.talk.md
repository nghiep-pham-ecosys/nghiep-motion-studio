<!-- Talk file of the narrated explainer for recycle-scale-up.md (next to this file): ledger entry psl-sizing-json. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2027-01-04/recycle-scale-up.md --talk samples/explainer-2027-01-04/recycle-scale-up.talk.md -->
<!-- Thumbnail: "2x the feed" / "8x the vapour" -->
Title: Recycle Loop Scale-Up in Python: 2x Feed, 8x Vapour
Job: en-2027-01-04-recycle-scale-up-explainer
Lang: en
Narrator: Nghiep | @host
Hook: I doubled the feed of a small recycle process in Python, and the simulation doubled everything. It looked perfect, and it was
  wrong. With the same reactor, the vapour grows almost 8 times. One input in the spec did not follow.
Bullets:
- Why a clean "everything doubled" can be a warning sign
- The input that stayed at its old value
- The snowball effect in a recycle loop, step by step
- What 10 percent more feed does, and where more feed gives less product
- A bigger reactor against a bigger drum
SummaryVI: Tôi tăng gấp đôi dòng nhập liệu của một quy trình có hồi lưu bằng Python, và mô phỏng báo mọi thứ gấp đôi. Kết quả
  trông rất đẹp nhưng sai. Nếu giữ nguyên bình phản ứng, lượng hơi tăng gần 8 lần. Video chỉ ra con số bị quên trong file đầu vào,
  giải thích hiệu ứng quả cầu tuyết, rồi so sánh việc mua bình phản ứng lớn hơn với mua bình tách lớn hơn.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/35
- The example flowsheet, by hand: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md
Sources:
- The reactor model: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/cstr.md
- Luyben, Snowball effects in reactor/separator processes with recycle (1994): https://doi.org/10.1021/ie00026a019

## Exactly double, and wrong
Short: My simulation doubled everything. It was wrong | Twice the feed through the same reactor gives almost 8 times the vapour. My first run missed it, because one input did not follow. | Nhập liệu gấp đôi qua cùng một bình phản ứng thì hơi tăng gần 8 lần. Lần chạy đầu không thấy, vì một thông số đầu vào không đổi theo.
[chart Vapour in the drum, mol/s | max 20 | The example = 2.5 (2.5) | 2 x feed, first answer = 5 (5.0) | 2 x feed, second answer = 19.8 (19.8) | source double_feed.expected]
Host: I doubled the feed of a small process, in Python.
Host: The simulation said: twice the vapour. Clean, and wrong.
Host: The better answer is almost 8 times.
Host: Same code, same equations. One input did not follow the feed.
Host: And the first answer came without any warning.
Host: So how do you catch an answer that looks this good?
[points Two answers for the drum | First answer: 29.1 cm wide | Second answer: 57.9 cm wide | In the example: 20.6 cm wide | source double_feed.expected]
Host: It's not a small thing. The vapour decides how wide the drum is.
Host: By the first answer, you'd order a drum of 29 centimetres.
Host: By the second one, it should be 58.

## Once around the loop
[image loop.png | A reactor, a drum, and a way back | source loop.typ, drawn by code]
Host: Here is the process. It's the example from my simulation library.
Host: Feed comes in on the left, and goes into a reactor.
Host: There, A slowly becomes B. B is what we want to sell.
Host: But not all of the A reacts. So a drum separates the mixture.
Host: The liquid at the bottom is the product. It's mostly B.
Host: The vapour at the top holds a lot of A. That's too good to throw away.
Host: So most of the vapour goes back to the start.
Host: A small part leaves the loop. That's called the purge.
[points The example, by hand | Reactor: 2 m3, and 0.02 m3 per second | On average, the liquid stays 100 seconds | k x time = 0.023 x 100 = 2.3 | A that reacts: 2.3 / 3.3 = 70 % | source recycle-scale-up.md]
Host: Now one number, because the whole story hangs on it.
Host: How long does the liquid stay in the reactor?
Host: The reactor holds 2 cubic metres. 0.02 flow through, every second.
Host: So, on average, it stays 100 seconds.
Host: In that time, 70 percent of the A reacts. The rest goes round again.
Host: Keep the 100 seconds in mind.

## The number that stayed behind
Short: Check the input that did not change | I doubled the feed. The reactor still thought it had 100 seconds. | Tôi tăng gấp đôi nhập liệu, nhưng bình phản ứng vẫn tưởng nó có đủ 100 giây.
[code double_feed.py 14-23 hl 17-19 | double_feed.py: change the spec, then solve]
Host: The process is described in a JSON file.
Host: This function takes that file, and multiplies some of its numbers.
Host: The first time, I only touched the feed. Two flows, times 2.
Host: One is A. The other is a part that does not react.
Host: That's what "double the feed" means. Right?
[output double_feed.expected 1-3 hl 2-3 | double_feed.py: only the feed is doubled]
Host: And look how nice this is.
Host: The vapour goes from 2.5 to 5. The product goes from 4.5 to 9.
Host: The drum is 1.41 times as wide. That's today's post on my blog.
Host: Twice the vapour, and the width grows with the square root.
Host: But one column should worry you. Which one?
Host: It's the first one. A used: 70 percent, both times.
Host: Twice the material goes through the same reactor.
Host: And it still reacts just as well? How?
[code reactor_excerpt.txt 2-8 hl 7-7 | The reactor in the spec of the example]
Host: Here is the reactor in the file. Read the last number.
Host: The volume flow is 0.02. It's typed in by hand.
Host: I doubled the feed. Nobody doubled this.
Host: So the model still counts with 100 seconds.
Host: That only works if the reactor is twice as big.
Host: The solver was happy. It solved exactly what I wrote down.
Host: It's not a bug in the equations. It's a hidden assumption.

## Let the flow follow
[code double_feed.py 33-43 hl 37-38, 41-43 | double_feed.py: repeat until the flow fits]
Host: So let's repair it. The volume flow has to follow the stream.
Host: But which stream? The feed, plus everything that comes back.
Host: I assume that every mole takes the same volume.
Host: So 3 times the moles means 3 times the flow.
Host: And we only know that after the solve. So we go in circles.
Host: Guess the flow, solve, and look at what really enters.
Host: If the two don't match, take the new one, and solve again.
[output double_feed.expected 8-14 hl 9-9 | double_feed.py: the guess, and what came out]
Host: I start with 2, because the feed is doubled.
Host: The solver says: that's not enough. You need 2.58.
Host: Fine, take 2.58. Now it wants 2.89.
Host: Then 3.04. Then 3.12. It keeps asking for more.
Host: But the steps get smaller, and it settles at 3.18.
Host: More than 3 times the flow, for twice the feed.
[output double_feed.expected 1-4 hl 4-4 | double_feed.py: the same reactor, honestly]
Host: And this is the honest line.
Host: Only 42 percent of the A reacts now.
Host: The vapour is at 19.8. That's 7.91 times the example.
Host: The drum is almost 58 centimetres wide.
Host: And the product? Not 9. Only 7.23.
Host: You can check it by hand. 100 seconds, divided by 3.18.
Host: That leaves 31.4 seconds. And with that, you get 42 percent.

## The snowball
Short: Why a recycle loop snowballs | Less time, less reaction, more coming back, and so even less time. | Ít thời gian hơn, phản ứng ít hơn, hồi lưu nhiều hơn, rồi thời gian lại càng ít.
[flow Each round pushes the next | more flow -> less time in the reactor -> less A reacts -> more A goes back -> more flow]
Host: Why does it grow so fast? Follow one round.
Host: More flow means less time in the reactor.
Host: Less time means that less A reacts.
Host: The A that's left goes into the vapour. It boils more easily than B.
Host: The vapour goes back, and joins the feed.
Host: So now there's even more flow. And you start again.
Host: This has a name: the snowball effect.
Host: William Luyben used it in the title of a paper, in 1994.
Host: Each round adds less than the one before, so here it stops.
Host: But it stops far away from where you started.
[points Is the square root rule wrong? | Vapour: 7.91 times | Square root of 7.91 = 2.81 | 2.81 x 20.6 cm = 57.9 cm | The rule holds. The vapour was wrong. | source double_feed.expected]
Host: So is the square root rule wrong? No, it's fine.
Host: The vapour is 7.91 times as much. The square root is 2.81.
Host: Times 20.6 centimetres, that's 57.9. It fits.
Host: The rule was right. I gave it the wrong vapour.

## Ten percent more, please
Short: 10 percent more feed, 36 percent more vapour | In a recycle loop, a small change does not stay small. | Trong vòng hồi lưu, một thay đổi nhỏ không còn nhỏ nữa.
[output double_feed.expected 16-22 hl 17-17 | double_feed.py: more and more feed, same reactor]
Host: Now, nobody doubles a feed on a Monday morning.
Host: A more likely wish is: can we run 10 percent more?
Host: Look at the first line. 10 percent more feed.
Host: You get 36 percent more vapour. And only 8 percent more product.
Host: A drum with room for 20 percent more vapour is already too small.
Host: So even a small step deserves the full loop.
[output double_feed.expected 16-22 hl 21-22 | More feed, less product]
Host: Now look at the last two lines, at the product.
Host: At 2.5 times the feed, you get 1.70 times the product.
Host: At 3 times the feed, you get 1.68.
Host: You put more in, and you get less out.
Host: The rest leaves in the purge, or as A that never reacted.

## Reactor or drum?
[chart Vapour at 2 x feed, mol/s | max 20 | Reactor of 2 m3 = 19.8 (19.8) | Reactor of 3 m3 = 9.2 (9.2) | Reactor of 4 m3 = 5 (5.0) | source double_feed.expected]
Host: So what do you do, if you really need twice the feed?
Host: You can keep the reactor, and buy a much bigger drum.
Host: That drum has 22.3 times the volume. And everything on the way back grows too.
Host: Or you give the reactor some of its time back.
Host: With 3 cubic metres, the vapour falls from 19.8 to 9.2.
Host: With 4, twice the volume, it's 5.
Host: And that is the first answer again. Exactly double.
Host: So the first run was not nonsense. It answered another question.
Host: It said: what if the reactor grows as well?
Host: Which one is cheaper? My code has no prices, so it can't say.

## What I ask a perfect answer
[points My view | Everything exactly doubled? Be suspicious | List the inputs that did not change | Ask of each one: should it follow? | First find the flow, then size the equipment | source my own view]
Host: Here's what I take from this.
Host: If a loop doubles perfectly, I get suspicious.
Host: Then I don't look at the results. I look at the inputs.
Host: Which ones did not change? And should they have?
Host: In this file, the answer was a single number.
Host: Before you size anything, find the flow that sets the size.
Host: And in a loop, that flow is a result. It's not an input.
[points The limits | 8 times is this example, not a law | The rate and the volume flow are made-up numbers | The temperature is fixed | The drum is sized for the vapour only | Every mole takes the same volume, and the recycle joins as liquid | source recycle-scale-up.md]
Host: And please don't take the 8 with you as a rule.
Host: It belongs to this example, and its numbers are made up.
Host: Another reaction or a bigger purge gives another number.
Host: The temperature is fixed here. A real reactor has to lose its heat.
Host: And the reactor is a liquid model.
Host: A real plant must condense or compress that vapour before it goes back.
Host: The drum is sized for the vapour only, not for the liquid.
Host: What stays is the direction. The loop makes a change bigger.

## Your own file
[points Try it | Double one input in your own model | Write down what stayed the same | Is there a flow that you typed by hand?]
Host: You can run this yourself. It's plain Python, and it takes a moment.
Host: Or take your own model, and double one input.
Host: Then write down everything that stayed the same.
Host: The code, the hand calculation and the fact check are linked below.
Host: Which number in your file was typed in by hand, long ago?
