# Lesson 2026-12-11: mock interview and IELTS, from the post "Check an agent's cost cap before the call"

Listening for this lesson (not part of the video): Practical AI episode 381, "Building Human-Centered AI", minutes
15–30, https://practicalai.show/381 (transcript: https://practicalai.show/381/transcript).

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| cost cap | trần chi phí cho một lượt chạy | The agent stops when the next call could pass the cost cap. |
| stop condition | điều kiện dừng | The loop has three stop conditions. |
| turn limit | giới hạn số lượt | A turn limit stops an agent that never finishes. |
| output ceiling | mức trần tiền output của một lần gọi | The output ceiling is max tokens times the output price. |
| a lower bound | cận dưới (thực tế có thể cao hơn) | The check is a lower bound, because it leaves the input out. |
| to tighten (a check) | làm cho phép kiểm chặt hơn | Counting input tokens first would tighten the check. |
| a fake HTTP client | client HTTP giả dùng trong test | My publisher passed three tests with a fake HTTP client. |
| unverified | chưa kiểm chứng | The pull request listed what was still unverified. |
| the live record | bản ghi từ lần chạy thật | Then the live record answered the question. |
| to refuse | từ chối (request bị từ chối) | Both first comments were refused. |

### (b) Script thu âm (\~190 từ)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> An AI agent / calls the model **again and again** / until the job is done. // Each call **costs** a little money. //
>
> It is **tempting** / to check the total / **after** each call. // But when that check fires, / the call that **broke** the cap / is already **paid for**. //
>
> In my Claude course, / the agent loop has **three** stop conditions. // The model's **stop reason**, / a **turn limit**, / and a **cost cap**. // And it checks the cap / **before** each call. //
>
> The rule is simple. // Take the money spent so far, / and add the **output ceiling** / of the next call. // If that passes the cap, / **stop**. // The ceiling is **max tokens** / times the **output price**. //
>
> Here is a **toy** run / with a very small cap, / just **four** thousandths of a dollar. // Checking after / made **five** calls / and went **over**. // Checking before / made **four** calls / and stopped **just under** the cap. //
>
> It is only a **lower bound**. // The check leaves the **input** out, / and the input **grows** every turn. // Counting input tokens first / would **tighten** it. //
>
> My lesson: / max tokens turns cost / into a number you **know** / before the call. // So that is **where** / I check the cap.

**5 chỗ khó:** *ceiling* /ˈsiː.lɪŋ/ (không đọc "cây-linh") · *conditions* /kənˈdɪʃ.ənz/ · *lower bound* /ˈləʊ.ə baʊnd/ · *already* /ɔːlˈred.i/ · *tighten* /ˈtaɪ.tən/ (âm "gh" câm). Âm cuối cần giữ: check**ed** /tʃekt/, stopp**ed** /stɒpt/, pass**es** /ˈpɑː.sɪz/, grow**s** /ɡrəʊz/, call**s** /kɔːlz/, token**s** /ˈtəʊ.kənz/.

**3 bước:** đọc theo cả bài 2 lần, ngắt đúng chỗ `/` `//` → gấp script, kể lại 60–90 giây bằng lời mình → tự chấm ngữ pháp, từ và âm cuối.

### (c) Phỏng vấn thử — trả lời mẫu, học thuộc (\~90 giây)

Câu hỏi: *"How would you stop an agent from spending too much?"* Khung trả lời: **câu trả lời ngắn → cách làm → ví dụ có số → giới hạn**.

> **Short answer:** I check the cost cap before each call, not after.
>
> **Approach:** If you check after a call, the call that broke the cap is already paid for. But max tokens gives every call a known output ceiling. Before each call, I add that ceiling to the money spent. If the sum passes the cap, the agent stops.
>
> **Example:** With Haiku 5.5, output costs fifty cents per million tokens. That price is for prompts up to a hundred thousand tokens. So a 1024-token call has a ceiling of about half a thousandth of a dollar. In a toy run with a tiny cap, the after-check made five calls and went over. The before-check made four and stayed under.
>
> **Limit:** It is only a lower bound, because it leaves the input out. Counting input tokens first would tighten it.

Câu follow-up nên chuẩn bị: *"Why not just set a turn limit?"* → answer: "A turn limit counts calls, not money. The input grows every turn, because the history goes back in. So the same number of turns can cost very different amounts. I keep the turn limit, because it stops a loop that never ends. But the cost cap is what protects the budget."; gợi ý: số lượt không nói được tiền; input lớn dần mỗi lượt vì lịch sử được gửi lại; cùng số lượt mà chi phí khác nhau; vẫn giữ giới hạn lượt để chặn vòng lặp không dừng

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: kế hoạch và thực tế)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*because, once, so*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you usually plan how much you will spend?**
> For bigger things, yes. I set a rough limit before I start. Once you're in a shop, it's easy to justify one more item.
>
> **Q: Do you prefer to try new things or read about them first?**
> I usually read a little first, but not too much. The first real try teaches me more than an hour of reading.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when something did not work as you expected. It was the first time you used it for real. You should say what it was and how you had prepared it. Then say what went wrong, and explain what you learned from it.*

> I'd like to talk about a small program that publishes my articles online.
>
> One week I tried a new format: a document that readers could page through. I could only test it against a fake version of the website. All the tests passed. Still, I made a short list of things the fake could not prove.
>
> When it ran for real, the posts appeared perfectly. But an automatic comment with a link was refused both times. That exact step was on my list of untested items.
>
> What I learned is that passing tests is not the same as working. The list of unknowns turned out to be the most useful thing I wrote. I still haven't found the cause, but I knew at once where to look.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Why do projects often cost more than planned?**
> Mainly because people plan for the normal case. They forget that costs grow as the work goes on. That's why I'd argue a limit only helps if you check it before the next expense.
>
> **Q: Should companies test products more before they launch them?**
> To some extent, yes, but lab tests have a ceiling. Some problems only appear with real users. So I'd test what you can, and state clearly what you haven't tested. Then I'd watch those points closely after launch.

**Từ/cụm band 7:** set a rough limit · justify one more item · turned out to be · passing tests is not the same as working · costs grow as the work goes on · have a ceiling.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people think new products should be tested thoroughly before release. Others think that only real use by customers can show whether a product works. Discuss both views and give your own opinion.**

> Before a new product reaches the market, someone must decide if it is ready. Some people believe careful testing should come first. Others argue that only real customers reveal real problems. In my view, both are needed, but testing must be honest about its limits.
>
> Supporters of thorough testing have strong arguments. A faulty product can harm users and damage a brand. Testing in a controlled setting is cheaper than fixing problems later. It also lets engineers repeat the same check many times. For safety-critical goods, such as medicines or cars, this step is essential.
>
> On the other hand, every test is a simplified copy of reality. A test can only check what its designers thought of. Real customers use products in unexpected ways and in unusual conditions. For example, a phone app may work well in the office but fail on a slow network. As a result, some faults appear after launch, however careful the testing was. This is why many software companies release new features to a small group first.
>
> In my opinion, the best approach combines the two. Companies should test everything they reasonably can. Then they should write down what their tests could not prove. Those points deserve the closest attention in the first weeks of real use. This way, early customers are not used as unpaid testers. Yet the company still learns from reality.
>
> In conclusion, early testing and learning from real use are not opposites. Testing finds the problems we can imagine. A clear list of what remains unverified connects them.

**Vì sao band 7:**

- **Task Response:** bàn đủ hai phía, quan điểm rõ ngay mở bài ("both are needed, but…") và giữ tới kết bài.
- **Coherence:** *Supporters of… / It also / On the other hand / For example / As a result / In my opinion / Then / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *faulty, controlled setting, safety-critical, simplified copy of reality, unpaid testers, unverified*.
- **Grammar:** mệnh đề nhượng bộ (*however careful the testing was*), bị động (*are not used as*), mệnh đề quan hệ rút gọn.
- **Band 8:** thay ví dụ chung ở đoạn 3 bằng một sản phẩm thật bị lỗi sau khi ra mắt (có nguồn), và nối hai phía chặt hơn ở kết bài.
