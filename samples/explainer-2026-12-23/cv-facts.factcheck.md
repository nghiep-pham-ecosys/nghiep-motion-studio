# Fact check: Resume as Code: Every Number Needs a Source

Reviewed-by:
Date: 2026-12-23
Narration: a7d02b32a665

Source: the study lesson cv-facts.md, built from the merged work `ecosys-cv-from-facts` (no lab-to-prod post used it).
Draft by the lane on 2026-12-17 (narrated by the owner's clone). Nothing is ticked, so the gate stops until a person
checks each claim, ticks it and writes a name after `Reviewed-by:`.

Run by the lane on 2026-12-17: `try_it.sh` with the real tool (tools/cv/cv of ecosys; its code was last changed in 8bb4c74),
`fix_try.py`, and the tool's own tests (13 pass). The outputs are the `.expected` files. The picture cv_alex.png is the
top half of the page that tools/cv/cv.typ prints for alex.yaml.

Read these first:

- Every fact on screen is synthetic (Alex Example, Acme). No real profile was opened for this video.
- The hole ("5k" is not seen, "40ms" is read as 4) is real and was open on main on 2026-12-17. If it is fixed before the
  voice is made, change "It is not merged yet" and the two lines about the test.
- The parts "What I take from this" and "Your turn" are new and are proposals for Nghiep to confirm.

- [ ] The checker refuses to build when a number has no fact with an ID - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/tools/cv/cv ("build runs check") and tools/cv/_cvlib.py:123-125
- [ ] "Served 5k users" in a loose note: the checker says ok and still counts 5 numbers - source: try_it.expected:14
- [ ] "Answers in 40ms" in a loose note: the error names number 4 - source: try_it.expected:16
- [ ] It stops three kinds of mistakes: the same ID twice, a missing or retired fact, a number outside a fact - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/53 and _cvlib.py:120, 136-144, 123-125
- [ ] Alex's file: 8 facts, 5 numbers, all tied to a fact; audit lists 2024, 50, 30 and 12; the fifth number, a team of 4, is in the retired fact - source: try_it.expected:1-7 and alex.yaml:18
- [ ] "Saved 50 hours a week" in a loose note and a CV with the retired fact are errors - source: try_it.expected:9-12
- [ ] The PDF has one column, real text and plain headings, made with Typst, which is free - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/tools/cv/cv.typ (header) and https://github.com/typst/typst (Apache-2.0); "should have no trouble" for application software is the aim, not a test
- [ ] The function remembers the nearest ID on the way down, and the error prints the place and the number, never the text - source: cvlib_excerpt.py:7-25 and test_check_ok_and_fail_without_printing_text in tools/cv/tests/test_cv.py
- [ ] The excerpt is the code of ecosys, unchanged - source: cvlib_excerpt.py equals tools/cv/_cvlib.py lines 31-32, 79-91 and 123-125
- [ ] The pattern wants no letter before the digits and no letter after them; on "40ms" it steps back to 4; on "5k" it finds nothing - source: fix_try.expected:3-4 and https://docs.python.org/3/library/re.html (lookahead and lookbehind)
- [ ] The test has S3 and B2B, because these are names and not numbers - source: test_letters_glued_to_digits_are_not_numbers in tools/cv/tests/test_cv.py
- [ ] With "5k" inside a fact, the audit list does not show it - source: try_it.expected:19-22
- [ ] The possible fix finds 5k and 40ms, and still skips B2B and S3; five short texts, not merged - source: fix_try.expected:1-6
- [ ] 900 pipelines in place of 12: ok - source: try_it.expected:24
- [ ] "Managed a team of twelve" in a loose note: ok - source: try_it.expected:27
- [ ] Opinion: the check finds the owner of a number, the person has to find the proof; worth it only when you send different CVs - source: the narrator's view, to be confirmed by Nghiep
