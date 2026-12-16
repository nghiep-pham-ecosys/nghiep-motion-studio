# Fact check: Lab to Prod: a green test over an empty glob

Reviewed-by: Nghiep Pham (approved 2026-12-16; the script was checked against its sources by independent agents the same day, and the errors they confirmed were fixed before the final render)
Date: 2026-12-17
Narration: fb2fad35ed81

Source: the lab-to-prod post 2026-12-17-cloud-p6 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-17-cloud-p6/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

Note from the draft, before the review above (written by the lane on 2026-12-16; narrated by the owner's clone; the post goes out on
17/12, so its blog link answers from then): nothing is ticked, so the gate's fact check fails until a person checks
each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the lab-to-prod copy at 3f5c9ab
(x.md left out). The lines marked "by hand" hold a claim the number guard cannot see (no digits, or numbers in words).

Checked by the lane on 2026-12-16: `python3 empty_glob.py` prints exactly `empty_glob.expected`; pull request 18 of
process-sim-lab with `gh pr view 18` and `git show f32d295`; and the real test, run again on a clean copy of f32d295:
green as merged (3 tests), `FAILED (failures=1)` with `Sorce:` in `units/cstr.py`, and with the folder renamed to
`unit` in the glob only `test_modules_found` fails, with "2 not greater than or equal to 7".

Read these first:

- The wrong folder is a what-if. The pull request shows only the typo, and the video says so ("a what-if, not a bug
  from my project").
- The real test also accepts "Sources:" and "Source of" at the start of a line; the video says "a source line".
- 8 modules is the number at the merge. The repository has more today (8 unit modules plus the 2 fixed ones = 10).
- New in the video and NOT in the post: what a glob is, the contrast with a fixed file name, subtests, "floor or exact
  number", and the examples outside tests in the lesson chapter. They are reasoning or Python behaviour, marked below.

- [x] The work behind the post: psl-source-convention-test in process-sim-lab, merged 2026-11-18: a convention test that fails when a model module has no Source line in its docstring or no matching test file - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/18
- [x] Code card: empty_glob.py lines 19-28 (the made-up modules), shown unchanged - source: empty_glob.py:19
- [x] Code card: empty_glob.py lines 34-43 (the list and the check), shown unchanged - source: empty_glob.py:34
- [x] Code card: empty_glob.py lines 45-47 (the guard), shown unchanged - source: empty_glob.py:45
- [x] Output card: empty_glob.expected lines 1-2 (right folder, typo: 8 modules checked, FAILED) equal a fresh run - source: empty_glob.expected:1
- [x] Output card: empty_glob.expected line 3 (wrong folder, no guard: 2 modules checked, OK) equals a fresh run - source: empty_glob.expected:3
- [x] Output card: empty_glob.expected lines 4-5 (wrong folder, guard: FAILED, "2 not greater than or equal to 7") equal a fresh run - source: empty_glob.expected:4
- [x] "It is part 6 of my Cloud and DevOps notes." - source: post.md:43 ("Part 6 of my Cloud & DevOps notes.") and the front matter (part: 6)
- [x] The card shows three runs of a toy example: a typo fails, a wrong folder passes, a wrong folder with a count fails; headline "Count what the test checked" - source: post.md front matter (card rows, headline, image_alt) and image.png
- [x] By hand, the rule: every model module names its source in its docstring and has its own test file - source: post.md:27 and the docstring of tests/test_conventions.py at f32d295 ("every model module states a source and has a test file")
- [x] By hand, "in November I added a test"; it globs the Python files of the units folder, adds antoine.py and flowsheet.py, and loops over the list - source: post.md:27 and tests/test_conventions.py at f32d295, model_modules() (`__init__.py` is left out, which the video does not say)
- [x] By hand, two checks for each module: a source line in the docstring and a matching test file; one bad module fails the test - source: tests/test_conventions.py at f32d295 (test_every_model_module_states_a_source, test_every_model_module_has_a_test_file)
- [x] By hand, a new file in the folder is found without a change to the test - source: the glob in model_modules(); main has two more unit modules today and the same test
- [x] By hand, in Python a glob over a missing folder gives no files and no error; reading a missing file gives an error - source: `list(Path('nope').glob('*.py'))` printed [] on Python 3.12 on 2026-12-16; https://docs.python.org/3/library/exceptions.html (FileNotFoundError: "Raised when a file or directory is requested but doesn't exist")
- [x] "glob finds 0 files": the loop runs zero times, no check runs, and the test is green - source: post.md:25 ("If the glob finds nothing, the loop runs zero times and the test is green.")
- [x] By hand, how it could happen: a typo in the folder name, or the folder is moved and the test keeps the old path; "a what-if, not a bug from my project" - source: post.md:31 (the what-if is written as "Point the glob at a folder that does not exist"); the moved folder is the narrator's reasoning
- [x] By hand, the toy script: made-up modules, strings in a dictionary, no files, a switch that turns "Source" into "Sorce" - source: empty_glob.py:3-7 and empty_glob.py:23-28
- [x] By hand, each module is its own subtest, so one bad module does not hide the next one - source: empty_glob.py:41 and https://docs.python.org/3/library/unittest.html (subtests: "Without using a subtest, execution would stop after the first failure")
- [x] Run one: the folder is right, one typo, 8 modules checked, the test fails and names the file - source: empty_glob.expected:1 and :2
- [x] Run two: the folder is "unit", only the 2 fixed files are left, both are fine, the result is OK, not one unit was checked - source: empty_glob.expected:3 and empty_glob.py:20
- [x] The guard: a second test that counts the modules and asserts at least 7 - source: empty_glob.py:45-47
- [x] Run three: the source check passes, the count fails with "2 not greater than or equal to 7" - source: empty_glob.expected:4 and :5 (failures=1)
- [x] The real test asserts at least 7 modules; there were 8 at the merge - source: post.md:31 and tests/test_conventions.py at f32d295 (test_modules_found); `git ls-tree f32d295`: 6 unit modules plus antoine.py and flowsheet.py
- [x] The real test with a folder that does not exist: 0 units, the 2 fixed modules pass, only the count fails, with the same message as in the toy script - source: post.md:31 and the lane's run of 2026-12-16 described above
- [x] By hand, before the merge "Source:" became "Sorce:" in the stirred-tank module; the test failed with 1 failure, the message named cstr.py and the missing line, and the change was reverted - source: post.md:33 and the text of pull request 18 (the second "Done when" item)
- [x] By hand, all modules already followed the rule, so the new test was green and no module needed a fix - source: pull request 18 ("All modules already comply, so no module needed a fix.")
- [x] By hand, "green alone is no proof that a test can go red" - source: post.md facebook section ("a test you have never seen fail has not been tested"); the narrator's wording
- [x] The merged work panel: process-sim-lab, pull request 18, merged 2026-11-18 ("the eighteenth of November" in the voice), one new test file, no model changed - source: work.yaml (psl-source-convention-test) and `git show --stat f32d295` (1 file changed: tests/test_conventions.py)
- [x] The limit: 7 is a floor; it catches an empty glob, not one missing module; with 8 modules one can disappear and the count is still 7 - source: post.md:37 ("7 is a floor. It catches an empty glob, not one missing module.")
- [x] By hand, an exact number would catch one missing file but must change with every new module; a floor is enough against an empty glob, which is the big risk for this test - source: the narrator's reasoning, not in the post
- [x] By hand, the lesson: assert how many files the test found, and break it once on purpose before you trust it - source: post.md:39
- [x] By hand, the same idea outside tests: a script that checks a folder should print how many files it checked; also table rows and test cases from a file - source: the narrator's reasoning, not in the post
- [x] Recap: a loop over an empty list checks nothing; at least 7 modules or the test fails; see the test fail once; a floor does not catch one missing file - source: post.md:25-39
