# Fact check: Flash Drum in Python: How Much Boils, and What Is in It

Reviewed-by:
Date: 2027-01-11
Narration: 8e7216d73cd3
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit f832604; the edits it asked for were applied afterwards and checked by the writer)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent
recomputed all numbers the same day and found them right. It asked for missing conditions in the text; they are in this version. The opinion lines wait for Nghiep. The date is a proposal.

Source: the study lesson flash-split.md, built from the merged work `psl-flash-rachford-rice` (process-sim-lab pull request 7, merged 2026-11-17) and
evaluation case 06 (pull request 22, merged 2026-11-18).

Run on 2026-12-28 with the local clone of process-sim-lab at bfbf522, Python 3.12: `flash_split.py` (its output equals flash_split.expected). A second short
calculation, without the library and not stored, used only the NIST constants and the two hand formulas of the lesson. It gave the same vapour share and mixtures for 343
to 349 K, the same bubble and dew points, the same boiling points and the same wrong split.

How it is new: the video of 2026-12-25 ("Size a Flash Drum in Python") starts from a given vapour flow and finds the width of the drum. The video of 2026-12-03 plants bugs
in three models; it says in one line that a ternary test is built backwards, and it shows that the balance of the library closes by construction. This one explains where the split comes from, with two
real substances, and adds the pressure check.

Read these first:

- The library does not compute K-values. `k_values` in flash_split.py does it from the Antoine data of the library. The video says it.
- "Pushes" is the word of the video for the vapour pressure above the liquid. "It falls from 53.5, little by little" is a picture: the model has no time in it, only the end state.
- "Boils" is used for "becomes vapour". The toluene leaves below its own boiling point, as part of the mixture.
- The picture sums.png uses the K-values with three decimals, as printed.
- The balance on the screen adds up with the rounded numbers: 2.02 + 2.98 = 5, 1.01 + 3.99 = 5, 3.03 + 6.97 = 10; also 3.49 + 1.51 and 2.33 + 2.67.
- The benzene share of the liquid is 42.75 %, so 42.8 % with one decimal and 43 % as a whole number.
- The mistake with the K-values of 347 K was made for the video. No real plant and no earlier mistake of the author is described.
- The paper of 1952 was not opened; its title, authors and year come from the Crossref record.

- [x] Code card: flash_excerpt.py lines 2-12 equal src/process_sim_lab/units/flash.py lines 115-125 at bfbf522 - source: flash_excerpt.py:2
- [x] Output cards: flash_split.expected lines 1-6, 28-37, 43-48, 50-55, 55-56 and 58 equal a fresh run - source: flash_split.expected:1
- [x] Picture: the difference of the two sums, with the guesses 25 % and 50 % and the answer 30.3 % - source: sums.typ and flash_split.expected:11-12, :16-17 and :22
- [x] At 50 kPa, benzene alone boils at 331.9 K (332) and toluene alone at 360.7 K (361); the drum at 345 K is 13 K above the first - source: flash_split.expected:11-12
- [x] 60 % of the benzene stays liquid, and a fifth of the toluene leaves as vapour - source: flash_split.expected:7-8 (40.4 % and 20.1 % leave as vapour)
- [x] 10 mol/s in, 3.03 out as vapour and 6.97 as liquid; 30.3 % vapour - source: flash_split.expected:4 and :6
- [x] The feed is half benzene, the vapour two thirds, the liquid 42.8 % - source: flash_split.expected:5
- [x] The drum: vapour leaves at the top and liquid at the bottom, one temperature and one pressure, two outlets in equilibrium - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/flash.md ("one equilibrium stage, vapour and liquid leave in equilibrium"); "no moving parts" and "mostly empty" are general knowledge
- [x] The model holds the temperature and the pressure of the drum while the feed boils; in a real drum boiling takes heat, and the model does not say how much - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/src/process_sim_lab/units/flash.py (docstring: "the drum runs at the feed temperature and pressure"; it has no energy balance) and flash-split.md ("Edge cases"); that boiling takes heat is general knowledge
- [x] 345 K is 72 degrees Celsius, and 50 kPa is about half of the normal air pressure - source: arithmetic (345 - 273.15 = 71.85; 50 / 101.325 = 0.49)
- [x] Raoult's law: each substance pushes with its own vapour pressure, times its share of the liquid - source: https://en.wikipedia.org/wiki/Raoult%27s_law
- [x] Benzene and toluene come fairly close to an ideal mixture - source: https://www.chemguide.co.uk/physical/phaseeqia/idealpd.html ("some liquid mixtures get fairly close to being ideal ... benzene and methylbenzene"; methylbenzene is toluene)
- [x] The vapour pressure curve of benzene is valid from 287.70 to 354.07 K - source: https://webbook.nist.gov/cgi/cbook.cgi?ID=C71432&Mask=4&Type=ANTOINE&Plot=on (read 2026-12-28; the constants equal those of the library)
- [x] The vapour pressure curve of toluene is valid from 308.52 to 384.66 K - source: https://webbook.nist.gov/cgi/cbook.cgi?ID=C108883&Mask=4&Type=ANTOINE&Plot=on (read 2026-12-28; the constants equal those of the library)
- [x] 342 to 350 K is inside both ranges, and the benzene curve ends 4 degrees higher - source: flash_split.expected:40-41 (354.07 - 350 = 4.07)
- [x] At 345 K, pure benzene pushes with 78 kPa and pure toluene with 29; the feed with 39.0 + 14.5 = 53.5 - source: flash_split.expected:11-13
- [x] The boiling stops when the liquid pushes with 50 kPa, at 42.8 % benzene - source: flash_split.expected:13 and :5
- [x] At 342 K the feed pushes 48.4 kPa and nothing boils; at 350 K all is vapour, and the last drop would still push 50.4 kPa - source: flash_split.expected:29, :37 and :39
- [x] For this feed at 50 kPa: first bubble at 342.97 K, last drop at 349.76 K, less than 7 degrees apart - source: flash_split.expected:38
- [x] Around 345 K, one degree moves the answer by about 14 points; so the drum needs a good thermometer - source: flash_split.expected:31-33 (15.8, 30.3 and 44.2 %: 14.5 and 13.9 points); the thermometer is the conclusion of the writer
- [x] K is the share in the vapour divided by the share in the liquid: 78.023 / 50 = 1.560 and 29.074 / 50 = 0.581 - source: flash_split.expected:11-12 and docs/units/flash.md (linked above)
- [x] The library does not work out the K-values - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/README.md ("you give the K-values ... The library does not compute them from the Antoine data")
- [x] At a guess of 50 %, the liquid adds up to 102.3 % and the vapour to 97.7 %; at 25 % it is the other way round - source: flash_split.expected:16-17
- [x] The difference only goes down, so there is one answer - source: docs/units/flash.md (linked above: "falls strictly on [0, 1]"); the script checks that its difference equals `rachford_rice` of the library
- [x] The Rachford-Rice equation was published in 1952 - source: https://doi.org/10.2118/952327-G (Crossref record read on 2026-12-28)
- [x] The search halves the range and ends after 40 rounds at 30.26 % - source: flash_excerpt.py:3-12 and flash_split.expected:22
- [x] Before the search, the code checks the two ends, all liquid and all vapour; outside of them there is no answer between 0 and 100 % - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/src/process_sim_lab/units/flash.py (lines 110-113 at bfbf522 and the docstring)
- [x] Case 06 starts from the answer: a quarter vapour, a liquid of 10, 30 and 60 %, K-values of 5, 1 and one third, a vapour of 50, 30 and 20 % - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/evals/cases/06-flash-ternary.json
- [x] The two streams of the answer add up to the feed of the case: 2, 3 and 5 mol/s - source: flash_split.expected:45-47
- [x] The case passes with 8 checks, and every number within one billionth - source: flash_split.expected:48 (one check is the word "two-phase", the other 7 are numbers with `abs_tol` 1e-09)
- [x] The case tests the search and not the substances - source: evals/cases/06-flash-ternary.json (linked above: components A, B and C, K-values given)
- [x] By hand: 20.926 / 48.949 = 42.75 %, 33.355 / 50 = 66.71 %, 7.25 / 23.96 = 30.26 % - source: flash_split.expected:25-26 and the arithmetic in flash-split.md
- [x] Benzene brings 33.4 of the 50 kPa, two thirds - source: arithmetic (0.4275 x 78.023 = 33.4)
- [x] With the K-values of 347 K the drum gives 58.2 % vapour, nearly twice as much, and every mole is there - source: flash_split.expected:52-55 (58.2 / 30.3 = 1.92)
- [x] At 345 K that liquid pushes 46.7 kPa, and the drum has 50 - source: flash_split.expected:56
- [x] The function carries the temperature along and does not compare it with the K-values - source: flash.py (linked above): the temperature is only copied to the two outlets
- [x] With Raoult's law, K does not depend on the mixture - source: flash_split.py:20-22 (K is the vapour pressure divided by the pressure)
- [x] Ethanol and water are not ideal; at a given pressure there is one mixture where the vapour is the same as the liquid, and boiling separates nothing - source: https://en.wikipedia.org/wiki/Azeotrope ("the liquid and vapour have the same composition, and no further separation occurs")
- [x] When both streams leave, the liquid must push with the pressure of the drum - source: docs/units/flash.md (linked above; follows from its equations: at the answer, the sums of x and of y = K x are both 1; with K = vapour pressure / drum pressure, the second sum is this statement). An all-liquid drum may push less: flash_split.expected:29
- [x] When both streams leave, the pressure check finds a wrong temperature, but not a mixture that is not ideal - source: flash_split.py:30-32 (it uses the same law and the same curves)
- [x] Exercise: at 345 K and 55 kPa nothing boils, because the feed pushes only 53.5 kPa - source: flash_split.expected:58 and :13
- [ ] Opinion of the author: "A balance that closes doesn't convince me. It only says that nothing got lost. Not that the split is right. So when both streams leave, I also check the pressure of the liquid."; the limit is that this check uses Raoult's law again, so a mixture that isn't ideal needs measured data - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: "And I wouldn't say "30 percent" without the temperature next to it." - source: the author; new for this video, follows from flash_split.expected:31-33. Waiting for Nghiep
- [ ] Opinion of the author: "For the search itself, I'd write the backwards test first."; the limit is said earlier: it tests the search and doesn't know what benzene is - source: the author; new for this video. Waiting for Nghiep
