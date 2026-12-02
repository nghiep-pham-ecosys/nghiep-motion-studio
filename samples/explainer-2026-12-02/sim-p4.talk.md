<!-- Talk file of the explainer for the lab-to-prod post 2026-12-02-sim-p4 (the copy next to this file). -->
<!-- Build: just explainer samples/explainer-2026-12-02/2026-12-02-sim-p4 --talk samples/explainer-2026-12-02/sim-p4.talk.md -->
Title: Lab to Prod: a valid range is not a promise of accuracy
Job: en-2026-12-02-sim-p4-explainer

## Intro {classroom}
Lan: Hello, and welcome to Lab to Prod. I'm Lan.
Minh: And I'm Minh. Today we open one post and the work behind it.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[image image.png | The post of the day]
Minh: The post is called: a valid range is not a promise of accuracy.
Lan: It is part 4 of the Simulation notes.
Lan: The card shows one number: 0.47 kelvin.
Minh: Off, inside the valid range. Water at 373 kelvin, one NIST fit against IAPWS-IF97.
Lan: And one lesson at the bottom: test every fit against reference data.
[points Today | Vapour pressure and the Antoine equation | Two guards in the code | Why water was left out | Two water fits against the reference | What a valid range does not say]
Minh: So what is on the menu?
Lan: First, vapour pressure, and the short formula behind it.
Minh: Then the two guards the code already had.
Lan: Then two fits for water, checked against the reference equation.
Minh: And at the end, what a valid range does not tell you.

## Vapour pressure {cafe}
[still]
Minh: Lan, what is vapour pressure?
Lan: Put a liquid in a closed box, and some of it turns into vapour.
Lan: The pressure of that vapour, at balance, is the vapour pressure.
Minh: And it grows with temperature.
Lan: Right. When it reaches the pressure around the liquid, the liquid boils.
Minh: So at 1 atm, the boiling point is where the vapour pressure equals 1 atm.
Lan: Exactly. Any distillation or flash model needs this number.
[card The Antoine equation | log10(P / bar) = A - B / (T + C) | T in kelvin, P in bar | Three fitted constants: A, B and C]
Minh: How does the simulator compute it?
Lan: With the Antoine equation, a classic short formula.
Lan: The log of the pressure is A, minus B over T plus C.
Minh: Three constants per liquid.
Lan: Yes. They are fitted to measured data, so we call each set a fit.
Minh: Where do the constants come from?
Lan: From the NIST Chemistry WebBook, a public reference database.
Lan: It lists Antoine fits for many compounds, each with its temperature range.

## Two guards {desk}
Minh: The work behind the post is a merged pull request in process-sim-lab.
Lan: It added Antoine vapour pressure for 3 components.
Lan: Benzene, toluene and ethylbenzene, with NIST WebBook constants.
[code antoine.py 82-89 hl 84-88 | antoine.py: three NIST fits, each with its range]
Minh: Here are the three fits in the code.
Lan: Each line has A, B and C, then t_min and t_max.
Lan: Benzene, for example, is valid from 287.70 to 354.07 kelvin.
Minh: So the range is part of the data, not a comment.
[code antoine.py 57-66 hl 57-61 | antoine.py: the first guard, the range check]
Lan: And here is the first guard.
Lan: Before any calculation, the code checks the temperature.
Minh: Outside the fitted range, it raises a ValueError.
Lan: Right. It refuses to extrapolate.
[code test_antoine.py 57-61 hl 58-61 | test_antoine.py: the range check is tested too]
Minh: And the tests check that it refuses.
Lan: Benzene at 360 kelvin must fail, because its fit ends at 354.07 kelvin.
Lan: Toluene at 300 kelvin must fail too. Its fit starts at 308.52 kelvin.
[code test_antoine.py 7-20 hl 9-13 | test_antoine.py: the second guard, the boiling point]
Minh: What is the second guard?
Lan: A test against the normal boiling point that NIST lists.
Lan: Benzene boils at 353.3 kelvin, with an uncertainty of 0.1 kelvin.
Lan: Toluene at 383.8 kelvin, plus or minus 0.2.
Lan: Ethylbenzene at 409.3 kelvin, plus or minus 0.4.
Minh: And the test solves each fit at 1 atm.
Lan: Yes. The answer must land within the uncertainty NIST states.
Minh: So the tolerance comes from the data, not from habit.
Lan: Exactly. Two guards: where the fit may be used, and one check of how good it is.

## Why water was left out {classroom}
[still]
Minh: Water is the most common liquid in a plant. Why is it not in the table?
Lan: Because of that second guard.
Lan: At 1 atm, water boils at about 373.12 kelvin, by the reference equation.
Minh: And the NIST water fits?
Lan: They end at 373 kelvin, or start at 379 kelvin.
Minh: So no fit covers 1 atm.
Lan: Right. The boiling-point test cannot run for water.
Minh: So the pull request left water out on purpose.
Lan: Yes. And the post asks the next question.
Lan: What if we use a water fit anyway, inside its range?
[card The reference: IAPWS-IF97 | The international standard for water and steam | Region 4: the saturation line | The script first reproduces its own test values]
Minh: To answer that, we need something better than a fit.
Lan: That is IAPWS-IF97, the reference equation for water.
Minh: An international standard for the properties of water and steam.
Lan: Its region 4 gives the saturation pressure at any temperature.

## The check {desk}
Minh: The post comes with a small script. It needs only the Python standard library.
[code water_antoine.py 44-47 | water_antoine.py: two NIST fits for water]
Lan: It holds two NIST fits for water.
Lan: Bridgeman and Aldrich, from 1964, valid from 344.0 to 373.0 kelvin.
Lan: And Stull, from 1947, valid from 255.9 to 373.0 kelvin.
Minh: Both end at 373 kelvin.
Lan: Yes. So both are valid at 373 kelvin, by their own range.
[output water_antoine.expected 1-2 hl 1 | python water_antoine.py]
Minh: First, can we trust the script's reference?
Lan: It checks itself. The first line reproduces the release's own test values, Table 35.
Lan: At 300, 500 and 600 kelvin, the pressures match the published ones.
Minh: And the second line?
Lan: The IF97 boiling temperature at 101325 Pa: 373.124 kelvin.
Minh: That is 1 atm, just above the end of both fits.
[code water_antoine.py 52-57 hl 54-57 | water_antoine.py: the comparison loop]
Minh: Then the comparison itself.
Lan: For each temperature inside a fit's range, it takes the IAPWS pressure.
Lan: Then it asks the fit: at this pressure, at what temperature do you boil?
Minh: And prints the difference to the reference temperature.
Lan: Right. Fit minus reference, in kelvin.

## The result {desk}
[output water_antoine.expected 3-8 hl 4-8 | python water_antoine.py]
Minh: Bridgeman and Aldrich first.
Lan: From 350 to 373 kelvin, it is 0.023 to 0.025 kelvin high.
Minh: Flat, and tiny.
Lan: Yes. That fit tracks the reference closely, all the way to its end.
[output water_antoine.expected 9-16 hl 13-16 | python water_antoine.py]
Minh: And Stull?
Lan: At 300 kelvin it is 0.083 kelvin low, and at 330 kelvin, 0.268 kelvin low.
Lan: Then the error changes sign and grows.
Minh: At 370 kelvin, 0.387 kelvin high.
Lan: And at 373 kelvin, the end of its range, 0.473 kelvin high.
Minh: The post rounds that to 0.47 kelvin.
[chart Fit minus reference near the end of the range (K) | max 1 | Stull at 360 K = 0.136 (+0.136 K) | Stull at 370 K = 0.387 (+0.387 K) | Stull at 373 K = 0.473 (+0.473 K) | Bridgeman and Aldrich at 373 K = 0.025 (+0.025 K) | note Full bar: 1 K | source water_antoine.expected]
Minh: Here it is as a chart.
Lan: Stull drifts upwards as it nears the end of its range.
Minh: And Bridgeman and Aldrich barely shows.
Lan: At 373 kelvin, it is 0.47 against 0.025.
Minh: Same range, same end point, a very different error.

## What a range does not say {classroom}
[still]
Minh: And the range check?
Lan: It accepts both fits. Both are inside their range at 373 kelvin.
Minh: So the first guard cannot tell them apart.
Lan: Right. Only reference data tells them apart.
[points The lesson | A valid range says where a fit may be used | It does not say how good the fit is there | Test every fit against a reference value | Inside its range, not only at its edge]
Minh: So the lesson of the post?
Lan: A valid range says where a fit may be used, not how good it is there.
Minh: And the fix?
Lan: Test every fit against a reference value inside its range.
Minh: For benzene and friends, the boiling-point test does that at one point.
Lan: Yes. For water, the script does it at several points.

## The limits {cafe}
[points The limits | One liquid: water | Two fits, both ending at 373 K | Seven temperatures in the script | One reference: IAPWS-IF97 | source water_antoine.py, post.md]
Minh: Is the result general?
Lan: No. It is one liquid, water, and two of its NIST fits.
Lan: The script checks seven temperatures, only inside each fit's range.
Minh: And the other fits in the library?
Lan: They are checked at their normal boiling point only, against NIST.
Minh: So a fit could still drift somewhere else in its range.
Lan: Right. One check point is better than none, but it is still one point.
[still]
Minh: I like that the script checks its own reference first.
Lan: Yes. A comparison is only as good as the thing you compare with.
Minh: And a range check is only half of a guard.

## Recap {classroom}
[card Recap | Antoine fits come with a valid range | The code refuses a fit outside it | Two water fits end at 373 K | Bridgeman and Aldrich: about 0.025 K high | Stull: 0.47 K high at 373 K]
Lan: Let's recap.
Minh: Every Antoine fit comes with a valid range. The code refuses to go outside it.
Lan: A test also checks each fit against the NIST boiling point.
Minh: Water was left out, because no NIST fit covers 1 atm.
Lan: Two water fits, checked against IAPWS-IF97, inside their ranges.
Minh: One was about 0.025 kelvin high. The other was 0.47 kelvin high at 373 kelvin.
Lan: The range check accepts both. Only reference data tells them apart.
Minh: The script is next to the post. Run it, and try another fit.
Lan: And tell us: which fitted correlations in your code have you checked?
Minh: Against reference data, not just their range.
Lan: Thanks for watching Lab to Prod. See you next time.
Minh: Bye for now.
