<!-- Talk file of the narrated explainer for exit-status.md (next to this file): ledger entry ecosys-merge-exit-status. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2027-01-08/exit-status.md --talk samples/explainer-2027-01-08/exit-status.talk.md -->
<!-- Thumbnail: "exit code: 0" / "Nothing merged" -->
Title: Bash Exit Code 0, but It Failed: Pipes and pipefail
Job: en-2027-01-08-exit-status-explainer
Lang: en
Narrator: Nghiep | @host
Hook: A shell line said exit code 0, and nothing was merged. The merge failed, and cat worked. Six ways to write that line, in three
  shells, and in this test only one of them is never wrong and still shows you the reason. It has "|| true" in it.
Bullets:
- Why a semicolon and a pipe forget the command that failed
- What bash -e and pipefail repair, and what GitHub Actions uses by default
- A right exit code with no reason on the screen
- Exit code 141, a failure that is really a success
- When I trust the number, and when I look for a word
SummaryVI: Một dòng lệnh shell báo exit code 0, nhưng chẳng có gì được merge. Lệnh merge hỏng, còn lệnh cat phía sau thì chạy tốt. Video thử
  sáu cách viết dòng đó trong ba kiểu shell, đếm số lần exit code trả lời sai, rồi giải thích bash -e, pipefail, mặc định của GitHub
  Actions và mã 141. Trong phép thử này, chỉ một cách vừa không sai lần nào, vừa luôn cho bạn thấy lý do.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/ecosys/pull/171
Sources:
- Bash manual, lists of commands: https://www.gnu.org/software/bash/manual/html_node/Lists.html
- Bash manual, pipelines: https://www.gnu.org/software/bash/manual/html_node/Pipelines.html
- GitHub Actions, workflow syntax (shell): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Linux, pipe(7): https://man7.org/linux/man-pages/man7/pipe.7.html
- Linux, signal(7): https://man7.org/linux/man-pages/man7/signal.7.html

## Zero, and nothing happened
Short: Exit code 0, and nothing was merged | The merge failed, cat worked, and the shell only reports the last command. | Lệnh merge hỏng, lệnh cat chạy tốt, và shell chỉ báo kết quả của lệnh cuối.
[flow One line, two commands | merge > log: fails with 2 -> cat log: works with 0 -> the line says 0]
Host: This line says zero. In a shell, zero means: all good.
Host: But the merge failed. Nothing was merged.
Host: The zero belongs to the second command. Cat printed an empty file, and that worked.
[output last_word.expected 1-7 hl 7-7 | Six ways to write it, and how often each one is wrong]
Host: So here are six ways to write this line, in three shells.
Host: The numbers count the wrong answers, out of 4.
Host: In this test, lines 5 and 6 are never wrong.
Host: But only the last one also shows you the reason, in all three shells.
Host: And that's the one with "or true" in it. The thing you were told never to write.

## How I got here
[points What happened in my repository | A coding agent calls my merge tool | The output goes to a file, then cat shows it | The repository was given the wrong way | The task looked successful | source ecosys, skills/lessons/lessons.md, 2026-12-19]
Host: This isn't a puzzle that I invented.
Host: I have a small tool that merges pull requests, if all the checks are green.
Host: A coding agent called it in the background. The name was in the wrong place.
Host: The tool said: wrong usage. And it stopped, with exit code 2.
Host: A program has two channels for text. One for output, and one for errors.
Host: The arrow only catches the first one. The usage message went to the second.
Host: So the log was empty. Cat showed an empty log, and was happy.
Host: No verdict, and a zero at the end. That looks like a quiet success.
[points Who has the last word? | a ; b gives you the status of b | a, piped into b: the status of b | a && b stops at a, if a fails | source the Bash manual, Lists and Pipelines]
Host: The Bash manual is clear about this.
Host: With a semicolon, you get the status of the last command.
Host: With a pipe, the same. The last one speaks for everybody.
Host: Only the double "and" is different. It stops at the first failure.

## Four endings of one tool
[code last_word.py 23-29 hl 26-28 | last_word.py: what the stand-in tool can do]
Host: To test the lines, I need a tool that fails in different ways.
Host: So the script has a stand-in. It never merges anything.
Host: It can say merged, with a zero. It can refuse, with a one.
Host: It can get a typo. Then it prints nothing, and gives a two.
Host: And it can do a dry run. Remember that one. It's the mean one.
Host: It checks everything, it works perfectly, and it gives a zero.
Host: But nothing is merged.
[code last_word.py 40-48 hl 45-46 | last_word.py: when is an answer wrong?]
Host: And now one rule. Zero has to mean: it was merged.
Host: If the line says zero without a merge, that's a wrong answer.
Host: And if it was merged, and the line says failed, that's wrong too.
[output last_word.expected 1-7 hl 2-2 | The first line, in plain bash]
Host: Here's the line from my story. In plain bash, it's wrong 3 times out of 4.
Host: It's only right when the merge works. A clock that stands still is like that, too.

## Doesn't bash -e fix this?
[points What GitHub Actions runs | Linux, no shell line: bash -e | With shell: bash, you also get pipefail | Same word, two different shells | source the GitHub Actions documentation]
Host: You may know the usual answer. Set minus e.
Host: Then the script stops at the first command that fails.
Host: And if you use GitHub Actions, you have that already.
Host: On Linux, a step without a shell line runs with bash, minus e.
Host: But if you write shell, bash, you get something else. You get pipefail as well.
Host: That's easy to miss. You name the default, and it changes.
[output last_word.expected 1-7 hl 2-3 | The second column: bash -e]
Host: So look at the second column. The first line gets better. From 3 to 1.
Host: The pipe doesn't. Still 3 wrong answers.
Host: Because minus e looks at the pipe as one command. And tee was fine.
Host: So here's a common step: run the tests, and pipe them into tee, for a log.
Host: Your tests are red. What color is the step? [pause 6]
Host: Green. In a step without a shell line, it's green.
Host: With pipefail, a pipe fails if any part of it fails.
Host: That's the third column. There, the pipe is down to 1.

## Right, but silent
Short: The exit code is right, and the log is empty | With bash -e, the script stops before cat can show you why it failed. | Với bash -e, script dừng trước khi cat kịp in ra lý do.
[output last_word.expected 9-15 hl 10-10 | Can you read why it was refused?]
Host: So, minus e and pipefail everywhere, and we go home?
Host: Not yet. There's a second question. Can you see why it failed?
Host: Look at line 1 again. In plain bash, yes. With minus e, no.
Host: The script stops at the merge. That's what we wanted.
Host: But cat comes after it, so cat never runs.
Host: The reason is in a file. And who opens the file after a red job?
Host: The status is right, and you know nothing.
[output last_word.expected 9-15 hl 13-14 | Two careful lines, and the same silence]
Host: Now line 4. That's the careful one. It saves the status, shows the log, and exits.
Host: In plain bash, that's nice work.
Host: With minus e, it never gets to the part where it saves something.
Host: Line 5 has the same problem.
Host: So these two were written for a shell without minus e.
Host: You copy them into a CI step, and they lose half of their job.

## The last wrong answer
[output last_word.expected 17-18 hl 18-18 | Who is still wrong, and when?]
Host: And what about the 1 that never goes away? Lines 3 and 4, in every shell.
Host: It's the dry run. The tool did exactly what it was asked to do.
Host: So zero is correct. It's just the answer to another question.
Host: The number says: the tool had no problem.
Host: What I want to know is: did the thing happen?
Host: No shell option can repair that. You have to ask for the word.
[points Line 6, piece by piece | merge > log: a fresh log | or true: don't stop here | cat log: always show the reason | grep: is the word there? It decides | source exit-status.md]
Host: That's what line 6 does. Run the tool, and write a new log.
Host: Then "or true". That only means: keep going, I'm not done.
Host: Show the log, whatever is in it.
Host: And the last command looks for one line. Verdict, merged.
Host: If it's there, zero. If not, one. Grep has the last word now.
Host: Normally, "or true" is where errors go to die. And that's still right.
Host: It's fine here for one reason. A stricter question comes after it.
Host: If you delete the grep, you're back at the beginning.

## Failed with 141, and merged
Short: Exit code 141 can mean it worked | grep -q finds the word and leaves, and the tool is stopped while it still writes. | grep -q tìm thấy từ cần tìm rồi thoát, và công cụ bị dừng khi vẫn đang ghi.
[output last_word.expected 28-31 hl 31-31 | The same pipe in three shells]
Host: You may think: that's long. Why not pipe the tool into grep?
Host: Here is that version, and a tool that talks a lot.
Host: First it says merged. Then it writes 100,000 more lines.
Host: In two shells, all good. With pipefail: 141.
Host: That's a failure. And the merge is done.
[flow Where 141 comes from | the tool says MERGED -> grep -q has its answer and leaves -> the tool writes on: nobody listens -> signal 13]
Host: Grep, minus q, stops at the first match. It has its answer, so it leaves.
Host: The tool is still writing, and nobody is on the other end.
Host: Then Linux stops the tool with a signal. Number 13, broken pipe.
Host: Bash adds 128 to that. And 128 plus 13 is 141.
Host: So pipefail does its job. It reports that a part of the pipe died.
Host: But here, it died after the work was done.
Host: And with a short log, it's worse. The tool may finish before grep leaves.
Host: Then it works today, and fails on some other day.
Host: With a file in between, there's no pipe. So this can't happen.

## What I merged
[output last_word.expected 20-26 hl 21-21 | The real hook of pull request 171 reads the same six lines]
Host: So what's in my pull request? Two things.
Host: A hook reads each shell line of the agent, before it runs.
Host: It blocks the first line, and says how to write it.
Host: Three endings are fine. The merge comes last, or only a double "and" comes after it.
Host: Or its status is saved right away. Or a grep looks for the word in that log.
Host: It lets the pipe into tee go through, although we saw that its number is wrong.
Host: There, the verdict is at least on the screen. A reader sees it. A script doesn't.
[code verdict_excerpt.py 4-7 hl 6-6 | Pull request 171: a usage error, on the normal output]
Host: The second thing is one line in the tool itself.
Host: If you call it the wrong way, it now also prints a verdict. Verdict, error.
Host: And it prints that on the normal output, so it lands in the log.
Host: This one may matter more. It helps everybody who calls the tool.
[output last_word.expected 33-35 hl 35-35 | An old log, and a new refusal]
Host: And one more trap, if you look for a word in a file.
Host: Two arrows add to the file. So the word from yesterday is still in there.
Host: Today is refused, grep finds yesterday, and the line says zero.
Host: The hook lets that through as well. It only reads the line, not the log.
Host: So: one arrow, and a new file each time.

## Ask the first one in the pipe
[output last_word.expected 37-40 hl 38-38, 40-40 | A pipe that remembers its first command]
Host: Maybe you like the pipe into tee. There are good reasons.
Host: You see the output while it runs, and you get a log for free.
Host: Then there's a small thing in bash that not many people know.
Host: After a pipe, bash keeps a list, with the status of every command in it.
Host: It's called pipe status. Number zero in this list is the first command.
Host: So you write the pipe, and then: exit, with the first number from the list.
Host: It's wrong once out of 4, in all three shells. That's the dry run again.
Host: And you can always read the reason.
Host: That's the best you can get from a number here.
Host: Two warnings. Use the list right away. The next command writes a new one.
Host: And it's a bash thing. Another shell may not have it.
Host: So when do I use which line?

## When is the number enough?
[points My view | The number is enough for tests and builds | Look for the word before you delete, publish or deploy | Limit: you need a tool with stable words | source my own view]
Host: Do I write all my lines like this? No.
Host: For a test or a build, the number is enough.
Host: If a test run gives a zero, I believe it. There is no second question.
Host: But then the number must be the right one. So: pipefail, or pipe status.
Host: But sometimes the next step deletes a branch, or publishes something.
Host: Then I want to read that the first thing happened. Not that nothing broke.
Host: The limit: that only works if the tool has a clear last line.
Host: And if somebody changes the word, my line always fails.
Host: That's annoying. But it's the safe side to fail on.
[points What the table doesn't show | Four endings are four cases | A tool that hangs gives no status at all | A stand-in tool, bash 5.2 on Linux | source last_word.py]
Host: And please don't read the table as a proof. Four endings are only four.
Host: A tool that hangs, for example, gives you no number at all.

## One line for you
[points Your turn | deploy, piped into tee, then && notify | Plain bash | The deploy fails. Who gets a message?]
Host: One for you, in plain bash. Deploy, pipe into tee, and then: notify.
Host: The deploy fails. Does your team get the message that it's done? [pause 8]
Host: Yes, they do. The pipe ends with tee, and tee was happy.
Host: The double "and" is careful. But it asks the pipe, and the pipe says zero.
Host: So look at your own scripts for lines that end with cat, tee or echo.
Host: And ask each one: whose zero is this?
Host: The script and the fact check are linked in the description.
