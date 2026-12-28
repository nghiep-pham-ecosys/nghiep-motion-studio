# Fact check: Bash Exit Code 0, but It Failed: Pipes and pipefail

Reviewed-by:
Date: 2027-01-08
Narration: 20491e51b6d1
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 0ca3977; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line and
ran the script again the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson exit-status.md, built from the merged work `ecosys-merge-exit-status` (ecosys pull request 171, merged 2026-12-21). The
lab-to-prod post of 2027-01-08 ("The exit status was cat's") uses the same work.

Run on 2026-12-28 with Python 3.12.3 and bash 5.2.21: `last_word.py`, with the hooks of commit 37470d3 (its output equals last_word.expected).

How it is new: no earlier video used this pull request. The post has five toy lines and one failing command. The video adds four results of the tool (the dry run
is new), `bash -e` and the default of GitHub Actions, the question "can you still read the reason?", exit code 141, `PIPESTATUS` and the old log.

Read these first:

- `merge` in the script is a stand-in, a shell function. The real merge tool is not part of the script. The hook is the real one. It only reads the text of a line.
- The story of the failed merge is told in the first person ("my merge tool", "a coding agent called it"). It is in the lessons file and in the post.
- NEW, and in no post or pull request: the hook allows `merge | tee log` and an old log with `>>`. The library was not changed and no issue was opened from here. If
  the hook changes before 2027-01-08, the video is still right about pull request 171.
- "Can you read the refusal?" looks for the word REFUSED in what the line prints. The typo has no text on stdout, so there is nothing to show.
- 141 needs a tool that writes more than the pipe can hold after the match. The script uses 100,000 lines. For a short log, the narration says "may": see the line below.
- "Never wrong" is about this test. The second agent also ran the six lines in dash and zsh, with and without -e: the same counts. One way to break lines 5 and 6: if the log
  can't be written (for example with `set -C` and an old log), the tool doesn't run, and grep reads the old word.
- The line with PIPESTATUS is for bash only. In zsh it is wrong 3 times in 4, without an error message (run on 2026-12-28, not stored).
- 141 is for a tool that dies from SIGPIPE. A Python script ignores the signal, and gave 120 (run on 2026-12-28, not stored). The merge tool of the repository is a Python script; the tool
  in the video is the stand-in.
- The second agent could not reach gnu.org. It read the two pages in the copy of web.archive.org of 2026-12-07; the quotes are the same.
- Pages of gnu.org were opened for lists and pipelines. For `set -e` and PIPESTATUS the source is `man bash` on the machine (5.2).

- [x] Code cards: last_word.py lines 23-29 and 40-48, shown unchanged - source: last_word.py:23
- [x] Code card: verdict_excerpt.py lines 4-7 equal tools/ship/_shiplib.py lines 68 and 76-78 at 37470d3 (the docstring between them is left out) - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/171/files (lines taken with `git show`)
- [x] Output cards: last_word.expected lines 1-7, 9-15, 17-18, 20-26, 28-31, 33-35 and 37-40 equal a fresh run - source: last_word.expected:1
- [x] The story: the merge ran in the background with its output in a file, the repository was given the wrong way, the tool refused, and the task exited 0 from cat - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/lessons.md ("argparse refused the positional repo, but the task exited 0 from `cat`, so it looked successful"; seen 2026-12-19)
- [x] The usage error went to stderr with exit code 2, and the log stayed empty - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/171 (tools/ship/tests/test_merge.py: "showed nothing but a usage line on stderr", exit code 2) and the post of 2027-01-08 ("an empty log")
- [x] The tool merges pull requests only when the checks are green - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/tools/ship/merge ("Merge a PR only when it is open, ready and green on two reads")
- [x] A dry run of the real tool also exits with 0 - source: the same file ("Exit codes: 0 merged (or dry run passed), 1 refused, 2 usage or gh read error")
- [x] With a semicolon, the status is that of the last command; && stops at the first failure - source: https://www.gnu.org/software/bash/manual/html_node/Lists.html ("The return status is the exit status of the last command executed"; "command2 is executed if, and only if, command1 returns an exit status of zero")
- [x] A pipe gives the status of its last command, unless pipefail is on - source: https://www.gnu.org/software/bash/manual/html_node/Pipelines.html ("the exit status of the last command in the pipeline, unless the pipefail option is enabled")
- [x] With pipefail, a pipe fails if any part fails - source: the same page ("the last (rightmost) command to exit with a non-zero status, or zero if all commands exit successfully")
- [x] `-e` stops the script at a failing command, and in a pipe only the last command counts - source: `man bash`, set ("Exit immediately if a pipeline ... exits with a non-zero status"; not for "any command in a pipeline but the last")
- [x] GitHub Actions, on Linux and macOS: no shell line gives `bash -e`; `shell: bash` also turns on pipefail - source: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax ("bash -e {0}"; "bash --noprofile --norc -eo pipefail {0}"; "this runs a different command to when bash is specified explicitly")
- [x] Tests that fail, piped into tee, give a green step without a shell line - source: last_word.expected:3 (line 2 under bash -e: 3 wrong answers) and the two lines above; not run on GitHub
- [x] Wrong answers in plain bash: 3, 3, 1, 1, 0, 0; with -e: 1, 3, 1, 1, 0, 0; with pipefail: 1, 1, 1, 1, 0, 0 - source: last_word.expected:2-7
- [x] With -e, lines 1, 4 and 5 don't show the refusal; lines 2 and 6 show it in all three shells - source: last_word.expected:10-15
- [x] The wrong answer that stays in line 4 is the dry run - source: last_word.expected:18 (line 3 gives the same count; it can only be the dry run, because && passes on every failure)
- [x] `grep -q` leaves at the first match - source: https://man7.org/linux/man-pages/man1/grep.1.html ("Exit immediately with zero status if any match is found")
- [x] A program that writes into a pipe nobody reads gets the signal SIGPIPE, number 13 - source: https://man7.org/linux/man-pages/man7/pipe.7.html ("a write(2) will cause a SIGPIPE signal to be generated") and https://man7.org/linux/man-pages/man7/signal.7.html ("Broken pipe: write to pipe with no readers"; SIGPIPE 13)
- [x] Bash adds 128 to the number of the signal: 141 - source: `man bash` ("128+n if the command is terminated by signal n") and last_word.expected:31
- [x] With a short log, the tool may finish before grep leaves - source: pipe(7), "Pipe capacity" (65,536 bytes: a short text fits, and the writer does not wait); run by the second agent on 2026-12-28, not stored: with 1 to 1,000 lines after the match, 16 to 19 of 200 runs gave 141 and the others 0
- [x] The hook of pull request 171 blocks line 1 and allows the other five - source: last_word.expected:21-26
- [x] Three endings are fine for the hook: the merge last (only && may follow), its status saved right after it, or a grep for MERGED on that log - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/171 ("allowed endings are a MERGED grep on that file ..., the merge itself at the end of the && chain, or an echo or NAME=$? of $? right after it"); last_word.expected:23 (`merge > log && cat log` is allowed)
- [x] A usage error now prints VERDICT: ERROR on stdout - source: verdict_excerpt.py:6
- [x] With two arrows, the MERGED of yesterday passes today; with one arrow it doesn't; the hook allows both - source: last_word.expected:34-35
- [x] PIPESTATUS holds the status of every command of the last pipe, and the next command writes a new one - source: `man bash` ("a list of exit status values from the processes in the most-recently-executed foreground pipeline (which may contain only a single command)")
- [x] With PIPESTATUS the pipe is wrong once in 4 and shows the refusal, in all three shells - source: last_word.expected:38-40
- [x] Exercise: `deploy | tee deploy.log && notify` sends the message although the deploy fails, in plain bash - source: the two lines on pipes and && above; last_word.expected:3
- [ ] Opinion of the author: for a test or a build the number is enough, with pipefail or PIPESTATUS; before a step that deletes, publishes or deploys, look for the word that says it happened; the limit is that this needs a tool with a clear last line and stable words, and if the word changes, the line always fails, which is the safe side - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: the verdict line in the tool may matter more than the hook, because it helps everybody who calls the tool - source: the author; new for this video. Waiting for Nghiep
