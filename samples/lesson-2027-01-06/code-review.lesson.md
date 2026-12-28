# Lesson 2027-01-06: write code review comments that are clear and not rude

<!-- Thumbnail: "This is wrong." / "Write it like this" -->

Title: Code Review Comments in English: Clear, Not Rude
Open:
- Lan: You wrote "This is wrong." What should I do with that?
- Minh: Change it, I guess? The code reads the wrong number.
- Lan: Then say what you saw, why it matters, and if I must fix it.
- Minh: Our team and this review are made up. The three-field rule is real.

Hook: "This is wrong." is a bad code review comment, even if you're right. Say what you saw, why it matters, and whether it must be
  fixed. Here is the English for it, from a small nit to a comment that blocks the merge.
Bullets:
- Why "This is wrong" helps nobody, and what to write in its place
- Eight phrases for a review, such as a nit, to overlook, as far as I can tell and it's up to you
- A model answer that sorts three comments, one must, one that can wait, one nit
- What to say when the author doesn't agree with you
SummaryVI: Tiếng Anh để viết nhận xét code review rõ ràng mà không thô. Thay vì "This is wrong", bạn học cách nói mình đã thấy gì,
  vì sao nó quan trọng, và chỗ nào bắt buộc phải sửa. Có tám cụm từ hay dùng, một đoạn để đọc đuổi, một câu trả lời mẫu, và cách
  đáp lại khi tác giả không đồng ý. Nhóm trong bài là giả định, còn quy tắc cộng ba trường token là thật.
Links:
- The real code behind the story: https://github.com/nghiep-pham-ecosys/ecosys/pull/185
- The three usage fields: https://platform.claude.com/docs/en/build-with-claude/prompt-caching

Short intro: Don't write "This is wrong" | Say what you saw, why it matters, and if it must be fixed. | Nói bạn đã thấy gì, vì sao quan trọng, và có bắt buộc sửa không.
Short words: 8 phrases for code review | A nit, to overlook, to hard-code, up to you and more, each with an example. | 8 cụm từ cho code review, mỗi cụm có câu ví dụ.
Short listen: One must, one nit | A short story about a number that says three, and a comment that says why. | Một con số ghi là ba, và một nhận xét nói rõ lý do.
Short listen-again: One must, one nit | A short story about a number that says three, and a comment that says why. | Một con số ghi là ba, và một nhận xét nói rõ lý do.
Short answer: "Which comments do I have to fix?" | The good part first, then the must, the reason, and the rest. | Khen điểm tốt trước, rồi tới chỗ bắt buộc, lý do, và phần còn lại.
Short follow-up: "I don't agree with your comment" | Say how sure you are, name your source, and offer a test. | Nói bạn chắc tới đâu, dẫn nguồn, rồi đề nghị thử.
Short recap: Recap: 8 phrases for code review | Say the eight phrases once more. | Ôn lại 8 cụm từ cho code review.

Listening for this lesson (not part of the video): LeeAnn Renninger, "The secret to giving great feedback" (The Way We Work, a TED series), 5 min,
about feedback in four steps, https://www.ted.com/talks/leeann_renninger_the_secret_to_giving_great_feedback (English and Vietnamese
subtitles; page opened on 2026-12-28).

### (a) Anki — 8 cụm từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a nit | lỗi vặt, góp ý nhỏ | This is just a nit, but the name is a bit long. |
| a must | điều bắt buộc | The test is a must before we merge. |
| to overlook | bỏ sót, không để ý thấy | I think we overlooked two fields. |
| as far as I can tell | theo những gì tôi thấy | As far as I can tell, nobody calls this function. |
| to hard-code | viết cứng giá trị vào mã | The limit is hard-coded in line ten. |
| to address a comment | xử lý một góp ý | I've addressed all your comments. |
| a follow-up | phần làm tiếp sau đó | Let's do the new name in a follow-up. |
| to be up to you | tuỳ bạn quyết định | You can keep it or change it. It's up to you. |

### (b) Script thu âm (\~120 từ) — nói điều mình thấy, không chấm điểm người viết

Nhóm và lần review là giả định (câu cuối phần mở đầu nói rõ điều đó). Quy tắc là thật: khi có prompt caching, trường input_tokens chỉ đếm
phần sau điểm cache cuối cùng, nên phải cộng cả ba trường (tài liệu của Anthropic; pull request 185 của repo ecosys làm đúng như vậy).
Con số 3 và 212.003 là ví dụ trong bài viết ngày 06/01, không phải số đo.

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> I'm reviewing a small **change**. // It warns you / when the **context** gets too big. //
>
> The idea is **good**, / and I say that **first**. //
>
> Then I see a **problem**. // The code reads one **field**, / and that field says **three**. // But as far as I can **tell**, / the model read two hundred **thousand** tokens. //
>
> I don't write: / "This is **wrong**." // I write what I **saw**, / and **why** it matters. // The warning would stay **silent**. //
>
> I also don't like one of the **names**. // But that's only a **nit**, / so I **call** it a nit. //
>
> One comment is a **must**. // The other one is up to **you**. // Now the author knows / where to **start**. //

**5 chỗ khó:** *review* /rɪˈvjuː/ · *field* /fiːld/ · *overlook* /ˌəʊ.vəˈlʊk/ · *address* (động từ) /əˈdres/ · *author* /ˈɔː.θər/. Âm cuối cần giữ: *fields* /fiːldz/, *names* /neɪmz/, *thousand* /ˈθaʊ.zənd/, *nits* /nɪts/.

**Đọc số:** 212,003 = *two hundred and twelve thousand and three* · trong câu chuyện chỉ nói tròn *two hundred thousand* · *thousand* không thêm *s* khi đứng sau một con số.

**3 bước:** đọc theo 2 lần → viết ba câu cho một nhận xét của bạn: thấy gì, vì sao quan trọng, bắt buộc hay tuỳ → đọc to và kiểm tra: trong câu có chữ nào nói về người viết không?

### (c) "Which comments do I have to fix?" — trả lời mẫu (45–60 giây)

Câu hỏi: *"You left three comments on my change. Which ones do I have to fix?"* Khung trả lời: **điểm tốt → chỗ bắt buộc → lý do → phần còn lại**.

**Scene:** Now a Wednesday at Example Co, our made-up team. I wrote the change, and Minh reviewed it.

> **The good part:** Thanks for this change. The warning is short, and the tests are easy to read.
>
> **The must:** Only one comment is a must. The code looks at one field, and I think we overlooked the other two.
>
> **The reason:** In my example, that field says three, but the model read over two hundred thousand tokens. So the warning would never come.
>
> **The rest:** The limit is hard-coded. That's fine for now. The name is just a nit, so it's up to you.

Câu follow-up nên chuẩn bị: *"I don't agree. Isn't one field enough?"* → answer: "Fair question. As far as I can tell, that field leaves out everything in the cache. The docs add up three fields. Can we try it on one real record, and then decide?"; gợi ý: nói mình chắc tới đâu; dẫn nguồn, không dẫn cảm giác; đề nghị thử trên một bản ghi thật
