# Lesson 2026-12-09: deciding to stop a benchmark run with incomplete data

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| incomplete data | dữ liệu chưa đủ | I had to decide with incomplete data. |
| to call it | quyết định dừng | At that point I called it and submitted. |
| entry | bài dự thi đã nộp | A rerun could not change my entry. |
| ablation | thí nghiệm bỏ bớt / đổi một phần để so | I reported the cheaper version as a cost ablation. |
| infrastructure failure | lỗi hạ tầng (không phải lỗi code) | I lost thirteen tasks to infrastructure failures. |
| within the noise | nằm trong độ dao động ngẫu nhiên | The drop was within the noise between repeat runs. |
| to halve | giảm một nửa | The new version halved the input tokens. |
| to stand behind | dám đứng tên, bảo đảm cho | I only submit results I can stand behind. |
| to mark as missing | ghi rõ là thiếu | The lost tasks are marked as missing, not as zero. |
| to move on | dừng lại và làm việc tiếp theo | I wrote down what I knew and moved on. |

### (b) Script thu âm (\~180 từ, 2 phút)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Last week / I had to make a **decision** / without all the data. //
>
> I was building an agent / for a public Kaggle benchmark / of **engineering** tasks. // There are **twenty-nine** practice tasks. // My submitted run / finished **twenty-four** of them. // It scored **zero point two one nine**. //
>
> Then I built a **cheaper** version. // It counts **every** model call / and keeps the prompt **small**. // I tried it on all twenty-nine tasks. // But the disk **filled up**, / and one task image / never **built**. // So I lost **thirteen** tasks / to infrastructure, / not to the agent. //
>
> I compared the **fifteen** tasks / that both versions finished. // Input tokens fell / from **209 million** / to **107 million**. // The score fell **eighteen** percent, / but that was **inside** the noise. //
>
> So I had a choice. // I could rerun thirteen tasks, / or **stop**. // The rules said / the results must come from the **submitted** harness. // A rerun / could **not** change my entry. //
>
> I **stopped**. // I submitted the first version. // I reported the cheaper one / as a **cost** experiment. // The lost tasks / are marked as **missing**. //
>
> What I learned: / before I spend more, / I ask **one** question. // **Can** this result change the decision? // If not, / I write down what I know, / and move on.

**5 chỗ khó:** *practice* /ˈpræk.tɪs/ · *infrastructure* /ˈɪn.frəˌstrʌk.tʃə/ · *submitted* /səbˈmɪt.ɪd/ · *repository* /rɪˈpɒz.ɪ.tər.i/ · *eighteen* (nhấn âm 2: eigh-**TEEN**, khác *eighty*). Âm cuối cần giữ: *tasks* /tɑːsks/, *counts*, *stopped* /stɒpt/, *compared* /kəmˈpeəd/, *marked* /mɑːkt/.

**Đọc số:** 0.219 = *zero point two one nine* · 209.3 M → 107.0 M = *two hundred and nine million to one hundred and seven million* · 3.229 → 2.632 = *three point two two nine to two point six three two* · 18 % = *eighteen percent* · 24 of 29 = *twenty-four of twenty-nine*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 2 phút theo khung Situation → choice → decision → learning.

### (c) Phỏng vấn hành vi (STAR) — mẫu học thuộc (\~90–120 giây)

Câu hỏi: *"Tell me about a time you had to make a decision without all the information."* Khung 5 phần: **Situation → Task → Action → Result → Learning**. Situation 1–2 câu, Task 1 câu, Action 3–4 câu (dùng "I"), Result 1–2 câu có số, Learning 1 câu.

> **Situation:** Last week I entered a public Kaggle benchmark with my own agent harness. My submitted run scored 0.219 across 29 engineering tasks.
>
> **Task:** I had built a cheaper version. I had to decide: keep testing it, or stop.
>
> **Action:** I tried the cheaper version on all 29 tasks. But the disk filled up and one image never built. So 13 tasks were lost to infrastructure. I compared only the 15 tasks both versions finished. Input tokens fell from 209 to 107 million. The score fell 18 percent, within the noise between repeat runs. And the rules said results had to come from the submitted harness. So another rerun could not change my entry.
>
> **Result:** I stopped and submitted the first version. I reported the cheaper one as a cost experiment. The lost tasks were marked as missing.
>
> **Learning:** before spending more, I ask whether the next result can change the decision. If it can't, I write down what I know and move on.

Câu follow-up nên chuẩn bị: *"What would you do differently?"* → answer: "I'd give the machine a much bigger disk from the start. I'd build and check every task image before the run. And I'd check free space before each task. The decision itself I'd keep. The rerun could not have changed my entry."; gợi ý: đĩa lớn hơn ngay từ đầu; build và kiểm mọi image trước khi chạy; kiểm chỗ trống trước mỗi bài; giữ nguyên quyết định dừng

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: quyết định và biết lúc dừng)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức; cần **rõ** và **liền mạch**.

**Part 1**

> **Q: Do you find it easy to make decisions?**
> Small ones, yes. For bigger ones, I like to have the facts first. But I've learnt something. Waiting for perfect information usually means deciding too late.
>
> **Q: Do you ask other people for advice before you decide?**
> Sometimes. I ask people who've done the same thing before. But in the end I make the call myself. I'm the one who has to live with it.

**Part 2** — cue card

*Describe a time when you decided to stop doing something. You should say what you were doing and why you decided to stop. Then say how you made the decision and how you felt afterwards.*

> I'd like to talk about a competition I took part in last week. It was an online engineering competition.
>
> I'd built an AI agent, and I was testing a cheaper version of it. Unfortunately, the computer I was renting ran out of space. Almost half of the test was lost, mostly because the disk filled up.
>
> I could have rented a bigger machine and tried again. But then I read the rules carefully. I realised that the new results couldn't change my final entry anyway. So I stopped and submitted what I had. I also wrote an honest report that said exactly what was missing.
>
> At first I felt a little disappointed. But by the evening I was relieved. I'd made the decision for a clear reason, rather than out of frustration.

**Part 3**

> **Q: Why do people find it hard to give up on a project?**
> I think it's mainly because of the effort they've already put in. People feel that stopping wastes that effort. But the effort is gone either way. The better question is whether more work will actually change the outcome.

**Từ/cụm band 7:** waiting for perfect information · make the call · live with it · took part in · ran out of space · couldn't change … anyway · out of frustration · the effort is gone either way.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (agree or disagree):* **It is often said that people should always finish what they start. To what extent do you agree or disagree?**

> Many people are taught as children to finish whatever they start. Persistence is admired, and giving up is often seen as a weakness. However, I largely disagree with this view. In my opinion, knowing when to stop is just as valuable as finishing.
>
> Admittedly, there are good reasons to finish what we begin. Many worthwhile goals only pay off after years of effort. Learning a language is one example. People who quit at the first difficulty rarely reach that point. In addition, finishing a task builds a reputation for reliability. Colleagues are more likely to trust someone who delivers what they promised. A half-finished project, on the other hand, may leave nothing useful behind.
>
> Nevertheless, continuing a project just because it has started can be costly. People often continue because of the time and money already spent. Yet that effort is gone whether they continue or not. This is often called the sunk cost trap. The only sensible question is whether further work can change the result. For example, an engineer testing a new design may lose part of the data. If a repeat test could not change the final decision, it is wiser to stop. She can then report honestly what is missing, and move on to the next task.
>
> In conclusion, finishing what we start is a useful habit, but not a rule. Before investing more, people should ask one question. Can the extra effort change the outcome? If it cannot, stopping is not a failure. It is a sensible decision, and it frees time for work that matters more.

**Vì sao band 7:**

- **Task Response:** trả lời thẳng "to what extent" ngay mở bài ("I largely disagree"), có nhượng bộ ở thân 1, giữ quan điểm tới kết bài.
- **Coherence:** *Admittedly / In addition / Nevertheless / For example / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *persistence is admired, worthwhile goals, pay off, a reputation for reliability, the effort is gone, frees time*.
- **Grammar:** bị động (*are taught, is admired, is often seen*), mệnh đề quan hệ (*someone who delivers what they promised*), câu điều kiện (*If a repeat test could not change …*).
- **Band 8:** thêm một ví dụ cụ thể cho thân 1 (giống ví dụ kỹ sư ở thân 2).
