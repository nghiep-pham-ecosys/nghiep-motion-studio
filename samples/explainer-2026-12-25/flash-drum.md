# Lesson 2026-12-25: Sizing a vertical flash drum with Souders-Brown

The merged work behind this lesson: `psl-sizing-json` in the lab-to-prod work ledger, pull request 35 of process-sim-lab,
merged 2026-11-25. https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/35

The library sizes a drum from its gas outlet. The example drum comes from the repository; its molar masses, its liquid
density, K and the height to diameter ratio are illustrative. The library is a study project. Do not build a vessel with it.

## Concept

- In a flash drum, gas leaves at the top and liquid at the bottom. If the gas rises too fast, it carries drops with it.
- Souders-Brown (1934) gives the highest gas speed: u_max = K x sqrt((liquid density - gas density) / gas density).
  https://en.wikipedia.org/wiki/Souders%E2%80%93Brown_equation
- Then: area = gas volume flow / u_max, diameter = sqrt(4 x area / pi), height = ratio x diameter. The library expects a
  ratio of usually 3 to 5.
- K is not a constant of nature. The example uses 0.07. The library notes give about 0.07 m/s for a drum with a mesh pad (Towler and Sinnott).
  Wikipedia quotes 0.107 m/s from the GPSA data book for a drum with a mesh pad at low pressure, and half of that
  without a pad.

## Worked example

The gas of the example: 2.5 mol/s at 330 K and 2 bar, average molar mass 0.0504 kg/mol.

By hand (these are the numbers in the test of the library):

1. Gas density: P M / (R T) = 200,000 x 0.0504 / (8.314 x 330) = 3.67 kg/m3.
2. Gas flow: 2.5 x 8.314 x 330 / 200,000 = 0.0343 m3/s, about 34 litres per second.
3. Highest speed: 0.07 x sqrt((800 - 3.67) / 3.67) = 1.03 m/s.
4. Area 0.0343 / 1.03 = 0.0333 m2, so the diameter is 0.206 m, about 21 cm. With a ratio of 4 the height is 82 cm. The
   volume is about 27 litres.

`sizing_excerpt.py` is the code of the library (commit 1bc957d). Its 10 tests for this unit pass.

`unit_slip.py` gives the molar masses in grams (60, 28, 60) where the library wants kilograms. The gas density becomes 1000
times too large, 3673.77 kg/m3, more than the 800 of the liquid, and the library stops with an error.

`drum_demo.py` was written for this video and calls the library. It changes one input at a time. The example is 20.6 cm wide. Twice the gas flow gives
29.1 cm, which is 1.41 times wider, not 2 times. Half the K gives the same 29.1 cm. Half the pressure gives 24.5 cm. With K = 0.107 the
drum would be 16.6 cm wide, about 17.

Then the liquid. In the example 0.472 litres of liquid leave the drum every second, about half a litre. 27.4 litres divided
by 0.472 is 58 seconds: less than one minute to fill the whole drum, from empty to full.

The merged change also writes the size into the JSON result of the flowsheet, so that another program can read it.
`json_check.txt` shows that block and two runs of the checker: the real file is valid, and a copy with a diameter of minus 0.2
is refused. The checker knows the form of a result, not if a drum is large enough.

## Edge cases

- The library says it in its own notes: "the liquid hold-up is not checked".
- A common rule asks for about 5 minutes of liquid between the normal level and the bottom, and a feed inlet near half the height
  (Wikipedia, the same page). With the lower half for the liquid, 5 minutes need a drum of 284 litres: 45 cm wide and 1.8 m
  high. In the narrow drum of 21 cm the same liquid would be a column of 4.3 m. The 284 litres are 10 times the volume of 27 litres, and the drum is more than 2 times as wide.
- The ideal gas law is a simplification. It gets worse at high pressure.
- The heads of the vessel, the nozzles and the wall thickness are not in this model.

## Quiz

1. Why does twice the gas flow not need twice the diameter?
   Answer: the area grows with the flow, and the diameter with the square root of the area: 1.41 times.
2. Why is a drum at lower pressure wider?
   Answer: the gas takes more space. It may also rise faster, but not by enough to make up for it.
3. The gas needs 21 cm and the liquid needs 45 cm. Which drum do you take?
   Answer: the wider one. The larger need decides.
