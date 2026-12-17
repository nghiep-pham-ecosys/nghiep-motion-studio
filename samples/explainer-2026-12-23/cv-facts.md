# Lesson 2026-12-23: A CV built from checked facts

The merged work behind this lesson: `ecosys-cv-from-facts` in the lab-to-prod work ledger, pull request 53 of the ecosys
repository, merged 2026-11-18. https://github.com/nghiep-pham-ecosys/ecosys/pull/53

Everything on screen is about a made-up person, Alex Example, at a made-up company, Acme. No real profile is used.

## Concept

- A CV is a view on a list of facts. The facts live in one file, and each fact has an ID that never changes.
- A variant is a list of IDs: which headline, which skills, which achievements. A CV for another job is another list.
- The checker refuses three things: the same ID twice, a variant that names a missing or retired fact, and a number that
  is not inside a fact with an ID.
- Then Typst, a free typesetting tool, prints a PDF with one column, real text and standard headings, so that the
  software that sorts applications (an applicant tracking system, ATS) can read it.
- The tool prints IDs and paths, never the text of the profile, so its log is safe to share.

## Worked example

`alex.yaml` holds 8 facts and 1 variant. `try_it.sh` runs the real tool (tools/cv/cv of ecosys, commit 8bb4c74) on it and
on 7 copies, each with one change. `try_it.expected` is the output of 2026-12-17. The tool's own 13 tests pass.

- Alex as written: ok, 5 numbers, all tied to a fact.
- `audit` prints the numbers on the CV, each with its fact: 2024, 50, 30 and 12. The fifth number, a team of 4, is in a
  retired fact, so it is not on the CV.
- "Saved 50 hours a week" in a loose note: an error, number 50 is not inside a fact with an ID.
- A variant with the retired fact: an error.
- "Served 5k users" in a loose note: ok. This is a bug. The pattern wants no letter after the digits, so "5k" is not a
  number for it.
- "Answers in 40ms" in a loose note: an error, but for number 4. The pattern gives up on 40, because a letter follows,
  steps back one digit, and accepts the 4.
- "Served 5k users" inside a fact: the audit list does not show it, so nobody is asked to check it.
- 900 pipelines a day in place of 12: ok. The number has an owner, and it is false.
- "Managed a team of twelve" in a loose note: ok. The pattern looks for digits only.

`fix_try.py` compares the pattern of today (line 32 of tools/cv/_cvlib.py) with a possible fix on 5 short texts. The fix is
not merged.

## Edge cases

- Names with a digit inside, such as B2B and S3, are not numbers. The fix must keep that: in "B2B, S3, Python 3" only the
  last 3 counts.
- A fact with an ID can still be false. The check finds the owner of a number, not the proof.
- Numbers written as words are not seen at all.

## Quiz

1. The checker says ok. Does this mean that the numbers are true?
   Answer: No. It means that each number it can see belongs to a fact with an ID.
2. Why is "40ms" reported as 4?
   Answer: the pattern allows no letter after the number, so it steps back one digit and takes the 4.
3. How do you stop using an old achievement?
   Answer: mark the fact as retired; a variant that still names it fails.
