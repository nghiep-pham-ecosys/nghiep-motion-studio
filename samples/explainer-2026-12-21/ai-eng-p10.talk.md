<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-18-ai-eng-p10 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-21/2026-12-18-ai-eng-p10 --talk samples/explainer-2026-12-21/ai-eng-p10.talk.md -->
<!-- Thumbnail: "0 of 66" / "had real work" -->
Title: AI Agent Guardrails: No Merged Work, No Post
Job: en-2026-12-21-ai-eng-p10-explainer
Lang: en
Narrator: Nghiep | @host
Hook: AI agent guardrails can be one check that fails. My agent drafts posts about my work, and when I added the check,
  0 of 66 planned posts had finished work behind them.
Bullets:
- Why a calendar of topics lets an agent write about work nobody did
- The work ledger: one entry for each piece of merged work
- Four made-up posts against the rule, three errors and one ok
- The real validator on a broken copy of my repository
- A false topic that passes with 0 errors, and who has to catch it
SummaryVI: AI agent viết nháp bài cho tôi từ một lịch chủ đề. Khi tôi thêm bước kiểm tra "không có việc đã merge thì
  không có bài", 0 trong 66 bài dự kiến có việc thật phía sau. Video chạy bộ kiểm tra thật trên một bản sao bị làm hỏng,
  rồi cho thấy giới hạn của nó: một chủ đề sai sự thật gắn với mã việc có thật vẫn qua với 0 lỗi.

## 0 of 66
Short: 0 of 66 planned posts had real work | I added one check to my AI writing pipeline, and the whole plan failed it. | Tôi thêm một bước kiểm tra, và cả 66 bài dự kiến đều không có việc thật phía sau.
[chart Planned posts, from week 48 on | max 66 | Planned = 66 (66) | With merged work = 0 (0)]
Host: I had 66 posts planned, and an AI agent to draft them.
Host: Then I asked one question: is there finished work behind each post?
Host: The answer was 0 of 66.
Host: So I wrote a check that fails, and all 66 went back on the shelf.
[points What you will see | How a plan drifts away from the work | The list that the agent has to answer to | The real check, on a calendar broken on purpose | A false post that still passes]
Host: I will show you how the plan got there.
Host: Then the list that fixed it, and the check that reads the list.
Host: Then we break a copy of my calendar, and run the real check on it.
Host: And then we get a false post through, with 0 errors.

## A topic is not proof
[flow Before the check | a list of topics -> the agent writes a draft -> a post about my work]
Host: Here is how the posts were made.
Host: I kept a calendar. Every planned post had a topic.
Host: Each week, the agent took the topics, and wrote the drafts.
Host: That sounds tidy. Look at what is missing.
[points What the calendar did not know | Is this work done? | When was it finished? | Where can I read the change? | source post.md]
Host: Nothing in the calendar said that the work was done.
Host: A topic is only a plan. "An agent with tools", for example.
Host: A language model can write a good post about that plan.
Host: And it can write it in the first person: "I built this."
Host: The text will look the same, whether it is true or not.
Host: So somebody has to remember, for each post, what was really done.
Host: With one post, that is easy. With 66, memory is not enough.
Host: To be clear, this is not a story about a fake post that went out.
Host: The problem is that nothing would have stopped one.

## One list of finished work
[points The work ledger: one entry for each merged change | id: a short name that never changes | ref: the pull request or the commit | merged: the date | what: one or two sentences on what it does | source work.yaml]
Host: The fix starts with a plain text file. I call it the work ledger.
Host: It has one entry for each piece of merged work.
Host: Each entry has an ID, a link to the change, and a merge date.
Host: And it has a sentence or two about what the work does.
Host: In November it started with 11 entries.
Host: By 17 December it had 35. I write an entry after the merge, not before.
Host: The file also lists the repositories that may be a source.
Host: If a repository is not on that list, its work can't become a post.
Host: So work that is not on the list stays out of the posts.
[flow After the check | merged work -> ledger entry -> calendar item -> draft -> post]
Host: Now the order is turned around.
Host: First the work is merged. Then it gets an entry.
Host: Only then can a calendar item point to it.
Host: And the agent drafts from that item.
[points Lab to Prod, pull request 41 | Merged 2026-11-17 | Adds the ledger and the check | Moves all 66 items to a parked list, without dates | source the pull request and work.yaml]
Host: This is pull request 41, merged on the seventeenth of November.
Host: It adds the ledger, and it adds the check.
Host: And in the same change, all 66 items lost their dates.
Host: They moved to a list called "parked".

## Four made-up posts
[code ledger_check.py 12-19 | Toy example: two pieces of work, four posts]
Host: Let me show you the rule with a toy example first.
Host: At the top is a small ledger, with two pieces of work.
Host: Below it are four planned posts. All of them are made up.
Host: Each one has a date, a topic, and the ID of its work.
Host: The first one has no work at all. It says: None.
[code ledger_check.py 22-29 | Toy example: the rule]
Host: And this is the rule. Three ways to fail, one way to pass.
Host: No work? That is an error.
Host: The work is not in the ledger? Also an error.
Host: The work was merged after the post date? Error again.
Host: That third one matters more than it looks.
Host: It stops me from posting on Monday about work for Friday.
[output ledger_check.expected 1-4 | Toy example: the output]
Host: Here is the output.
Host: The gradient descent post has no work, so it fails.
Host: The MCP server was merged one day after its post. It fails.
Host: The tool schemas post is fine.
Host: And the caching post names work that nobody can find.
Host: One out of four passes.

## The same rule in my repository
[code validate_excerpt.py 6-19 hl 10-11,15-16,17-18 | tools/validate.py in lab-to-prod (excerpt)]
Host: Now the real one. This is from my repository, unchanged.
Host: It is part of a Python script called validate.
Host: The script runs on every pull request.
Host: You can see the same three errors.
Host: If there are no IDs, and the date needs work, it reports an error.
Host: Then it loops over the IDs, because a post can have more than one.
Host: It looks up each one in the ledger. Not there? Error.
Host: And then it compares two dates: the merge, and the post.
Host: There is no AI in here. It is a lookup and a comparison.
Host: That is the point. It gives the same answer every time.
Host: The script also compares each post with its calendar item.
Host: If the two name different work, that is an error too.

## A broken copy of my calendar
Short: A broken calendar, to test the check | One deleted line, and the real validator stops the pull request. | Xóa một dòng trong lịch, và bộ kiểm tra thật báo lỗi ngay.
[output real_check.expected 1-4 hl 3-3 | The real check: no work]
Host: A toy is easy. So this video runs the real check too.
Host: We take a scratch copy of my repository, and we break it.
Host: First, we delete one line: the work of the post for 14 December.
Host: The validator says: every item needs work, with an ID from the ledger.
Host: It reports 2 errors. One of them is on the screen.
Host: The other says that the post no longer matches the calendar.
Host: And an error here is not a hint. It blocks the merge.
[output real_check.expected 6-9 hl 8-8 | The real check: work that does not exist]
Host: Second, we put the line back, with an ID that does not exist.
Host: "Robot arm" is an invented name, only for this test.
Host: The validator looks for it, and does not find it.
Host: So the agent can't invent an ID either.

## The false post that passes
Short: This false post passes my check | A real work ID with a false topic gives 0 errors, because the check compares IDs, not meaning. | Mã việc thật nhưng chủ đề sai vẫn qua với 0 lỗi, vì máy chỉ so mã, không đọc nghĩa.
[output real_check.expected 11-15 hl 13-13 | The real check: a false topic with a real ID]
Host: Now the weak side.
Host: Third run. The ID is real, and only the topic is changed.
Host: It now says: I trained my own language model in one weekend.
Host: That topic is invented too, only for this test. Look at the last line.
Host: 0 errors.
Host: The check compares IDs and dates. It does not read.
Host: It knows that some work exists. It can't know if the post is about it.
[points Pull request 43: the second half of the rule | The reviewer opens the merged change | A claim about my work must show in the code, a test or the pull request | If it does not, the claim is cut | source post.md and pull request 43]
Host: That is why there is a second half, in pull request 43.
Host: The fact check now opens the merged change itself.
Host: If a post says that I built, measured or fixed something, it looks for it.
Host: It must be in the code, in a test, or in the pull request text.
Host: If it is not there, the sentence is cut.
[points It caught a sentence about itself | The draft: every post points to a merged pull request | The ledger also accepts a commit | So the sentence was changed before the post went out | source the fact check of week 51 in lab-to-prod]
Host: Here is a real case.
Host: The review read the post that this video is based on.
Host: The short version said: every post points to a merged pull request.
Host: But the ledger also accepts a commit. So the sentence was wrong.
Host: Not a big lie. Just a bit too neat.
Host: The sentence was changed to "a ledger entry of merged work".
Host: A lookup could never find that. A reader can.
Host: But that reader is also an AI model, so it can be wrong.
Host: So I think the last reader should be a person.

## What I take from this
Short: A rule in a prompt is a request | A check that fails is a rule; a line in a prompt is only a request. | Một dòng trong prompt chỉ là lời nhờ; một bước kiểm tra biết báo lỗi mới là luật.
[points My view | A line in a prompt is a request | A check that fails is a rule | Let code check what code can check | Keep a reader for the meaning | source post.md and my own view]
Host: Here is what I take from this.
Host: I could have added a line to the prompt: "never invent work."
Host: But a line in a prompt is a request. The model can miss it.
Host: And when it does, nothing turns red.
Host: A check that fails is different. It does not depend on a good day.
Host: So let code check what code can check: an ID, a date, a link.
Host: And keep a careful reader for the meaning.
[points The price | Less merged work means fewer posts | An empty day stays empty | Counted on 2026-12-17: 66 items still parked | source post.md and the calendar]
Host: It has a price. A week with less merged work gets fewer posts.
Host: One month later, on 17 December, all 66 were still parked.
Host: I think that is fine. An empty day costs me very little.
Host: One false post about my own work would cost me much more.
Host: This view has a limit. My work leaves a trace: a pull request.
Host: If your work is mostly calls and meetings, there is no merge date.
Host: Then you need another kind of proof, and the check gets harder to write.

## Try it on your own agent
[points Three questions for your agent | What does it claim that I did? | Where is the proof? | What fails when the proof is missing? | source my own view]
Host: If an AI writes about your work, ask three questions.
Host: What does it say that I did? Where is the proof?
Host: And what turns red when the proof is missing?
Host: It can be release notes, a status report, or a CV.
Host: If the last answer is "nothing", start there.
Host: The post, the code and the fact check are linked below.
Host: One last thing: this is my own voice, cloned by a local AI model.
Host: So tell me: what stops your AI from describing work you did not do?
