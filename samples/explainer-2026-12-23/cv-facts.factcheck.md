# Fact check: Resume as Code: Every Number Needs a Source

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-23
Narration: 94fe948dd33b

Source: the study lesson cv-facts.md, built from the merged work `ecosys-cv-from-facts` (no lab-to-prod post used it) and its
fix, https://github.com/nghiep-pham-ecosys/ecosys/pull/135 (merged 2026-12-17).
Checked on 2026-12-17. The video is narrated by the cloned voice of the author.

Runs: `try_it.sh` with the real tool (tools/cv/cv of ecosys) at 8bb4c74, before the fix (try_it.expected), and at 5c2cb98,
after it (try_after.expected); `fix_try.py`; the tool's own tests (13 pass before the fix, 15 after it). The outputs are the
`.expected` files. The picture cv_alex.png is the
top half of the page that tools/cv/cv.typ prints for alex.yaml.

Read these first:

- Every fact on screen is synthetic (Alex Example, Acme). No real profile was opened for this video.
- The hole ("5k" was not seen, "40ms" was read as 4) was real and is fixed. Cards from before the fix say so.
- Line numbers of _cvlib.py are those at 8bb4c74.
- The last two runs (900 pipelines, "twelve") are from the fixed version; the old version gives the same answer.

- [x] The checker refuses to build when a number has no fact with an ID - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/tools/cv/cv ("build runs check") and tools/cv/_cvlib.py:123-125
- [x] Before the fix, "Served 5k users" in a loose note: the checker said ok and still counted 5 numbers - source: try_it.expected:14
- [x] Before the fix, "Answers in 40ms" in a loose note: the error named number 4 - source: try_it.expected:16
- [x] It stops three kinds of mistakes: the same ID twice, a missing or retired fact, a number outside a fact - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/53 and _cvlib.py:120, 136-144, 123-125
- [x] Alex's file: 8 facts, 5 numbers, all tied to a fact; audit lists 2024, 50, 30 and 12; the fifth number, a team of 4, is in the retired fact - source: try_it.expected:1-7 and alex.yaml:18
- [x] "Saved 50 hours a week" in a loose note and a CV with the retired fact are errors - source: try_it.expected:9-12
- [x] The PDF has one column, real text and plain headings, made with Typst, which is free - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/tools/cv/cv.typ (header) and https://github.com/typst/typst (Apache-2.0); "should have no trouble" for application software is the aim, not a test
- [x] The function remembers the nearest ID on the way down, and the error prints the place and the number, never the text around it - source: cvlib_excerpt.py:7-25 and test_check_ok_and_fail_without_printing_text in tools/cv/tests/test_cv.py
- [x] The excerpt is the code of ecosys before the fix, unchanged - source: cvlib_excerpt.py equals tools/cv/_cvlib.py at 8bb4c74, lines 31-32, 79-91 and 123-125
- [x] The old pattern wanted no letter before the digits and no letter after them; on "40ms" it stepped back to 4; on "5k" it found nothing - source: fix_try.expected:3-4 and https://docs.python.org/3/library/re.html (lookahead and lookbehind)
- [x] The old test has S3 and B2B in it, but not 5k, because these are names and not numbers - source: test_letters_glued_to_digits_are_not_numbers in tools/cv/tests/test_cv.py
- [x] Before the fix, with "5k" inside a fact, the audit list did not show it - source: try_it.expected:19-22
- [x] The first fix finds 5k and 40ms, and still skips B2B and S3, on five short texts - source: fix_try.expected:1-6
- [x] A close version is merged, with two new tests: one for short texts like 5k, 40ms and 99.9 percent, one for 5k outside a fact - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/135 (test_a_number_keeps_its_unit, test_number_with_a_unit_outside_a_fact_fails)
- [x] After the fix both copies are errors, for 5k and 40ms, and the audit list shows the 5k - source: try_after.expected:14-23
- [x] 900 pipelines in place of 12: ok - source: try_after.expected:25
- [x] "Managed a team of twelve" in a loose note: ok - source: try_after.expected:28
- [x] Opinion of the author: the check finds the owner of a number, the person has to find the proof; worth it only when you send different CVs - source: the author's own view
