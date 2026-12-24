<!-- Talk file of the narrated explainer for brief-guard.md (next to this file): ledger entry ecosys-lane-brief-guard. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-30/brief-guard.md --talk samples/explainer-2026-12-30/brief-guard.talk.md -->
<!-- Thumbnail: "20 of 24 blocked" / "Good guard?" -->
Title: Claude Code Hooks: Check an Agent's Brief Before It Runs
Job: en-2026-12-30-brief-guard-explainer
Lang: en
Narrator: Nghiep | @host
Hook: A Claude Code hook reads the brief of a coding agent before the agent starts. On my old briefs it would block 20 of
  24. The useful question is not how many, but why, and when a guard should block and when it should only warn.
Bullets:
- A PreToolUse hook on the Agent tool: what it reads, and how it says no
- Seven made-up briefs through the first and the merged version of the real hook
- The one brief that moved from block to warn after review
- How to read a replay of 95 stored prompts
- What this guard can't see, and why it lets the agent start when it breaks
SummaryVI: Một hook của Claude Code đọc bản giao việc trước khi agent bắt đầu. Chạy lại trên các bản giao việc cũ, nó sẽ
  chặn 20 trên 24. Video chạy hai phiên bản của hook thật trên bảy bản giao việc giả định, chỉ ra trường hợp duy nhất đổi
  từ chặn sang cảnh báo, và cách quyết định: file chứng minh được thì chặn, còn lại chỉ cảnh báo.
Links:
- The hook, pull request 157: https://github.com/nghiep-pham-ecosys/ecosys/pull/157
- The hooks folder and its README: https://github.com/nghiep-pham-ecosys/ecosys/tree/main/.claude/hooks
Sources:
- Claude Code docs, hooks reference: https://code.claude.com/docs/en/hooks

## 20 of 24 blocked
Short: My guard would block 20 of 24 briefs | A high number of blocks says little until you read the reasons. | Con số bị chặn cao chưa nói lên gì, cho tới khi bạn đọc lý do.
[chart My 24 old agent briefs, read by the new hook | max 24 | Would be blocked = 20 (20) | Not blocked = 4 (4) | source pull request 157, replay of 19 December 2026]
Host: I wrote a guard for my coding agents, and tested it on my old briefs.
Host: It would block 20 of 24.
Host: Is that a good guard, or a broken one?
Host: You can't tell from the number. You have to read the reasons.
[chart Why the 20 would be blocked | max 20 | Only a new line is missing = 16 (16) | No Test line = 4 (4) | A wrong test command = 0 (0) | source pull request 157]
Host: 16 were blocked only for a line that didn't exist when I wrote them.
Host: 4 had no test command at all.
Host: And not one was blocked because its test command was wrong.
Host: So the count looks strict. The reasons tell a different story.
Host: In this video I run the real hook on made-up briefs.
Host: And then we sort its checks by one question: can a file prove it?

## A brief is an input
[points A brief for a coding agent | Task and goal | Worktree: the folder to work in | Test: the command that checks the work | Checked: how I looked for existing work | Ending: commit, do not push | source the brief template in the ecosys spec]
Host: First, what is a brief?
Host: I hand coding tasks to AI agents. One task each, in its own folder.
Host: Each one gets a short text, with a few fixed lines.
Host: The task, the folder, the test command, and: do not push.
Host: Twice, a brief of mine had a test command that didn't fit the repository.
Host: For example "just ci", in a repository with no justfile.
Host: just is a small command runner. Its recipes live in a file, the justfile.
Host: No file, no recipe. And the agent finds out only after it has started.
[flow Where the hook sits | main session writes a brief -> hook reads it -> agent starts]
Host: So the check should come before the start.
Host: Claude Code has hooks for this. A hook is a program that it runs for you.
Host: This one runs before a tool call. The event is called PreToolUse.
Host: And starting an agent is a tool call too. The tool is called Agent.
[code settings_excerpt.txt 1-2 hl 1-1 | settings.json in my ecosys repository]
Host: Here is the setup. The matcher names the tool.
Host: Task is the older name of the same tool, so both are there.
Host: Then comes the command: a Python script in the repository.
[points How the hook answers | Exit code 2: the call is blocked, and Claude reads the reason | Exit code 0: the call goes on | A warning goes back as JSON, in additionalContext | source Claude Code docs, hooks reference]
Host: The script gets the brief as JSON, and answers with an exit code.
Host: Exit code 2 blocks the call. Claude gets the reason as an error.
Host: Exit code 0 lets it go on.
Host: One detail is easy to miss. With exit code 0, Claude doesn't see stderr.
Host: So a warning has to go back as JSON, in a field for extra context.
Host: If you only print it, the model will never read it.

## Seven briefs, two versions
[code try_hook.py 20-28 hl 26-26 | try_hook.py: seven made-up briefs]
Host: Now let's run it. This script builds a throwaway repository.
Host: It has a justfile with two recipes, test and lint. A README. A package.json.
Host: Then it writes seven briefs. All of them are made up.
Host: Each line tries one thing: the test command, the Checked line, or the goal.
Host: No agent starts here, and no test runs. The hook only reads.
Host: And I give each brief to two versions of the real hook.
Host: The first commit of the pull request, and the version that I merged.
[output try_hook.expected 1-8 hl 6-6 | try_hook.py: first version against merged version]
Host: Look at the two columns.
Host: The first four briefs are blocked, by both versions.
Host: No test line. A recipe that isn't there. A script that isn't there.
Host: And a fix without the Checked line.
Host: Number six is a good brief. It passes, without a word.
Host: Now look at number five. It is the only row that changes.
Host: The first version blocks it. The merged version only warns.
[output try_hook.expected 10-13 hl 12-13 | Brief 2: a block, with the reason]
Host: Here is what a block looks like. This is brief number two.
Host: It asks for the recipe ci, and the justfile doesn't define it.
Host: The message also lists the recipes that do exist: lint and test.
Host: So the main session can fix the brief in one edit.

## Can a file prove it?
Short: Should your guard block or warn? | Block when a file on disk decides. Warn when the check can't know. | File trên đĩa quyết định được thì chặn; không biết chắc thì chỉ cảnh báo.
[output try_hook.expected 15-19 hl 18-19 | Brief 5: a warning, not a block]
Host: Brief number five runs a script called smoke dot py.
Host: No README, no CI file and no justfile mentions that command.
Host: Is it wrong? Maybe. Or maybe nobody wrote it down.
Host: My first version said: I can't find it, so it's blocked.
Host: But "I can't find it" is not "it doesn't exist".
Host: A repository may run a command in a way that my hook doesn't read.
Host: In review I changed that. Now the hook says: please check this.
[points Block: a file on disk decides | No Test line in the brief | A just recipe that the justfile does not define | An npm script that package.json does not define | A feat or fix brief without a Checked line | source pull request 157]
Host: So here is how I sort the checks. On one side, the certain ones.
Host: Is there a Test line? The brief itself decides.
Host: Is there a recipe called ci? The justfile decides.
Host: Is there a script called lint? The package.json decides.
Host: Does a fix say how I looked for existing work? The brief decides again.
Host: Nobody has to guess. So the hook may say no.
[points Warn: the hook can't know | A command that no file of the repository names | A workspace it does not look into | A repository or a folder it can't find | source pull request 157]
Host: On the other side, everything that needs a guess.
Host: A command that no file names. A workspace that the hook doesn't look into.
Host: A repository that it can't find. There it warns, and the agent starts.
[code check_excerpt.py 3-14 hl 7-7,12-12 | _lanebrief.py: a reason blocks, a note warns]
Host: In the code, the difference is a return or an append.
Host: At the top, the recipe isn't in the justfile. The function returns a reason.
Host: A reason means: block.
Host: At the bottom, the command is in none of the files. It appends a note.
Host: A note means: warn, and go on.
Host: Moving a check from one side to the other is a small change.
Host: Deciding on which side it belongs is the real work.

## Reading the replay again
Short: Test a guard on your old inputs first | A replay shows what a new check would have stopped, and why. | Chạy lại đầu vào cũ để biết bộ kiểm tra mới sẽ chặn gì, và vì sao.
[points The replay of 19 December | 95 stored prompts | 24 were agent briefs | 20 would block | 0 blocked on a test command | source pull request 157]
Host: Back to the replay. I had 95 stored prompts.
Host: 24 of them were briefs for agents. The other prompts pass untouched.
Host: You can't run this one yourself, because my prompts aren't public.
Host: That's why the video uses made-up briefs, and quotes the pull request here.
[chart Why the 20 would be blocked | max 20 | Only a new line is missing = 16 (16) | No Test line = 4 (4) | A wrong test command = 0 (0) | source pull request 157]
Host: So, 16 were blocked only for the Checked line.
Host: That line is newer than those briefs. The same pull request added it.
Host: So these are not old mistakes. They show what the new rule will cost me.
Host: From now on, every fix needs one more line.
Host: The 4 without a Test line are different.
Host: The template already had that line, and those briefs left it out.
Host: Now the zero. No brief was blocked for its test command.
Host: That's good news: no false alarm, in 24 briefs.
Host: But it isn't proof that the check works on a real mistake.
Host: The replay had no such case. For that, I have the tests in the pull request.
Host: And you saw it on the made-up briefs.
Host: So a replay answers one question well: what will this rule stop?

## What the guard can't see
[output try_hook.expected 6-8 hl 8-8 | try_hook.py: the last brief passes]
Host: Now the weak side. Look at the last brief.
Host: Its test command is right. Its Checked line is there.
Host: And its goal says: make it better. That's all.
Host: The hook lets it pass, without a word.
Host: That goal tells the agent almost nothing.
Host: But no file can prove that a goal is bad. A person has to read it.
Host: There's a second gap. The script in brief five doesn't even exist.
Host: The hook only says that no file mentions it.
Host: It checks names. It doesn't run anything.
[code open_excerpt.py 3-13 hl 6-8 | _guardlib.py: when the hook itself breaks]
Host: And what happens when the hook itself has a bug?
Host: Here is that part. An unexpected error is caught.
Host: The hook prints a note, exits with 0, and the agent starts.
Host: That's called failing open. It was a choice.
Host: This hook guards a working rule. If it breaks, I lose a check.
Host: My hook that guards secrets does the opposite. On an error, it blocks.
Host: One case blocks in both hooks: input that isn't valid JSON.
[points One more default to know | A hook that runs into its timeout | On PreToolUse, the call goes on | Unless you set onFailure to block | source Claude Code docs, hooks reference, Timeouts]
Host: One more thing from the docs. A hook can also run out of time.
Host: By default, a timeout doesn't block the tool call.
Host: So if your guard has to be strict, set that on purpose.

## Block or warn, in your own hook
[points My view | Block only what a file can prove | Warn on the rest | Replay old inputs before you switch it on | source my lab-to-prod post of 30 December]
Host: So this is where I draw the line.
Host: Let a guard block only what a file can prove. Warn on the rest.
Host: And replay old inputs, to see what it catches.
Host: Then read the reasons, not only the count.
[points Where this stops | One person, one set of repositories | 24 briefs is a small sample | A correct Test line does not make a good brief]
Host: The limits: this is one workspace, and 24 briefs.
Host: And a correct Test line doesn't make a good brief.
[points Quick check | A brief says: npm run deploy | package.json has no script called deploy | Block or warn? | Answer: block]
Host: One question for you. A brief says: npm run deploy.
Host: The package.json has no script with that name. Block, or warn?
Host: Block. The file decides.
Host: You'll find the script, the hook and the fact check below the video.
Host: What does your guard block that it can't really prove?
