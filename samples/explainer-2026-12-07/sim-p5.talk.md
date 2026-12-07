<!-- Talk file of the explainer for the lab-to-prod post 2026-12-07-sim-p5 (the copy next to this file). -->
<!-- Build: just explainer samples/explainer-2026-12-07/2026-12-07-sim-p5 --talk samples/explainer-2026-12-07/sim-p5.talk.md -->
Title: Lab to Prod: more passes will not fix this recycle loop
Job: en-2026-12-07-sim-p5-explainer

## Intro {classroom}
Lan: Hello, and welcome to Lab to Prod. I'm Lan.
Minh: And I'm Minh. Today we open one post and the work behind it.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[image image.png | The post of the day]
Minh: The post is called: more passes will not fix this recycle loop.
Lan: It is part 5 of the Simulation notes.
Lan: The card compares two solvers on one loop, at three purge fractions.
Minh: Plain substitution needs 34, 98 and 199 passes.
Lan: Wegstein needs 5, 5 and 27.
Minh: And with no purge, there is no steady state at all.
Lan: The lesson at the bottom: compute the loop gain before raising max_iter.
[points Today | What a recycle loop is, and how a solver tears it | The test loop: mixer, reactor, splitter | The loop gain | Plain substitution against Wegstein | No purge: nothing to converge to]
Minh: So what is on the menu?
Lan: First, what a recycle loop is, and how the solver breaks it open.
Minh: Then the small test loop, and one number that rules it: the loop gain.
Lan: Then two update rules, plain substitution and Wegstein.
Minh: And at the end, a loop that no limit can fix.

## The recycle loop {cafe}
[still]
Minh: Lan, why do plants recycle a stream at all?
Lan: A reactor rarely converts all of its feed in one go.
Lan: So the outlet still holds reactant. You send part of it back to the inlet.
Minh: And a simulator has to handle that loop.
Lan: Right. The units downstream need the recycle, and the recycle needs them.
Minh: A chicken and egg problem.
Lan: Yes. The usual trick is called tearing.
[flow Tearing a recycle loop | guess the recycle -> run every unit once, run every unit once -> compute a new recycle, compute a new recycle -> compare with the guess, compare with the guess -> repeat until it stops moving]
Lan: You cut the loop at one stream, the tear stream.
Lan: You guess it, run every unit once, and get a new value for it.
Minh: One pass.
Lan: Then you compare the new value with the guess, and repeat.
Minh: Until the guess stops moving.
Lan: Exactly. In the library, that means a scaled residual below ten to the minus ten.

## The work {desk}
Minh: The work behind the post is a merged pull request in process-sim-lab.
Lan: It added a flowsheet read from JSON, with a solver for recycle loops.
Lan: The solver tears the recycle stream and converges it to 1e-10.
Minh: By direct substitution or by Wegstein.
[code flowsheet.py 8-21 hl 13-21 | flowsheet.py: the model in the docstring]
Lan: Here is the model, in the docstring of flowsheet.py.
Lan: x is the guess of the tear stream. g of x is what one pass computes.
Minh: The answer is the fixed point, where x equals g of x.
Lan: And the residual scales each difference, so large flows are compared relatively.
Minh: Then the two update rules at the bottom.
Lan: Direct substitution just takes g of x as the next guess.
Lan: Wegstein is more clever. We come back to it in a moment.

## The test loop {classroom}
[card The linear test loop | Feed: 10 mol/s of A | Mixer, then a stirred tank: A to B, X = 0.5 | Splitter: purge a fraction p, recycle 1 - p | Tear stream: the recycle, first guess zero]
Minh: What loop does the post test?
Lan: The simplest one with a recycle. A feed of 10 mol/s of A.
Lan: A mixer, then a stirred-tank reactor that turns A into B.
Lan: Its Damkohler number is 1, so it converts half of what comes in.
Minh: And after the reactor?
Lan: A splitter. It purges a fraction p, and sends the rest back to the mixer.
[code recycle_loop.py 20-25 hl 22-25 | recycle_loop.py: one pass of the loop]
Minh: The post comes with a small script. It needs only the Python standard library.
Lan: Here is one pass. The mixer adds the feed to the guessed recycle.
Lan: The reactor uses its closed form: the outlet A is the inlet over 1 plus Da.
Minh: Whatever A disappears, shows up as B.
Lan: Right. Then both flows are multiplied by 1 minus p, and that is the new recycle.

## The loop gain {cafe}
[still]
Minh: Why does the purge matter so much?
Lan: Look at the total moles. A to B keeps the number of moles.
Lan: So the reactor does not change the total. Only the splitter does.
Minh: And it keeps 1 minus p of it.
Lan: Yes. Every pass multiplies the moles in the recycle by 1 minus p.
Lan: That factor is the loop gain.
Minh: So plain substitution shrinks its error by the loop gain, on every pass.
Lan: Exactly. At a purge of 0.5, the error halves each pass.
Lan: At 0.1, it keeps 0.9 of itself each time. That is slow.

## Plain substitution {desk}
[output recycle_loop.expected 1-5 hl 2-4 | python recycle_loop.py]
Minh: So what does the script measure?
Lan: Passes from a zero first guess to a scaled residual of 1e-10.
Lan: At a purge of 0.5, plain substitution needs 34 passes.
Minh: At 0.2?
Lan: 98 passes. And at 0.1, 199 passes.
Minh: The script also prints 0.05: 393 passes.
Lan: Each time the purge halves, the passes roughly double.
Minh: Because the gain moves closer to 1.
[output recycle_loop.expected 6 hl 6 | python recycle_loop.py]
Lan: And here is the practical trap.
Lan: The default limit of the library is 100 passes.
Minh: So at a purge of 0.1, direct substitution fails.
Lan: Right. The script prints: not converged.
[code test_flowsheet.py 243-250 hl 244-250 | test_flowsheet.py: the max_iter guard is tested]
Minh: And the library has a test for exactly that.
Lan: With a purge of 0.1, 100 passes of direct substitution are not enough.
Lan: The test expects a ConvergenceError that says so.
Minh: So the usual fix would be: raise max_iter. One test gives a direct run 500.
Lan: It would work here. But it is the slow fix.

## Wegstein {classroom}
[code flowsheet.py 638-651 hl 647-650 | flowsheet.py: one Wegstein step]
Minh: What does Wegstein do differently?
Lan: It fits a secant to each tear variable, from the last two passes.
Lan: s is the slope of g against x.
Lan: Then q is s over s minus 1, and the next guess mixes x and g with that weight.
Minh: Why does that help?
Lan: For a variable that responds linearly, the step lands on the fixed point at once.
Minh: And our loop is linear.
Lan: Yes. Its first step is plain substitution, because a secant needs two points.
Lan: Then it jumps close to the answer. It needs 5 passes at a purge of 0.5, and 5 at 0.2.
[output recycle_loop.expected 1-5 hl 3-5 | python recycle_loop.py]
Minh: But at 0.1, it needs 27. And at 0.05, 60.
Lan: Right. It slows down too, because its step is bounded.
[code test_flowsheet.py 271-275 hl 272-275 | test_flowsheet.py: q is bounded to -5]
Lan: The library bounds q between -5 and 0.
Lan: This test uses a slope of 0.9, the gain at a purge of 0.1.
Minh: That gives q equal to -9.
Lan: And the bound cuts it to -5. So the step falls short of the answer.
Minh: So the closer the gain gets to 1, the more Wegstein is held back.
Lan: Exactly. Still, 27 passes against 199.

## No purge {desk}
[still]
Minh: And with no purge at all?
Lan: Then the gain is exactly 1. Nothing ever leaves the loop.
[output recycle_loop.expected 7-10 hl 7-10 | python recycle_loop.py]
Lan: Look at the recycle. After pass 1 it holds 10 mol/s.
Lan: After pass 2, 20 mol/s. After pass 3, 30 mol/s.
Minh: Every pass adds the feed to the loop.
Lan: Right. There is no steady state to converge to.
Minh: And Wegstein?
Lan: The script gives it 2000 passes. Still not converged.
[code test_flowsheet.py 256-260 hl 257-260 | test_flowsheet.py: no purge, no steady state]
Minh: And the library tests this case too.
Lan: Everything is recycled, so the moles pile up by 10 mol/s every pass.
Lan: Both methods must raise a ConvergenceError.
Minh: So no max_iter fixes a missing steady state.
Lan: Exactly. That is a mass balance problem, not a solver problem.

## The results {classroom}
[chart Passes to 1e-10 by purge fraction | max 500 | Direct, 0.5 = 34 (34) | Direct, 0.2 = 98 (98) | Direct, 0.1 = 199 (199) | Direct, 0.05 = 393 (393) | Wegstein, 0.1 = 27 (27) | Wegstein, 0.05 = 60 (60) | note Passes for each method and purge fraction; full bar: 500 | source recycle_loop.expected]
Minh: Here it is as a chart.
Lan: Plain substitution climbs fast as the purge gets smaller.
Minh: Wegstein stays far below it.
Lan: At a purge of 0.1, 27 passes against 199.
Minh: And at 0.05, 60 against 393.
Lan: And at zero purge, no bar at all. Neither method converges.

## The limits {cafe}
[points The limits | One linear, isothermal test loop | One tear stream | A to B keeps the moles, so the gain is exactly 1 - p | Real flowsheets: more tears, nonlinear units | source post.md, recycle_loop.py]
Minh: Is the result general?
Lan: No. It is one linear, isothermal test loop, with one tear stream.
Lan: Real flowsheets have more tears and nonlinear units.
Minh: So the gain is not one clean number there.
Lan: Right. But the idea carries over. A small purge means a gain close to 1.
[points The lesson | Before raising max_iter, compute the loop gain | Close to 1: use an accelerator | Equal to 1: check the mass balance, not the solver]
Minh: So the lesson of the post?
Lan: Before raising max_iter, compute the loop gain.
Minh: Close to 1, use an accelerator, like Wegstein.
Lan: Equal to 1, check the mass balance, not the solver.
[still]
Minh: I like that the test checks the failure, not only the success.
Lan: Yes. A guard that is never tested is only a hope.

## Recap {classroom}
[card Recap | A solver tears a recycle loop and repeats passes | Each pass shrinks the error by the loop gain, 1 - p | Plain substitution: 34, 98, 199 passes | Wegstein: 5, 5, 27 passes | No purge: no steady state]
Lan: Let's recap.
Minh: A solver tears a recycle loop, guesses it, and repeats passes.
Lan: In this loop, each pass shrinks the error by the loop gain, 1 minus p.
Minh: Plain substitution needed 34, 98 and 199 passes. The last one is over the limit.
Lan: Wegstein needed 5, 5 and 27. At 0.1, its bounded step slows it down.
Minh: With no purge, the recycle grows by 10 mol/s every pass.
Lan: There is nothing to converge to, so no limit helps.
Minh: The script is next to the post. Run it, and try another purge.
Lan: And tell us: did a recycle loop ever refuse to converge for you?
Minh: What was the real cause?
Lan: Thanks for watching Lab to Prod. See you next time.
Minh: Bye for now.
