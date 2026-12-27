# Lesson 2027-01-04: Double the feed of a recycle loop, and the vapour grows 8 times

The merged work behind this lesson: `psl-sizing-json` in the lab-to-prod work ledger, pull request 35 of process-sim-lab,
merged 2026-11-25. https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/35

The lab-to-prod post of the same day ("Twice the vapour, 1.41 times the diameter") sizes one drum. It starts from the vapour. This
lesson starts one step earlier: what makes the vapour double? The answer comes from the whole loop. `double_feed.py` was written
for this lesson on 2026-12-27 and calls the library at commit a6c6287. The library is a study project, and the data of the
example are illustrative. Do not size a plant with it.

## Concept

- The loop: feed and recycle are mixed and go into a reactor, where A becomes B. A drum splits the outlet. The liquid is the
  product. Of the vapour, 80 % goes back to the start and 20 % leaves as purge.
  https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md
- **Space time:** the reactor volume divided by the volume flow. More flow through the same reactor means less time for the
  reaction. The model of the library: tau = V / Q, and the part of A that reacts is k tau / (1 + k tau).
  https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/cstr.md
- In the drum, A goes mostly into the vapour (K-value 5), and B mostly stays in the liquid (K-value one third). So the A that did not react
  is what goes back.
- **Snowball effect:** a change of the feed comes back as a much larger change of the recycle. W. L. Luyben used the name in a paper of
  1994, "Snowball effects in reactor/separator processes with recycle". https://doi.org/10.1021/ie00026a019

## Worked example

### The example, by hand

The reactor holds 2 m3, and 0.02 m3 flow through it per second. So on average the liquid stays 100 seconds. With k = 0.023 per second,
k tau is 2.3, and 2.3 / 3.3 = 70 % of A reacts. The drum gets 2.5 mol/s of vapour and is 20.6 cm wide.

### A perfect, wrong answer

Double the two feed flows in the JSON spec, and solve. The result: still 70 %, 5.0 mol/s of vapour, a drum of 29.1 cm, 9.00 mol/s of
B in the product. Everything is exactly twice the example, and the drum is 1.41 times as wide. The solver converges, and there is no
warning.

But the volume flow of the reactor is an input of its own, "volumetric_flow": 0.02. It did not change. So twice the material goes
through the reactor, and still gets its 100 seconds. For that, the reactor would have to be twice as large.

### Let the volume flow follow

`solve_all` repeats the solve until the volume flow in the spec fits the stream that enters the reactor:

| Run | Volume flow in the spec | Needed |
|---|---|---|
| 1 | 2.00 | 2.58 |
| 2 | 2.58 | 2.89 |
| 3 | 2.89 | 3.04 |
| 4 | 3.04 | 3.12 |
| 27 | 3.18 | 3.18 |

All numbers are multiples of the example. It ends at 3.18: 31.8 mol/s enter the reactor in place of 10. By hand: 100 / 3.18 =
31.4 seconds. k tau is 0.023 x 31.4 = 0.72, and 0.72 / 1.72 = 42 % of A reacts.

| Case | A used | Vapour, mol/s | Drum, cm | B in the product, mol/s |
|---|---|---|---|---|
| the example, 2 m3 | 70 % | 2.5 | 20.6 | 4.50 |
| 2 x feed, spec only | 70 % | 5.0 | 29.1 | 9.00 |
| 2 x feed, 2 m3 | 42 % | 19.8 | 57.9 | 7.23 |
| 2 x feed, 3 m3 | 60 % | 9.2 | 39.4 | 8.50 |
| 2 x feed, 4 m3 | 70 % | 5.0 | 29.1 | 9.00 |

The vapour is 7.91 times the example, about 8 times. The rule of the post still holds: the square root of 7.91 is 2.81, and 2.81 x 20.6
= 57.9 cm, about 58 (the first answer was about 29). At a fixed height-to-width ratio the drum has 22.3 times the volume. The product grows only 1.61 times.

### A little more feed, and too much

| Feed | Vapour | Drum volume | B in the product |
|---|---|---|---|
| 1.1 | 1.36 | 1.6 | 1.08 |
| 1.2 | 1.78 | 2.4 | 1.16 |
| 1.5 | 3.46 | 6.4 | 1.37 |
| 2 | 7.91 | 22.3 | 1.61 |
| 2.5 | 14.48 | 55.1 | 1.70 |
| 3 | 22.82 | 109.0 | 1.68 |

All with the same 2 m3 reactor, as multiples of the example. 10 % more feed gives 36 % more vapour, and 8 % more product. At
3 times the feed, the product is a little less than at 2.5 times: 1.68 against 1.70.

A reactor of 4 m3, twice the volume, brings the vapour back to exactly 2 times. Half of that step, 3 m3, gives 9.2 mol/s, which is 3.7 times.

## Edge cases

- "8 times" belongs to this example. Another rate, another purge or other K-values give another number.
- The volume flow is taken as proportional to the moles that enter: every mole takes the same volume, so 3 times the moles means 3 times
  the flow. The value itself is
  illustrative: 0.02 m3/s for 10 mol/s is 2 litres per mole, far more than the liquid density of the drum data would give.
- The temperature is fixed. A real reactor also has to get rid of its heat, and the drum is at the same pressure as
  the reactor.
- The reactor is a liquid model, so the recycle joins as liquid. A real plant must condense or compress the vapour before it goes back.
- A bigger purge also makes the recycle smaller, but it throws A away. With twice the feed and the same reactor, the vapour grows 10.1
  times with a purge of 10 %, 7.9 times with 20 %, 6.8 times with 30 % and 5.7 times with 50 %, each against its own start.
- The drum is sized for the vapour only, not for the liquid.
- The library does what its spec says. The volume flow is documented as an input, so this is a trap in the use, not a wrong equation.

## Quiz

1. You double the feed in the spec, and every result is exactly twice as large. What do you check?
   Answer: the inputs that did not change. Here the volume flow of the reactor stayed at 0.02.
2. Why does the vapour grow faster than the feed?
   Answer: more flow means less time in the reactor. Less A reacts, more A goes back, and that makes the flow larger again.
3. The feed doubles. What brings the vapour back to twice the example?
   Answer: twice the reactor volume, 4 m3. Then the liquid stays 100 seconds again.
