# Fact check: Claude Code Hooks: Check an Agent's Brief Before It Runs

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-30
Narration: ec88cbed9873
Re-checked: 2026-12-24 a second Claude Code agent, not the writer (every claim and the whole narration, against the sources opened the same day; examples rerun)

Draft of 2026-12-24. A ticked line was compared with its source on 2026-12-24. The opinions, and the
lines without a source that says them as written, were ticked the same day, after the approval of Nghiep.

Source: the study lesson brief-guard.md, built from the merged work `ecosys-lane-brief-guard` (ecosys pull request 157,
merged 2026-12-19 06:21 UTC, 13:21 local time). The lab-to-prod post of 2026-12-30 ("Block what a file can prove") uses
the same work. The video is narrated by the cloned voice of the author.

Read on 2026-12-24: `gh pr view 157` with its three commits, the hook files at 539ef4b (first commit) and 86d2451 (merge
commit), .claude/hooks/README.md, and https://code.claude.com/docs/en/hooks. Run on 2026-12-24: `try_hook.py` on both
versions (the output equals try_hook.expected).

Read these first:

- New, and in no post or pull request text: the side-by-side run of the first and the merged version on seven made-up
  briefs. The briefs and the repository acme-lab are made up; both hook versions are the real files, unchanged.
- To run it again: `python3 try_hook.py FIRST MERGED`, with the .claude/hooks folders of ecosys at 539ef4b and at
  86d2451. 539ef4b is a commit of the pull request branch, not of `main`.
- The replay of 95 prompts was not run again for this video. The prompts are private, and the video says so. Its numbers are
  quoted from the pull request.
- "4 had no Test line": the hooks README says that 3 of these 4 had no Checked line either. The chart sorts by the pull
  request text (16 only for the Checked line, 4 for a missing Test line).
- In the seven briefs, number 1 differs from the others in more than the Test line: it is a docs brief with no Checked line, so
  that only the Test line can block it. The video says that each line "tries one thing".
- "I", "my" and "when I wrote them" cover work done with a coding agent. The approved post uses the same words.
- The pull request says "three correctness passes" and does not say who reviewed. The video only says "in review".
- `try_hook.py` shortens the paths in the messages and cuts the list of lessons at the end of the block message.

- [x] Code cards: settings_excerpt.txt lines 1-2, try_hook.py lines 20-28, check_excerpt.py lines 3-14, open_excerpt.py lines 3-13, shown unchanged - source: settings_excerpt.txt:1, try_hook.py:20, check_excerpt.py:3, open_excerpt.py:3
- [x] The excerpts are the real code: .claude/settings.json lines 57-58, _lanebrief.py lines 424-429 and 557-561, _guardlib.py lines 2237-2247, all at 86d2451 - source: https://github.com/nghiep-pham-ecosys/ecosys/tree/86d2451/.claude
- [x] Output cards: try_hook.expected lines 1-19 equal a fresh run - source: try_hook.expected:1
- [x] The replay: 95 stored prompts, 24 agent briefs, 20 would block, 16 only for the new Checked line, 4 for a missing Test line, none on a test command - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/157 ("Replay of 95 stored briefs: 24 lane briefs, 20 block (16 only for the new Checked line, 4 for a missing Test line), none on a real Test command")
- [x] "Not blocked = 4" and "A wrong test command = 0" on the charts: 24 - 20 = 4, and none on a test command - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/157 (same line)
- [x] The replay ran on 19 December 2026; the other 71 prompts are not agent briefs and pass untouched - source: .claude/hooks/README.md at 86d2451 ("A replay of the 95 stored briefs ... on 2026-12-19"; "the other 71 are not lane briefs")
- [x] The Checked line is newer than the briefs and came with the same pull request; the Test line was in the template before - source: `git show 86d2451 -- docs/spec.md` (adds the Checked line; the Test line is there from 0bce256, 2026-11-12; the oldest stored prompt file is dated 2026-11-26)
- [x] Twice, a brief had a test command that did not fit the repository, such as "just ci" with no justfile - source: the lab-to-prod post of 2026-12-30 (content/2026-W53/2026-12-30-ai-eng-p13/post.md, status approved)
- [x] The lines of a brief: Task, Goal, Worktree, Test, Checked, Ending with "do NOT push" - source: docs/spec.md of ecosys, Appendix C
- [x] By hand, just is a command runner whose recipes live in a justfile - source: https://github.com/casey/just ("`just` is a handy way to save and run project-specific commands"; "Commands, called recipes, are stored in a file called `justfile`"; README opened 2026-12-24)
- [x] PreToolUse runs before a tool call and can block it; the matcher filters by tool name, and Agent is a tool name - source: https://code.claude.com/docs/en/hooks ("Before a tool call executes. Can block it"; the PreToolUse list of tool names includes `Agent`)
- [x] The hook gets the tool input as JSON on stdin - source: https://code.claude.com/docs/en/hooks ("Claude Code sends the tool input as JSON on stdin to the hook")
- [x] Task is the older name of the Agent tool - source: https://code.claude.com/docs/en/sub-agents ("In version 2.1.63, the Task tool was renamed to Agent. Existing `Task(...)` references in settings and agent definitions still work as aliases", opened 2026-12-24)
- [x] Exit code 2 blocks the call, and Claude gets the stderr text as the error - source: https://code.claude.com/docs/en/hooks ("a `PreToolUse` hook blocks the tool call"; "Claude receives the script's stderr as the tool's error")
- [x] With exit code 0 the call goes on and Claude does not see stderr; a warning goes back in additionalContext - source: https://code.claude.com/docs/en/hooks ("Claude never sees stderr from a hook that exits 0"; "The `additionalContext` field passes a string from your hook into Claude's context window")
- [x] Seven briefs, two versions: the first four are blocked by both, number 5 moves from block to warn, 6 and 7 pass in both - source: try_hook.expected:1-8
- [x] "In review I changed that": a command that the hook cannot place only warns now, because a repository may run it in a way that the hook does not read - source: the approved post of 2026-12-30 (same words); commit 3d2c437 of pull request 157 ("fix: address review on the lane brief guard"; "warns on a command no README or CI holds")
- [x] The two cards "Block" and "Warn" list real checks of the merged version (not all of them) - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/157 ("Blocks only what files on disk decide"; "Warns otherwise")
- [x] In the code, a returned reason blocks and an appended note warns - source: check_excerpt.py:3-14 and open_excerpt.py:9-12
- [x] The tests in the pull request cover a wrong test command - source: .claude/hooks/tests/test_lane_brief_guard.py at 86d2451 (34 tests)
- [x] Brief 5 names a script that does not exist in acme-lab, and the hook does not say so - source: try_hook.py:31-41 (the files that it creates) and try_hook.expected:15-19
- [x] The hook checks names and runs nothing - source: .claude/hooks/README.md at 86d2451 ("the hook checks that a command exists, not that it passes or that it is the right one")
- [x] On an unexpected error the hook prints a note, exits with 0 and the agent starts; input that is not JSON blocks (in the secrets hook too, which reads its input with the same function); it was a choice, because it guards a working rule - source: open_excerpt.py:3-8 and _guardlib.py at 86d2451, lines 117-126 and 2235-2236 ("these hooks guard working rules, not secrets")
- [x] The hook that guards secrets blocks on its own errors - source: .claude/hooks/secret-path-guard.py at 86d2451 (it calls `run_guard`; _guardlib.py: "Block on a reason or on a crash")
- [x] A PreToolUse hook that times out does not block by default; onFailure "block" changes that - source: https://code.claude.com/docs/en/hooks ("a timed-out `command`, `http`, or `mcp_tool` hook doesn't block the tool call"; "set `onFailure: "block"`")
- [x] Opinion of the author: let a guard block only what a file can prove, warn on the rest, and replay old inputs - source: the approved post of 2026-12-30 ("let a guard block only what a file can prove, and replay old inputs to see what it catches"). Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: read the reasons of a replay, not only the count; a replay shows what a rule will stop, not that the check works on a real mistake - source: the author; it follows from the replay numbers. Approved by Nghiep on 2026-12-24
- [x] The limits: one workspace, 24 briefs, a correct Test line does not make a good brief - source: brief-guard.md, "Edge cases", and try_hook.expected:8
