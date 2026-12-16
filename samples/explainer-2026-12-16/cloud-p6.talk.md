<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-17-cloud-p6 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-16/2026-12-17-cloud-p6 --talk samples/explainer-2026-12-16/cloud-p6.talk.md -->
Title: Lab to Prod: a green test over an empty glob
Job: en-2026-12-16-cloud-p6-explainer
Lang: en
Narrator: Nghiep | @host
Hook: A test that loops over files is green when it finds no files at all. My convention test asserts that it found at
  least 7 modules, and I watched it fail once before I merged it.
Bullets:
- The rule: every model module names its source and has its own test file
- Why a loop over an empty glob passes
- A toy script with three cases: a typo, a wrong folder, and a wrong folder with a count
- Breaking the test once on purpose, before the merge
- The limit: 7 is a floor, so one missing module can still slip through
SummaryVI: Một test chạy vòng lặp trên danh sách file sẽ xanh khi danh sách đó rỗng. Test quy ước của tôi đếm số module
  và báo lỗi nếu tìm thấy ít hơn 7. Trước khi merge, tôi cố ý gõ sai một dòng "Source:" để thấy test đỏ. Giới hạn: 7
  là mức sàn, nên thiếu một module thì phép đếm chưa chắc bắt được.

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: a green test over an empty glob.
Host: It is part 6 of my Cloud and DevOps notes.
Host: The card shows three runs of a toy example.
Host: In the first run, one file has a typo, and the test fails. Good.
Host: In the second run, the folder name is wrong, and the test passes.
Host: In the third run, the folder is still wrong, but a count catches it.
Host: The headline: count what the test checked.
[points Today | A rule, and a test for it | Why an empty glob is green | A toy script with three cases | Breaking a test on purpose | What the count cannot catch]
Host: Here is the plan.
Host: First, a rule in one of my projects, and the test that checks it.
Host: Then, why a test like that can be green for the wrong reason.
Host: Then a toy script that shows three cases.
Host: After that, how I broke the real test once, on purpose.
Host: And at the end, what the count can't catch.

## A rule and its test
[points The rule | Every model module names its source in its docstring | Every model module has its own test file | Project: process-sim-lab | source post.md]
Host: The project is called process-sim-lab.
Host: It is my small library for process simulation.
Host: It has a rule, and the rule has two parts.
Host: Every model module names the source of its model.
Host: That goes into the docstring, the text at the top of the file.
Host: And every model module has its own test file.
Host: A rule like this is easy to write down, and easy to forget.
Host: So in November I added a test that checks it.
[flow What the test does | find the .py files in units -> add antoine.py and flowsheet.py -> check each module]
Host: Here is how the test works.
Host: First, it uses a glob. A glob is a file pattern with a wildcard.
Host: This one means: the Python files in the units folder.
Host: Then it adds two files that live outside that folder.
Host: They are called antoine and flowsheet.
Host: Then it loops over the whole list.
[points Two checks for each module | A "Source:" line in the docstring | A file tests/test_<module>.py | One module without them: the test fails | source post.md]
Host: For each module, it checks two things.
Host: Is there a source line in the docstring?
Host: And is there a test file with the matching name?
Host: If one module breaks the rule, the test fails.
Host: The nice part is that nobody has to list the units by hand.
Host: Add a new file to the folder, and the test finds it.

## An empty glob is green
Short: Why a test over an empty glob is green | If the pattern finds no files, the loop runs zero times, and nothing can fail. | Mẫu tìm file không khớp file nào thì vòng lặp chạy 0 lần, nên không có gì để sai.
[flow The happy path | glob finds files -> loop checks each file -> green means checked]
Host: Now the problem.
Host: When the glob finds files, a green test means: they were checked.
Host: But what if the glob finds nothing?
[flow The empty path | glob finds 0 files -> loop runs zero times -> still green]
Host: In Python, a glob over a missing folder is not an error.
Host: You simply get no files.
Host: A fixed file name is different. Read a missing file, and you get an error.
Host: A pattern that matches nothing stays silent.
Host: So the loop runs zero times.
Host: No check runs, so no check can fail.
Host: And the test is green.
[points How a glob can go empty | A typo in the folder name | Someone renames or moves the folder | The test keeps the old path | source my own what-if]
Host: How could that happen?
Host: A small typo in the folder name is enough.
Host: Or somebody moves the folder, and the test keeps the old path.
Host: To be clear, this is a what-if, not a bug from my project.
Host: It is a question you can ask about any test with a loop.
Host: If the list were empty, would I notice?

## A toy script
[code empty_glob.py 19-28 | empty_glob.py: made-up modules]
Host: For the post, I wrote a toy script that replays the problem.
Host: The modules in it are made up.
Host: They are strings in a dictionary, so the script needs no files.
Host: Each one has a short docstring with a source line.
Host: And there is a switch that adds a typo.
Host: It turns "Source" into "Sorce", without the letter u.
[code empty_glob.py 34-43 | empty_glob.py: the list and the check]
Host: Here is the part that matters.
Host: The first function builds the list of modules.
Host: It takes the names in one folder, then adds the two fixed files.
Host: Below it is the test.
Host: It loops over that list, and looks for the source line.
Host: If the line is missing, the message names the file.
Host: Each module is its own subtest.
Host: So one bad module will not hide the next one.

## Three runs
Short: The same wrong folder, with and without a count | Without a count the test says OK; with a count it fails and tells you it found 2 modules. | Cùng một thư mục sai: không đếm thì báo OK, có đếm thì báo lỗi vì chỉ tìm thấy 2 module.
[output empty_glob.expected 1-2 hl 1-1 | Run one: right folder, one typo]
Host: Run one. The folder is right, and one module has the typo.
Host: The script checks 8 modules, and the test fails.
Host: The message tells me which file, and what is missing.
Host: That is the test doing its job.
[output empty_glob.expected 3 | Run two: wrong folder, no count]
Host: Run two. The folder name is wrong: "unit", without the s.
Host: Now the folder part of the list is empty.
Host: Only the 2 fixed files are left, and both are fine.
Host: So the result is: OK.
Host: Not one unit was checked, and the test is green.
Host: This is the dangerous run, because it looks like good news.
[code empty_glob.py 45-47 | empty_glob.py: the guard]
Host: Now the guard. It is a second test, and it is very short.
Host: It counts the modules in the list.
Host: And it asserts that there are at least 7.
[output empty_glob.expected 4-5 hl 5-5 | Run three: wrong folder, with the count]
Host: Run three. The same wrong folder, but with the guard.
Host: The source check still passes.
Host: But the count fails.
Host: It says: 2 not greater than or equal to 7.
Host: So the test is red, and the message shows how little it found.

## The real test
[points The count in the real test | At least 7 modules | There were 8 when I merged it | A folder that does not exist: 0 units, 2 fixed modules | "2 not greater than or equal to 7" | source post.md]
Host: The real test in the project has the same guard.
Host: It asserts at least 7 modules.
Host: When I merged it, there were 8.
Host: If you point the real test at a folder that does not exist, it finds 0 units.
Host: The 2 fixed modules still pass, so only the count fails.
Host: You get the same message as in the toy script.
[points Before the merge: break it once | Misspell "Source:" as "Sorce:" in the stirred-tank module | The message: cstr.py, no 'Source:' line | FAILED (failures=1) | Then revert the change | source post.md]
Host: The second guard is not code. It is a habit.
Host: Before I merged the test, I broke the rule on purpose.
Host: I misspelled the source line in one module, the stirred tank.
Host: And I ran the test.
Host: The test went red, and it reported 1 failure.
Host: The message named the file, and said that the source line was missing.
Host: Then I reverted the change.
Host: Why bother? Because all the modules already followed the rule.
Host: So the new test was green, and no module needed a fix.
Host: And green alone is no proof that a test can go red.
[points The merged work | process-sim-lab, pull request 18 | Merged 2026-11-18 | One new test file, no model changed | source work.yaml and the PR]
Host: This is the merged work behind the post.
Host: Pull request 18, merged on the eighteenth of November.
Host: It adds one test file, and it changes no model.

## What the count cannot catch
Short: A count is a floor, not a full list | At least 7 catches an empty glob, but with 8 modules, one can go missing and the count still passes. | Mức sàn 7 bắt được danh sách rỗng, nhưng có 8 module thì mất một module vẫn qua.
[points The limit | 7 is a floor | It catches an empty glob | It does not catch one missing module | source post.md]
Host: Now the honest limit.
Host: The number 7 is a floor.
Host: It catches an empty glob.
Host: But there were 8 modules, so one could disappear.
Host: The count would be 7, and the test would still pass.
[points Floor or exact number? | Exact number: catches one missing file | Exact number: must change with every new module | Floor: less strict, less upkeep | source my own reasoning]
Host: Could I assert the exact number instead?
Host: Yes, and it would catch one missing file.
Host: But then every new module means a change to the test.
Host: A floor is less strict, and it needs less care.
Host: For this test, the big risk is an empty glob. A floor is enough for that.

## The lesson
Short: Count what your test checked | When a test loops over files, assert how many it found, and break it once before you trust it. | Test chạy vòng lặp trên file: hãy đếm số file tìm được, và làm nó đỏ một lần trước khi tin.
[points The lesson | Assert how many files the test found | Break it once on purpose, before you trust it | Ask: would I notice an empty list? | source post.md]
Host: So what is the lesson?
Host: When a test loops over files, assert how many it found.
Host: And break it once, on purpose, before you trust it.
Host: The same idea works outside tests.
Host: Think of a script that checks every file in a folder.
Host: Let it print how many files it checked.
Host: Or a loop over the rows of a table, or over test cases in a file.
Host: If the input can be empty, count it.
Host: "Zero files checked" is very different from "no problems found".

## Recap
[points Recap | An empty glob: zero loops, green test | First guard: assert a minimum count | Second guard: watch the test fail once | A floor catches an empty list, not one missing file]
Host: Let's recap.
Host: A loop over an empty list checks nothing, and the test is green.
Host: The first guard is a count: at least 7 modules, or the test fails.
Host: The second guard is a habit: see the test fail once.
Host: And the limit: a floor catches an empty list, not one missing file.
Host: Tell me: how do you check that a new test can actually fail?
Host: Thanks for watching Lab to Prod, and see you next time.
