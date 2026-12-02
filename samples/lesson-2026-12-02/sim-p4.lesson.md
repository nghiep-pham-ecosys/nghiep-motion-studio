# Lesson 2026-12-02: behavioural interview (STAR), from the post "A valid range is not a promise of accuracy"

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| vapour pressure | áp suất hơi | I added vapour pressure to my simulator. |
| fit / fitted constants | bộ hằng số khớp từ dữ liệu | Each fit has three constants. |
| valid range | khoảng nhiệt độ hợp lệ | The code raises an error outside the valid range. |
| reference equation | phương trình chuẩn | IAPWS-IF97 is the reference equation for water. |
| to tell (them) apart | phân biệt được | Only reference data tells them apart. |
| to drift | trôi dần, lệch dần | The error drifts to 0.47 kelvin at 373 kelvin. |
| guard | một lớp chặn / kiểm tra | A test adds a second guard. |
| out of scope | ngoài phạm vi | Water was out of scope for that test. |
| to own a mistake | nhận lỗi, chịu trách nhiệm | I owned it and added a test. |
| takeaway | điều rút ra | My takeaway is simple. |

### (b) Script thu âm (\~170 từ)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Two weeks ago / I added **vapour pressure** / to my small process simulator in Python. // It uses the **Antoine** equation / with constants from the **NIST** WebBook. //
>
> Every fit / comes with a **temperature range**. // My code **refuses** / to use a fit outside it. // I felt safe. //
>
> Then I checked **two fits for water** / against **IAPWS-IF97**, / the reference equation. // Both fits end at **three hundred and seventy-three kelvin**. // The first one / is about **zero point zero two five** kelvin high. // The second one / is **zero point four seven** kelvin high / at the same point. // And it is **still inside** its valid range. //
>
> My range check / accepted **both**. // Only reference data / could tell them **apart**. //
>
> So here is my takeaway. // A valid range says **where** a fit may be used, / not **how good** it is there. // Now I test every fit / against a **reference value** / inside its range.

**5 chỗ khó:** *vapour* /ˈveɪ.pə/ · *equation* /ɪˈkweɪ.ʒən/ · *reference* /ˈref.ər.əns/ · *accuracy* /ˈæk.jə.rə.si/ · *kelvin* /ˈkel.vɪn/. Âm cuối: fit**s** /fɪts/, add**ed** /ˈæd.ɪd/, check**ed** /tʃekt/, accept**ed** /əkˈsep.tɪd/, refuse**s** /rɪˈfjuː.zɪz/.

**Đọc số:** 0.47 K = *zero point four seven kelvin* · 0.025 K = *zero point zero two five kelvin* · 373 K = *three hundred and seventy-three kelvin* · IAPWS-IF97 = *I-A-P-W-S, I-F ninety-seven*.

**3 bước:**

1. Đọc theo cả bài 2 lần, ngắt đúng chỗ `/` `//`.
2. Gấp script, kể lại 60–90 giây bằng lời mình (phần quan trọng nhất).

### (c) Phỏng vấn hành vi (STAR) — mẫu học thuộc (\~90–120 giây)

Câu hỏi: *"Tell me about a time you found a problem that your checks had missed."* Khung 5 phần: **Situation → Task → Action → Result → Learning**. Situation 1–2 câu, Task 1 câu, Action 3–4 câu (dùng "I"), Result 1–2 câu có số, Learning 1 câu.

> **Situation:** I build a small process simulator in Python as a side project. It already had a range check on every fitted correlation.
>
> **Task:** I wanted to know if that check was enough. I planned to write about it publicly.
>
> **Action:** I took two published fits for water that share the same range. I compared them with the international reference equation. I went point by point, inside their ranges. I wrote the comparison as a small script, so anyone could rerun it.
>
> **Result:** one fit was within about 0.025 kelvin. The other was 0.47 kelvin off at 373 kelvin, and my range check accepted both.
>
> **Learning:** a range check tells you where a model may be used, not how accurate it is. So I now test every fit against reference data.

Câu follow-up nên chuẩn bị: *"How did you share what you found with others?"* → gợi ý: viết phép so sánh thành một script nhỏ để ai cũng chạy lại được; viết một bài ngắn về nó; thêm một test so mỗi fit với dữ liệu chuẩn.

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: sai số và kiểm tra lại)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến (*out of curiosity, noticeably less accurate, mostly relieved*); câu phức (*because, even though, rather than, unless*); sai sót nhỏ không làm khó hiểu. Cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you usually check your work twice?**
> For anything important, yes. I've learnt that the first version almost always has a small mistake. So I'd rather spend five extra minutes than fix a bigger problem later.
>
> **Q: Do you prefer to work fast or carefully?**
> Carefully, on the whole. Speed matters, but in engineering a quick answer that's slightly wrong can cost far more than a slow one that's right.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when you found a mistake in something important. You should say: what it was, how you found it, what you did, and how you felt about it.*

> I'd like to talk about a mistake I found in my own simulation code. It was a couple of weeks ago. The program checked that every formula stayed within its valid temperature range. I assumed that was enough.
>
> Out of curiosity, I compared two formulas for water with the official reference values. One of them turned out to be noticeably less accurate. Even so, it passed the check.
>
> I added a new test the same day and wrote a short post about it. I felt slightly embarrassed at first, but mostly relieved. I'd found it myself, rather than a user finding it for me.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Why do people often trust numbers without checking them?**
> I think numbers look objective, so people assume someone has already checked them. In reality, every figure comes from a method with its own limits. Unless we know those limits, we can't really judge the number.

**Từ/cụm band 7:** I'd rather · on the whole · out of curiosity · turned out to be · noticeably less accurate · mostly relieved · look objective · its own limits.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (~265 từ, 40 phút)

*Đề (opinion essay):* **Some people believe that young people should learn practical skills, such as cooking or managing money, at school. Others think schools should focus only on academic subjects. Discuss both views and give your own opinion.**

> Schools today face pressure to prepare students not only for exams but also for adult life. While some argue that the curriculum should be limited to academic subjects, others believe that everyday skills such as cooking and managing money deserve a place in the classroom. In my view, both matter, but practical skills are best taught through academic subjects rather than instead of them.
>
> Those who favour an academic focus point out that school time is limited. A crowded curriculum already struggles to cover mathematics, science and languages, and these subjects are what universities and employers use to assess young people. Supporters of this view also argue that families are better placed to teach cooking or budgeting at home, where children can practise these habits every day. For example, a student preparing for final exams may have little time to spare, so a weekly cooking class could come at the cost of revision.
>
> On the other hand, not every family is in a position to pass on such skills. A teenager who has never been taught how interest on a loan works may make a costly mistake within a few years of leaving school. Moreover, practical tasks can make academic content more meaningful: calculating the real cost of a phone contract is a mathematics lesson, and preparing a simple meal can illustrate basic chemistry.
>
> In conclusion, although academic subjects should remain the core of education, schools can equip students with financial literacy and other life skills by linking them to existing lessons. This approach puts theory into practice without sacrificing the knowledge that exams require.

**Dàn ý của bài (để học theo):**

- **Introduction:** 2 câu: nhắc lại đề bằng lời khác + nêu quan điểm (cả hai, nhưng kỹ năng thực hành nên dạy *qua* môn học thuật).
- **Body one:** phe học thuật: thời gian có hạn, gia đình dạy được kỹ năng sống, thi cử đo bằng môn học thuật.
- **Body two:** phe thực hành: không phải gia đình nào cũng dạy, sai lầm về tiền bạc đắt, kỹ năng thực hành làm môn học có ý nghĩa.
- **Conclusion:** 2 câu: nhắc lại quan điểm, không thêm ý mới.
- **Traps:** chỉ bàn một phe (mất điểm Task Response) · quan điểm mơ hồ hoặc đổi giữa bài · ví dụ chung chung "many people" · lặp "practical skills" (dùng *life skills*, *everyday skills*, *hands-on abilities*).
- **Useful phrases:** *a crowded curriculum* · *equip students with* · *financial literacy* · *not every family is in a position to* · *a costly mistake* · *put theory into practice*.
