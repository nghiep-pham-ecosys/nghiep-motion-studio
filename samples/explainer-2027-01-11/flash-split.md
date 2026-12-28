# Lesson 2027-01-11: The flash drum: how much boils, and what is in it

The merged work behind this lesson: `psl-flash-rachford-rice` in the lab-to-prod work ledger, pull request 7 of process-sim-lab, merged
2026-11-17. https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/7

The test case that anchors it is evaluation case 06, from pull request 22, merged 2026-11-18.
https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/evals/cases/06-flash-ternary.json

The video of 2026-12-25 asks how wide the drum must be, and starts from a given vapour flow. This lesson asks where that vapour comes from, and
what is in it. `flash_split.py` was written for this lesson on 2026-12-28 and calls the library at commit bfbf522. The library is a
study project. Do not size a plant with it.

## Concept

- The drum: a hot mixture enters, vapour leaves at the top and liquid at the bottom. The model takes one temperature and one pressure for the
  whole drum, and takes the two outlets as being in equilibrium.
  https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/flash.md
- **Vapour pressure:** how hard a pure liquid pushes to become vapour. It rises with the temperature. The library computes it with the Antoine
  equation and constants of NIST. https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/antoine.md
- **Raoult's law:** in an ideal mixture, each substance pushes with its own vapour pressure, times its share of the liquid.
  https://en.wikipedia.org/wiki/Raoult%27s_law
- **K-value:** the share of a substance in the vapour, divided by its share in the liquid. With Raoult's law, K is the vapour pressure
  divided by the pressure of the drum.
- **Rachford-Rice:** guess how much of the feed is vapour. The feed and the K-values then give a liquid and a vapour. The right guess is the
  one where both add up to 100 %. Published in 1952 by H. H. Rachford and J. D. Rice. https://doi.org/10.2118/952327-G

## Worked example

### The drum

The feed is 5 mol/s of benzene and 5 mol/s of toluene, 10 mol/s together. The drum is at 345 K (72 degrees Celsius) and 50 kPa, about half
of the normal air pressure.

| mol/s | Feed | Vapour | Liquid |
|---|---|---|---|
| benzene | 5.00 | 2.02 | 2.98 |
| toluene | 5.00 | 1.01 | 3.99 |
| total | 10.00 | 3.03 | 6.97 |
| benzene | 50.0 % | 66.7 % | 42.8 % |

So 30.3 % of the feed becomes vapour and 69.7 % (about 70 %) stays liquid. By substance: 40.4 % of the benzene and 20.1 % of the toluene leave as vapour, so
about 60 % of the benzene stays liquid.

Alone, at 50 kPa, benzene boils at 331.9 K, about 332. Toluene boils at 360.7 K, about 361. At this pressure, the drum is 13 K above the first one and 16 K
below the second one.

### Why it stops

At 345 K, pure benzene pushes with 78.0 kPa (78.023) and pure toluene with 29.1 kPa (29.074). In the feed, half of each: 39.0 + 14.5 = 53.5 kPa. That is
more than the 50 kPa of the drum, so it boils. The vapour takes more benzene than toluene. The liquid that is left
has less benzene and pushes less. At 42.8 % benzene it pushes 33.4 + 16.6 = 50.0 kPa. It matches the drum, and nothing more boils.

| T, K | The feed pushes, kPa | Vapour |
|---|---|---|
| 342 | 48.4 | 0.0 % |
| 343 | 50.0 | 0.4 % |
| 344 | 51.8 | 15.8 % |
| 345 | 53.5 | 30.3 % |
| 346 | 55.4 | 44.2 % |
| 347 | 57.2 | 58.2 % |
| 348 | 59.2 | 72.5 % |
| 349 | 61.1 | 87.7 % |
| 350 | 63.2 | 100.0 % |

The first bubble comes at 342.97 K (the bubble point), and the last drop goes at 349.76 K (the dew point). For this feed, the two are 6.8 K apart, about 7. Around 345 K, one kelvin moves the
answer by about 14 points. At 350 K, even the last drop, the one richest in toluene, would push 50.4 kPa, more than 50.

### Guess, and check the sums

At 345 K, K is 1.560 for benzene and 0.581 for toluene.

| Guess | The liquid adds up to | The vapour adds up to | Next guess |
|---|---|---|---|
| 50 % | 102.3 % | 97.7 % | less vapour |
| 25 % | 99.7 % | 100.9 % | more vapour |
| 37.5 % | 100.6 % | 99.0 % | less vapour |

The library halves the range like this 40 times and ends at 30.26 %. The difference of the two sums falls all the way from 0 to 100 %, so there is only one
answer.

### By hand, without the search

With two substances, the balance of the pressures gives the liquid directly. Its benzene share is x, and x times 78.023 plus (1 - x) times 29.074 must be
50. So x = (50 - 29.074) / (78.023 - 29.074) = 20.926 / 48.949 = 42.75 %. The vapour: 42.75 % of 78.023 kPa is 33.355 kPa, and 33.355 / 50 = 66.71 %.
The amount: (50 - 42.75) / (66.71 - 42.75) = 7.25 / 23.96 = 30.26 % vapour. The same number as the search.

Rounded, as the video says them: 78 and 29 kPa for the pure substances, K-values of 1.56 and 0.58, 43 % benzene in the liquid and 67 % (two thirds) in the vapour.

### A test built backwards: case 06

Start with the answer. Take 10 mol/s, a quarter (25 %) of it vapour: 2.5 mol/s of vapour and 7.5 of liquid. The liquid is 10 % A, 30 % B and 60 % C. The
K-values are 5, 1 and one third, so the vapour is 50 % A, 30 % B and 20 % C. Add both streams:

| mol/s | Liquid | Vapour | Feed |
|---|---|---|---|
| A | 0.75 | 1.25 | 2.00 |
| B | 2.25 | 0.75 | 3.00 |
| C | 4.50 | 0.50 | 5.00 |

The test gives the drum only the feed, 2, 3 and 5, and the K-values. The drum has to find the quarter and both mixtures. The case has 8 checks: the word
"two-phase" and 7 numbers, each within a tolerance of 1e-9, one billionth.

### A wrong answer that balances

Take the K-values of 347 K, and keep the drum at 345 K. The drum gives 58.2 % vapour. The flows: benzene 3.49 + 1.51 = 5.00, toluene 2.33 + 2.67 = 5.00. The balance is
perfect and the answer is wrong. But at 345 K, this liquid pushes only 46.7 kPa, and the drum has 50. When both streams leave,
the two must be equal.

## Edge cases

- The model trusts its K-values. The function reads them as inputs, copies the temperature and the pressure of the feed to the outlets, and does not compare them.
  https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/src/process_sim_lab/units/flash.py
- Raoult's law is for ideal mixtures. Benzene and toluene (methylbenzene) come fairly close: https://www.chemguide.co.uk/physical/phaseeqia/idealpd.html
  Ethanol and water do not. At a given pressure, there is one mixture where their vapour has the same composition as the liquid (an azeotrope), and one more flash changes nothing.
  https://en.wikipedia.org/wiki/Azeotrope
- The Antoine fits have a range: 287.70 to 354.07 K for benzene, 308.52 to 384.66 K for toluene. All of 342 to 350 K is inside both. Outside, the library
  stops with an error. The upper end for benzene is only 4 K above 350.
  https://webbook.nist.gov/cgi/cbook.cgi?ID=C71432&Mask=4&Type=ANTOINE&Plot=on
  https://webbook.nist.gov/cgi/cbook.cgi?ID=C108883&Mask=4&Type=ANTOINE&Plot=on
- Equilibrium is an assumption. A real drum also needs time and contact.
- The model holds the temperature and the pressure. In a real drum, boiling takes heat, and the model does not say how much.
- The pressure check uses the same Raoult's law and the same Antoine fits. It finds K-values of the wrong temperature or pressure. It does not find a mixture that is not
  ideal. It holds when both streams leave: an all-liquid drum may push less than the drum pressure, as in question 2.
- Case 06 tests the search. Its K-values are given, and A, B and C are no real substances.

## Quiz

1. At 50 kPa, the drum is 13 K above the boiling point of benzene. Why does 60 % of the benzene stay liquid?
   Answer: it is not alone. In the mixture it pushes only with its share. When the liquid as a whole pushes with 50 kPa, the boiling stops.
2. The same feed at 345 K, but the drum is at 55 kPa. How much boils?
   Answer: nothing. The feed pushes only 53.5 kPa, less than 55.
3. The flows in and out agree exactly. Is the split right?
   Answer: not for sure. With the K-values of 347 K they agree too. When both streams leave, check that the liquid pushes with the pressure of the drum.
