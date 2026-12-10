# Lesson 2026-12-12: Monday standup on a recycle loop that a higher limit cannot fix

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a recycle loop | vòng hồi lưu | The recycle loop would not converge. |
| to purge | xả bớt (một phần dòng) | Part of the recycle is purged on every pass. |
| loop gain | hệ số khuếch đại của vòng | Each pass multiplies the recycle by the loop gain. |
| plain substitution | phép thế trực tiếp (lặp đơn) | Plain substitution needed 98 passes. |
| an accelerator | phương pháp tăng tốc hội tụ | Close to 1, use an accelerator like Wegstein. |
| an iteration limit | giới hạn số lần lặp | The default iteration limit is 100. |
| a steady state | trạng thái ổn định | With no purge, there is no steady state. |
| a mass balance | cân bằng vật chất | Check the mass balance, not the solver. |
| to be behind plan | chậm so với kế hoạch | If a task is behind plan, say so at the standup. |
| going forward | từ giờ trở đi | Going forward, I compute the loop gain first. |

### (b) Script thu âm (\~200 từ) — standup đầu tuần

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Good morning. // Here's my update / for **last week**, / and the plan / for **this week**. //
>
> **Last week**, / my main note / was about **recycle loops** / in my process simulator. // When a loop will not converge, / the usual fix / is to raise the **iteration limit**. // I tested / whether that really **works**. //
>
> In my test loop, / part of the recycle / is **purged** on every pass. // So each pass / multiplies the recycle / by **one minus the purge**. // That's the **loop gain**. // Plain substitution / shrinks its error / by that gain / on every pass. //
>
> With twenty percent purged, / plain substitution needs **ninety-eight** passes. // With ten percent, / it needs **one hundred and ninety-nine**. // So the default limit / of **one hundred** / fails. // **Wegstein's** method, / an **accelerator**, / needs **five** / and **twenty-seven**. //
>
> With **no** purge, / there is no steady state **at all**. // The loop gains **ten** moles per second / on every pass, / and no limit / fixes that. //
>
> **This week**, / I'm adding **automated checks** / to my content repository. //
>
> **Blockers:** / none right now. // One **risk**: / the result comes from / one **linear** test loop. // Real flowsheets / have more tear streams / and **nonlinear** units. // So **going forward**, / I compute the **loop gain** first, / before I raise any limit.

**5 chỗ khó:** *recycle* /ˌriːˈsaɪ.kəl/ · *purged* /pɜːdʒd/ (một âm tiết) · *converge* /kənˈvɜːdʒ/ · *iteration* /ˌɪt.əˈreɪ.ʃən/ · *steady state* /ˌsted.i ˈsteɪt/. Âm cuối cần giữ: *loops* /luːps/, *passes* /ˈpɑː.sɪz/, *needs* /niːdz/, *fails* /feɪlz/, *multiplies* /ˈmʌl.tɪ.plaɪz/, *gains* /ɡeɪnz/.

**Đọc số:** 98 = *ninety-eight* · 199 = *one hundred and ninety-nine* · 1 − p = *one minus p* · 10 mol/s = *ten moles per second* · 5 and 27 = *five and twenty-seven*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 60–90 giây theo khung **Last week (một phát hiện có số) / This week / Blockers và risks** → tự chấm ngữ pháp, từ và âm cuối.

### (c) Standup thử — trả lời mẫu, học thuộc (\~90 giây)

Câu hỏi: *"It's Monday. What did you get done last week, and what's next?"* Khung 3 phần: **tuần trước → tuần này → việc đang chặn và rủi ro**. Mỗi phần 2–3 câu, có một con số.

> **Last week:** I tested recycle loops in my process simulator. Raising the iteration limit is the usual fix. With ten percent purged, plain substitution is slow. It needs one hundred and ninety-nine passes. Wegstein's method needs twenty-seven.
>
> **This week:** I'm adding automated checks to my content repository.
>
> **Blockers:** none right now. One risk: my result comes from one linear test loop. Real flowsheets are harder.

Câu follow-up nên chuẩn bị: *"Why not just raise the limit to a thousand?"* → answer: "It would hide the real question. With ten percent purge it would work, just slowly. With no purge it would run a thousand passes and still fail. There is nothing to converge to. So I compute the loop gain first, and if it's close to one, I switch to Wegstein."; gợi ý: tăng giới hạn che mất câu hỏi thật; purge 10% thì vẫn hội tụ nhưng chậm; không purge thì không có gì để hội tụ; tính loop gain trước, gần 1 thì dùng Wegstein

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: kiên trì và đổi cách làm)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*although, so, because, unless*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you like solving puzzles?**
> Yes, especially logic puzzles. I love the moment when a hard one suddenly makes sense. But if I'm stuck for too long, I put it down and come back later.
>
> **Q: Do you usually finish what you start?**
> Mostly, yes. I don't like leaving things half done. That said, I've learned that some things aren't worth finishing.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when trying harder did not solve a problem. You should say what the problem was and what people usually try. Then say what you found, and explain what you learned from it.*

> I'd like to talk about a test I ran on a small computer model of a chemical plant.
>
> In the model, part of the material flows back to the start. So the program goes round a loop until the numbers settle.
>
> When a loop like this won't settle, people usually let the program run longer. I wanted to see if that really helps.
>
> When only a little material left the loop, it did help, but very slowly. It needed about two hundred rounds.
>
> When nothing left the loop, it could never work. The amount inside grew on every round. So there was no final answer to find.
>
> What I learned is that trying harder only works if a solution exists. Sometimes the smart move is to stop and check the basics.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Is persistence always a good quality?**
> Mostly, yes, but it depends on the direction. Persistence helps when you're making slow but steady progress. However, if an approach can't work at all, more effort just wastes time. So I'd say persistence works best with regular checks on the plan.
>
> **Q: Why do people find it hard to change their approach?**
> Partly because they've already invested so much in it. Changing course can feel like admitting failure. There's also a habit of reaching for the familiar fix. I think teams should make it normal to stop and ask why something isn't working.

**Từ/cụm band 7:** suddenly makes sense · half done · not worth finishing · the numbers settle · trying harder only works if · check the basics · it depends on the direction · invested so much in it · changing course · reaching for the familiar fix.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people believe that hard work and persistence are the keys to success. Others think that knowing when to change direction matters more. Discuss both views and give your own opinion.**

> Many success stories praise people who never gave up. However, others argue that the real skill is knowing when to stop. In my view, persistence is valuable, but only when it is aimed at the right goal.
>
> Those who value persistence have a strong case. Most worthwhile skills take years to master. A musician or an athlete improves through thousands of hours of practice. Without persistence, people would give up at the first difficulty. Many important inventions also came after a long series of failures. Their inventors kept going when others would have stopped.
>
> On the other hand, effort alone cannot fix a plan that is wrong. If a method cannot work, doing more of it only wastes time and money. For example, a company may keep investing in a product that customers do not want. The longer it continues, the harder it becomes to admit the mistake. Every extra month of effort only makes the loss larger. In such cases, changing direction early is a sign of good judgement, not weakness.
>
> In my opinion, the two qualities work best together. People should keep going when they are making steady progress. However, they should also check regularly whether their approach still makes sense. A simple question helps here. Is more effort likely to change the result? If the answer is no, it is time to try something else.
>
> In conclusion, persistence and flexibility are not opposites. Hard work drives progress. Good judgement points it in the right direction. The most successful people know how to combine both.

**Vì sao band 7:**

- **Task Response:** bàn đủ hai phía, quan điểm rõ ngay mở bài ("persistence is valuable, but only when it is aimed at the right goal") và giữ tới kết bài.
- **Coherence:** *However / Those who value… / On the other hand / For example / In such cases / In my opinion / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *worthwhile, take years to master, a long series of failures, admit the mistake, a sign of good judgement, flexibility*.
- **Grammar:** câu điều kiện (*If a method cannot work…*), so sánh kép (*The longer it continues, the harder it becomes…*), mệnh đề quan hệ (*a product that customers do not want*).
- **Band 8:** thay ví dụ công ty chung ở đoạn 3 bằng một trường hợp thật có nguồn, và nối hai phía chặt hơn ở kết bài.
