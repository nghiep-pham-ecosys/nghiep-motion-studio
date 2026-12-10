# Fact check: English for engineers: Monday standup on a recycle loop that a higher limit cannot fix

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-12
Narration: 7575d02a0052

DRAFT for Nghiep's review (written by the lane on 2026-12-10, made two days ahead so the Monday 14/12 lesson has its
video): nothing below is ticked yet, so the gate's fact-check fails until a person checks each claim, ticks it and
writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word (the Vietnamese gloss
on screen), the IELTS test format it uses, and the story's numbers from the public Lab to Prod post "More passes will
not fix this recycle loop" (Simulation part 5). The narration hash is the one `motion-studio lesson` builds from
`standup.lesson.md`; a changed lesson or builder makes it stale (the gate prints the new one). The lane checked every
claim below against its source on 2026-12-10: the post and `recycle_loop.py` at lab-to-prod commit 1b1711f (the
script run again with python3; its output matches `recycle_loop.expected` line for line), process-sim-lab
`flowsheet.py` at 1bc957d for the default limit, Wiktionary and ielts.org fetched that day.

Changed from the study book: the section (14/12, EN morning) has the words (a), the script (b), a voice-mode standup
with three questions and one follow-up (c) and a quiz (d). The lesson format needs one model answer, IELTS Speaking
and IELTS Writing Task 2, so these parts are NEW TEXT written for the video from the section's own facts and are NOT
in the study book: the model standup answer (last week, this week, blockers and risk, built from the script), the
IELTS Speaking sample (Part 1, the Part 2 cue card "a time when trying harder did not solve a problem" and its answer,
which retells the post in plain words, Part 3, the phrases) and the Writing Task 2 essay (persistence against changing
direction, 257 words) with its band 7 notes. Please read them as new text. Nothing personal: two lines of the study
book's script about the author's own weekly plan (a second "this week" item and its risk line) are left out; the risk is now the post's own limit ("one linear test loop; real flowsheets have more tear
streams and nonlinear units"), and the script ends "So going forward, I compute the loop gain first, before I raise
any limit" (the post's lesson). The Anki examples of "to be behind plan" and "going forward" are new generic
sentences for the same reason. Script edits so each sentence fits one subtitle cue and the script reaches about 190
words (193): "my main technical note" became "my main note"; "With ten percent, it needs one hundred and ninety-nine,
so the default limit of one hundred fails" became two sentences; "I tested that" became "I tested whether that really
works"; added "Plain substitution shrinks its error by that gain on every pass" (the post's own sentence) and "an
accelerator" after "Wegstein's method" (the post: "Close to 1, use an accelerator"). The follow-up answer is the
section's, with its long sentence split ("... and still fail. There is nothing to converge to."). The listening
item, the schedule, the voice-mode prompt and the quiz are not part of the video. One builder line ("Repeat each
phrase in the pause: ...", the shadowing intro, not lesson text) still takes two subtitle cues.

Source for the story: the Lab to Prod post "More passes will not fix this recycle loop" (Simulation part 5)
https://github.com/nghiep-pham-ecosys/lab-to-prod/blob/1b1711f/content/2026-W50/2026-12-07-sim-p5/post.md with its
script `recycle_loop.py` and `recycle_loop.expected` in the same folder (called "the post" below).

- [x] a recycle loop: a loop in a flowsheet where part of a stream goes back to an earlier unit ("vòng hồi lưu") - source: the post ("a splitter that purges a fraction p and recycles the rest"; "recycle loop") and https://en.wiktionary.org/wiki/recycle ("To break down and reuse component materials")
- [x] to purge: to remove part of a stream from the loop ("xả bớt (một phần dòng)") - source: the post ("a splitter that purges a fraction p and recycles the rest") and https://en.wiktionary.org/wiki/purge ("(transitive) To remove by cleansing"; "the machine purges the chamber")
- [x] loop gain: the factor each pass multiplies the recycle by, here 1 - p ("hệ số khuếch đại của vòng") - source: the post ("each pass multiplies the moles in the recycle by 1 - p. That is the loop gain")
- [x] plain substitution: the simple fixed-point iteration that feeds each pass's result into the next ("phép thế trực tiếp (lặp đơn)") - source: the post ("Plain substitution shrinks its error by that gain on every pass") and recycle_loop.py (method "direct": the new guess is the pass result)
- [x] an accelerator: a method that speeds up convergence, such as Wegstein ("phương pháp tăng tốc hội tụ") - source: the post ("Close to 1, use an accelerator"; "Wegstein fits a secant to each tear variable") and https://en.wiktionary.org/wiki/accelerator ("One who, or that which, accelerates")
- [x] an iteration limit: the most passes a solver may make ("giới hạn số lần lặp"); the default is 100 - source: the post ("the default limit of 100 fails"), process-sim-lab src/process_sim_lab/flowsheet.py at 1bc957d (tear setting "max_iter: int = 100") and https://en.wiktionary.org/wiki/iteration ("A single repetition of the code within such a repetitive process")
- [x] a steady state: a state that does not change over time ("trạng thái ổn định") - source: https://en.wiktionary.org/wiki/steady_state ("Any state that does not change over time, or is in a dynamic equilibrium") and the post ("No max_iter fixes a missing steady state")
- [x] a mass balance: conservation of mass applied to what enters and leaves a system ("cân bằng vật chất") - source: https://en.wiktionary.org/wiki/mass_balance ("An application of conservation of mass to the analysis of physical systems, taking into account the material that enters and leaves a system") and the post ("check the mass balance, not the solver")
- [x] to be behind plan: not as far along as planned ("chậm so với kế hoạch") - source: https://en.wiktionary.org/wiki/behind (adjective: "Not advanced to the required or expected degree"; "I'm very behind in my schedule") and https://en.wiktionary.org/wiki/behind_schedule ("Later than anticipated; delayed")
- [x] going forward: from now on ("từ giờ trở đi") - source: https://en.wiktionary.org/wiki/going_forward ("In the immediate future and beyond")
- [x] IELTS Speaking Part 2: one minute to prepare with a task card, then about two minutes of speaking - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes (the sample has 257 words, counted on 2026-12-10; the video does not state the count) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("You need to write at least 250 words in about 40 minutes")
- [x] The four writing criteria named on screen (task response, coherence, lexical resource, grammar) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("Task achievement/response", "Coherence and cohesion", "Lexical resource", "Grammatical range and accuracy")
- [x] The test loop: part of the recycle is purged on every pass, and each pass multiplies the recycle by one minus the purge, the loop gain - source: the post ("a splitter that purges a fraction p and recycles the rest ... each pass multiplies the moles in the recycle by 1 - p. That is the loop gain")
- [x] The usual fix for a loop that will not converge is to raise the iteration limit - source: the post ("Raising max_iter is the usual fix when a recycle loop will not converge")
- [x] Plain substitution needs 98 passes at 20 % purge and 199 at 10 %, so the default limit of 100 fails - source: the post ("p = 0.2: 98 passes"; "p = 0.1: 199 passes, so the default limit of 100 fails") and recycle_loop.expected ("0.2 0.8 98 5"; "0.1 0.9 199 27"; "p = 0.1, direct, limit 100 passes: not converged")
- [x] Wegstein's method needs 5 passes at 20 % purge and 27 at 10 % - source: the post ("Wegstein ... 5 passes at p = 0.2, 27 at p = 0.1") and recycle_loop.expected
- [x] With no purge there is no steady state: the loop gains 10 mol/s on every pass and no limit fixes that - source: the post ("At p = 0 there is nothing to converge to. Every pass adds the 10 mol/s feed to the loop. No max_iter fixes a missing steady state") and recycle_loop.expected ("p = 0, pass 1: recycle holds 10 mol/s"; pass 2: 20; pass 3: 30; "p = 0, wegstein, 2000 passes: not converged")
- [x] The risk line: the result comes from one linear test loop; real flowsheets have more tear streams and nonlinear units - source: the post ("The limits: one linear, isothermal test loop. Real flowsheets have more tears and nonlinear units")
- [x] "Going forward, I compute the loop gain first, before I raise any limit" restates the post's lesson - source: the post ("The lesson: before raising max_iter, compute the loop gain")
- [x] "This week, I'm adding automated checks to my content repository" is a plan from the study book, not a result - source: the study book section (this week: "thêm kiểm tra tự động cho repo nội dung"); read as a plan
- [x] Follow-up answer (raising the limit to a thousand hides the real question; at 10 % purge it works, slowly; with no purge a thousand passes still fail, nothing to converge to; compute the loop gain first, close to one switch to Wegstein) is the study book's answer, split into shorter sentences - source: the study book section (c) and the post ("Close to 1, use an accelerator"); recycle_loop.expected ("p = 0, wegstein, 2000 passes: not converged")
- [x] The model standup answer (c) is NEW TEXT built from the script: 199 passes at 10 % purge for plain substitution, 27 for Wegstein, one linear test loop - source: the post and recycle_loop.expected (as above); read as new text
- [x] The Part 2 answer is NEW TEXT that retells the post in plain words: a small computer model of a chemical plant, material flows back to the start, the loop runs until the numbers settle; with a little material leaving it helped slowly, about two hundred rounds (199 at 10 % purge); with nothing leaving, the amount inside grew every round and there was no final answer - source: the post ("p = 0.1: 199 passes"; "Every pass adds the 10 mol/s feed to the loop"); read as new text
- [x] The Part 1 and Part 3 answers, the band 7 phrases, the essay and its notes are NEW TEXT with no facts to check (general opinions and examples) - source: none; read as new text
