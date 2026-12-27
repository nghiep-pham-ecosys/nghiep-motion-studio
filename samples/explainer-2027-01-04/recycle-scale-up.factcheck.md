# Fact check: Recycle Loop Scale-Up in Python: 2x Feed, 8x Vapour

Reviewed-by: Nghiep Pham (approved 2026-12-27 as one batch of three, from the titles and every opinion line; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2027-01-04
Narration: c0c9f03f2031
Re-checked: 2026-12-27 a second Claude Code agent, not the writer (the text of commit 33e7a4e; the edits it asked for were applied afterwards, checked by the writer, and read by the orchestrating agent)

Draft of 2026-12-27, by the writer. A ticked line was compared with its source on 2026-12-27. The opinions were
ticked the same day, after the approval of Nghiep. A second agent found every number right
and asked for corrections in the text; they are in this version.

Source: the study lesson recycle-scale-up.md, built from the merged work `psl-sizing-json` (process-sim-lab pull request 35, merged
2026-11-25). The lab-to-prod post of 2027-01-04 ("Twice the vapour, 1.41 times the diameter") uses the same work.

Runs on 2026-12-27 with the local clone of process-sim-lab at a6c6287, Python 3.12: `double_feed.py` (its output equals
double_feed.expected). A second short solver, written without the library and not stored, gave the same flows, conversions and products for
the example and for the cases of 1.1, 2, 2.5 and 3 times the feed with 2 m3, and 2 times the feed with 3 and 4 m3.

How it is new: the video of 2026-12-25 ("Size a Flash Drum in Python") used the same pull request and sized one drum from a given
vapour flow. This one asks where the vapour flow comes from.

Read these first:

- NEW, and in no post, pull request or test: the whole finding (7.91 times the vapour) and `double_feed.py`, made on 2026-12-27. The
  library does what its documents say: the volume flow of a reactor is an input. It gives no warning when that input does not fit the
  stream. No issue was opened for it.
- "I doubled the feed" and "nobody doubled this": the runs were made for this video, with a coding agent. No real plant and no earlier
  mistake of the author is described.
- "The better answer" assumes that the volume flow is proportional to the moles that enter the reactor. That is an added rule, not a rule
  of the library. The video says it.
- The volume flow of the example is illustrative and does not fit the liquid density of the drum data: 2 litres per mole, against about
  0.06 (0.0504 kg/mol / 800 kg/m3). The video says that the numbers are made up. The ratios do not use the density.
- The width of the drum is for the vapour only. The video of 2026-12-25 shows that the liquid can ask for more.
- "Today's post on my blog" is true only if the post goes out on 2027-01-04 as planned.

- [x] Code cards: double_feed.py lines 14-23 and 33-43, shown unchanged - source: double_feed.py:14
- [x] Code card: reactor_excerpt.txt lines 2-8, unchanged from the example of the library - source: reactor_excerpt.txt:2 equals examples/reactor_flash_recycle.json lines 8-14 at a6c6287
- [x] Output cards: double_feed.expected lines 1-4, 8-14 and 16-22 equal a fresh run - source: double_feed.expected:1
- [x] Picture: the loop with mixer, reactor, drum, recycle and purge - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md (section 1)
- [x] The example: 2.5 mol/s of vapour, a drum of 20.6 cm, 4.50 mol/s of B in the liquid - source: double_feed.expected:2
- [x] First answer, only the feed doubled: 5.0 mol/s of vapour, 29.1 cm, product 9.00, still 70 % of A used - source: double_feed.expected:3
- [x] Second answer, the volume flow follows: 19.8 mol/s, 57.9 cm, product 7.23, 42 % of A used - source: double_feed.expected:4
- [x] The first run gives no warning - source: run on 2026-12-27: the solve ends after 3 passes and the `warnings` of all four units are empty
- [x] B is mostly in the liquid, and A is a large part of the vapour: 4.5 of 7.5 mol/s, and 1.25 of 2.5 mol/s - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md (section 2)
- [x] A boils more easily than B: the K-values are 5 and one third - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/examples/reactor_flash_recycle.json
- [x] Most of the vapour goes back (80 %) and a small part leaves as purge (20 %) - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md (section 1)
- [x] By hand: 2 / 0.02 = 100 seconds on average (a stirred tank is perfectly mixed, so single drops stay shorter or longer); 0.023 x 100 = 2.3; 2.3 / 3.3 = 70 % - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/cstr.md (tau = V / Q; X = k tau / (1 + k tau)) and the worked example, section 1
- [x] The volume flow of the reactor is an input that is typed into the spec - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/cstr.md ("Params: ... `volumetric_flow` (m³/s)") and reactor_excerpt.txt:7
- [x] Exactly double fits a reactor that is twice as big: the runs "2 x, spec only" and "2 x, 4 m3" are equal - source: double_feed.expected:3 and double_feed.expected:6
- [x] The guesses: 2.00 needs 2.58, 2.58 needs 2.89, 2.89 needs 3.04, 3.04 needs 3.12; it settles at 3.18 - source: double_feed.expected:9-13
- [x] By hand: 100 / 3.18 = 31.4 seconds; 0.023 x 31.4 = 0.72; 0.72 / 1.72 = 42 % - source: arithmetic and double_feed.expected:14
- [x] 7.91 times the vapour; the square root is 2.81; 2.81 x 20.6 = 57.9 cm - source: double_feed.expected:20 and arithmetic
- [x] Twice the vapour makes the drum 1.41 times as wide - source: the lab-to-prod post of 2027-01-04 (sizing.expected) and double_feed.expected:2-3 (29.1 / 20.6 = 1.41)
- [x] More flow, less time, less reaction, more A back: the round of the snowball - source: the model in docs/units/cstr.md (linked above) and double_feed.expected:4 against double_feed.expected:2
- [x] The name "snowball effect", and the paper of 1994 with "snowball effects" in its title: W. L. Luyben, "Snowball effects in reactor/separator processes with recycle", Industrial and Engineering Chemistry Research 33, 299-305 - source: https://doi.org/10.1021/ie00026a019 (title, author and year read in the Crossref record, https://api.crossref.org/works/10.1021/ie00026a019; the paper itself was not opened)
- [x] 1.1 times the feed: 1.36 times the vapour, 1.08 times the product; a drum with room for 20 % more vapour is too small - source: double_feed.expected:17
- [x] The product is 1.70 times at 2.5 times the feed, and 1.68 at 3 times - source: double_feed.expected:21-22
- [x] The rest leaves in the purge, or as A that did not react - source: the loop has only two outlets, purge and liquid: the worked example, section 1
- [x] The drum for 7.91 times the vapour has 22.3 times the volume, at a fixed ratio of height to width - source: double_feed.expected:20
- [x] With twice the feed: 19.8 mol/s of vapour with 2 m3, 9.2 with 3 m3, 5.0 with 4 m3 - source: double_feed.expected:4-6
- [x] The limits: a fixed temperature, no prices, and a drum sized for the vapour only - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/cstr.md ("isothermal") and flash_drum_sizing.py in the library ("the liquid hold-up is not checked")
- [x] The feed has two flows: A (5.6 mol/s) and I (2.4 mol/s), an inert that does not react - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md (section 1)
- [x] The assumption that every mole takes the same volume, so 3 times the moles means 3 times the flow - source: double_feed.py:33-43 (the volume flow is multiplied by the ratio of the moles that enter); the assumption is the writer's and the video says "I assume"
- [x] The reactor is a liquid model - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/units/cstr.md ("liquid-phase reaction"; "constant volumetric flow Q (liquid, no density change)")
- [x] By hand: vapour from the drum must be condensed, to join as liquid, or compressed, to flow back into the loop, because in the example the drum and the reactor are at the same 2 bar - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md (section 1: "at 330 K and 2 bar"); the need itself is reasoning, no source says it as written
- [x] A bigger purge gives another number: with twice the feed and 2 m3, the vapour grows 10.1 times at 10 % purge, 7.9 at 20 %, 6.8 at 30 % and 5.7 at 50 %, each against the same purge with 1 x feed - source: run on 2026-12-27 with `solve_all` of double_feed.py and changed purge fractions, not stored
- [x] Another reaction gives another number - source: the model in docs/units/cstr.md (linked above): the part of A that reacts depends on k
- [x] Everything on the way back grows too: the recycle is a fixed 80 % of the vapour, so it also grows 7.91 times, from 2.0 to 15.8 mol/s - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md (section 1) and double_feed.expected:20
- [x] Opinion of the author: before you size equipment, find the flow that sets its size - source: the lab-to-prod post of 2027-01-04 (status approved) says it for one drum; "in a loop, that flow is a result, not an input" is new. Approved by Nghiep on 2026-12-27
- [x] Opinion of the author: when everything doubles exactly, be suspicious, and list the inputs that did not change - source: the author; follows from the two runs of the video. Approved by Nghiep on 2026-12-27
- [x] Opinion of the author: even a small step, such as 10 percent more feed, deserves a run of the full loop - source: the author; follows from double_feed.expected:17. Approved by Nghiep on 2026-12-27
