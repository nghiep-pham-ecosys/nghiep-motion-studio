<!-- Talk file of the narrated explainer for tmp-symlink.md (next to this file): ledger entry nms-tmp-guard-upload-count. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2027-01-05/tmp-symlink.md --talk samples/explainer-2027-01-05/tmp-symlink.talk.md -->
<!-- Thumbnail: "It is in /tmp" / "My check: no" -->
Title: Python Path.resolve(): The Symlink My /tmp Check Missed
Job: en-2027-01-05-tmp-symlink-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Four Python checks answer one question, is this file under /tmp? I emptied a test folder to see who was right. The text
  check was wrong 3 times in 6, resolve() 2 times, and the check that I had merged was wrong once.
Bullets:
- Why Path.resolve() says that a venv in /tmp is not in /tmp
- A check of the start and the end, and the link that slips through the middle
- A short function that walks a path link by link
- A test that empties a folder and looks what is gone
- When resolve() is the right choice after all
SummaryVI: Bốn cách kiểm tra bằng Python cho cùng một câu hỏi, file này có nằm trong /tmp không. Tôi xoá sạch một thư mục thử để
  xem cách nào đúng. So chuỗi sai 3 trên 6 lần, resolve() sai 2 lần, còn bản tôi đã merge vẫn sai 1 lần. Video giải thích vì sao
  symlink lọt qua, và viết một hàm ngắn đi theo từng bước của đường dẫn.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/126
Sources:
- Python, pathlib: https://docs.python.org/3/library/pathlib.html
- Python, venv: https://docs.python.org/3/library/venv.html
- systemd, tmpfiles.d: https://www.freedesktop.org/software/systemd/man/latest/tmpfiles.d.html

## One path, two addresses
Short: This file is in /tmp. Python says no | resolve() follows a symlink to the end and forgets where it started. | resolve() đi theo symlink tới đích và quên mất nó bắt đầu từ đâu.
[flow One path, two addresses | /tmp/venv/bin/python -> is a link -> /usr/bin/python3]
Host: Is this file in the tmp folder?
Host: Read the path, and the answer is yes. Ask Python's resolve, and it's no.
Host: The file is a link, and resolve only tells you where it ends.
Host: My guard trusted that answer. Then I fixed it.
Host: And later I found a second hole, in the fix.
Host: So let's stop guessing. We empty the folder, and look what's gone.
[output wipe_test.expected 1-8 hl 8-8 | Six paths, four checks, and the truth on the right]
Host: Here is the score, in the last line. Wrong answers, out of 6.
Host: 3, 2, 1, 0. The third one is the check that I merged.
Host: Let's go through them from left to right.

## A render that lost its Python
[points Why I need this check | 1 December: Linux ran out of memory and restarted | The restart emptied /tmp | A render that takes hours lost its Python and its inputs | source pull request 126]
Host: First, why do I care where a file is?
Host: I render long videos on my laptop. One render can take hours.
Host: On the first of December, Linux ran out of memory, and restarted.
Host: And the restart emptied the tmp folder.
Host: My render had its inputs in there. And its Python, too.
Host: That was my mistake, not a bug in Linux.
Host: On my machine, there's a rule for this folder. At boot, its content goes.
[points The new rule | A long job checks its paths first | Input, venv or output under /tmp? | Then it refuses to start | source pull request 126]
Host: So I wrote a guard. Before a long job starts, it looks at every path.
Host: If one of them is under tmp, the job doesn't start.
Host: It sounds like one line of code. It took more than one.

## Letters are not folders
[code wipe_test.py 19-20 | wipe_test.py: compare the text]
Host: The first idea is to compare text.
Host: Does the path start with the name of the folder?
[output wipe_test.expected 1-8 hl 4-6 | The first column: three wrong answers]
Host: Look at the first column. It's wrong 3 times.
Host: One is easy to see. The folder tmp-old is a neighbour.
Host: It starts with the same letters, and it's another folder.
Host: So the check blocks a file that is perfectly safe.
Host: The other two start in home, and lead into tmp through a link.
Host: The text can't know that. You have to ask the disk.
Host: And before you ask: Python has a better way to compare folders.
Host: It's called is relative to, and it doesn't fall for the neighbour.
Host: But it doesn't open the disk either. So the links still get through.

## Follow the link, lose the start
[code guard_excerpt.py 3-6 hl 5-5 | Pull request 126, the first commit]
Host: So the first commit of my pull request asked the disk.
Host: It calls resolve, and then it looks at the folders.
Host: A quick reminder. A symlink is a small file with a path in it.
Host: When a program opens the link, Linux goes on to that path.
Host: Resolve follows every link, and gives back the real place.
Host: That looks careful. And it catches the link from home into tmp.
[output wipe_test.expected 1-8 hl 3-3 | The second column: the venv is missed]
Host: But now look at the line with the venv.
Host: That's a folder with its own Python packages.
Host: And on Linux, its Python is usually not a copy. It's a link.
Host: It points to the Python of the system. So resolve ends up there.
Host: The check says: not in tmp, go ahead.
Host: Then the folder is emptied. The link is gone, and the packages too.
Host: The very thing that I lost in December would pass this guard.
Host: The review found it before the merge.

## Ask twice
[code guard_excerpt.py 13-19 hl 18-19 | Pull request 126, the merged code]
Host: So the merged version asks twice.
Host: Once for the path as it's written, and once for the resolved path.
Host: The start and the end. If one of them is in tmp, the job stops.
Host: There's a test for both directions, and it's green.
Host: I was happy with that. Would you be? [pause 5]
[output wipe_test.expected 1-8 hl 5-5 | The third column: one path left]
Host: Here is the path that it misses.
Host: In my home folder, there's a link called venv. It points into tmp.
Host: As written, the path starts in home. That's fine, says the check.
Host: Resolved, it ends in the Python of the system. Also fine.
Host: But the way from one to the other goes through tmp.
[flow The way of home/venv/bin/python | home/venv: a link -> tmp/venv/bin/python: a link again -> /usr/bin/python3]
Host: One link leads to the next link. I checked both ends of the road.
Host: The bridge is in the middle.
Host: And this isn't a strange setup. A disk is full, so you move a big venv.
Host: You leave a link in the old place, and everything still works.
Host: A month later, nobody remembers where the folder really is.
Host: I also tried it with the real tmp folder. The guard lets the job start.

## Walk every step
Short: Check every step of a symlink path | The start is fine, the end is fine, and the middle is in /tmp. | Điểm đầu ổn, điểm cuối ổn, nhưng đoạn giữa nằm trong /tmp.
[code wipe_test.py 31-43 hl 35-37 | wipe_test.py: every place on the way]
Host: So the fourth check walks. One part of the path at a time.
Host: It keeps a list of the parts that are still to do.
Host: Take one, add it to the place where you are, and report that place.
[code wipe_test.py 31-43 hl 38-43 | wipe_test.py: what happens at a link]
Host: And if this place is a link?
Host: Then its target goes on the list, and we go back one folder.
Host: So the walk goes on from where the link points.
Host: One detail: after 40 links, it gives up.
Host: Because a link can point to itself, and then you'd walk forever.
[points The walk for home/venv/bin/python | home, then home/venv: a link | tmp, then tmp/venv: here it is | tmp/venv/bin, then its python: a link | /usr/bin/python3: the end | source tmp-symlink.md]
Host: Let's do it once by hand, for the path that got away.
Host: Start in home. Then venv. That's a link, so we follow it.
Host: Now we're in tmp. And here the answer is clear.
Host: If you walk on, you find the next link, and you end in the system.
Host: Resolve shows you only that last stop. The walk shows you every stop.
[code wipe_test.py 46-47 | wipe_test.py: the fourth check]
Host: The check itself is one line. Is any place on the way in tmp?
[output wipe_test.expected 1-8 hl 5-5 | The fourth column agrees with the last one]
Host: And now the last path is caught.
Host: The fourth column says the same as the truth, 6 times out of 6.
Host: It's stricter, too. Take a path that goes into tmp, and right out again.
Host: The walk says stop, and the file would be fine.
Host: For a render that takes hours, I can live with that mistake.

## Where the truth comes from
Short: Don't trust the check, empty the folder | Do the damage in a copy, then see which check was right. | Gây thiệt hại thật trong một bản sao, rồi xem cách kiểm tra nào đúng.
[code wipe_test.py 77-85 hl 79-80, 84-84 | wipe_test.py: ask first, then empty the folder]
Host: But how do I know that the last column is the truth?
Host: Because it isn't a fifth opinion. The script does the damage.
Host: It makes two new folders. One plays tmp, and one plays home.
Host: It asks the four checks, and writes the answers down.
Host: Then it empties the folder, like a restart does.
Host: And at the end it asks one simple question. Does this path still exist?
[points Two kinds of tests | My old test: does the check say what I expect? | This test: does the check say what happens? | The old one was green, with the hole inside | source tests/test_guard.py and wipe_test.py]
Host: My old test was different. It had two links that I had thought of.
Host: And the check agreed with me. Of course it did.
Host: We both forgot the same case.

## When resolve is right
[points Two questions, two answers | Does it break if this folder is emptied? Look at every step | May this user read outside the upload folder? Look at the end | source tmp-symlink.md]
Host: So is resolve bad? No. It answers another question.
Host: Think of a web app with an upload folder.
Host: A user asks for a file. May they read it?
Host: There, the end of the way is what counts. So resolve is the right start.
Host: Here, I ask what breaks when a folder disappears.
Host: And for that, every step counts.
[points My view | A guard protects against some damage | Do that damage once, in a copy | Compare what is gone with what the guard said | Limit: only where the damage is cheap to stage | source my own view]
Host: Here's my view. If you write a guard, do the damage once.
Host: In a copy, of course. Then compare it with what the guard said.
Host: It has a limit. A folder is cheap to destroy.
Host: For a payment or a big database, that's a lot more work.
Host: There, I'd start with a small model of it.
[points What this doesn't show | Six paths are six cases, not a proof | A link can change after the check | Mounts and config files are not links | source tmp-symlink.md]
Host: And six paths are not a proof.
Host: A link can change one second after the check.
Host: And a config file can name a path in tmp. No walk will see that.

## Look at your own venv
[points Try it | ls -l venv/bin/python | Where does it point? | Which folders are on the way?]
Host: You can try this in a minute. Go to one of your projects.
Host: List the Python in your venv, and look where it points.
Host: Then ask: which folder on the way could disappear?
Host: The script and the fact check are linked in the description.
Host: And if you know a path that beats the fourth check, send it to me.
