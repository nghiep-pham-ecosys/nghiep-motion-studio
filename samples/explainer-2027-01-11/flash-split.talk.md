<!-- Talk file of the narrated explainer for flash-split.md (next to this file): ledger entry psl-flash-rachford-rice, evaluation case 06. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2027-01-11/flash-split.md --talk samples/explainer-2027-01-11/flash-split.talk.md -->
<!-- Thumbnail: "Hot enough to boil" / "70 % stays liquid" -->
Title: Flash Drum in Python: How Much Boils, and What Is in It
Job: en-2027-01-11-flash-split-explainer
Lang: en
Narrator: Nghiep | @host
Hook: At 50 kPa, this drum is 13 degrees above the boiling point of benzene, and still 60 % of the benzene stays liquid. I work out why, by
  hand and in Python, and then I show you a wrong answer whose balance is perfect.
Bullets:
- Why a hot mixture boils only in part, and where it stops
- Rachford-Rice in plain words, guess a share and check two sums
- The same split by hand, without any search
- A test that is built backwards from its answer
- A wrong split that balances, and the check that finds it
SummaryVI: Ở áp suất 50 kPa, bình tách này nóng hơn nhiệt độ sôi của benzene 13 độ, vậy mà 60 % benzene vẫn ở thể lỏng. Video giải thích vì sao hỗn hợp chỉ sôi một
  phần, cách code tìm ra 30,3 % hơi (phương trình Rachford-Rice, nói bằng lời), cách tính tay ra cùng con số, và một bài test được dựng ngược từ
  đáp án. Cuối cùng là một kết quả sai mà cân bằng vật chất vẫn khớp hoàn hảo.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/7
- The unit page: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/flash.md
- Evaluation case 06: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/evals/cases/06-flash-ternary.json
Sources:
- Rachford and Rice (1952): https://doi.org/10.2118/952327-G
- NIST, vapour pressure of benzene: https://webbook.nist.gov/cgi/cbook.cgi?ID=C71432&Mask=4&Type=ANTOINE&Plot=on
- NIST, vapour pressure of toluene: https://webbook.nist.gov/cgi/cbook.cgi?ID=C108883&Mask=4&Type=ANTOINE&Plot=on
- Ideal mixtures: https://www.chemguide.co.uk/physical/phaseeqia/idealpd.html
- Azeotropes: https://en.wikipedia.org/wiki/Azeotrope

## Hot enough, and still liquid
Short: 13 degrees too hot, and still liquid | At 50 kPa, benzene alone would boil away in this drum. In the mixture, 60 percent of it doesn't. | Ở 50 kPa, benzene nguyên chất sẽ sôi hết trong bình này. Trong hỗn hợp, 60 % vẫn ở thể lỏng.
[points Who boils, at 50 kPa? | Benzene alone: at 331.9 K | The drum: 345 K | Toluene alone: at 360.7 K | Benzene that stays liquid anyway: 60 % | source flash_split.expected]
Host: At about half the normal air pressure, benzene boils at 332 kelvin.
Host: My drum is at 345. That's 13 degrees hotter.
Host: So all the benzene should be gone. But 60 percent of it stays liquid.
Host: The reason is its neighbour. It's mixed with toluene.
Host: Toluene boils at 361. The drum never gets there.
Host: And still, a fifth of the toluene leaves as vapour.
[output flash_split.expected 1-6 hl 4-4 | flash_split.py: 10 mol/s in, 10 mol/s out]
Host: So here's the whole answer. 10 moles come in, every second.
Host: 3.03 leave as vapour. 6.97 leave as liquid.
Host: The answer isn't all, and it isn't nothing. It's 30.3 percent.
Host: And the two streams aren't the same mixture any more.
Host: The feed was half benzene. The vapour is two thirds benzene.
Host: That's why people build this thing.

## One room, two ways out
[flow What the drum does | hot mixture -> drum: 345 K and 50 kPa -> vapour out at the top, liquid out at the bottom]
Host: A flash drum is a simple machine. It's mostly an empty vessel.
Host: A hot mixture comes in. A part of it turns into vapour.
Host: The vapour leaves at the top, and the liquid at the bottom.
Host: No moving parts, and nothing inside that knows what benzene is.
Host: You choose two things: the temperature and the pressure.
Host: Here it's 345 kelvin. That's 72 degrees Celsius.
Host: And 50 kilopascal. That's about half of the normal air pressure.
Host: The model holds both of them. In a real drum, boiling takes heat.
Host: So something has to keep it at 345. My model doesn't say how much heat.
[points What I assume | Equilibrium: vapour and liquid have settled | Ideal mixture: Raoult's law | Vapour pressures: Antoine fits from NIST | Valid for benzene: 287.70 to 354.07 K | Valid for toluene: 308.52 to 384.66 K | source flash-split.md]
Host: I assume three things, and I want to say them out loud.
Host: First, equilibrium. The vapour and the liquid had time to settle.
Host: Second, an ideal mixture. A molecule doesn't care which neighbour it has.
Host: So each substance pushes as usual. It just counts less.
Host: Because there's less of it. That's Raoult's law.
Host: Benzene and toluene are close relatives, so they come fairly close to this.
Host: Third, the vapour pressures. They come from curves published by NIST.
Host: Each curve is only valid in a certain range of temperatures.
Host: Today I go from 342 to 350 kelvin. That's inside both ranges.
Host: But only just. For benzene, the curve ends 4 degrees higher.

## A liquid that pushes less and less
Short: Why boiling stops halfway | The benzene leaves first, and the liquid that's left pushes less. | Benzene bay đi trước, nên phần lỏng còn lại đẩy yếu dần.
[points Who pushes, at 345 K? | Benzene alone: 78.0 kPa | Toluene alone: 29.1 kPa | The feed: 39.0 + 14.5 = 53.5 kPa | The drum pushes back: 50 kPa | source flash_split.expected and flash-split.md]
Host: So why does it stop at 30 percent?
Host: Think of a liquid as something that pushes. It wants to become vapour.
Host: At 345 kelvin, pure benzene pushes with 78 kilopascal.
Host: Pure toluene pushes with 29.
Host: The feed is half and half. So take half of each, and add them.
Host: That's 53.5. And the drum pushes back with 50.
Host: The liquid wins. So it boils.
[flow And then it slows down | mostly benzene leaves -> less benzene in the liquid -> the liquid pushes less -> 50 kPa: a draw]
Host: But look at what leaves. More benzene than toluene.
Host: So the strong one goes first, and the weak one stays behind.
Host: The liquid that's left has less benzene. So it pushes less.
Host: It falls from 53.5, little by little. And at 50, it's a draw.
Host: Nothing more boils. That's the liquid that you get.
Host: It has 42.8 percent benzene in it, not 50 any more.
[output flash_split.expected 28-37 hl 29-29, 32-32, 37-37 | flash_split.py: from nothing to all]
Host: Now let's turn the temperature. At 342 kelvin, the feed pushes 48.4.
Host: That's less than 50. So nothing boils at all.
Host: At 350, it's all vapour. Even the last drop would still push too hard.
Host: The first bubble comes at 342.97. The last drop goes at 349.76.
Host: For this feed, everything between nothing and all happens in less than 7 degrees.
Host: Around 345, one degree moves the answer by about 14 points.
Host: So a drum like this one needs a good thermometer.

## Two sums that must be 100
Short: Guess, and let the sums tell you | A mixture must add up to 100 percent. At a wrong guess, it doesn't. | Một hỗn hợp phải cộng lại đủ 100 %. Đoán sai thì tổng không khớp.
[points The K-value | Share in the vapour, divided by share in the liquid | Benzene: 78.023 / 50 = 1.560 | Toluene: 29.074 / 50 = 0.581 | Above 1: it prefers the vapour | source flash_split.expected]
Host: How does the code find the 30.3?
Host: It gets one number for each substance. It's called the K-value.
Host: It says how much richer the vapour is in this substance than the liquid.
Host: For benzene it's 1.56. For toluene it's 0.58.
Host: My library doesn't work these out for you. You bring them.
Host: In this script, I take them from Raoult's law.
[image sums.png | The right guess makes both sums fit | source sums.typ, drawn from the K-values]
Host: And now the trick. You guess.
Host: Say that half of the feed is vapour. That's the blue point.
Host: With this guess and the K-values, you can work out both mixtures.
Host: Then you add up the shares. A real mixture gives 100 percent.
Host: The liquid gives 102.3. The vapour gives 97.7. So this can't be real.
Host: The vapour isn't full. You guessed too much of it.
Host: So take a quarter. Now it's the other way round, and you need more.
Host: The line in the picture is the difference between the two sums.
Host: It only goes down. So it hits zero once, and there's one answer.
Host: This is the Rachford-Rice equation. It was published in 1952.
[code flash_excerpt.py 2-12 hl 8-11 | process-sim-lab, flash.py: the search]
Host: And here is the search in my library.
Host: It takes the middle of the range, and asks: too little vapour, or too much?
Host: Then it throws away the wrong half, and starts again.
Host: After 40 rounds, it's at 30.26 percent.
Host: Before that, it checks the two ends: all liquid, or all vapour.
Host: Without that check, it would search for an answer that isn't there.

## An answer, built backwards
Short: Write the answer first, then the test | Pick the result, work out the question, and give the code only the question. | Chọn đáp án trước, tính ngược ra đề bài, rồi chỉ đưa đề bài cho code.
[points Start with the answer | 10 mol/s, a quarter of it is vapour | Liquid: 10 % A, 30 % B, 60 % C | K-values: 5, 1 and one third | So the vapour is 50 % A, 30 % B, 20 % C | source evals/cases/06-flash-ternary.json]
Host: But how do I know that the search is right?
Host: I could run the code, and save what it says as the expected result.
Host: Then the test only tells me that nothing changed.
Host: So case 6 in my test set goes the other way. It starts with the answer.
Host: I decide that a quarter of the feed is vapour.
Host: I decide what's in the liquid: 10, 30 and 60 percent.
Host: I pick three K-values, so that the vapour adds up to 100 as well.
[output flash_split.expected 43-48 hl 45-47 | flash_split.py: from the answer back to the feed]
Host: Now add the two streams, line by line.
Host: 0.75 and 1.25 is 2. Then 3. Then 5. That's the feed.
Host: You can do this on paper. No search, no equation to solve.
Host: And the code only gets the feed and the K-values.
Host: It has to find the quarter by itself, and both mixtures.
Host: 8 checks, and every number has to fit within one billionth. It passes.
Host: But be fair. This tests the search. It doesn't know what benzene is.

## The same drum on paper
[points Two pressures and the drum | Pure: 78.023 and 29.074 kPa, drum: 50 kPa | Liquid: 20.926 / 48.949 = 42.75 % benzene | Vapour: 33.355 / 50 = 66.71 % benzene | Amount: 7.25 / 23.96 = 30.26 % vapour | source flash-split.md]
Host: So for benzene and toluene, I want a second way to get there.
Host: With only two substances, you don't have to guess.
Host: The liquid has to push with exactly 50.
Host: Toluene alone gives 29. Benzene alone gives 78.
Host: So how far is 50 on the way from 29 to 78? About 43 percent.
Host: That's the benzene in the liquid. Now the vapour.
Host: Benzene brings 33.4 of the 50. That's two thirds.
Host: And the amount? The feed has 50 percent benzene.
Host: It must lie between the liquid, with 43, and the vapour, with 67.
Host: It's closer to the liquid. So there's more liquid.
Host: With all the digits, it's 30.26 percent. The same as the search.

## A perfect balance, and wrong
Short: The balance is perfect. The answer is wrong. | Everything adds up, and the split is still nearly twice too big. | Cân bằng khớp hoàn toàn, nhưng lượng hơi sai gần gấp đôi.
[output flash_split.expected 50-55 hl 54-55 | flash_split.py: one input from the wrong temperature]
Host: Now I make a mistake on purpose.
Host: The drum is at 345. But I take the K-values of 347.
Host: Two degrees. A wrong line in a table, for example.
Host: The code says 58.2 percent vapour. Nearly twice as much.
Host: And look at the balance. 3.49 and 1.51 is 5.
Host: 2.33 and 2.67 is 5. Every mole is there.
Host: How would you notice? [pause 5]
[output flash_split.expected 55-56 hl 56-56 | flash_split.py: ask the liquid]
Host: Ask the liquid how hard it pushes, at 345.
Host: It says 46.7. But the drum has 50. That's not a draw.
Host: And when both streams leave, it has to be a draw.
Host: So this liquid and this drum don't belong together.
[points The limit | The drum trusts its K-values | It never compares them with the temperature | Benzene and toluene: nearly ideal | Ethanol and water: not ideal | source flash.py and flash-split.md]
Host: That's the limit of this model. It trusts its K-values.
Host: It carries the temperature along, but it never compares the two.
Host: And with Raoult's law, K doesn't depend on the mixture.
Host: For ethanol and water, it does.
Host: At a given pressure, there's even one special mixture of the two.
Host: Its vapour has the same composition as its liquid.
Host: You can flash that one all day, and nothing gets separated.
Host: My script would never tell you that.

## What I'd check first
[points My view | A balance that closes is not enough | Two streams? Check the pressure of the liquid too | Give the split together with its temperature | Limit: this can't find a mixture that isn't ideal | source my own view]
Host: So here's what I take from this.
Host: A balance that closes doesn't convince me.
Host: It only says that nothing got lost. Not that the split is right.
Host: So when both streams leave, I also check the pressure of the liquid.
Host: It's one line of code.
Host: And I wouldn't say "30 percent" without the temperature next to it.
Host: For the search itself, I'd write the backwards test first.
Host: The limit: my pressure check uses Raoult's law again.
Host: So it finds a wrong temperature. It doesn't find a mixture that isn't ideal.
Host: For that, you need measured data.

## Your turn
[points One question for you | The same feed: 5 + 5 mol/s | The same 345 K | But the drum is at 55 kPa | How much boils? | source flash-split.md]
Host: One for you. The same feed, and the same 345 kelvin.
Host: But now the drum is at 55 kilopascal. How much boils? [pause 8]
[output flash_split.expected 58-58 | flash_split.py: 5 kPa more]
Host: Nothing. The feed pushes with 53.5, and that's not enough.
Host: You don't need the search for that. One sum, and you know.
Host: The script, the hand calculation and the fact check are linked below.
Host: Which of your results do you trust, only because it adds up?
