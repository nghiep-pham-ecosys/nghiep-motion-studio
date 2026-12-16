# Lesson 2026-12-16: a mock interview on turning a rule into a test

Hook: When I added one check to my notes pipeline, none of the 66 planned items had merged work behind it. This
  lesson practises how to tell that story, and how to defend the rule, in an English job interview.
Bullets:
- Ten words with example sentences: a content calendar, a ledger, merged work, to gate, to back and five more
- A short story about a work ledger, to listen to and then shadow
- An interview answer: how do you stop an AI agent from writing claims that are not true?
- The follow-up question about the cost, then IELTS Speaking and Writing samples at band 7
SummaryVI: Bài học tiếng Anh từ bài viết "No merged work, no post". Bạn học 10 từ, shadowing một câu chuyện ngắn về
  việc biến một quy tắc thành một phép kiểm, rồi luyện câu trả lời phỏng vấn. Khi phép kiểm được bật, không mục nào
  trong 66 mục đã lên lịch có việc đã merge đứng sau. Cuối bài có mẫu IELTS band 7.
Links:
- Blog note: https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-18-ai-eng-p10/

Short words: 10 English words about proof of work | Ten words for talking about checks and proof: a ledger, to gate, to back, to park and more, each with an example. | 10 từ tiếng Anh về kiểm tra và bằng chứng: a ledger, to gate, to back, to park… mỗi từ có câu ví dụ.
Short listen: A story in English: no merged work, no post | A short story about a work ledger, a new check and sixty-six parked items. | Câu chuyện ngắn: sổ ghi việc đã xong, một phép kiểm mới và 66 mục bị gác lại.
Short listen-again: A story in English: no merged work, no post | A short story about a work ledger, a new check and sixty-six parked items. | Câu chuyện ngắn: sổ ghi việc đã xong, một phép kiểm mới và 66 mục bị gác lại.
Short answer: How to answer: stopping false AI claims | A model interview answer: check each claim against a code change, a test or a pull request, and cut the rest. | Câu trả lời mẫu: kiểm từng khẳng định với thay đổi code, test hoặc pull request; không có thì bỏ.
Short follow-up: The follow-up: what does the rule cost you? | A model answer to the question every strict rule gets: what does it cost? | Câu trả lời mẫu cho câu hỏi đào sâu: quy tắc này tốn gì?
Short speaking: IELTS Speaking: a rule that you follow | A band 7 sample for the cue card about a rule you follow at work or in your studies. | Bài nói mẫu band 7: một quy tắc bạn tuân theo khi làm việc hoặc học.
Short writing: IELTS Writing: should employers check posts? | A band 7 essay: should companies check everything that employees publish online? | Bài viết mẫu band 7: công ty có nên duyệt mọi bài nhân viên đăng?
Short recap: Recap: 10 words about checks and proof | Say the ten words once more: a ledger, merged work, to gate, to park, a trade-off and more. | Ôn lại 10 từ: a ledger, merged work, to gate, to park, a trade-off…

Listening for this lesson (not part of the video): Andrej Karpathy, "Software Is Changing (Again)", minutes 0–15,
https://www.youtube.com/watch?v=LCEmiRjPEtQ (turn on the English subtitles).

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a content calendar | lịch nội dung | The calendar had topics, but no link to real work. |
| a ledger | sổ ghi | The ledger has one entry per piece of merged work. |
| a piece of merged work | một việc đã merge vào nhánh chính | Every new note must point to a piece of merged work. |
| to gate (a pull request) | chặn pull request nếu kiểm không đạt | The validation script gates every pull request. |
| to back (a claim) | làm chỗ dựa cho một khẳng định | A test or a code change can back a claim. |
| to park | tạm gác lại, chưa xếp ngày | All sixty-six items were parked, without dates. |
| a reference | trường trỏ tới một thứ khác | An item with no work reference fails the check. |
| to differ from | khác với | The check fails when a note's work differs from the calendar. |
| to cut (a claim) | bỏ hẳn một khẳng định | A claim with no evidence is cut. |
| a trade-off | cái giá phải đánh đổi | The trade-off is that a quiet week has fewer posts. |

### (b) Script thu âm (\~200 từ) — quy tắc trở thành phép kiểm

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> I write my engineering notes / with help from an **AI agent**. // It drafts each week / from a **content calendar**. //
>
> The calendar had **topics**. // But nothing tied a topic / to work I had **actually** done. //
>
> So I added a **work ledger**. // It has one entry / per piece of **merged** work. // Each entry has a merge date / and a short **summary**. // It started with **eleven** entries. //
>
> Then I made my validation script / **stricter**. // An item with **no** work reference fails. // Work merged **after** the post date fails. // An id that is **not** in the ledger fails. //
>
> When I added that check, / **sixty-six** items were planned / from week forty-eight on. // **None** of them / had merged work behind it. // So all sixty-six / moved to a **parked** list, / without dates. //
>
> The **review** changed too. // The judge is told / to **open** each merged change. // And the fact check / must **cut** any claim about my work / that has no **evidence**. // Evidence means the code change, / a test, / or the pull request text. //
>
> The cost is **real**: / a week with less merged work / gets **fewer** posts. //
>
> My lesson: / don't leave a rule like this / in a **prompt**. // Make it a **check** / that can **fail**. //

**5 chỗ khó:** *ledger* /ˈledʒ.ə/ · *validation* /ˌvæl.ɪˈdeɪ.ʃən/ · *actually* /ˈæk.tʃu.ə.li/ · *reference* /ˈref.ər.əns/ · *evidence* /ˈev.ɪ.dəns/ (nhấn âm 1). Âm cuối cần giữ: *merged* /mɜːdʒd/, *parked* /pɑːkt/, *changed* /tʃeɪndʒd/, *fails* /feɪlz/, *items* /ˈaɪ.təmz/, *entries* /ˈen.triz/.

**Đọc số:** 11 entries = *eleven entries* · 66 items = *sixty-six items* (nhấn cả hai "six") · week 48 = *week forty-eight*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 2 phút theo khung vấn đề, sổ ghi, phép kiểm, kết quả, cái giá, bài học → tự chấm ngữ pháp, từ và âm cuối.

### (c) Phỏng vấn thử — trả lời mẫu (60–90 giây)

Câu hỏi: *"How would you stop an AI agent from writing claims that are not true?"* Khung trả lời: **câu trả lời ngắn → cách làm → ví dụ → giới hạn**.

> **Short answer:** I don't rely on a promise in the prompt. I ask for evidence, and I let a check say no.
>
> **Approach:** Every claim about finished work must point to something I can open. It can be a code change, a test or a pull request. First, a script checks that the reference is valid. Then a second agent compares the draft with the merged change. If nothing shows the claim, it is cut.
>
> **Example:** My own notes pipeline works like this. When I added the check, sixty-six items were already planned. None of them had merged work behind it. So I parked all of them, and planned again from finished work.
>
> **Limit:** The script can only check the link, not the sentence. It can't tell if my words match the change. That part still needs a careful reader, and the reader can miss things too.

Câu follow-up nên chuẩn bị: *"What does this rule cost you?"* → answer: "It costs me posts. A week with less merged work gets fewer of them. I accept that, because a missing post does little harm. A false claim about my own work is much harder to repair. So I would rather publish less."; gợi ý: tuần ít việc đã merge thì ít bài hơn; thiếu một bài thì ít hại; một khẳng định sai về việc của mình khó sửa hơn nhiều

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: kế hoạch, ghi chép và quy tắc)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*because, if, when, as long as*); cần **rõ** và **liền mạch**.

**Sample:** This sample aims at band 7.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you plan your week?**
> Yes, but only roughly. I write down the three things that really matter. Everything else can move if something urgent comes up.
>
> **Q: Do you prefer paper or apps for your notes?**
> Apps, mostly, because I can search them later. But when I'm stuck on a problem, I still reach for a pen and paper.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a rule that you follow at work or in your studies. You should say what the rule is and where it came from. Then say how you follow it, and explain why it matters to you.*

> I'd like to talk about a simple rule. I only write about work that I have finished.
>
> It came from a problem with my notes. I publish short notes about my projects. An AI tool helps me with the first draft. My plan was full of topics. But nothing in it proved that the work was done.
>
> So I started to keep a list of finished work. Before a note is written, the topic has to be on that list. If it isn't, the topic has to wait. When I first applied the rule, every single topic had to wait.
>
> It matters to me because readers can't see me working. They have to take my word for it. I'd rather write less, as long as I can back up what I say.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Are rules or trust better for a team?**
> I think a team needs both. Trust makes people faster, because nobody has to wait for permission. But a few clear rules protect everyone when things get busy. The best rules are easy to check, so nobody has to play the police officer.
>
> **Q: Will AI make people more or less honest at work?**
> It could go either way. AI makes it easy to write something that sounds right but isn't. On the other hand, it can also help us to check our facts. In the end, people have to take responsibility for what they publish.

**Từ/cụm band 7:** comes up · reach for · every single · take my word for it · back up what I say · play the police officer · it could go either way · take responsibility for.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people think companies should check everything employees publish online. Others believe that employees should be trusted to decide for themselves. Discuss both views and give your own opinion.**

> Many employees now write about their jobs on social media. Some people think that companies should check every post before it appears. Others believe that staff can use their own judgement. In my view, companies should check the risky topics. They should trust people with the rest.
>
> There are clear reasons for checking. Firstly, one careless post can reveal private information. A photo of an office, for example, may show a customer's name on a screen. Secondly, a false claim about a product can mislead buyers. Once it has been shared, it is difficult to take back. A short review can prevent both problems.
>
> On the other hand, checking everything has a cost. Every post has to wait until a busy manager has time. As a result, many people may simply stop writing. This would be a loss, because honest posts can show what a company does well. Moreover, strict control sends the message that nobody is trusted. People who feel watched may take less responsibility, not more.
>
> I believe the answer is a small number of clear rules. Posts about customers, money or safety should be reviewed by someone else. For everything else, employees could use a short checklist. Is it true, can I show evidence, and does it reveal anything private? If the answers are good, they should be free to publish.
>
> In conclusion, both control and trust have a place at work. Companies should review the posts that could do real harm. They should trust their staff with the others. They should also teach them how to check their own claims.

**Vì sao band 7:**

- **Task Response:** bàn cả hai phía rồi nêu ý kiến rõ ngay mở bài ("In my view…") và giữ tới kết bài.
- **Coherence:** *Firstly / Secondly / On the other hand / As a result / Moreover / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *careless, reveal private information, mislead buyers, take back, use their own judgement, do real harm*.
- **Grammar:** mệnh đề quan hệ (*posts that could do real harm*), hiện tại hoàn thành (*Once it has been shared*), bị động (*should be reviewed*), điều kiện (*If the answers are good…*).
- **Band 8:** phát triển ý ở đoạn 2 sâu hơn (có thể thêm một ví dụ từ trải nghiệm của mình, không cần nguồn), và nói rõ ai quyết định chủ đề nào là "risky".
