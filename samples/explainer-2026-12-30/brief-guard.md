# Lesson 2026-12-30: Check an agent's brief with a hook, and decide between block and warn

The merged work behind this lesson: `ecosys-lane-brief-guard` in the lab-to-prod work ledger, pull request 157 of the
public ecosys repository, merged on 2026-12-19: https://github.com/nghiep-pham-ecosys/ecosys/pull/157

The lab-to-prod post of 2026-12-30 ("Block what a file can prove", AI Engineering part 13) uses the same work. This
lesson adds what the post left out: the first version and the merged version of the hook, run side by side on seven
made-up briefs, and what the replay does not show. Those runs were made on 2026-12-24.

## Concept

- A coding agent gets one task and a written brief: the task, the folder, the test command and "do not push". Twice, a
  brief had a test command that did not fit the repository, such as `just ci` in a repository with no justfile (the
  post of 2026-12-30).
- Claude Code hooks can check that brief. "PreToolUse: Before a tool call executes. Can block it." A matcher picks the
  tool by its name, and `Agent` is a tool name. The hook gets the tool input as JSON on stdin.
  https://code.claude.com/docs/en/hooks
- Exit code 2 blocks the call, and Claude receives the hook's stderr as the error. Exit code 0 lets it go on. "Claude
  never sees stderr from a hook that exits 0", so a warning has to travel in the JSON field `additionalContext`. (Same
  page, read 2026-12-24.)
- Two answers for two kinds of doubt: block when a file on disk decides, warn when the hook cannot know.

## Worked example

1. The replay (pull request 157): 95 stored prompts, 24 of them agent briefs. 20 would be blocked: 16 only for the new
   `Checked:` line, 4 for a missing `Test:` line. None on its test command. The hooks README adds the detail: of the 4,
   3 had no `Checked:` line either. The replay ran on 19 December (2026-12-19). The `Test:` line has been
   in the brief template since 12 November, before the oldest stored prompt; the `Checked:` line is new. The prompts are not public, so nobody else can run it.
2. The merge: 2026-12-19, with 34 tests for the hook. The pull request names three review passes. It has three commits.
   The first one, 539ef4b, holds the first version of the hook; the second one says "address review".
3. `try_hook.py` builds a throwaway repository, acme-lab, with a justfile (recipes `test` and `lint`), a README and a
   package.json (script `build`). It writes seven made-up briefs and gives each one to both versions of the real hook.
   No agent starts and no test command runs. The result is in `try_hook.expected`:

   | Brief | First version | Merged version |
   |---|---|---|
   | 1 no Test line | block | block |
   | 2 `just ci`, no such recipe | block | block |
   | 3 `npm run lint`, no such script | block | block |
   | 4 a fix without a Checked line | block | block |
   | 5 `python3 tools/smoke.py`, named in no file | block | warn |
   | 6 a good brief | pass | pass |
   | 7 the goal says only "make it better" | pass | pass |

   One brief of the 7 changes: number 5.
4. The code of that decision is short (`check_excerpt.py`). A recipe that is not in the justfile returns a reason, and a
   reason blocks. A command that is in none of the files appends a note, and a note only warns.
5. On an internal error the hook lets the call go on, with a note on stderr (`open_excerpt.py`). The docstring gives the
   reason: "these hooks guard working rules, not secrets". The hook that guards
   secrets, `secret-path-guard`, does the opposite and blocks on its own errors. Input that is not valid JSON still blocks.

## Edge cases

- A high count in a replay is not a verdict. 16 of the 20 blocks are for a line that did not exist when the briefs were
  written. The same pull request adds that line to the brief template.
- Zero blocks on a test command has two sides: no false alarm in 24 briefs, and also no proof that the check catches a
  wrong command in a real brief. The unit tests and the made-up briefs show that part.
- The hook checks that a command exists, not that it passes or that it is the right one (the hooks README, "Limits").
- Brief 5 names a script that does not exist in acme-lab. The hook does not say so: it only says that no file mentions
  the command.
- A correct Test line does not make a good brief. "make it better" passes.
- A hook that runs into its timeout does not block a PreToolUse call by default (hooks page, "Timeouts").

## Quiz

1. A brief names a just recipe that the justfile does not define. Block or warn?
   Answer: block. The justfile decides.
2. A brief names a command that no README, CI file or justfile mentions. Block or warn?
   Answer: warn. The repository may run it in a way that the hook does not read.
3. A replay blocks 20 of 24 old briefs. Is the guard too strict?
   Answer: read the reasons first. Here, 16 were blocked only for a line that is newer than the briefs.
