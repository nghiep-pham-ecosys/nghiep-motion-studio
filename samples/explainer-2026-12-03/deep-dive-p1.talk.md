<!-- Talk file of the explainer for the lab-to-prod deep dive 2026-12-05 (deep-dive-p1; the copy next to this file). -->
<!-- Build: just explainer samples/explainer-2026-12-03/2026-12-05-deep-dive-p1 --talk samples/explainer-2026-12-03/deep-dive-p1.talk.md -->
Title: Lab to Prod: three process models, each tested against a closed-form answer
Job: en-2026-12-03-deep-dive-p1-explainer

## Intro {classroom}
Lan: Hello, and welcome to Lab to Prod. I'm Lan.
Minh: And I'm Minh. Today we open one deep dive and the work behind it.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[card The deep dive | Three process models, each tested against a closed-form answer | Part 1 of the Deep dive series]
Minh: The title: three process models, each tested against a closed form.
Lan: It opens with three numbers. 4 of 5, 4 of 8, 8 of 12.
Minh: Those are tests that still passed, after one wrong formula went into each model.
Lan: Every bug was caught. But almost always by the same kind of test.
Minh: A test that compares the model with an answer worked out by hand.
[points Today | Three models, three exact answers | The experiment: one bug at a time | Swapping the two reactor formulas | A symmetric test case hid a bug | The property that did catch it | Two edge cases and the limits]
Lan: So what is on the menu?
Minh: First, the three models and their exact answers.
Lan: Then the experiment: plant one bug, run the tests, see who notices.
Minh: Then three surprises, one per bug family.
Lan: And at the end, what the experiment does not show.

## Three models {cafe}
[still]
Minh: The work behind the article is process-sim-lab.
Lan: It is a small library for chemical process simulation.
Minh: It is built in public, in Python, one unit at a time.
Minh: The deep dive looks at the first three units.
Lan: A stirred tank, a plug-flow reactor and a flash drum.
Minh: Each was merged in its own pull request.
Lan: All three are idealised on purpose.
Lan: Isothermal, steady state and constant density.
Minh: Why idealise them?
Lan: Because then each one has a closed form, an exact answer you can write by hand.
[code cstr.py 66-68 hl 68 | cstr.py: the stirred tank, merged in PR #2]
Minh: Here is the stirred tank, a CSTR, for a first-order reaction A to B.
Lan: Tau is the volume over the flow. That is the space time.
Lan: Damkohler is k times tau, the reaction rate against the time in the tank.
Minh: And the conversion is Da over 1 plus Da.
[code pfr.py 69-72 hl 71-72 | pfr.py: the plug-flow reactor, merged in PR #6]
Lan: The plug-flow reactor has the same reaction, and a different formula.
Minh: X equals 1 minus e to the minus k tau.
Lan: Written with expm1, so it keeps its digits when Da is tiny.
Minh: Keep that line in mind. It comes back later.
[code flash.py 66-68 hl 68 | flash.py: the Rachford-Rice function, merged in PR #7]
Lan: The third unit is an isothermal flash drum.
Minh: A feed goes in, and it splits into vapour and liquid.
Lan: Psi is the vapour fraction. The drum solves the Rachford-Rice equation for it.
Minh: A sum over the components, set to zero.
Lan: Each term is z i, times K i minus 1, over 1 plus psi times K i minus 1.
Minh: And that has no closed form in general.
Lan: Right. But with two components, it becomes linear in psi.

## The exact test cases {desk}
[code test_cstr.py 11-18 hl 12,18 | test_cstr.py: the exact CSTR case]
Minh: So what does an exact test look like?
Lan: For the stirred tank, tau is 500 seconds, and k tau is 5.
Lan: Then the conversion must be 5 over 6, to 12 decimal places.
[code test_pfr.py 12-20 hl 13,20 | test_pfr.py: the half-life case]
Minh: And the plug-flow reactor?
Lan: Pick k tau equal to ln 2. Then e to the minus k tau is one half.
Minh: So the conversion must be exactly one half.
[code test_flash.py 20-23 | test_flash.py: the closed form for two components]
Lan: For the flash drum, the test file solves the two-component case by hand.
Minh: Clear the denominators, and psi drops out of a straight line.
[code test_flash.py 43-47 hl 44,47 | test_flash.py: the unequal split]
Lan: With z equal to 0.4 and 0.6, and K equal to 3 and 0.2, psi is 0.2.
Minh: And for three components?
Lan: The test builds a case backwards. Pick psi equal to 0.25.
Lan: Pick the liquid and the K-values, then compute the feed that must produce them.
[card Property tests | Moles are conserved | Zero rate gives zero conversion | Conversion rises with volume | Bad inputs raise an error]
Minh: Each unit also has property tests.
Lan: Moles are conserved. Zero rate gives zero conversion.
Lan: Conversion rises with volume. Bad inputs raise an error.
Minh: Those are true for any reactor or any drum.
Lan: Yes. And that turned out to matter.

## The experiment {desk}
Minh: So, the experiment. How do you plant a bug?
Lan: A script copies the repository at the merge commit of PR #7.
Lan: It replaces exactly one line of model code.
Lan: Then it runs that unit's own test file.
[code closed_form_mutations.py 21-33 hl 22-23 | closed_form_mutations.py: five bugs, one line each]
Minh: Here are the five bugs.
Lan: The CSTR gets the plug-flow formula.
Lan: The PFR gets the stirred-tank formula.
Minh: Then the PFR loses expm1, and uses 1 minus exp instead.
Lan: The flash drum loses z i in Rachford-Rice.
Minh: And last, the flash drum loses its bubble-point check.
[output closed_form_mutations.expected 1-3 | python closed_form_mutations.py process-sim-lab]
Minh: First, the run with no bug.
Lan: 5 of 5, 8 of 8 and 12 of 12 tests pass.
[output closed_form_mutations.expected 4-8 | python closed_form_mutations.py process-sim-lab]
Lan: And here is every bug.
Minh: Each line says how many tests still pass, and which tests failed.
Lan: Every bug was caught by at least one test.
[chart Tests that caught each bug | max 8 | CSTR: plug-flow formula = 1 (1 of 5) | PFR: stirred-tank formula = 4 (4 of 8) | PFR: 1 - exp instead of expm1 = 1 (1 of 8) | Flash: z_i left out = 4 (4 of 12) | Flash: no bubble-point check = 1 (1 of 12) | note Full bar: 8 tests | source closed_form_mutations.expected]
Minh: As a chart, the caught counts are small.
Lan: Three of the five bugs were caught by a single test.
Minh: So which tests did the catching?

## Swapping the reactor formulas {classroom}
[output closed_form_mutations.expected 4-5 | python closed_form_mutations.py process-sim-lab]
Lan: Start with the two reactor bugs. They are mirror images.
Minh: The CSTR got the PFR formula, and the PFR got the CSTR formula.
Lan: In both cases, every property test passed.
Minh: How can that be?
Lan: A plug-flow formula in a stirred tank still conserves moles.
Lan: It still gives zero conversion at zero rate.
Lan: And it still converts more in a bigger tank.
Minh: So does the reverse.
Lan: Exactly. The tests that failed all pin a number.
[points The tests that failed pin a number | X = 5/6 in the stirred tank | X = 1/2 at k tau = ln 2 | X = 0.9 at k tau = ln 10 | The limit of 2000 tanks in series]
Minh: 5 over 6, one half, and 0.9 at k tau equal to ln 10.
Lan: And one more: the limit of 2000 tanks in series.
[code test_pfr.py 56-67 hl 56,65-67 | test_pfr.py: 2000 stirred tanks against one plug-flow reactor]
Minh: That one is a different kind of exact answer.
Lan: The CSTR model checks the PFR model.
Lan: N equal tanks in series give 1 minus, 1 plus k tau over N, to the minus N.
Minh: And as N grows, that tends to the PFR formula.
Lan: With 2000 tanks, the series must come within 2e-4 of the PFR.
[card Family and member | A property describes a family of models | A closed form describes one member of it | A swap inside the family passes every property]
Minh: A property describes a family of models.
Lan: A closed form describes one member of it.
Minh: If the bug swaps one member for another, only the closed form can tell.

## A symmetric case hid a bug {cafe}
[still]
Lan: The flash bug is the one I find most useful.
Minh: Why that one?
Lan: Because a closed-form test passed with the bug in place.
[code flash.py 66-68 hl 68 | flash.py: the line the bug changes]
Minh: The bug drops z i, the feed mole fraction, from Rachford-Rice.
[code test_flash.py 27-34 hl 28,33 | test_flash.py: the equal split]
Lan: The equal-split case has z equal to 0.5 and 0.5, and K equal to 2 and 0.5.
Minh: And it still passed.
Lan: The reason is algebra, not luck.
Lan: With equal z, every term of f carries the same factor, 0.5.
Lan: Dropping it multiplies f by 2.
Minh: And a function and twice that function have the same root.
Lan: Right. The bisection lands on psi equal to 0.5 either way.
[chart The unequal split: psi with and without the bug | max 0.5 | Exact answer = 0.2 (0.2) | With z_i left out = 0.375 (0.375) | note Full bar: psi = 0.5 | source post.md]
Minh: And the unequal case?
Lan: With z equal to 0.4 and 0.6, psi moved from the exact 0.2 to 0.375.
Minh: And that test failed.
[points The lesson | A closed form is only as strong as the case you feed it | Symmetric inputs can make a missing term cancel | Pick exact cases with unequal inputs]
Lan: So a closed form is only as strong as the case you feed it.
Minh: Symmetric inputs can make a missing term cancel.
Lan: Now, when I pick an exact case, I make the inputs unequal on purpose.

## The property that caught it {desk}
Minh: Four flash tests caught the missing z i.
Lan: One of them is a property test: conserves moles and keeps state.
Minh: Why did that property work, when the reactor ones did not?
[code flash.py 146-148 | flash.py: the vapour flow is the feed minus the liquid]
Lan: It was not the mole balance.
Lan: The liquid flow of each component is computed from psi.
Lan: And the vapour flow is the feed minus the liquid.
Minh: So the balance closes for any psi, right or wrong.
Lan: Yes. A check that is true by construction tests nothing.
[code test_flash.py 70-79 hl 78 | test_flash.py: the line that failed]
Minh: So what failed?
Lan: The next line. The liquid mole fractions must sum to 1.
[chart Sum of the liquid mole fractions | max 2 | Correct model = 1 (1) | With z_i left out = 1.2143 (1.2143) | note Full bar: 2 | source post.md]
Minh: And with the bug?
Lan: They summed to 1.2143.
[card Why that line is strong | sum x_i - 1 = -psi * f(psi) | x_i = z_i / (1 + psi a_i), and sum z_i = 1 | For psi > 0: the sum is 1 exactly when f(psi) = 0]
Minh: Why is that line so strong?
Lan: Write x i as z i over 1 plus psi a i. The z i sum to 1.
Lan: Then the sum of x, minus 1, is minus psi times f of psi.
Minh: So for psi above zero, the fractions sum to 1 exactly when f is zero.
Lan: Right. This property is the Rachford-Rice equation in another form.
Lan: Which is why it caught a wrong equation.

## Two edge cases {classroom}
[output closed_form_mutations.expected 6 | python closed_form_mutations.py process-sim-lab]
Minh: The last two bugs were each caught by a single test.
Lan: And both are edge cases.
[code pfr.py 71-72 hl 72 | pfr.py: expm1, not 1 - exp]
Minh: 1 minus exp gives the same conversion as minus expm1, for any normal input.
Lan: It only breaks at tiny k tau, where it loses digits to cancellation.
[code test_pfr.py 85-90 hl 86,90 | test_pfr.py: the one test that sees it]
Minh: One test, at k tau equal to 1e-12, checks 11 decimal places of X over Da.
Lan: Without it, the swap is invisible.
[code flash.py 109-111 hl 110-111 | flash.py: the bubble-point check]
Minh: And the bubble-point check?
Lan: Remove it, and an all-liquid feed goes into the bisection.
[code test_flash.py 86-92 hl 87,90 | test_flash.py: the subcooled feed]
Minh: Only the subcooled feed test checks that case.
Lan: There, the sum of z i times K i is 0.55, below 1.
Minh: So if either test did not exist?
Lan: The bug would pass every remaining test.
Minh: Edge cases are where a single test is the whole guard.

## The limits {cafe}
[points The limits | Five bugs, picked by hand | No mutation testing tool run yet | Closed forms exist only for idealised models | source post.md]
Minh: Is the result general?
Lan: No. Five bugs is a small sample, and they were picked by hand.
Lan: A mutation testing tool would generate hundreds of changes.
Minh: Has one run on this repository?
Lan: Not yet.
Minh: And the closed forms?
Lan: They only exist because the models are idealised.
Lan: A non-isothermal reactor has no exact answer to test against.
Minh: Nor do K-values that depend on composition.
Lan: For those, the plan is other oracles.
Lan: Limits between models, like the tanks in series.
Minh: And equations that must hold at the solution, like the sum of mole fractions.
[still]
Lan: The next step is to run a mutation testing tool over the three units.
Minh: And see whether the survivors look like these bugs, or like something new.

## Recap {classroom}
[card Recap | Every bug was caught, mostly by a closed-form test | Property tests passed the swapped reactor formulas | A symmetric case hid the missing z_i | The sum of x is Rachford-Rice in another form | Edge cases hang on a single test]
Lan: Let's recap.
Minh: Five bugs went into three models, one line at a time.
Lan: Every bug was caught, almost always by a test that pins a number.
Minh: The property tests passed both swapped reactor formulas.
Lan: A symmetric test case hid the missing z i. The unequal one caught it.
Minh: The property that worked was the equation itself, in another form.
Lan: And two edge cases each hung on a single test.
Minh: The script is next to the article. Run it, and plant your own bug.
Lan: Which of your tests pin a number, and which only check a property?
Minh: Thanks for watching Lab to Prod. See you next time.
Lan: Bye for now.
