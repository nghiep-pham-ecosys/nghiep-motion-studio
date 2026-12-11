# Lesson 2026-12-13: the four layers of an agent-ready simulation library

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a tool runner | lớp chạy tool (kiểm đối số rồi gọi phép tính) | The tool runner checks the arguments, then calls the operation. |
| to raise (an exception) | ném lỗi | The runner never raises for a bad call. |
| a structured error | lỗi có cấu trúc (loại lỗi + đường dẫn trường) | A bad call comes back as a structured error. |
| an evaluation case | ca đánh giá | Twenty-five evaluation cases have expected values. |
| a tolerance | sai số cho phép | Each case has its source and its tolerance. |
| to wrap | bọc (một lớp ngoài) | The MCP server wraps the same runner. |
| a pass | một lượt lặp | Wegstein needed three passes; plain substitution needed twelve. |
| to listen on (an address) | nhận kết nối trên một địa chỉ | The demo listens on the local address only. |
| a strict build | build nghiêm (cảnh báo cũng là lỗi) | The docs site is built in strict mode. |
| to overflow | tràn số | A huge integer used to overflow; now it is invalid input. |

### (b) Script thu âm (\~160 từ) — trình bày kiến trúc

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Today, / I'll walk you through / the **agent layer** / of my simulation library. // It's open source, / and it has **four** layers. //
>
> At the bottom / are the **unit operations**, / like reactors / and a flash drum. // Each operation is a tool / with a **JSON Schema**. // The agent sees **ten** tools. //
>
> Above them / is the **tool runner**. // It checks the arguments / against the schema, / and runs the operation. // Then it returns **plain JSON**. // It **never** raises. // A bad call comes back / as one of **four** error types. //
>
> The third layer / is the **MCP server**. // It wraps the **same** runner, / so any MCP client / can list and call / every tool. //
>
> On top, / there's a small **web demo** / and a **docs** site. // The demo solves a flowsheet / with a **recycle** loop. // With the default values, / **Wegstein** converges / in **three** passes. // Plain substitution / needs **twelve**. //
>
> How do I know / the numbers are **right**? // **Twenty-five** evaluation cases, / each with a source / and a tolerance. // All twenty-five **pass**, / with **no** model call.

**5 chỗ khó:** *architecture* /ˈɑː.kɪ.tek.tʃə/ · *integer* /ˈɪn.tɪ.dʒə/ · *tolerance* /ˈtɒl.ər.əns/ · *convergence* /kənˈvɜː.dʒəns/ (nhấn âm 2) · *wraps* /ræps/ (w câm). Âm cuối cần giữ: *layers* /ˈleɪ.əz/, *checks* /tʃeks/, *returns* /rɪˈtɜːnz/, *raises* /ˈreɪ.zɪz/, *passes* /ˈpɑː.sɪz/, *cases* /ˈkeɪ.sɪz/.

**Đọc số:** 10 tools = *ten tools* · 3 vs 12 = *three passes against twelve* · 25/25 = *twenty-five out of twenty-five* · 127.0.0.1 = *one two seven dot zero dot zero dot one* · port 7860 = *port seventy-eight sixty*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 2 phút theo khung bốn lớp, từ dưới lên: unit operations → runner → MCP server → demo và docs, rồi một câu "how I know it's right" → tự chấm ngữ pháp, từ và âm cuối.

### (c) Trình bày demo — trả lời mẫu (\~2 phút)

Câu hỏi: *"Can you walk us through the architecture of your library's agent layer?"* Khung 4 bước: **bối cảnh → kiến trúc → demo → bài học rút ra**. Mỗi bước 2–3 câu.

> **Context:** process-sim-lab is a small Python library for chemical process simulation. It was built for agents from the start. Every model states its equations and its source.
>
> **Architecture:** there are four layers. Unit operations at the bottom, each with a JSON Schema. A tool runner that validates the call and never raises. A bad call comes back as a structured error, with the path of the bad field. An MCP server that wraps the same runner. And a local web demo, plus a docs site, on top.
>
> **Demo:** I open the demo on my own machine. It's a form around a flowsheet with a recycle loop. I press Solve and get three tables. With the default values, the drum is zero point two oh six metres across. That matches the hand calculation in the docs. Last, I show a bad call in Python. A heat exchanger with a negative coefficient comes back as invalid input.
>
> **Takeaway:** the whole agent layer is tested without an agent. The honest limit: I haven't measured yet how well a model uses these tools.

Câu follow-up nên chuẩn bị: *"Why doesn't the runner just raise an exception?"* → answer: "Because an exception may never reach the model. A structured error names the bad field, so the model can read it and fix it. It also lets me count error types. That shows where calls go wrong."; gợi ý: exception có thể không tới được model; lỗi có cấu trúc nêu đúng trường sai để model đọc và sửa; đếm được loại lỗi, biết lời gọi hỏng ở đâu

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: giải thích và chia sẻ thứ mình làm ra)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*although, so, because, unless*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you enjoy explaining things to other people?**
> Yes, I do, as long as they're interested. I like finding a simple picture for a hard idea. If I can't explain something simply, I don't understand it well yet.
>
> **Q: Do you prefer learning from videos or from written guides?**
> It depends on the topic. For a quick overview, I like a short video. But when I need to do something step by step, a written guide is easier to follow.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe something you built that helps other people learn. You should say what it is and how it works. Then say how you checked it, and explain why you are proud of it.*

> I'd like to talk about a small web page I built for my own simulation library.
>
> The library calculates parts of a chemical plant, like a reactor and a drum. Normally you need to write code to use it. The web page removes that step.
>
> You fill in a form, press one button, and get three tables.
>
> To check it, I compared the answer with a calculation by hand. The numbers matched. I also keep twenty-five fixed test cases, and every one of them passes.
>
> I'm proud of it because it turns something abstract into something people can try. Still, I'm honest about its limits. It runs only on your own machine, and it's a teaching tool, not a service.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Why is it important to explain technical work clearly?**
> Because most decisions are made by people who didn't build the thing. If they can't follow the explanation, they either trust it blindly or reject it. Neither is good. A clear explanation with one or two numbers lets them judge for themselves.
>
> **Q: Should tools that many people rely on be open source?**
> In many cases, yes. Open code lets others find mistakes and learn from it. However, open source isn't free to maintain. So I'd say it works best when there's a clear owner behind it.

**Từ/cụm band 7:** as long as · a simple picture for a hard idea · it depends on the topic · step by step · removes that step · something abstract · honest about its limits · trust it blindly · judge for themselves · a clear owner behind it.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people think that software should be tested thoroughly before anyone uses it. Others believe it is better to release it early and fix problems later. Discuss both views and give your own opinion.**

> Software is now part of almost everything we do. People disagree about when a program is ready to be used. In my view, early release is useful, but only once the core is tested.
>
> Those who favour early release make a fair point. Real users find problems that no test plan predicts. A team that waits for perfection may spend months on features nobody wants. Releasing early brings feedback while changes are still cheap. For a small team, this can decide whether a product survives. Many popular apps improved fast because early users said what was missing.
>
> On the other hand, some software cannot afford to be wrong. A banking system or a medical device can harm people if it fails. In such cases, a bug found by a user is not feedback; it is damage. Careful testing also builds trust. Once users lose trust in a product, they rarely come back.
>
> In my opinion, the answer depends on what a failure would cost. Parts that handle important data should be tested before anyone relies on them. Less critical parts, like a screen layout, can be released early. They can be improved later. The key is to know which part is which. Teams should also tell users honestly what has not been tested yet.
>
> In conclusion, both views have merit. Both sides want the same thing: software that people can rely on. Early release speeds up learning, while thorough testing prevents serious harm. The wisest teams test what matters most first. Then they release the rest step by step.

**Vì sao band 7:**

- **Task Response:** bàn đủ hai phía, quan điểm rõ ngay mở bài ("early release is useful, but only once the core is tested") và giữ tới kết bài.
- **Coherence:** *Those who favour… / On the other hand / In such cases / In my opinion / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *make a fair point, cannot afford to be wrong, builds trust, rarely come back, have merit, step by step*.
- **Grammar:** câu điều kiện (*if it fails*), mệnh đề quan hệ (*Parts that handle important data…*), đối lập (*while thorough testing prevents…*).
- **Band 8:** thêm một ví dụ thật có nguồn ở đoạn 3, và nói rõ hơn cách quyết định phần nào "quan trọng" ở đoạn 4.
