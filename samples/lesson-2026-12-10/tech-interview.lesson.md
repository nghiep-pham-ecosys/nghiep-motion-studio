# Lesson 2026-12-10: technical interview on tool schemas, units and MCP tool errors

Listening for this lesson (not part of the video): Practical AI episode 381, "Building Human-Centered AI", minutes
0–15, https://practicalai.show/381 (transcript: https://practicalai.show/381/transcript; both links checked on
2026-12-09).

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a schema | lược đồ, khuôn mô tả dữ liệu | Each tool has its own JSON Schema. |
| to validate | kiểm tra hợp lệ | The server validates every call before it runs. |
| a unit slip | nhầm đơn vị | A unit slip passes every range check. |
| to slip through | lọt qua (không bị bắt) | A flow in litres per second slipped through. |
| a field path | đường dẫn tới trường bị sai | The error names the field path, $.volume. |
| a protocol error | lỗi giao thức (tầng JSON-RPC) | An unknown tool is a protocol error. |
| to self-correct | tự sửa | The model can read the error and self-correct. |
| to converge | hội tụ | The recycle loop did not converge. |
| a fake (client) | bản giả dùng trong test | Three tests passed against a fake HTTP client. |
| least privilege | quyền tối thiểu | The task role follows least privilege. |

### (b) Script thu âm (\~190 từ, 2 phút)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> When I give a language model **tools**, / I worry about **two** things. // Can the tool **catch** a bad call? // And can the model **see** the error / and fix it? //
>
> My small process simulation library / has **nine** tools, / each with a **JSON Schema**. //
>
> Here is the **first** lesson. // I called the reactor tool. // The flow was **zero point zero zero four** / cubic metres per second. // Conversion: **zero point eight three**. // Then I typed the flow as **four**, / meaning **litres** per second. // The validator **accepted** it. // The conversion dropped / to **zero point zero zero five**, / and **nothing** failed. //
>
> A schema checks **type** / and **range**. // It cannot check the **unit**. // So every field description / now states its unit. //
>
> The **second** lesson / is about **errors**. // An **unknown** tool / is a **protocol** error. // Its code is **minus thirty-two thousand six hundred and two**. // But **bad input** / is a normal **result**, / with **isError** set to true. // So is a loop / that does not **converge**. // So the model can **read** it / and correct the call. //
>
> My evaluation set grew / from **eleven** to **twenty-five** cases. // **Five** of them expect an **error**, / and all twenty-five **pass**. //
>
> The honest limit: / I have **not** tested a model yet. // Does it read the units? // Does it recover from the errors? // That is the **next** experiment.

**5 chỗ khó:** *schema* /ˈskiː.mə/ · *validator* /ˈvæl.ɪ.deɪ.tə/ · *protocol* /ˈprəʊ.tə.kɒl/ · *converge* /kənˈvɜːdʒ/ (nhấn âm 2) · *litres* /ˈliː.təz/. Âm cuối cần giữ: *tools* /tuːlz/, *accepted* /əkˈsep.tɪd/, *typed* /taɪpt/, *dropped* /drɒpt/, *failed* /feɪld/, *cases* /ˈkeɪ.sɪz/.

**Đọc số:** 0.004 m³/s = *zero point zero zero four cubic metres per second* · 0.83 = *zero point eight three* · 0.005 = *zero point zero zero five* · −32602 = *minus thirty-two thousand six hundred and two* · 11 → 25 = *from eleven to twenty-five*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 2 phút theo khung hai câu hỏi → bài học 1 (đơn vị) → bài học 2 (lỗi) → giới hạn.

### (c) Phỏng vấn kỹ thuật — trả lời mẫu (60–90 giây)

Câu hỏi: *"How do you design tool schemas for an LLM agent?"* Khung trả lời: **short answer → approach → example → limit**.

> **Short answer:** I treat the schema as a contract the model reads, not only a check.
>
> **Approach:** Each tool gets a JSON Schema with types and ranges. Every property description states its unit. For a flow, it says "cubic metres per second, greater than zero". The validator returns the path of each bad field, so the error is useful.
>
> **Example:** In my simulation library, a negative volume was rejected at once. But it accepted a flow of 4, meant in litres per second. The conversion fell from 0.83 to 0.005, with no error. I also test the tools without the model first. Ten fixed cases, each tied to a hand-checked test, pass with no LLM call.
>
> **Limit:** A schema checks type and range, not the unit. And I have not yet tested whether a model reads the descriptions.

Câu follow-up nên chuẩn bị: *"How would you test whether the model reads the units?"* → answer: "I'd give the model the same task twice. The first time, the unit is only in the description. The second time, there is no unit at all. Then I'd count how often it sends a value in the wrong unit. I'd also add plausibility bounds. Then a flow a thousand times too small fails loudly."; gợi ý: cùng một bài, hai lần: đơn vị chỉ nằm trong mô tả / không có đơn vị; đếm số lần gửi sai đơn vị; thêm giới hạn hợp lý để giá trị nhỏ gấp nghìn lần bị báo lỗi

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: kiểm tra và sai sót nhỏ)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức; cần **rõ** và **liền mạch**.

**Part 1**

> **Q: Do you usually check your work twice?**
> For anything important, yes. I don't check every line by hand, though. I'd rather write a small test that checks it for me, every time.
>
> **Q: Have you ever made a mistake with units or measurements?**
> Yes, and it's an easy mistake to make. You type the right number in the wrong unit. Everything looks fine, but the answer is completely wrong.

**Part 2** — cue card

*Describe a time when a small mistake could have caused a big problem. You should say what the mistake was and how you found it. Then say what you changed afterwards.*

> I'd like to talk about a small test I ran recently. I was adding tools to a simulation program. An AI model would call them.
>
> To see what could go wrong, I typed a flow as four. I meant litres per second, but the program expected cubic metres per second. It accepted the number without a complaint. Four is a perfectly valid positive number, after all.
>
> The result changed completely, from more than eighty percent to under one percent. And nothing failed. No error, no warning.
>
> What I changed afterwards was simple. Every field now says its unit in plain words. I also realised that a check can only catch what it was built to see.

**Part 3**

> **Q: Why do people sometimes trust computers too much?**
> I think it's because computers rarely complain. When a program gives a clean answer, we assume it must be right. But a program only checks what someone told it to check. So the quiet errors are often the most dangerous ones.

**Từ/cụm band 7:** I'd rather · an easy mistake to make · without a complaint · after all · in plain words · built to see · the quiet errors.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~250 từ, 40 phút)

*Đề (agree or disagree):* **Some say automatic checks can now replace human review of technical work. To what extent do you agree or disagree?**

> Software now checks much of our technical work. Programs test code, validate data and flag errors in seconds. Some people therefore argue that human review is no longer needed. I agree that automatic checks are essential. But I do not believe they can replace people.
>
> Admittedly, automatic checks have clear strengths. They are fast, cheap and consistent. A test written once can run thousands of times, and it never gets tired. In addition, a good check explains what is wrong. It can point to the exact field that failed, so the error is easy to fix.
>
> Nevertheless, a check only sees what its author expected. A data validator, for example, can confirm that a number is positive. It cannot tell whether the number was typed in the wrong unit. Similarly, a test that uses a fake server may pass every time. Yet the real service can still refuse a request that the fake always accepted. In both cases, the checks pass and the problem stays hidden. This matters. A wrong number that looks normal can travel far before anyone notices.
>
> For this reason, the best approach combines the two. Engineers should automate everything that can be counted. They should also write down what their tests cannot see. Then they should check those points by hand, or in real use.
>
> In conclusion, automatic checks are a powerful tool. But they do not replace human judgement. They answer the questions we think to ask. People are still needed for the questions nobody has asked yet.

**Vì sao band 7:**

- **Task Response:** trả lời thẳng "to what extent" ngay mở bài ("I agree that ... but I do not believe ..."), có nhượng bộ ở thân 1, giữ quan điểm tới kết bài.
- **Coherence:** *Admittedly / In addition / Nevertheless / Similarly / For this reason / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *flag errors, consistent, point to the exact field, stays hidden, human judgement*.
- **Grammar:** bị động (*can be counted*, *are still needed*), mệnh đề quan hệ (*a test that uses a fake server*, *a request that the fake always accepted*), câu ghép với *so / but / yet*.
- **Band 8:** thêm một ví dụ đời thường, ngoài kỹ thuật, cho thân 1 (ví dụ máy tính tiền tự kiểm tổng).
