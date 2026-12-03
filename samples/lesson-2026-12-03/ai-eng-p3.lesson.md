# Lesson 2026-12-03: technical interview (LLM evaluation and cost), from the post "A format check next to the LLM judge"

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| rubric | bảng tiêu chí chấm | The judge scores only what its rubric names. |
| deterministic | cho cùng kết quả mỗi lần | A rule in code is deterministic. |
| to gate (a release) | chặn / cho qua một bản phát hành | The format check does not gate approval yet. |
| informational | chỉ để tham khảo, không chặn | For now the check is informational. |
| a blind spot | điểm mù | The missing ending was the judge's blind spot. |
| to calibrate | hiệu chỉnh, so với chuẩn | I calibrate the judge against human labels. |
| a regression | lỗi lùi (bản mới tệ hơn bản cũ) | The eval set catches regressions before release. |
| stop reason | lý do mô hình dừng (trường stop_reason) | The loop branches on the stop reason. |
| a prefix | phần đầu (của prompt) | Keep the prefix stable so caching works. |
| trade-off | sự đánh đổi | It is a trade-off between cost and coverage. |

### (b) Script thu âm (\~170 từ)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Here is a **mistake** / my evaluation pipeline missed. //
>
> I use an **LLM judge** / to score my posts / on five things. // They include **accuracy**, / **sources** / and **voice**. // In my first week, / it passed **five of five** posts. //
>
> Then I added a **format check** / in plain Python. // It found / that **all five** posts / ended **without** an open question. // My own writing rule / asked for one. //
>
> The judge never flagged it, / because the ending / was **not in its rubric**. // A judge scores / only what the rubric **names**. //
>
> So now I split the work. // If a check can be **counted**, / it lives in **code**. // Think of length, / or a question mark / in the last paragraph. // It costs nothing, / and it gives the **same answer** / every run. // I ask the model / only about **meaning**. //
>
> The limit is honest. // My rule sees a question mark, / not whether the question / is **open**.

**5 chỗ khó:** *rubric* /ˈruː.brɪk/ · *deterministic* /dɪˌtɜː.mɪˈnɪs.tɪk/ · *accuracy* /ˈæk.jə.rə.si/ · *flagged* /flæɡd/ · *meaning* /ˈmiː.nɪŋ/. Âm cuối: post**s** /pəʊsts/, pass**ed** /pɑːst/, add**ed** /ˈæd.ɪd/, name**s** /neɪmz/.

**2 bước:** đọc theo 2 lần, ngắt đúng chỗ `/` `//` → gấp script, kể lại 60–90 giây bằng lời mình.

### (c) Phỏng vấn kỹ thuật — trả lời mẫu (60–90 giây)

Câu hỏi: *"How do you evaluate an LLM feature before you ship it?"* Khung trả lời: **câu trả lời ngắn → cách làm → ví dụ có số → đánh đổi**.

> **Short answer:** I build a small evaluation set from real inputs first. The expected behaviour is written down for each one.
>
> **Approach:** Then I check in layers. Deterministic checks in code cover anything I can count. An LLM judge with a written rubric checks the meaning. A person checks the cases where an error would reach a user.
>
> **Example:** In my own pipeline, a one-line rule in code caught a problem. The judge had missed it in five of five posts. The ending was simply not in its rubric.
>
> **Trade-off:** The trade-off is coverage. Rules are cheap and stable. But they only see what you thought of in advance.

Câu follow-up nên chuẩn bị: *"How would you cut the cost of a chatbot that resends a long prompt every turn?"* → answer: "I would use prompt caching. I keep the tools and the system prompt as a stable prefix. Anything that changes, like a timestamp, goes after the cache breakpoint. Then I read the cache read tokens in the usage block to confirm hits. The trap is the cache lifetime. If calls are further apart than that, every call pays the higher write price. So for slow traffic, I choose the longer cache lifetime.";gợi ý: giữ tools và system prompt làm phần đầu cố định; phần thay đổi (timestamp) đặt sau cache breakpoint; đọc cache_read_input_tokens trong usage để xác nhận cache hit; lưu lượng thưa thì chọn thời gian sống (TTL) dài hơn

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: máy móc và độ tin cậy)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*because, but, without*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you trust the technology you use every day?**
> Mostly, yes, but I've learnt to check the important things. For example, I trust my phone's map for directions. But I'd double-check anything involving money or health.
>
> **Q: Has a piece of technology ever let you down?**
> Plenty of times. Usually it's something small, like an app that crashes at the worst moment. Those experiences taught me to keep a backup plan.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when you had to check someone else's work. You should say: what the work was, how you checked it, what you found, and how you felt about it.*

> I'd like to talk about a learning project I reviewed recently. Someone had built a system that answered questions from documents. The demo looked impressive.
>
> I didn't just watch the demo, though. I asked a few questions whose answers I already knew. Two of the answers were confidently wrong. We traced the problem to how the documents had been split into pieces.
>
> I felt a bit awkward pointing it out, because the builder was proud of the work. But they were grateful in the end, and the fixed version was much better.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Should people rely more on machines to make decisions?**
> For routine decisions, I think so. Machines are consistent and don't get tired. But some decisions affect people's lives. For those, a person should stay responsible. A machine can be confidently wrong without realising it.

**Từ/cụm band 7:** I've learnt to · let you down · keep a backup plan · confidently wrong · traced the problem to · felt a bit awkward · stay responsible · without realising it.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (~260 từ, 40 phút)

*Đề (discuss both views + opinion):* **Some people think computers and AI tools should check people's work. Others believe people must always check the work of machines. Discuss both views and give your own opinion.**

> More and more work is now checked by software rather than by people. Some argue that machines should review human work. Others insist that people must always review what machines produce. This question matters more as AI tools become common at work. In my view, each should check what it does best.
>
> Supporters of machine checking point to consistency. A program applies the same rule every time. It does not get tired at the end of a long day. It can also check thousands of documents in minutes. For example, a spelling checker or a format rule catches small errors. A busy editor would miss them. Using machines for such routine checks frees people for harder work. It also keeps checking cheap as the volume of work grows.
>
> On the other hand, machines can be confidently wrong. An AI system may produce an answer that looks perfect but contains a false fact. It rarely signals that it is unsure. For instance, a chatbot may quote a refund rule that does not exist. Moreover, some decisions affect someone's health, money or job. For those, a person must be accountable. A machine cannot take responsibility for a mistake. So a human reviewer is still needed wherever an error would reach real people.
>
> In conclusion, the real question is not who should do the checking. Rules that can be counted belong in software. Judgements about meaning and fairness should stay with people. Each side covers the blind spots of the other. Combining the two gives a check that is both fast and trustworthy.

**Dàn ý của bài (để học theo):**

- **Introduction:** nhắc lại đề bằng lời khác + nêu quan điểm: mỗi bên kiểm phần mình giỏi.
- **Body one:** máy kiểm việc của người: nhất quán, không mệt, nhanh; ví dụ trình kiểm chính tả, luật định dạng.
- **Body two:** người kiểm việc của máy: máy có thể sai mà rất tự tin; quyết định về sức khỏe, tiền, việc làm cần người chịu trách nhiệm.
- **Conclusion:** nhắc lại quan điểm: luật đếm được để cho phần mềm, phán đoán về ý nghĩa và sự công bằng để cho người.
- **Useful phrases:** *rather than* · *point to consistency* · *frees people for* · *confidently wrong* · *rarely signals that* · *be accountable* · *take responsibility for* · *both fast and trustworthy*.
