# Lesson 2026-12-31: walk an interviewer through how you found a bug

<!-- Thumbnail: "Fine before saving" / "Too loud after" -->

Title: Technical Interview English: How Did You Find the Bug?
Open:
- Minh: The sound was fine. Then I saved the file, and it was too loud.
- Lan: So where was the bug?
- Minh: I didn't know. So I checked every step, one by one.
- Lan: I'm not a real interviewer. But the bug is real.

Hook: Tell a bug story in a technical interview, like a detective. The sound was fine, the saved file was too loud, and my first
  fix was wrong. Go from the symptom to the last good step, then to the cause, and end with the proof.
Bullets:
- Why a bug story starts with the symptom, not with the cause
- Ten phrases for a bug story, such as to isolate, a red herring, to pinpoint and the root cause
- A model answer in five steps, with the cause held back
- How to answer "How do you know that was the cause?"
- IELTS Speaking and Writing samples about solving a problem
SummaryVI: Tiếng Anh để kể lại cách bạn tìm ra một lỗi trong phỏng vấn kỹ thuật. Âm thanh đang ổn, lưu file xong thì đỉnh quá
  cao, và lần sửa đầu tiên lại sai chỗ. Bạn học cách kể như thám tử, từ triệu chứng, bước cuối cùng còn tốt, tới nguyên nhân
  và bằng chứng. Hãy nói rõ cả điều mình chưa kiểm tra. Cuối bài có mẫu IELTS nhắm band 7.
Links:
- The bug and its fix: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/107
- The issue: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/issues/103
Sources:
- IELTS Speaking format: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking

Short intro: Fine before saving, too loud after | A bug story starts with what you saw, not with the cause. | Kể chuyện tìm lỗi thì bắt đầu từ điều bạn thấy, chưa nói nguyên nhân.
Short words: 10 phrases for a bug story | To isolate, a red herring, to pinpoint, the root cause and more, each with an example. | 10 cụm từ để kể chuyện tìm lỗi, mỗi cụm có câu ví dụ.
Short listen: A bug story, told like a detective | The symptom, a wrong turn, three measurements, and then the cause. | Triệu chứng, một lần đi sai hướng, ba lần đo, rồi mới tới nguyên nhân.
Short listen-again: A bug story, told like a detective | The symptom, a wrong turn, three measurements, and then the cause. | Triệu chứng, một lần đi sai hướng, ba lần đo, rồi mới tới nguyên nhân.
Short answer: "Walk me through how you found a bug." | Symptom, last good step, first bad step, cause, proof. | Triệu chứng, bước cuối còn tốt, bước đầu bị hỏng, nguyên nhân, bằng chứng.
Short follow-up: "How do you know that was the cause?" | Change one thing, measure again, and say what you did not check. | Đổi đúng một thứ, đo lại, và nói rõ điều mình chưa kiểm tra.
Short speaking: IELTS Speaking: my first explanation was wrong | A sample answer about a problem that was not where it seemed to be. | Bài nói mẫu: lần đầu đoán sai nguyên nhân của một vấn đề.
Short writing: IELTS Writing: a quick fix, or the cause first? | A sample essay about what to do when something goes wrong. | Bài viết mẫu: sửa thật nhanh, hay tìm nguyên nhân trước?
Short recap: Recap: 10 phrases for a bug story | Say the ten phrases once more. | Ôn lại 10 cụm từ để kể chuyện tìm lỗi.

Listening for this lesson (not part of the video): Working Software (the Acima Development Podcast), episode 7, "Debugging
Skills" (2022), minutes 0–12: how to find the last wolf in Ireland, and a flooded window,
https://acima-development.fireside.fm/7 (40 min; the transcript is on the same page; opened on 2026-12-24).

### (a) Anki — 10 cụm từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a symptom | triệu chứng, dấu hiệu của lỗi | The symptom was a peak above the limit. |
| to suspect | nghi ngờ | At first, I suspected the wrong step. |
| to jump to conclusions | vội kết luận | Don't jump to conclusions. Measure first. |
| a red herring | manh mối đánh lạc hướng | The good report was a red herring. |
| to isolate | tách riêng ra để tìm | I isolated the step that changed the sound. |
| to pinpoint | xác định chính xác | Three measurements helped me pinpoint the step. |
| the culprit | thủ phạm | The culprit was a default setting. |
| the root cause | nguyên nhân gốc | Name the root cause, not just the symptom. |
| to reproduce | làm cho lỗi xảy ra lại | I could reproduce the jump with a test sound. |
| to confirm | xác nhận | To confirm it, I turned the setting off. |

### (b) Script thu âm (\~190 từ) — năm bước của một chuyện tìm lỗi

Buổi phỏng vấn là giả định (câu cuối phần mở đầu nói rõ điều đó); lỗi và các con số là thật, ngày 15/12.

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> One of my **videos** / failed a **check**. // The check says: / the highest peak / must not go **over** / minus **one**. // This file / was at **plus** / zero point **nine**. // That was the **symptom**. //
>
> The strange part? // The loudness **filter** / had reported minus **two**. // So the sound / looked **fine**. // That report / was a red **herring**. //
>
> I jumped to **conclusions**. // I pushed the peak **down**, / and made the whole video **again**. // It came out / too **quiet**. // I had fixed / the wrong **step**. //
>
> So I **stopped** guessing. // I measured the **same** sound / at **three** points. // Before the filter, / **after** the filter, / and in the **finished** file. // The original sound / was **clean**. // But the finished file / had a very short **burst**, / in only **one** channel. //
>
> Now I could **pinpoint** the step. // It was the **last** one: / the **encoder**. // And the culprit / was a **default** setting. // It fills some high sounds / with made-up **noise**. //
>
> To **confirm** it, / I turned that setting **off**, / and measured **again**. // The noise / between the channels / dropped by twenty **decibels**. //
>
> Start with what you **saw**. // Keep the cause / for the **end**. // And always / bring the **proof**. //

**5 chỗ khó:** *symptom* /ˈsɪmp.təm/ · *culprit* /ˈkʌl.prɪt/ · *isolate* /ˈaɪ.sə.leɪt/ · *herring* /ˈher.ɪŋ/ · *decibels* /ˈdes.ɪ.belz/. Âm cuối cần giữ: *failed* /feɪld/, *looked* /lʊkt/, *jumped* /dʒʌmpt/, *stopped* /stɒpt/, *dropped* /drɒpt/, *points* /pɔɪnts/.

**Đọc số:** giới hạn -1 dBTP = *minus one* · +0,9 dBTP = *plus zero point nine* · -2,0 dBTP = *minus two* · từ -18,7 xuống -38,8 dB = *dropped by twenty decibels* (khoảng 20 dB). Khi nói, bỏ bớt đơn vị nếu người nghe không làm về âm thanh.

**3 bước:** đọc theo 2 lần → viết một lỗi thật của bạn theo năm bước, mỗi bước tối đa hai câu → đọc to và kiểm tra: người nghe có biết bước cuối cùng còn tốt trước khi nghe nguyên nhân không?

### (c) Phỏng vấn kỹ thuật — trả lời mẫu (60–90 giây)

Câu hỏi: *"Walk me through how you found a bug."* Khung trả lời: **triệu chứng → bước cuối còn tốt → bước đầu bị hỏng → nguyên nhân → bằng chứng**.

**Scene:** Now a technical interview, with a made-up interviewer. I ask, and Minh answers.

> **Symptom:** One of my videos failed a loudness check. The highest peak was at plus 0.9, and the limit is minus 1. But the filter had reported minus 2.
>
> **Where it was still fine:** My first fix was a guess, and it cost me a full render. Then I compared the same sound at three points. The original was clean, and the same in both channels.
>
> **Where it went wrong:** The finished file had a short burst in one channel. So I could isolate one step: the encoder, which makes the final file.
>
> **Root cause:** The encoder has a default setting that replaces some high sounds with noise. The noise is different in each channel. That pushed the peak up. It was one cause, not the only one.
>
> **Proof:** I turned it off, and the noise dropped by about twenty decibels. Very short clicks are now limited too. The new file was at minus 1.5, and it passed every check.

Câu follow-up nên chuẩn bị: *"How do you know that was the cause?"* → answer: "I turned that setting off, and measured again. The noise between the channels dropped a lot. I could also reproduce a similar jump with a test sound. But it was one cause, not the only one, so every finished file is now measured. And there's one thing I didn't check: whether anyone could hear the noise."; gợi ý: đổi một thứ rồi đo lại; dựng lại được lỗi bằng âm thử; nói rõ đây là một nguyên nhân, không phải tất cả; nêu điều chưa kiểm tra

### (d) IELTS Speaking — bài mẫu nhắm band 7 (chủ đề: giải quyết vấn đề)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*instead of, once, whether, even if*); cần **rõ** và **liền mạch**.

Đây là câu trả lời mẫu: "I" là một thí sinh giả định, không phải thói quen hay cảm xúc của tác giả.

**Sample:** These are sample answers. They aim at band 7.

**Part 1** (trả lời 2–3 câu)

> **Q: Are you good at solving problems?**
> Fairly good, if I don't rush. My first idea is often wrong. So I've learned to check it before I act on it.
>
> **Q: Do you like puzzles or detective stories?**
> Yes, especially detective stories. I enjoy trying to work out who did it before the end. I hardly ever get it right, though.

**Part 2** — cue card (1 phút chuẩn bị, nói tới 2 phút; bài mẫu chỉ dài khoảng 1 phút, khi thi hãy thêm chi tiết)

*Describe a time when your first explanation for a problem was wrong. You should say what the problem was and what you thought at first. Then say how you found the real reason, and explain what you learned from it.*

> I'd like to talk about a sound problem in a video that I made.
>
> When the video was finished, a small part of the sound was far too loud. That was odd, because the sound had looked fine just before I saved the file.
>
> At first, I blamed the recording. I turned the loud part down and made the whole video again. It took ages, and the result was worse, because now everything was too quiet.
>
> So I slowed down. I compared the sound at each step, instead of looking only at the end. It was perfect until the very last step. That's when the computer packs everything into a smaller file. One setting there was adding a bit of noise.
>
> What I learned is quite simple. Find out where a problem starts before you try to repair it. Otherwise, you may work hard on the wrong thing.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Why do people often treat the symptom instead of the cause?**
> Mostly because it's quicker, and you see a result at once. If you have a headache, you take a pill. You don't ask why you sleep so badly. The trouble is that the problem tends to come back.
>
> **Q: Can problem-solving be taught at school?**
> Partly, I think. Children can learn to test an idea instead of just guessing. But they also need problems without a clear answer. Real life rarely tells you which chapter to look in.

**Từ/cụm hay:** if I don't rush · act on it · work out who did it · hardly ever · it took ages · instead of looking only at the end · at once · tends to come back · rarely.

### (e) IELTS Writing Task 2 — bài mẫu nhắm band 7 (\~255 từ, 40 phút)

*Đề (discuss both views):* **When something goes wrong at work, some people think that it should be fixed as quickly as possible. Others believe that it is more important to find the cause first. Discuss both views and give your own opinion.**

> Things go wrong in every workplace, from broken machines to unhappy customers. Some people believe that speed matters most in these moments. Others argue that nothing should be changed until the cause is clear. I believe that the damage should be stopped first. However, the work is not finished until the cause is known.
>
> There are good reasons to act quickly. While a problem continues, customers wait and costs grow. If a pipe is leaking, nobody studies the pipe before they turn off the water. A fast reaction also shows people that somebody has taken responsibility.
>
> On the other hand, a quick fix can hide the real problem. The visible sign disappears, and everyone goes back to work. A month later, the same thing happens again. In addition, a repair that is based on a guess may be made in the wrong place. In that case, time and money are spent, and the situation may even become worse.
>
> In my view, these two steps should not compete. The first step is to limit the damage, for example with a spare machine. The second step is to compare what worked with what failed. It ends when the cause can be shown, and not only suspected. Managers should plan time for this step, because it is often the one that is skipped.
>
> In conclusion, a fast reaction protects people today. Finding the cause protects them tomorrow. A good team does both, in that order. It does not call a problem solved simply because it is no longer visible.

**Vì sao nhắm band 7:**

- **Task Response:** bàn cả hai phía, ý kiến rõ ("the damage should be stopped first. However, the work is not finished until the cause is known") và giữ tới kết bài.
- **Coherence:** *However / On the other hand / In addition / In that case / In my view / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *taken responsibility, a quick fix, based on a guess, limit the damage, a spare machine, no longer visible*.
- **Grammar:** câu điều kiện (*If a pipe is leaking…*), mệnh đề quan hệ (*a repair that is based on a guess*), bị động (*time and money are spent*).
- **Band 8:** thêm một ví dụ cụ thể về một lần sửa vội phải làm lại, và nói khi nào không cần tìm nguyên nhân.
