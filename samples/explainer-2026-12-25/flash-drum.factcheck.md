# Fact check: Size a Flash Drum in Python (Souders-Brown)

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-25
Narration: f00ca2b2ce5c

Source: the study lesson flash-drum.md, built from the merged work `psl-sizing-json` (no lab-to-prod post used it).
Checked on 2026-12-17. The video is narrated by the cloned voice of the author.

Runs on a scratch clone of process-sim-lab at 1bc957d: `drum_demo.py`, `unit_slip.py`, the checker on
the example result and on a broken copy (json_check.txt; the paths are shortened), and the 10 tests of the sizing unit.
The picture drum.png is drawn by drum.typ.

Read these first:

- New, and in no post or doc of the project: the 58 seconds, the 5 minute drum of 45 cm, the column of 4.3 m, the run with K of
  0.107 and the run with grams. They are arithmetic on the numbers of the example.
- Not opened for this check: Towler and Sinnott (K of 0.07), Wankat (ratio 3 to 5) and the GPSA data book (K of 0.107). The
  video names them only as "a design book" and "another well-known source"; the numbers are from the library notes and Wikipedia.
- The example is small and illustrative. The video says that the library is not a design tool.

- [x] Souders-Brown: highest gas speed = K x sqrt((liquid density - gas density) / gas density), published in 1934 - source: https://en.wikipedia.org/wiki/Souders%E2%80%93Brown_equation and the source notes in https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/src/process_sim_lab/units/flash_drum_sizing.py
- [x] If the gas rises too fast it carries drops out of the top; a wider drum makes it slower - source: the same Wikipedia page ("a design velocity which minimizes the entrainment of any liquid droplets")
- [x] By hand: gas density 3.67 kg/m3, flow about 34 L/s, speed 1.03 m/s, area 0.0333 m2, 21 cm wide, 82 cm high, 27 L - source: drum_demo.expected:1-3 and the comments in tests/test_flash_drum_sizing.py (lines 21-31)
- [x] The code and test cards are unchanged from the library - source: sizing_excerpt.py:3 equals flash_drum_sizing.py lines 109-129, test_excerpt.py:3 equals test_flash_drum_sizing.py lines 28-36, both at 1bc957d
- [x] Grams in place of kilograms: the gas is 1000 times too heavy and the library stops with both densities in the message - source: unit_slip.expected:1
- [x] The merged change writes each size into the JSON result; a mixer, a reactor, the drum and a loop are in the example - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/35 (merged 2026-11-25) and docs/flowsheet-worked-example.md, sections 1 and 6
- [x] The checker: the real result is valid, a width below zero is refused and the place is named - source: json_check.txt:11-16
- [x] Twice the gas flow gives 29.1 cm in place of 20.6, 1.41 times - source: drum_demo.expected:5 and test_diameter_grows_with_the_square_root_of_the_vapour_flow
- [x] Half the pressure gives 24.5 cm, K of 0.107 gives 16.6 cm - source: drum_demo.expected:6 and :8
- [x] K is 0.07 m/s in the example; the library notes give about that value (Towler and Sinnott, mesh pad) and 0.107 m/s in another source (GPSA, mesh pad, low pressure); without a pad that source takes half - source: flash_drum_sizing.py:15-16 and https://en.wikipedia.org/wiki/Souders%E2%80%93Brown_equation ("Typically use one-half of the above k values ... without mesh pads")
- [x] The liquid: about half a litre per second, 58 seconds for the whole drum - source: drum_demo.expected:10; the liquid flows (0.75, 2.25, 4.5 mol/s) are in docs/flowsheet-worked-example.md
- [x] A rule of thumb asks for about 5 minutes of liquid, with the feed near half the height - source: https://en.wikipedia.org/wiki/Souders%E2%80%93Brown_equation ("about 5 minutes of liquid inventory between the normal liquid level and the bottom of the vessel"; "feed inlet at about the half-full level")
- [x] 5 minutes in the lower half: 284 L, 45 cm wide, 1.8 m high, 10 times the volume; in the narrow drum a column of 4.3 m - source: drum_demo.expected:11-12
- [x] The notes in the code say "the liquid hold-up is not checked", and heads are left out - source: flash_drum_sizing.py:18-19
- [x] Opinion of the author: green tests check the code, not the question; print both widths - source: the author's own view (the library does not print the second width)
