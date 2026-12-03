# Lesson 2026-12-04: mock interview and IELTS, from the post "Three process models, each tested against a closed-form answer"

### (a) Anki — 11 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| closed form | công thức tính ra đáp số chính xác | The plug-flow reactor has a closed form for its conversion. |
| exact answer | đáp số chính xác (tính tay) | The test compares the model with an exact answer. |
| property test | test kiểm một tính chất chung | A property test checks that moles are conserved. |
| to plant a bug | cố ý cài một lỗi | I planted one wrong formula at a time. |
| mutation testing | kiểm thử đột biến (sửa code xem test có bắt) | A mutation testing tool would generate hundreds of changes. |
| to conserve | bảo toàn | The wrong model still conserved moles. |
| to cancel out | triệt tiêu nhau | With equal inputs, the missing term cancelled out. |
| symmetric | đối xứng | A symmetric test case hid a bug. |
| edge case | trường hợp biên | Edge cases are where a single test is the whole guard. |
| true by construction | đúng theo cách dựng, nên không kiểm gì | A check that is true by construction tests nothing. |
| an oracle | nguồn đáp án đúng để so | For harder models I will need other oracles. |

### (b) Script thu âm (\~200 từ)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> I planted **five bugs** / in my process simulator, / one at a time. // Then I ran the tests / and watched **which ones** noticed. //
>
> The simulator has three small models. // A **stirred tank**, / a **plug-flow reactor**, / and a **flash drum**. // Each one is simple enough / to have an **exact answer** / worked out by hand. //
>
> First, / I swapped the two **reactor formulas**. // Every **property test** still passed. // The wrong model still **conserved** moles. // It still converted more / in a bigger tank. // Only the tests / that pin an **exact number**, / like **five-sixths**, / caught the swap. //
>
> Next, / I dropped one term / from the flash equation. // A test with **equal inputs** / still passed, / because the missing term / **cancelled out**. // The **unequal** case moved / from zero point **two** / to zero point three seven **five**. // That test **failed**. //
>
> Two more bugs / were caught by **one test each**, / both at **edge cases**. //
>
> My lesson: / a property describes a **family** of models. // An exact answer describes **one** of them. // And I now pick test inputs / that are **unequal** on purpose. //
>
> The limit is honest: / five bugs is a **small** sample, / and I chose them **myself**.

**5 chỗ khó:** *simulator* /ˈsɪm.jə.leɪ.tər/ · *reactor* /riˈæk.tər/ · *conserved* /kənˈsɜːvd/ · *equation* /ɪˈkweɪ.ʒən/ · *sixths* /sɪksθs/ (khó nhất: nói chậm "six-th-s"). Âm cuối cần giữ: plant**ed** /ˈplɑːn.tɪd/, swapp**ed** /swɒpt/, pass**ed** /pɑːst/, cancell**ed** /ˈkæn.səld/, model**s** /ˈmɒd.əlz/. Số: *0.375* đọc "zero point three seven five".

**3 bước:** đọc theo cả bài 2 lần, ngắt đúng chỗ `/` `//` → gấp script, kể lại 60–90 giây bằng lời mình → tự chấm ngữ pháp, từ và âm cuối.

### (c) Phỏng vấn thử — trả lời mẫu, học thuộc (\~90 giây)

Câu hỏi: *"How do you know your tests would actually catch a bug?"* Khung trả lời: **câu trả lời ngắn → cách làm → ví dụ có số → giới hạn**.

> **Short answer:** I test the tests. The simplest way is to plant a bug on purpose and see which tests fail.
>
> **Approach:** In my simulator I planted five bugs, one at a time, in three models. So every model now has at least one exact-value test. And I pick unequal inputs, so a missing term can't cancel out.
>
> **Example:** When I swapped the two reactor formulas, every property test still passed. The wrong model still conserved moles. Only the tests that compare with an exact, hand-worked answer failed.
>
> **Limit:** I chose those five bugs myself. A mutation testing tool would try changes I would not think of. That is my next step.

Câu follow-up nên chuẩn bị: *"Tell me about a time a test passed but the code was wrong."* → answer: "In my flash-drum model, I removed the feed composition from the main equation. One exact test still passed, so I worked out why. Its two feed fractions were equal. So the missing factor only scaled the equation. The unequal case moved from 0.2 to 0.375 and failed. Now I pick unequal inputs on purpose for every exact test. A test is only as strong as the case you feed it."; gợi ý: kể theo STAR — tình huống (bỏ thành phần feed khỏi phương trình flash) → việc cần làm (xem test có bắt không) → hành động (tìm vì sao một test vẫn qua) → kết quả (chọn đầu vào không bằng nhau) → bài học

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: con số và tính toán)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*although, so, because*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Did you enjoy maths at school?**
> Yes, I did, although not every part of it. I liked problems with a clear answer that I could check. But I found long proofs quite tiring. Later, at university, maths became much more useful, so I appreciated it more.
>
> **Q: Do you still do calculations by hand?**
> Only small ones, like splitting a bill. For anything serious I use a computer. But I usually estimate the answer first. Then I notice if a result looks strange.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when you checked an answer by working it out yourself. You should say: what the problem was, how you worked it out, what you found, and explain why it was worth doing.*

> I'd like to talk about a small experiment with a computer program. It simulates chemical equipment.
>
> The program had several automatic tests, and they all passed. So in theory everything was fine. But I wanted to know whether those tests would actually notice a mistake. So I deliberately broke one formula and ran them again.
>
> To my surprise, most of the general tests still passed. They checked things that are true for any reasonable model. So a wrong model could pass them too. The only tests that failed compared it with an answer worked out by hand. I had done those with pen and paper.
>
> What I found most interesting was one hand-worked test that passed anyway. Its inputs were perfectly symmetric, so the mistake cancelled itself out.
>
> It was worth doing because it changed how I write tests. Now I always include at least one exact answer. And I choose uneven numbers on purpose. It took an afternoon, but it showed me which checks I could really trust.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Should students still learn to calculate without a calculator?**
> I think so, at least for the basics. The point isn't speed; it's being able to tell when an answer is unreasonable. A student who can estimate will notice a misplaced decimal point. One who relies entirely on the machine probably won't.
>
> **Q: Do people trust numbers from computers too easily?**
> Quite often, yes. A number on a screen looks precise, even when the input behind it was wrong. I'd argue that we must check software independently. The more we rely on it, the more this matters.

**Từ/cụm band 7:** not every part of it · I appreciated it more · estimate the answer first · deliberately broke · in theory · cancelled itself out · uneven numbers on purpose · a misplaced decimal point · I'd argue that · check software independently.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (agree or disagree):* **Computers can now do calculations for us. Some people believe schools no longer need to teach calculation by hand. To what extent do you agree or disagree?**

> Computers now perform calculations faster and more accurately than any person. As a result, some argue that schools should stop teaching calculation by hand. This question matters more as software spreads into every job. I disagree with this view. Hand calculation remains essential, although schools can teach less of it.
>
> It is true that computers have changed what students need. In most jobs, nobody multiplies large numbers on paper. Calculators and spreadsheets already do this work in most offices. Spending months on long division may therefore waste time. That time could go to statistics or programming instead. Schools should clearly reduce the amount of mechanical practice.
>
> However, removing hand calculation completely would be a mistake. The main reason is checking. A person who can estimate a result will notice a strange answer from a computer. A wrong input, a misplaced decimal point or a faulty formula can all mislead. Each can produce a confident but wrong number. Without basic skills, students cannot recognise such errors. For example, an engineer who checks a load by hand can spot a typing error. Without that check, the error could reach a real building. Moreover, working through a calculation by hand builds understanding. A student who has done it once knows what the software is actually doing.
>
> In conclusion, computers should do most calculations. A quick estimate is often enough to check them. But students must still learn to do simple ones themselves. The aim is not to compete with machines. It is to keep the ability to judge whether their answers make sense.

**Vì sao band 7:**

- **Task Response:** quan điểm rõ ngay mở bài ("I disagree… although…"), giữ tới kết bài.
- **Coherence:** *It is true that / therefore / However / The main reason is / Moreover / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *mechanical practice, estimate, a misplaced decimal point, a faulty formula, recognise, judge*.
- **Grammar:** mệnh đề quan hệ (*A person who can estimate…*), câu có *therefore*, câu nhượng bộ (*although schools can teach less of it*).
- **Band 8:** thêm một câu phản biện mạnh hơn cho phía bên kia (ví dụ kỹ sư ở đoạn 3 là kiểu ví dụ cụ thể cần có).
