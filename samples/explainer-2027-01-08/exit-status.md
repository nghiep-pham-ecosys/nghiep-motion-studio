# Lesson 2027-01-08: Exit code 0, and nothing was merged: six ways to end a shell line

The merged work behind this lesson: `ecosys-merge-exit-status` in the lab-to-prod work ledger, pull request 171 of ecosys, merged 2026-12-21.
https://github.com/nghiep-pham-ecosys/ecosys/pull/171

The lab-to-prod post of 2027-01-08 ("The exit status was cat's") uses the same work and shows five toy lines with one failing command. This lesson goes
further. `last_word.py` was written for this video on 2026-12-28. It runs six endings in three shells, with four results of the tool, and counts how often the exit
status is wrong. It also asks a second question: can you still read why it failed?

The links were opened on 2026-12-28.

## Concept

- **Exit status:** the number that a command leaves behind. 0 means success, everything else means trouble.
- **A line with `;`:** "The return status is the exit status of the last command executed."
  https://www.gnu.org/software/bash/manual/html_node/Lists.html
- **A pipe:** "The exit status of a pipeline is the exit status of the last command in the pipeline, unless the pipefail option is enabled."
  https://www.gnu.org/software/bash/manual/html_node/Pipelines.html
- **`set -e`:** the script stops at the first command that fails. In a pipe, only the last command counts for that. (`man bash`, the set builtin)
- **GitHub Actions:** on Linux and macOS, a step with no `shell:` line runs with `bash -e`. A step with `shell: bash` runs with `bash --noprofile --norc -eo pipefail`.
  https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax

## Worked example

### What happened

A coding agent called a small merge tool in the background, and wrote its output to a file: `merge org/repo 12 > log; cat log`. The repository was
given the wrong way. The tool wrote a usage message to stderr and exited with 2. The log stayed empty. Then `cat` printed the empty log, and exited
with 0. The task looked successful. (ecosys, skills/lessons/lessons.md, 2026-12-19)

### Four results, six endings, three shells

The stand-in tool can end in four ways. Only the first one is a merge.

| Result | It prints | Exit status |
|---|---|---|
| merged | VERDICT: MERGED | 0 |
| refused | VERDICT: REFUSED | 1 |
| typo | nothing on stdout | 2 |
| dry run | VERDICT: DRY-RUN | 0 |

An answer is wrong when the line exits with 0 and nothing was merged, or the other way round. Wrong answers in 4 tries:

| Line | bash | bash -e | pipefail |
|---|---|---|---|
| 1 `merge > log; cat log` | 3 | 1 | 1 |
| 2 `merge \| tee log` | 3 | 3 | 1 |
| 3 `merge > log && cat log` | 1 | 1 | 1 |
| 4 `merge > log; rc=$?; cat log; exit $rc` | 1 | 1 | 1 |
| 5 `merge > log; cat log; grep MERGED log` | 0 | 0 | 0 |
| 6 `merge > log \|\| true; cat log; grep MERGED log` | 0 | 0 | 0 |

In the script, `grep MERGED` is `grep -q 'VERDICT: MERGED'`, and the third shell is `bash -eo pipefail`.

- Line 1 in plain bash is wrong for refused, typo and dry run: 3 of 4.
- The 1 that stays in lines 3 and 4 is the dry run. The tool did what it was asked to do, so it exits with 0. But nothing was merged.
- Lines 5 and 6 don't look at the number. They look for the word.

### Right, but silent

With `bash -e`, line 1 stops at the failed merge, so `cat` never runs. The status is right, and the reason is not on the screen. The same
happens to lines 4 and 5. Only two lines show the refusal in all three shells: line 2 and line 6. Only line 6 is also never wrong. Its `|| true` keeps
the script alive, so that `cat` can run. The verdict comes from `grep`, in the last place.

### 141

`merge | grep -q 'VERDICT: MERGED'` looks shorter. But `grep -q` stops at the first match and closes the pipe. If the tool still writes 100,000 lines, Linux stops
it with the signal SIGPIPE, number 13. Bash reports 128 + 13 = 141. With pipefail, the line fails although the merge is done. In the other
two shells it exits with 0. https://man7.org/linux/man-pages/man7/pipe.7.html , https://man7.org/linux/man-pages/man7/signal.7.html

With a short log, the tool can be done before `grep` closes the pipe. Then the result depends on timing: with 1 to 1,000 more lines, 16 to 19 of
200 runs gave 141, and the others gave 0. Not every tool dies from the signal. A Python script ignores it, fails with `BrokenPipeError`, and gave 120.

### What pull request 171 changed

1. A hook reads the shell lines of the coding agent. It blocks line 1. The merge has to come last (only `&&` may follow it), or its status is saved
   right away, or a `grep` for MERGED on that log decides.
2. A usage error now also prints a line on stdout: `VERDICT: ERROR`. Before, it went to stderr only, so the log was empty.

The hook allows line 2, `merge | tee log`, although its status in plain bash is wrong 3 times. The verdict is on the screen there, so a reader sees it.

### The first command in the pipe

Bash keeps the status of every command of the last pipe in a list, `PIPESTATUS`. So `merge | tee log; exit ${PIPESTATUS[0]}` gives the status of the merge. In all
three shells it is wrong 1 time in 4 (the dry run), and the refusal is on the screen. That is as good as a number can get here. The list is gone after the next
command, and it exists in bash, not in every shell. (`man bash`, PIPESTATUS)

## Edge cases

- **Yesterday's log:** with `>>`, the old MERGED stays in the file, and `grep` finds it. The line exits with 0 on a day when the merge was refused. With `>`, the
  file starts empty, and it exits with 1. The hook allows both, because it only
  reads the line, not the log.
- Line 6 trusts the words of the tool. If someone changes the word, the line always fails. That is the safe direction.
- `|| true` without a check after it hides every failure.
- "Never wrong" holds for this test. If the log can't be written, the tool doesn't run, and `grep` reads what was there before.
- 4 results are 4 cases. A tool can also hang, or be killed in the middle.
- The numbers hold for bash 5.2 on Linux. `sh` on Ubuntu is dash, not bash. Lines 1 to 6 gave the same counts in dash and zsh. The line with `PIPESTATUS`
  did not: zsh calls the list `pipestatus` and starts at 1, so there the line is wrong 3 times in 4.

## Quiz

1. A step in GitHub Actions has no `shell:` line and runs `npm test | tee test.log`. The tests fail. What color is the step?
   Answer: green. The step runs with `bash -e`, without pipefail, and `tee` worked.
2. Why does `bash -e` make the first line right, and still leave you without a reason?
   Answer: the script stops at the merge, so `cat` never prints the log.
3. Why is `|| true` not dangerous in line 6?
   Answer: the last command is a `grep` for the verdict, and that decides the exit status.
