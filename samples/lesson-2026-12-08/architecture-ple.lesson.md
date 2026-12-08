# Lesson 2026-12-08: architecture walkthrough of a token-saving agent harness

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| harness | khung chạy agent (nối model với tool và task) | The harness sits between the model and each task. |
| to walk someone through | trình bày từng bước cho ai | Let me walk you through the design. |
| leak | chỗ rò (tốn mà không thấy) | I found three leaks in the token budget. |
| hard cap | trần cứng (không vượt được) | Now the budget is a hard cap. |
| compaction | nén hội thoại (cắt bớt prompt) | Compaction cuts the prompt to a target in one pass. |
| to re-read | đọc lại | One in five tool calls re-read a file. |
| deliverable | sản phẩm phải nộp | The harness checks that the deliverable exists. |
| checkpoint | mốc kiểm tra | There are checkpoints at thirty, fifty and eighty percent. |
| reasoning effort | mức suy luận của model | Lower reasoning effort used fewer tokens. |
| points per million tokens | điểm trên mỗi triệu token | Points per million tokens doubled. |

### (b) Script thu âm (\~190 từ)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Today / I'd like to walk you through / the **design** of my agent harness. // It's for a Kaggle **engineering** benchmark. //
>
> The harness sits **between** the model / and each task. // It sends the conversation to the model / and runs the tools it asks for. // It also keeps a **budget**. //
>
> An earlier full run / finished **nineteen** tasks. // It used **two hundred and twenty-two million** input tokens. // When I read the logs, / I found **three** leaks. // First, / almost **one fifth** of the tokens / went to summary calls. // The budget **never counted** them. // Second, / compaction was set at **ninety thousand** tokens. // But prompts grew / past **two hundred thousand**. // Third, / **one in five** tool calls / re-read a file / it had **already** read. //
>
> So I changed **four** things. // Every call **counts**. // Compaction cuts to a **target** / in **one** pass. // The agent keeps a **notes** file, / and the harness shows it / every **twenty-five** calls. // And at **thirty**, **fifty** and **eighty** percent of the budget, / it checks one thing. // Does the deliverable **exist**? //
>
> On a five-task test, / input tokens fell by **twenty-seven** percent. // With lower reasoning effort, / points per million tokens / **doubled**.

**5 chỗ khó:** *harness* /ˈhɑː.nəs/ · *compaction* /kəmˈpæk.ʃən/ · *deliverable* /dɪˈlɪv.ər.ə.bəl/ · *thousand* /ˈθaʊ.zənd/ · *percent* /pəˈsent/ (nhấn âm 2). Âm cuối cần giữ: *counts* /kaʊnts/, *tasks*, *cuts*, *doubled* /ˈdʌb.əld/, *checks*.

**Đọc số:** 222,000,000 = *two hundred and twenty-two million* · 90,000 = *ninety thousand* · 27 % = *twenty-seven percent* · 0.0295 → 0.0605 = *zero point zero two nine five to zero point zero six zero five*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 60–90 giây.

### (c) Trình bày demo — trả lời mẫu (\~2 phút)

Câu hỏi: *"Can you walk us through the architecture of your agent harness?"* Khung 4 bước: **bối cảnh → kiến trúc → demo → bài học rút ra**. Mỗi bước 2–3 câu.

> **Context:** I'm building an agent for a public Kaggle benchmark of engineering tasks. Each task gives the agent documents and drawings. A judge grades the files it writes.
>
> **Architecture:** the harness is a small server. For every task, it runs a loop. Call the model, run the tools it asks for, and add the results. Around that loop, there are three guards. A token budget, compaction, and checks on the deliverable.
>
> **Demo:** here is the step log of one task. Every model call prints its input size. At ninety thousand tokens, compaction cuts the old tool results. It does it in one pass, down to about sixty thousand. At thirty percent of the budget, the harness asks: does the package exist yet? Here it doesn't, so the agent builds a first version now, not at the end.
>
> **Takeaway:** the fixes made the run cheaper, but not better on their own. The score per token only doubled when we also lowered the reasoning effort. So measure first, then change one thing at a time.

Câu follow-up nên chuẩn bị: *"How do you know the cheaper run isn't just worse?"* → answer: "I compared the same five tasks before and after. After the first fix, points per million tokens stayed the same. After the second, they doubled. One task moved a lot between runs, so I treat a single run as noisy."; gợi ý: so sánh trên cùng 5 task, trước và sau; nêu điểm trên mỗi triệu token sau từng lần sửa; nói rằng một lần chạy có nhiễu

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: lãng phí và tiết kiệm)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức; cần **rõ** và **liền mạch**.

**Part 1**

> **Q: Do you try to avoid wasting things?**
> I try to, especially food and electricity. I'm not perfect. But I've got into the habit of switching off anything I'm not using. And I only buy what I can finish in a week.
>
> **Q: Is it easy to save money where you live?**
> It depends on what you spend on. Day-to-day costs are fairly low, but small things add up quickly. So I check my spending once a week, rather than once a month.

**Part 2** — cue card

*Describe a time when you found a way to reduce waste. You should say what was wasted and how you noticed it. Then say what you changed and how you felt about the result.*

> I'd like to talk about a software project I worked on recently. I was running an AI agent on a set of engineering tasks. The cost was much higher than I expected.
>
> Instead of guessing, I went through the logs line by line. I noticed that a large share of the work was simply repeated. The agent kept reading the same files again and again. And some calls were never even counted.
>
> So I changed a few rules. Every call was counted, and the agent kept its own notes. The next test used about a quarter fewer resources. I felt relieved, but also a bit embarrassed that I hadn't measured it earlier.

**Part 3**

> **Q: Should companies or individuals be responsible for reducing waste?**
> I'd say both, but companies have more leverage. One change in a factory or a data centre saves a great deal. It can save more than thousands of people changing their habits. That said, individual choices push companies to change in the first place.

**Từ/cụm band 7:** got into the habit of · small things add up · went through the logs line by line · a large share of · about a quarter fewer · felt relieved · have more leverage · in the first place.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people think careful measurement is the best way to cut costs. Others believe that quick action matters more than careful measurement. Discuss both views and give your opinion.**

> Every organisation wants to spend less. Some people believe the first step is careful measurement. Others argue that acting quickly matters more. In my view, measurement should come first. However, it must not become an excuse for delay.
>
> Those who favour measurement have a strong case. Without data, people tend to cut the wrong things. A team may cut a cost that is easy to see, not the one that is large. As a result, it saves little and may even harm the work. For example, an engineer who reads the logs may find a large hidden cost. That cost may have been invisible because nobody ever counted it. No quick guess would have revealed it.
>
> On the other hand, measuring takes time and money as well. A detailed study can last longer than the problem itself. Meanwhile, the waste continues every day. Moreover, some savings are obvious and cost almost nothing to make. Switching off unused machines, for instance, needs no long report. Teams can also become so focused on numbers that they never decide anything.
>
> Personally, I believe the two approaches work best together. A quick, rough measurement is usually enough to find the largest leaks. After that, changes should be made one at a time. Each change should be measured again. A week of data is often enough to show whether it worked. That way, people know which change really helped.
>
> In conclusion, quick action saves time. However, careful measurement avoids costly mistakes. The best approach is to measure first, act quickly, and check the result.

**Vì sao band 7:**

- **Task Response:** nêu cả hai quan điểm, ý kiến riêng rõ ngay mở bài ("measurement should come first … it must not become an excuse for delay"), giữ tới kết bài.
- **Coherence:** *Those who favour / On the other hand / Moreover / Personally / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *have a strong case, an excuse for delay, the largest leaks, costly mistakes, so focused on numbers*.
- **Grammar:** mệnh đề quan hệ (*a cost that is easy to see*), bị động (*changes should be made*), *so … that*.
- **Band 8:** thêm một ví dụ cụ thể cho đoạn 3 (giống ví dụ ở đoạn 2).
