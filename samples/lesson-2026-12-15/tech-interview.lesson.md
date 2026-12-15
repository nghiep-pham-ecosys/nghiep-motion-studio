# Lesson 2026-12-15: technical interview (DevOps): one template, and every tool pinned

Short words: 10 English words for DevOps interviews | Ten words for talking about repo templates and pinned tools: template, render, pin and more, each with an example sentence. | 10 từ tiếng Anh về template repo và ghim phiên bản công cụ, mỗi từ có câu ví dụ.
Short answer: How to answer: securing CI dependencies | A model interview answer: pin every action by commit SHA and check every download against two checksums. | Câu trả lời mẫu khi phỏng vấn: ghim action theo commit SHA và kiểm mọi bản tải bằng hai checksum.
Short recap: Recap: 10 DevOps words to say out loud | Say the ten words once more: template, render, pin, checksum, allowlist, trust policy and more. | Ôn lại 10 từ: template, render, pin, checksum, allowlist, trust policy…

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| a template | khuôn mẫu | I built one template for every new repository. |
| to render | sinh ra (file từ template) | Copier renders the template into a new folder. |
| to pin (a version) | ghim phiên bản | Every action is pinned by its full commit SHA. |
| a checksum | mã kiểm tổng | Each archive must match its pinned checksum. |
| to drift apart | lệch dần nhau | A test fails when the versions drift apart. |
| an allowlist | danh sách bỏ qua | The history scan adds no allowlist. |
| to force-commit | ép commit (file đã bị gitignore) | The scan caught a force-committed secret. |
| a three-way merge | gộp ba chiều | The update does a three-way merge with local edits. |
| temporary credentials | thông tin đăng nhập tạm thời | The job gets temporary credentials, not a stored key. |
| a trust policy | chính sách tin cậy của IAM role | The trust policy limits the role to one repository. |

### (b) Script thu âm (\~200 từ) — một template cho mọi repo mới

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> I built **one** template / for every **new** repository / in my workspace. // You answer **nine** questions. // You get a repository / that already has the **rules**. // That means secret scanning, / a title check, / licences / and **pinned** tools. //
>
> The first idea / is to pin **everything**. // Every GitHub action / is pinned by its **full** commit SHA. // Every tool archive / must match a **pinned** checksum. // The versions live in **four** files, / and a test **fails** / if they drift **apart**. //
>
> Being strict / has a **cost**. // Checksum files / come in **two** formats: / two **spaces**, / or a **star** / before the file name. // My **first** script / looked only for **two spaces**. // Now it compares the **fields**, / and a new test / runs it **offline** / with **both** formats. //
>
> The second idea / is **secrets**. // One scan reads the working folder, / but skips / the **virtual environment**. // The other scan / reads the full **history**, / without that exception. // So a secret / committed there by **force** / still **fails** the check. //
>
> The last idea / is **updates**. // A test creates a repository / with a **local** edit. // Then it changes the template / and runs the **update**. // The change **arrives**, / the local edit **stays**, / and there are **no** conflicts. //
>
> The honest limit: / no **real** repository / uses the template yet. // The update path / is proven only in **tests**.

**5 chỗ khó:** *template* /ˈtem.pleɪt/ · *archive* /ˈɑː.kaɪv/ · *environment* /ɪnˈvaɪ.rən.mənt/ (nhấn âm 2) · *licences* /ˈlaɪ.sən.sɪz/ · *conflicts* /ˈkɒn.flɪkts/ (danh từ, nhấn âm 1). Âm cuối cần giữ: *pinned* /pɪnd/, *failed* /feɪld/, *fields* /fiːldz/, *skips* /skɪps/, *arrives* /əˈraɪvz/, *stays* /steɪz/.

**Đọc số:** 9 questions = *nine questions* · 4 files = *four files* · v0.1.0 = *version zero point one point zero* · SHA-256 = *shah two fifty-six*.

**3 bước:** đọc theo 2 lần → gấp script, kể lại 2 phút theo khung một template, pin mọi thứ, lỗi gặp phải, secret, update, giới hạn → tự chấm ngữ pháp, từ và âm cuối.

### (c) Phỏng vấn kỹ thuật — trả lời mẫu (60–90 giây)

Câu hỏi: *"How do you secure the dependencies of a CI pipeline?"* Khung trả lời: **short answer → approach → example → trade-off**.

> **Short answer:** Pin everything, and check what you download.
>
> **Approach:** Actions are pinned by full commit SHA, not by a tag that can move. Tools come from release archives. Each archive must match a checksum that I pinned. That checksum must also be in the release's own checksum file. And a test fails if the same tool has two different versions in my files.
>
> **Example:** Being strict has a cost. Checksum files come in two formats: two spaces, or a star before the file name. My first script looked only for two spaces. Now it compares the fields instead. A new offline test accepts both formats, and it rejects a missing pin.
>
> **Trade-off:** Updates are manual. One version bump can touch four files and a checksum. So I bump versions together, in one pull request.

Câu follow-up nên chuẩn bị: *"Why pin actions by SHA and not by version tag?"* → answer: "A tag can be moved to different code after I review it. A full commit SHA can't, so the code that runs is the code I checked. The cost is that updates are manual, so I bump them together."; gợi ý: tag có thể bị dời sang code khác sau khi mình đã xem; SHA đầy đủ thì không; cái giá là phải cập nhật bằng tay

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: chuẩn bị trước và thứ giúp tiết kiệm thời gian)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài cụm ít phổ biến; câu phức (*although, so, because, when*); cần **rõ** và **liền mạch**.

**Part 1** (trả lời 2–3 câu)

> **Q: Do you like to plan things, or do you just start?**
> I usually plan a little, especially for work. Ten minutes of planning saves me from doing the same thing twice. At weekends, though, I'm happy to see how the day goes.
>
> **Q: Do you often use checklists?**
> Yes, I'd be lost without them. I keep a short list for tasks that I repeat. It means I don't have to remember every small step.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe something you made that saves you time. You should say what it is and how it works. Then say how you checked it, and explain why it is useful.*

> I'd like to talk about a starter kit for new software projects.
>
> Every project needs the same boring files at the beginning. There are licences, safety checks and a page of rules. I used to think about them again and again.
>
> So I put them all into one template. It asks nine short questions, and then it creates the files for me.
>
> I didn't want to trust it blindly, so I wrote some tests. One of them changes the template and updates a test project. My own edits have to survive.
>
> I haven't used it for a real project yet, to be honest. But I'm looking forward to it. It means I can start with the interesting part, instead of the paperwork.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Why do some people dislike following standard procedures at work?**
> I think it's because procedures can feel like a lack of trust. People want to use their own judgement. If nobody explains the reason for a rule, it just feels like extra work.
>
> **Q: Is it better for a team to work in the same way?**
> For routine tasks, yes. When everyone works in the same way, it's easy to help each other. It also makes mistakes easier to spot. However, people still need room to try new ideas. Otherwise, nothing ever improves.

**Từ/cụm band 7:** I'd be lost without · again and again · trust it blindly · to be honest · a lack of trust · use their own judgement · easier to spot · room to try.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (\~260 từ, 40 phút)

*Đề (discuss both views):* **Some people think that employees should always follow standard procedures. Others believe that workers should be free to decide how they do their job. Discuss both views and give your own opinion.**

> Many companies ask their staff to follow the same steps every time. Some people support this, while others prefer more freedom at work. In my view, standard procedures should cover routine and risky tasks. Everything else should be left to the worker.
>
> There are good reasons to use standard procedures. Firstly, they reduce mistakes. A pilot who follows a checklist is less likely to forget an important step. Secondly, they save time. New employees learn quickly, because the best method is written down. Finally, problems are easier to find when everyone works in the same way.
>
> On the other hand, too many rules can be harmful. People who are told exactly what to do may stop thinking for themselves. A procedure can also become out of date. If nobody is allowed to question it, the company will repeat the same mistake. Moreover, creative jobs, such as design or research, need room for new ideas. A fixed list of steps would only slow these people down.
>
> I believe that the two views can be combined. Companies should standardise tasks that are repeated often or could hurt someone. They should also explain the reason for each rule, and review it regularly. Elsewhere, employees should choose their own methods, as long as the results are good.
>
> In conclusion, standard procedures protect quality and save time. However, they should not control every detail. The best workplaces give people clear and simple rules for the basics. They also give them the freedom to improve everything else.

**Vì sao band 7:**

- **Task Response:** bàn cả hai phía rồi nêu ý kiến rõ ngay mở bài ("In my view…") và giữ tới kết bài.
- **Coherence:** *Firstly / Secondly / Finally / On the other hand / Moreover / In conclusion*; mỗi đoạn một ý.
- **Lexical:** *standard procedures, less likely to forget, out of date, standardise, as long as the results are good*.
- **Grammar:** mệnh đề quan hệ (*people who are told exactly what to do*), bị động (*is allowed to question*, *are repeated often*), điều kiện (*If nobody is allowed…, the company will…*).
- **Band 8:** thêm một ví dụ cụ thể ở đoạn 3, và nói rõ ai quyết định khi nào một quy trình cần sửa.
