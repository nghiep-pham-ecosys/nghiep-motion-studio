# Lesson 2026-12-07: standup update on a benchmark run that hit its spend cap

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| spend cap | trần chi tiêu (tự dừng dịch vụ) | The spend cap paused the model API partway through the run. |
| to hit a limit | chạm giới hạn | The second run hit the limit at 5 a.m. |
| credits | tiền dùng thử miễn phí | New cloud accounts often come with free credits. |
| runaway task | tác vụ chạy mất kiểm soát | Three runaway tasks used most of the budget. |
| token budget | hạn mức token | I added a token budget for each task. |
| to misread an error | đọc nhầm lỗi | I almost misread the error as a bug in my code. |
| root cause | nguyên nhân gốc | The root cause was the cap, not the harness. |
| blocker | việc đang chặn | My only blocker is the new spend limit. |
| on track | đúng tiến độ | The writeup is still on track for the deadline. |
| to tear down | dỡ bỏ (máy, tài nguyên) | I tear the machine down after each run. |

### (b) Script thu âm (\~180 từ) — báo cáo tiến độ

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Here's my update / on the **Kaggle** engineering benchmark. //
>
> **Last week**, / I ran my agent / on all **twenty-nine** practice tasks. // It ran on a cloud machine. // The score was **zero point one seven**, / but the run was **not complete**. //
>
> The interesting part / was **why**. // Eleven tasks failed / in a few **seconds**, / and I first thought / my code was **broken**. // It wasn't. // The model API returned **"spend cap breached"**. // My own **budget limit** / had paused the service. //
>
> The **root cause** of the cost / was three **runaway tasks**. // Each one sent / **sixty to seventy million** tokens / and still scored **zero**. //
>
> So I added a **token budget** / for every task. // When a task uses it up, / the agent **stops** / and writes its summary. //
>
> **This week**, / I'll re-run the failed tasks / within the **free credits** that are left. // Then I'll **tear down** the machine. //
>
> **No blockers** right now. // The writeup is still **on track** / for the deadline.

**5 chỗ khó:** *benchmark* /ˈbentʃ.mɑːk/ · *breached* /briːtʃt/ · *runaway* /ˈrʌn.ə.weɪ/ · *credits* /ˈkred.ɪts/ · *twenty-nine* (nhấn "nine"). Âm cuối cần giữ: *tasks*, *paused*, *stops*.

**3 bước:** nghe/đọc theo cả bài 2 lần, ngắt đúng chỗ `/` `//` → gấp script, kể lại 60–90 giây theo khung Yesterday / Today / Blockers → tự chấm ngữ pháp, từ và âm cuối.

### (c) Standup thử — trả lời mẫu, học thuộc (\~90 giây)

Câu hỏi: *"It's Monday. Can you give us your update for the week?"* Khung 3 phần: **tuần trước → tuần này → việc đang chặn**. Mỗi phần 2–3 câu, có một con số.

> **Last week:** I ran my agent on all twenty-nine practice tasks. The run hit my spend cap, so eleven tasks failed in seconds. I almost misread the error as a bug in my code.
>
> **This week:** I added a token budget for each task. Now I'll re-run the failed tasks within the free credits that are left. Then I'll tear down the machine.
>
> **Blockers:** none right now. My next update will have the scores of the re-run.

Câu follow-up nên chuẩn bị: *"What exactly does the token budget do?"* → answer: "It counts the input tokens over the whole task. When a task goes past the budget, the agent stops. Then it writes its summary, so the work so far is not lost."; gợi ý: nói nó đếm gì (token đầu vào của cả bài); nói chuyện gì xảy ra khi vượt (agent dừng); nói vì sao có ích (vẫn viết tóm tắt, không mất việc đã làm)

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: tiền, ngân sách và kế hoạch)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*although, so, because, unless*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you usually keep a budget?**
> Yes, a rough one. I don't track every coffee, but I know what I can spend each month. It saves me from nasty surprises at the end of the month.
>
> **Q: Do you prefer to plan ahead or decide at the last minute?**
> I'm mostly a planner, especially at work. That said, I leave some room for change. Plans rarely survive the first week unchanged.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when something cost more than you expected. You should say: what it was, how you found out, what you did, and what you learned.*

> I'd like to talk about a computer experiment I ran recently. I was testing a program on a rented cloud machine.
>
> I had set a spending limit, which I thought was generous. So I started the run and went to bed.
>
> The next morning, part of the run had failed. At first I assumed my code was broken. But then I read the error carefully. It said the spending limit had been reached.
>
> It turned out that a few tasks had simply kept going. They used far more than their fair share and produced nothing useful.
>
> So I added a limit for each task, not just one for the whole run. When a task reaches it, the program stops and writes down what it has.
>
> What I learned is that one big limit only tells you when it is too late. Smaller limits tell you where the money is going.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Why do people often underestimate costs?**
> Mainly because we picture the normal case, not the worst one. We plan for things going smoothly. In reality, a few problems usually take most of the time and money. So a sensible budget leaves a margin for the unexpected.
>
> **Q: Should companies limit how much staff can spend on tools?**
> To some extent, yes. A clear limit protects the company from a single costly mistake. However, if the limits are too strict, people waste time asking for permission. I'd argue that limits work best when they come with good visibility. Then people can see what they spend as they go.

**Từ/cụm band 7:** saves me from nasty surprises · leave some room for change · I thought was generous · it turned out that · their fair share · only tells you when it is too late · leaves a margin for the unexpected · to some extent · I'd argue that · as they go.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people think budgets and deadlines help people work more efficiently. Others think such limits reduce creativity. Discuss both views and give your opinion.**

> Most projects today run under fixed budgets and deadlines. Some people believe that such limits make work more efficient. Others argue that they discourage creative thinking. In my view, limits are useful, provided that they are set with care.
>
> Those who favour strict limits have a strong case. A fixed budget forces people to decide what really matters. Without one, a project can grow quietly until it costs far more than planned. Deadlines work in a similar way. A team with no end date tends to polish details that few users notice. For example, a team with a two-week deadline ships its best features first.
>
> On the other hand, limits can harm creative work. New ideas often need time to fail before they succeed. If every hour must be justified, people choose safe ideas over original ones. The result is often a safe but forgettable product. A designer who fears missing a deadline will rarely try an untested approach. Moreover, a budget that is far too tight can waste money. People spend effort working around it instead of doing the job.
>
> Personally, I believe the solution lies in how limits are designed. A good limit is small enough to catch problems early. However, it should also be generous enough to allow some experiments. Limits should also be reviewed, since a project rarely goes exactly as planned.
>
> In conclusion, strict limits improve focus and protect resources. But they can discourage new ideas. The best approach is to set clear but reasonable limits. Then adjust them as the work develops.

**Vì sao band 7:**

- **Task Response:** nêu cả hai quan điểm, ý kiến riêng rõ ngay mở bài ("limits are useful, provided that they are set with care"), giữ tới kết bài.
- **Coherence:** *Those who favour / On the other hand / Moreover / Personally / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *have a strong case, keep polishing details, an untested approach, working around it, adjust them*.
- **Grammar:** câu điều kiện (*If every hour must be justified…*), mệnh đề quan hệ (*details that few users notice*), *provided that*.
- **Band 8:** thêm một ví dụ cụ thể cho đoạn 3 (giống ví dụ đội phần mềm ở đoạn 2).
