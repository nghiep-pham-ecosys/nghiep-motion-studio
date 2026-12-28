<!-- Talk file of the narrated explainer for pick-clips.md (next to this file): nghiep-motion-studio pull request 148. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2027-01-07/pick-clips.md --talk samples/explainer-2027-01-07/pick-clips.talk.md -->
<!-- Thumbnail: "Same title" / "Paid twice" -->
Title: Dynamic Programming State: The Bug That Counted Twice
Job: en-2027-01-07-pick-clips-explainer
Lang: en
Narrator: Nghiep | @host
Hook: My video tool picks short clips with dynamic programming, and a review found a bug in it. In a small model of that bug, the
  search says 280 points for a set that is worth 180. The obvious repair gives the right score, and still picks the wrong set.
Bullets:
- Why comparing with the clip just before is not enough
- An obvious repair that fails on four clips, worked out by hand
- The rule for a DP state, what can a later choice still ask?
- A test against every possible set, 2,000 random timelines at a time
- What the bigger state costs, 65 chains against 22,505
SummaryVI: Công cụ làm video của tôi chọn các clip ngắn bằng quy hoạch động, và một lần review đã tìm ra lỗi. Trong mô hình nhỏ của lỗi đó,
  thuật toán báo 280 điểm cho một bộ clip chỉ đáng 180, vì tính một tiêu đề hai lần. Cách sửa hiển nhiên tính đúng điểm nhưng vẫn chọn sai. Video tính tay từng bước, đưa tiêu đề vào
  trạng thái, rồi so với cách thử hết mọi bộ clip trên 2.000 trường hợp ngẫu nhiên.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/148
Sources:
- Optimal substructure: https://en.wikipedia.org/wiki/Optimal_substructure
- Bellman equation, state augmentation: https://en.wikipedia.org/wiki/Bellman_equation

## 280 points, worth 180
Short: Dynamic programming counted a title twice | The search says 280 points. The set is worth 180, and a better one was there. | Thuật toán báo 280 điểm, nhưng bộ clip chỉ đáng 180, và có một bộ tốt hơn.
[chart Three clips, two answers | max 280 | What the search says = 280 (280) | What its set is worth = 180 (180) | The best set = 260 (260) | source pick_clips.expected]
Host: This search is very sure. It has the best set, with 280 points.
Host: The set is worth 180.
Host: And there was a better one, with 260.
Host: The search looked at it, and said no.
Host: Nothing crashed. The numbers even look good.
Host: It's dynamic programming, and it forgot one small fact.
Host: The obvious repair makes the score right. And the answer stays wrong.
Host: That second part is the one to watch.

## Three clips, no overlap
[points The job | One long video, a few short clips | Clips must not overlap | Every new title is worth 100 points | A clean cut is worth up to 30 | source pick-clips.md]
Host: Here's the job. I have a long video, and a tool cuts short clips from it.
Host: The clips must not overlap. That's the first rule.
Host: The second rule is about titles.
Host: Two clips with the same title look like the same clip, posted twice.
Host: So each title counts once in a set.
Host: In my little model, a new title is worth 100 points.
Host: The rest is about the cut. Does the clip start where a chapter starts?
Host: That gives up to 30 points.
Host: Why 100 for a title, and not 10? Because three nice cuts can give 90.
Host: A title must be worth more than all of them together.
Host: Then titles always win, and the cut only decides between equal sets.
[points Why not try them all? | 40 possible clips | Take 3: 9,880 ways | Take 6: 3,838,380 ways | source pick-clips.md]
Host: You could just try every set.
Host: With 40 possible clips, there are 9,880 ways to take 3.
Host: For 6 clips, it's almost 4 million. And a longer video has more clips.
[code pick_clips.py 41-54 hl 46-52 | pick_clips.py: grow the chains]
Host: Dynamic programming does it in a smarter way.
Host: It grows chains. Take a chain, and add a clip that starts later.
Host: It starts with one clip, then two, then three.
Host: And now the important step. Many chains end with the same clip.
Host: The search keeps the best one, and throws the others away.
Host: Why is that allowed? Because the future only sees the last clip.
Host: That's the idea, at least. The next clip must start after the last one ends.
Host: What came before doesn't matter any more.
Host: So with 40 clips, there are only 40 chains to remember. Not millions.
Host: Keep that idea in mind: only the last clip matters. It's the bug.

## The A that came back
[points Four clips | 0 to 50: title A, 30 points | 50 to 100: no title, 20 points | 100 to 150: title A, 30 points | 103 to 150: title C, 10 points | source pick-clips.md]
Host: Four clips. We may take three of them.
Host: The first one has title A. The next one has no title.
Host: Then you can choose. A again, with a clean cut, for 30 points.
Host: Or C, with an ugly cut, for 10.
Host: C is right. A new title brings 100 points more.
[code pick_excerpt.py 5-5 | The old code, one line of it]
Host: And this is the line that decided. It's from the real code.
Host: If the clip has a title, and it's not the title of the clip before, pay the bonus.
Host: The clip before has no title. A is not the same as nothing.
Host: So A gets paid. For the second time.
[output pick_clips.expected 1-5 hl 2-2 | The first timeline]
Host: The search says 280. That's 80 for the clips, and 200 for two titles.
Host: But there's only one title in there. It's worth 180.
Host: The set with C is honest. 60 for the clips, 200 for two titles, so 260.
Host: It lost against points that don't exist.
Host: If the two A clips were neighbours, the line would work.
Host: A test with two neighbours is green. And it proves nothing about this case.
[points In the real tool | A review found it, not a user | 29 of 3,000 random cases: a good set was there | And the next step refused the video | source issue 137]
Host: In my tool, a review found this.
Host: The step after the search does count every title once.
Host: So it looked at the set, saw A twice, and refused the video.
Host: The issue has a number. In 29 of 3,000 random cases, a valid set was there.
Host: Two parts of one program had two different rules.

## The obvious repair
Short: The right score, the wrong answer | The search counts well now, and it has already thrown the winner away. | Giờ thuật toán tính điểm đúng, nhưng nó đã lỡ vứt bỏ bộ clip tốt nhất.
[code pick_clips.py 22-24 hl 24-24 | pick_clips.py: count every title once]
Host: So how would you repair it?
Host: The first idea: don't look at one clip. Look at the whole chain.
Host: Collect the titles, and count the different ones. It's one line.
[output pick_clips.expected 1-5 hl 3-3 | The first timeline, whole chain]
Host: And it works. A, nothing, C. 260 points.
Host: The bug is gone, the test is green. Are we done? [pause 5]
[points Four other clips | 0 to 50: title A, 30 points | 3 to 50: title B, 10 points | 50 to 100: no title, 20 points | 100 to 150: title A, 30 points | source pick-clips.md]
Host: Here are four other clips. Now the choice is at the start.
Host: A or B. Then the clip without a title. And at the end, only A.
Host: By hand, it's easy. Take B first, because A comes later anyway.
[points After two clips | A, then no title: 150 points | B, then no title: 130 points | Both end with the same clip | The search keeps 150 | source pick-clips.md]
Host: But the search can't see the end yet. After two clips, it has two chains.
Host: A with 150 points. B with 130.
Host: Both end with the same clip. So it keeps the better one.
Host: B is gone. And that was the winner.
[output pick_clips.expected 7-11 hl 9-9 | The second timeline]
Host: Now comes the last clip, with title A. And A is used already.
Host: The score says 180, and this time that's honest.
Host: The best set has 260. But nobody can go back to it.
Host: And this bug is worse than the first one.
Host: The first one gives you a number that you can check, and it's wrong.
Host: Here, every number is right. Only the answer isn't.

## What may the future ask?
[points The state | It's what the search remembers | Two chains with the same state: only one stays | So ask: can a later clip tell them apart? | source pick-clips.md]
Host: What went wrong? Not the score. The memory.
Host: In dynamic programming, that memory is called the state.
Host: Two chains with the same state are the same, for the search.
Host: One of them has to go.
Host: So the question is: can a later clip tell them apart?
Host: Here, it can. A later A gets the 100 points after B, and not after A.
Host: So the used titles belong in the state.
[code pick_clips.py 33-38 hl 38-38 | pick_clips.py: two memories]
Host: In the code, it's a small change. The memory was the last clip.
Host: Now it's the last clip, and the titles that are used.
Host: The search itself doesn't change at all.
[output pick_clips.expected 7-11 hl 10-10 | The second timeline, with titles]
Host: And B, nothing, A is the answer. 260 points.
[code pick_excerpt.py 8-10 hl 9-9 | Pull request 148, the merged code]
Host: The merged code does the same thing.
Host: Every chain carries its used titles, and a title is only new if it's not in there.
Host: This has a long name, state augmentation. It means: remember one more thing.

## Ask somebody slow
Short: Test a clever search with a stupid one | Try every set on small cases, and compare. The bug shows up at once. | Thử hết mọi bộ clip trên các ca nhỏ rồi so sánh, lỗi lộ ra ngay.
[code pick_clips.py 57-63 hl 60-63 | pick_clips.py: try all sets]
Host: But the last repair looked done, too. So how do we know now?
Host: We ask somebody slow. This function has no memory, and no trick.
Host: It looks at every set, and takes the best one.
Host: For a real video, that takes too long. For 10 clips, it's nothing.
[output pick_clips.expected 13-19 hl 15-19 | 2,000 random timelines, five times]
Host: So let's make 2,000 small random timelines, and compare.
Host: The old rule is wrong in 283 of them. That's about one in 7.
Host: The obvious repair is wrong in 95.
Host: That's about one in 20. You can use a tool for weeks, and not see it.
Host: And with the titles in the state: 0.
Host: Five different seeds, and the picture is the same.
[points The same test in the pull request | 3,000 random timelines, against every set | The old code differs in 340 | The merged code differs in 0 | source pull request 148]
Host: The pull request has this test for the real code.
Host: 3,000 timelines. The old code differs in 340, and the merged code in none.
Host: Not each of the 340 is a worse set. Some are only a tie in another order.
Host: But most of them are worse: 298, when the old code runs again.
[points Does the random test hit the bad cases? | The test counts them | A title that comes back, a clip without a title, a tie | Each one more than 20 times, or the test fails | source tests/test_shorts.py in pull request 148]
Host: One detail in that test is worth stealing.
Host: Random cases can be too kind. Maybe no title ever comes back.
Host: Then the test is green, and it has checked nothing.
Host: So it counts. How often did a title come back? How often was there a tie?
Host: If one of them happened 20 times or less, the test fails.
Host: A test by hand finds this bug too. But somebody has to think of A, nothing, A.
Host: The random test doesn't have to think of it.

## The bill
[output pick_clips.expected 21-27 hl 27-27 | How many chains the search must remember]
Host: Is that for free? No. A bigger state means more chains.
Host: Here, every title comes back again and again. That's the bad case.
Host: With 2 titles, nobody cares. It's 9 chains against 13.
Host: With 10 titles, the short memory has 65 chains.
Host: With the titles, it's 22,505.
Host: A title is used, or it's not. So one more title can double the work.
Host: That's what you pay when the search remembers one more thing.
[code pick_excerpt.py 13-15 hl 14-14 | Pull request 148: forget a title]
Host: The real code has an answer to that. It forgets again, but on purpose.
Host: If no later clip can have title A, then A is not a question any more.
Host: So A leaves the state, and many chains become the same again.
Host: In a normal video, a title stays in its chapter. So the state stays small.
[points The real numbers | 60 minutes, every title once: 0.05 seconds | 60 minutes, 22 titles that all come back: more than 100 seconds | source pull request 148]
Host: For a video of 60 minutes, the search takes 0.05 seconds.
Host: But the bad case is still in there. With 22 titles that all come back, it's over 100 seconds.
Host: Real videos are far from that. So it's written down as a known limit.

## Before I trust a DP
[points My view | Say in one sentence what the state forgets | Then ask if a later step can need it | Test it against a version that tries everything | Limit: only small cases, and only the rule you wrote down | source my own view]
Host: So here's my view. Before I trust a search like this, I want one sentence.
Host: This state forgets, and then a list.
Host: Ours forgets which titles are used. Say it aloud, and you hear the bug.
Host: And I want the slow version next to it, in the tests.
Host: It has a limit. The slow version only works for small cases.
Host: And it follows the rule that you wrote down.
Host: If the rule is wrong, both of them agree. And both are wrong.
Host: There's a cheaper way out, too. Don't allow the same title twice.
Host: Then no title can come back, and the old line is enough.
Host: If you own the input, that may be the better repair.

## One stair for you
[points Your turn | Steps of 1, 2 or 3 | Never the same size twice in a row | What must the state know?]
Host: One for you. You climb a stair, with steps of 1, 2 or 3.
Host: You may never take the same size twice in a row.
Host: What must the state know? [pause 7]
Host: Where you are, and the size of your last step.
Host: Now change the rule. Each size at most 2 times in all.
Host: Then the last step isn't enough. You need a count for each size.
Host: One small word in the rule, and the state is another one.
Host: The script and the fact check are linked in the description.
Host: Do you have a search that keeps only the best? What does it forget?
