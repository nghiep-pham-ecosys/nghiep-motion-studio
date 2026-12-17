<!-- Talk file of the narrated explainer for cv-facts.md (next to this file): ledger entry ecosys-cv-from-facts. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-23/cv-facts.md --talk samples/explainer-2026-12-23/cv-facts.talk.md -->
<!-- Thumbnail: "My checker said OK" / "It was wrong" -->
Title: Resume as Code: Every Number Needs a Source
Job: en-2026-12-23-cv-facts-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Resume as code means that the CV is built from a file of facts, and a checker refuses a number with no source. Mine
  let "5k users" through, and I show why, with a made-up person and a possible fix of one line.
Bullets:
- A checker that said ok to "5k users"
- Facts with an ID, and a CV that is only a list of IDs
- Three mistakes that the checker stops
- Why a regular expression reads 40ms as the number 4
- What a check like this can never know: if the number is true
SummaryVI: CV được dựng từ một file dữ kiện, mỗi con số phải nằm trong một dữ kiện có mã. Nhưng bộ kiểm tra của tôi bỏ lọt
  "5k users" và đọc 40ms thành số 4. Video chạy thử với một người hư cấu, giải thích lỗi biểu thức chính quy, thử một cách
  sửa một dòng, và nói rõ điều máy không biết, đó là con số có đúng hay không.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/ecosys/pull/53
- The CV tool: https://github.com/nghiep-pham-ecosys/ecosys/tree/main/tools/cv
Sources:
- Python, regular expressions: https://docs.python.org/3/library/re.html
- Typst: https://typst.app/docs/

## It said ok
Short: My CV checker said ok to a number with no source | The rule is simple, every number needs a fact behind it, and "5k users" walked past it. | Luật là số nào cũng phải có nguồn, vậy mà "5k users" vẫn lọt qua.
[output try_it.expected 14-15 hl 15-15 | The checker, on a CV with a number from nowhere]
Host: I wrote a checker for CVs. It has one important rule.
Host: Every number needs a source, or the CV is not built.
Host: Then I typed "served 5k users", with no source at all.
Host: And it said: ok.
[points The plan | What the checker is for | Three mistakes that it catches | Why it missed this one | What no checker can know]
Host: So this is a story about a good rule with a hole in it.
Host: I will show you the idea first, because I still like it.
Host: Then the things that it catches, and then the hole.
Host: The person on the screen is made up. His name is Alex Example.

## Facts first, pages later
[flow From facts to a PDF | a file of facts -> a list of IDs -> the checker -> a PDF]
Host: The usual way to write a CV is to copy the last one, and edit it.
Host: After a few copies, you have a few versions of the truth.
Host: Then two of them disagree, and you don't know which one is right.
Host: So I turned it around. The CV is not the source. The facts are.
[code alex.yaml 9-18 hl 16-18 | alex.yaml: the facts about a made-up person]
Host: This is a file of facts about Alex.
Host: Each achievement is one line, and each line has an ID.
Host: He cut a nightly job from 50 to 30 minutes. That is a fact.
Host: He runs 12 pipelines a day. That is another one.
Host: And the last line is marked as retired.
Host: He no longer wants to use it, but it is not deleted.
Host: Why keep it? Because an old CV may still use that ID.
Host: If you delete it, or give the ID to another fact, you lose the trail.
[code alex.yaml 19-25 | alex.yaml: one CV is a list of IDs]
Host: And this is a CV. It is only a list of IDs.
Host: This headline, this summary, these two achievements.
Host: For another job, you write another list.
Host: The facts stay the same, so two CVs can't disagree.
[image cv_alex.png | The PDF, built from the file]
Host: A free tool called Typst turns the list into a PDF.
Host: One column, real text, and plain headings.
Host: It looks a bit boring, and that is on purpose.
Host: The software that sorts applications should have no trouble with it.

## Three mistakes it stops
[output try_it.expected 1-7 hl 2-2 | Alex as written: ok]
Host: Here is the tool on Alex's file.
Host: The first command checks. It found 5 numbers, all tied to a fact.
Host: The second command is the useful one. It is called audit.
Host: It prints every number on the CV, next to the fact that owns it.
Host: 2024, 50, 30 and 12. You can read that list in ten seconds.
Host: For each line you ask: can I explain this number in an interview?
Host: The check found 5 numbers, but the list has 4.
Host: The missing one is "a team of 4". It sits in the retired fact.
Host: So it is in the file, but it is not on this CV.
[points The three errors | The same ID twice | A CV that names a missing or retired fact | A number outside any fact | source pull request 53]
Host: The checker stops three kinds of mistakes.
Host: Two facts with the same ID. Then nobody knows which one is meant.
Host: A CV that points to a fact that is missing, or retired.
Host: And a number that sits outside any fact.
[output try_it.expected 9-12 hl 10-10,12-12 | Two copies of the file, one mistake in each]
Host: Let me show two of them. I made copies, with one mistake in each.
Host: First, a loose note: "saved 50 hours a week."
Host: The error says: number 50 is not inside a fact with an ID.
Host: Second, the CV uses the retired fact. That is an error too.
Host: So far, so good.

## How it finds the owner
[code cvlib_excerpt.py 7-19 hl 9-9,19-19 | The walk through the file (excerpt)]
Host: How does it know which fact owns a number? With one small function.
Host: It walks through the whole file, from the top down.
Host: When it meets a block with an ID, it remembers that ID.
Host: When it meets a text, it looks for numbers in it.
Host: Each number is written down with the last ID that it saw.
Host: So the owner is always the nearest fact around the number.
[code cvlib_excerpt.py 22-25 | The rule (excerpt)]
Host: And this is the rule itself.
Host: If a number has no owner, that is an error.
Host: Look at what the message prints: the place, and the number.
Host: It never prints the text around it.
Host: A CV file is full of private things, and logs travel.
Host: So the tool names IDs and places, and nothing else.
Host: One of its tests feeds it a bad file with a sentence in it.
Host: Then it checks that the sentence is not in the error message.

## The hole
Short: Why my regex reads 40ms as 4 | The pattern allows no letter after a number, so it steps back one digit and is happy with the 4. | Mẫu không cho phép chữ cái đứng sau số, nên nó lùi lại một chữ số và nhận số 4.
[output try_it.expected 14-17 hl 15-15,17-17 | Two more copies]
Host: Now back to the start. "Served 5k users", in a loose note.
Host: The checker says ok. It still counts 5 numbers, so it saw nothing new.
Host: I tried one more: "answers in 40ms", without a space.
Host: This time there is an error. But read it.
Host: It complains about the number 4. There is no 4 in my text.
[code cvlib_excerpt.py 3-4 hl 4-4 | The pattern that finds numbers]
Host: The reason is this one line. It is a regular expression.
Host: It says: find digits, with no letter before them.
Host: And with no letter after them.
Host: There is a good reason for that. Think of S3, or B2B.
Host: Those have digits, but they are names, not numbers.
[flow What happens to 40ms | take 40 -> a letter follows: no -> step back to 4 -> a digit follows: ok]
Host: But look at what it does with 40ms.
Host: It takes 40. A letter comes next, so that is not allowed.
Host: Then it does what these patterns do. It steps back, and tries less.
Host: It takes only the 4. The next character is a zero, not a letter.
Host: So the rule is happy, and the number is 4.
Host: With 5k, there is no digit to give back. So it finds nothing.
Host: This is called backtracking, and it is easy to forget.
Host: The bad part is not the wrong number. An error makes you look.
Host: The bad part is the silent one. "5k" gave no error at all.

## Why that is worse than it looks
[output try_it.expected 19-22 | The audit list, with "5k users" in a fact]
Host: You may say: who writes a loose note in a CV file?
Host: Fair. So I put the 5k where it belongs, inside a fact.
Host: Here is the audit list again.
Host: 2024, 50 and 30. The 5k is not there.
Host: That list is the safety net. A person reads it before the CV goes out.
Host: And the biggest number on the page is missing from it.
[code fix_try.py 8-9 | fix_try.py: today, and a possible fix]
Host: Here is a possible fix. It is one line.
Host: Don't forbid the letters after the digits. Keep them.
Host: Then 5k stays 5k, and 40ms stays 40ms.
[output fix_try.expected 1-6 hl 3-4 | fix_try.py: the output]
Host: I tried both patterns on five short texts.
Host: The new one finds 5k and 40ms.
Host: And in the last line, it still skips B2B and S3.
Host: This is an experiment for the video. It is not merged yet.
Host: When it is, it needs a test for each of these lines.
Host: The old test has S3 and B2B in it. I had not thought of 5k.

## What I take from this
Short: A number with an owner can still be false | I changed 12 pipelines to 900, and the checker said ok. | Tôi sửa 12 thành 900, bộ kiểm tra vẫn báo ok. Có nguồn không có nghĩa là đúng.
[output try_it.expected 24-25 hl 25-25 | 900 pipelines a day, in place of 12]
Host: One last run. I changed 12 pipelines a day to 900.
Host: That is a lie, and the checker says ok.
Host: Of course it does. The number has an owner. It is just not true.
[output try_it.expected 27-28 hl 28-28 | "Managed a team of twelve", in a loose note]
Host: And there is one more way around it. Write the number as a word.
Host: "Managed a team of twelve", with no source. The checker says ok.
Host: It looks for digits. It can't read.
Host: You could add a list of number words. Then someone writes "a dozen".
Host: At some point, you stop adding rules, and you read the page.
[points My view | The check finds the owner of a number | The person has to find the proof | A green check can make you lazy | source my own view]
Host: So here is my view.
Host: A check like this does not make a CV honest.
Host: It makes it easy to be honest, because it shows you where to look.
Host: The proof is still my job: a report, a log, a pull request.
Host: And a green check has a risk. It can make you lazy.
Host: Is it worth it? If you send one CV a year, no. Make a list by hand.
Host: If you send a different CV for each kind of job, I think yes.
Host: I would build it again, for one reason.
Host: When you correct a fact, the next build of every CV has it right.

## Your turn
[points Try it without any tool | List every number on your CV | Write down where each one comes from | Remove the ones you can't explain]
Host: You don't need my tool for this.
Host: Take your CV, and list every number on it.
Host: Next to each one, write where it comes from.
Host: If you can't, take it out before somebody asks you.
Host: The tool, the made-up file and the fact check are linked below.
Host: This is my own voice, cloned by a local AI model.
Host: Which number on your CV would be the hardest to explain?
