# Fact check: Lab to Prod: a valid range is not a promise of accuracy

Reviewed-by:
Date: 2026-12-02
Narration: 29f25de51972

Source: the lab-to-prod post 2026-12-02-sim-p4 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-02-sim-p4/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-02): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the
lab-to-prod copy at e96530b; antoine.py and test_antoine.py are src/process_sim_lab/antoine.py and
tests/test_antoine.py of process-sim-lab at the merge commit of PR #8 (01c6c10). `python water_antoine.py` was run
on 2026-12-02 and its output equals water_antoine.expected. The lines marked "by hand" hold numbers the voice says
in words (the number guard does not see them) or a number the guard matched to a line with another meaning.

- [ ] The work behind the post: psl-antoine-lmtd in process-sim-lab, merged 2026-11-17: Antoine vapour pressure for 3 components with NIST WebBook constants and valid ranges, and a counter-current heat exchanger sized from the LMTD (A = Q / (U LMTD)). - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/8
- [ ] Code card: antoine.py lines 82-89, shown unchanged - source: antoine.py:82
- [ ] Code card: antoine.py lines 57-66, shown unchanged - source: antoine.py:57
- [ ] Code card: test_antoine.py lines 57-61, shown unchanged - source: test_antoine.py:57
- [ ] Code card: test_antoine.py lines 7-20, shown unchanged - source: test_antoine.py:7
- [ ] Code card: water_antoine.py lines 44-47, shown unchanged - source: water_antoine.py:44
- [ ] Output card: water_antoine.expected lines 1-2 equal a fresh run of its script - source: water_antoine.expected:1
- [ ] Code card: water_antoine.py lines 52-57, shown unchanged - source: water_antoine.py:52
- [ ] Output card: water_antoine.expected lines 3-8 equal a fresh run of its script - source: water_antoine.expected:3
- [ ] Output card: water_antoine.expected lines 9-16 equal a fresh run of its script - source: water_antoine.expected:9
- [ ] "It is part 4 of the Simulation notes." (intro-7) - source: 4 at post.md:46
- [ ] "The card shows one number: 0.47 kelvin." (intro-8) - source: 0.47 at post.md:11
- [ ] "Water at 373 kelvin, one NIST fit against IAPWS-IF97." (intro-10) - source: 373 at post.md:21
- [ ] "So at 1 atm, the boiling point is where the vapour pressure equals 1 atm." (vapour-pressure-7) - source: 1 at post.md:72
- [ ] "It added Antoine vapour pressure for 3 components." (two-guards-2) - source: 3 at work.yaml (psl-antoine-lmtd):5
- [ ] "Benzene, for example, is valid from 287.70 to 354.07 kelvin." (two-guards-6) - source: 287.70 at antoine.py:83, 354.07 at antoine.py:83
- [ ] "Benzene at 360 kelvin must fail, because its fit ends at 354.07 kelvin." (two-guards-14) - source: 360 at test_antoine.py:59, 354.07 at antoine.py:83
- [ ] "Toluene at 300 kelvin must fail too." (two-guards-15) - source: 300 at test_antoine.py:61
- [ ] "Its fit starts at 308.52 kelvin." (two-guards-16) - source: 308.52 at antoine.py:85
- [ ] "Benzene boils at 353.3 kelvin, with an uncertainty of 0.1 kelvin." (two-guards-19) - source: 353.3 at test_antoine.py:10, 0.1 at test_antoine.py:10
- [ ] "Toluene at 383.8 kelvin, plus or minus 0.2." (two-guards-20) - source: 383.8 at test_antoine.py:11, 0.2 at test_antoine.py:11
- [ ] "Ethylbenzene at 409.3 kelvin, plus or minus 0.4." (two-guards-21) - source: 409.3 at test_antoine.py:12, 0.4 at test_antoine.py:12
- [ ] "And the test solves each fit at 1 atm." (two-guards-22) - source: 1 at post.md:72
- [ ] "At 1 atm, water boils at about 373.12 kelvin, by the reference equation." (why-water-was-left-out-4) - source: 1 at post.md:33, 373.12 at post.md:33
- [ ] "They end at 373 kelvin, or start at 379 kelvin." (why-water-was-left-out-6) - source: 373 at post.md:33, 379 at post.md:33
- [ ] "So no fit covers 1 atm." (why-water-was-left-out-7) - source: 1 at post.md:33
- [ ] "Region 4: the saturation line" (why-water-was-left-out card) - source: 4 at water_antoine.py:8
- [ ] "Its region 4 gives the saturation pressure at any temperature." (why-water-was-left-out-17) - source: 4 at water_antoine.py:8
- [ ] "Bridgeman and Aldrich, from 1964, valid from 344.0 to 373.0 kelvin." (the-check-4) - source: 1964 at water_antoine.expected:3, 344.0 at water_antoine.expected:3, 373.0 at post.md:11
- [ ] "And Stull, from 1947, valid from 255.9 to 373.0 kelvin." (the-check-5) - source: 1947 at water_antoine.expected:9, 255.9 at water_antoine.expected:9, 373.0 at post.md:11
- [ ] "Both end at 373 kelvin." (the-check-6) - source: 373 at post.md:74
- [ ] "So both are valid at 373 kelvin, by their own range." (the-check-8) - source: 373 at post.md:62
- [ ] "The first line reproduces the release's own test values, Table 35." (the-check-11) - source: 35 at water_antoine.py:9
- [ ] "At 300, 500 and 600 kelvin, the pressures match the published ones." (the-check-12) - source: 300 at test_antoine.py:29, 500 at water_antoine.py:50, 600 at water_antoine.py:50
- [ ] "The IF97 boiling temperature at 101325 Pa: 373.124 kelvin." (the-check-14) - source: 101325 at water_antoine.py:10, 373.124 at water_antoine.expected:2
- [ ] "That is 1 atm, just above the end of both fits." (the-check-15) - source: 1 at post.md:33
- [ ] "From 350 to 373 kelvin, it is 0.023 to 0.025 kelvin high." (the-result-2) - source: 350 at post.md:37, 373 at post.md:11, 0.023 at post.md:37, 0.025 at post.md:11
- [ ] "At 300 kelvin it is 0.083 kelvin low, and at 330 kelvin, 0.268 kelvin low." (the-result-7) - source: 300 at test_antoine.py:29, 0.083 at water_antoine.expected:10, 330 at post.md:38, 0.268 at water_antoine.expected:11
- [ ] "At 370 kelvin, 0.387 kelvin high." (the-result-9) - source: 370 at post.md:38, 0.387 at water_antoine.expected:14
- [ ] "And at 373 kelvin, the end of its range, 0.473 kelvin high." (the-result-10) - source: 373 at post.md:11, 0.473 at water_antoine.expected:16
- [ ] "The post rounds that to 0.47 kelvin." (the-result-11) - source: 0.47 at post.md:27
- [ ] "Stull at 360 K: 0.136 (+0.136 K)" (the-result panel) - source: 360 at test_antoine.py:59, 0.136 at water_antoine.expected:13
- [ ] "Stull at 370 K: 0.387 (+0.387 K)" (the-result panel) - source: 370 at post.md:38, 0.387 at water_antoine.expected:14
- [ ] "Stull at 373 K: 0.473 (+0.473 K)" (the-result panel) - source: 373 at post.md:11, 0.473 at water_antoine.expected:16
- [ ] "Bridgeman and Aldrich at 373 K: 0.025 (+0.025 K)" (the-result panel) - source: 373 at post.md:11, 0.025 at post.md:11
- [ ] "At 373 kelvin, it is 0.47 against 0.025." (the-result-15) - source: 373 at post.md:21, 0.47 at post.md:74, 0.025 at post.md:74
- [ ] "Both are inside their range at 373 kelvin." (what-a-range-does-not-sa-3) - source: 373 at post.md:62
- [ ] "Two fits, both ending at 373 K" (the-limits panel) - source: 373 at post.md:74
- [ ] "Two water fits end at 373 K" (recap card) - source: 373 at post.md:35
- [ ] "Bridgeman and Aldrich: about 0.025 K high" (recap card) - source: 0.025 at post.md:11
- [ ] "Stull: 0.47 K high at 373 K" (recap card) - source: 0.47 at post.md:11, 373 at post.md:11
- [ ] "Water was left out, because no NIST fit covers 1 atm." (recap-5) - source: 1 at post.md:72
- [ ] "One was about 0.025 kelvin high." (recap-7) - source: 0.025 at post.md:62
- [ ] "The other was 0.47 kelvin high at 373 kelvin." (recap-8) - source: 0.47 at post.md:62, 373 at post.md:62
- [ ] By hand: "At 300, 500 and 600 kelvin, the pressures match the published ones." The 300 K is the IAPWS Table 35 test point of water_antoine.py:50 (not the toluene test value the guard matched); the printed values 3.536589413e-03, 2.638897756e+00 and 1.234431458e+01 MPa equal Table 35 of IAPWS-IF97 - source: water_antoine.expected:1, https://iapws.org/technical-guidance/release/IF97-Rev
- [ ] By hand: "At 300 kelvin it is 0.083 kelvin low" uses the Stull row "300 K: -0.083 K" (not the benzene test value the guard matched) - source: water_antoine.expected:10
- [ ] By hand: "Stull at 360 K" on the chart is the Stull row "360 K: +0.136 K" (not the benzene test value the guard matched) - source: water_antoine.expected:13
- [ ] By hand: "Three fitted constants: A, B and C" and "Each line has A, B and C, then t_min and t_max" (the Antoine form log10(P / bar) = A - B / (T + C) of the NIST WebBook) - source: antoine.py:3-8, post.md:31
- [ ] By hand: "Then the error changes sign and grows." (Stull: -0.268 K at 330 K, -0.058 K at 350 K, +0.136 K at 360 K) - source: water_antoine.expected:11-13
- [ ] By hand: "The script checks seven temperatures, only inside each fit's range." (the loop over 300, 330, 350, 360, 370, 372 and 373 K, skipped outside a fit's range) - source: water_antoine.py:54-55
- [ ] By hand: "They are checked at their normal boiling point only, against NIST." (the three library fits; the other tests check the range, a hand value for benzene at 300 K, a round trip and the volatility order, not a reference curve) - source: test_antoine.py:17-48
- [ ] By hand: "IAPWS-IF97 ... the international standard for the properties of water and steam" and "Its region 4 gives the saturation pressure" - source: water_antoine.py:8, https://iapws.org/technical-guidance/release/IF97-Rev
- [ ] By hand: "The pull request left water out on purpose." (the PR description: "Water is left out on purpose") - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/8
- [ ] By hand: the chart "Fit minus reference near the end of the range (K)" runs from 0 to a full bar of 1 K ("max 1", note "Full bar: 1 K"); 1 K is the chart's scale, not a measured value (the guard matched it to "1 atm") - source: water_antoine.expected:13-16
