# Lesson 2026-12-01: architecture demo, from the post "Where is the sensor? Frame order in tf2"

### (a) Anki — 10 từ

| Từ / cụm | Nghĩa | Câu mẫu |
| --- | --- | --- |
| coordinate frame | hệ toạ độ (khung) | Every part of the robot has its own coordinate frame. |
| parent / child frame | khung cha / con | Each frame has one parent, except the root. |
| transform | phép biến đổi (dời + xoay) | A transform maps a point from the child into the parent. |
| to compose | ghép (nhân nối tiếp) | I compose three transforms from the root down. |
| root | gốc | The root of the tree is map. |
| to face | quay mặt về | The robot faces +y. |
| to cancel (in the middle) | triệt tiêu (ở giữa) | The frame names cancel in the middle. |
| silently | âm thầm, không báo lỗi | The wrong order fails silently. |
| toy example | ví dụ đồ chơi (nhỏ, tự dựng) | It's a toy example, not real robot data. |
| within (1e-6) | sai lệch không quá | The test agrees within one in a million. |

### (b) Script thu âm (~170 từ)

`/` = ngắt ngắn, `//` = ngắt dài, **in đậm** = nhấn.

> Today / I'd like to show you / one small bug / that every robot developer meets. //
>
> A robot keeps a **tree** of coordinate frames: / **map**, / then **odom**, / then **base link**, / and a sensor / under base link. // Each transform / moves a point / from a child frame / into its parent. //
>
> In my example, / odom is **two metres** along x. // The robot is at **one, zero**, / turned **ninety degrees** left. // The sensor is **twenty centimetres** / straight ahead. //
>
> If I multiply / from the root **down**, / the sensor is at **three point zero, zero point two**. // If I reverse the order, / I get **one point two, two point zero**. // That's **two point five five** metres away, / and there is **no error**, / and **no warning**. //
>
> So my rule is simple: / name each transform / **parent underscore child**, / and check that the names **cancel** in the middle. // If they don't, / the order is wrong.

**5 chỗ khó:** *coordinate* /kəʊˈɔː.dɪ.nət/ · *transform* (danh từ) /ˈtræns.fɔːm/ · *reverse* /rɪˈvɜːs/ · *degrees* /dɪˈɡriːz/ · *centimetres* /ˈsen.tɪˌmiː.təz/. Âm cuối: frame**s** /freɪmz/, transform**s**, turn**ed** /tɜːnd/, cancel /ˈkæn.səl/.

**Đọc số:** (3.0, 0.2) = *three point zero, zero point two* · 2.55 m = *two point five five metres* · 1e-6 = *one times ten to the minus six* (hoặc *one in a million*).

**2 bước:**

1. Nghe/đọc theo cả bài 2 lần, ngắt đúng chỗ `/` `//`.
2. Gấp script, kể lại 60–90 giây bằng lời mình (phần quan trọng nhất).

### (c) Trình bày demo — khung 4 bước (~2 phút)

Câu hỏi: *"Can you walk us through a short demo of what you are building?"* Khung 4 bước: **context → architecture → demo → takeaway**. Mỗi bước 2–3 câu.

> **Context:** I'm writing a ROS 2 course in English and Vietnamese. Lesson two is about coordinate frames.
>
> **Architecture:** the frames form a tree, map, odom, base link, sensor. Each frame has exactly one parent, and the library tf2 walks the tree for you.
>
> **Demo:** here I compose the three matrices by hand. Root first, the sensor lands at three point zero, zero point two. Now I swap the order... one point two, two point zero. Same numbers, wrong place, no error.
>
> **Takeaway:** the lesson's test checks my hand result against tf2 within one in a million. The naming rule catches the mistake before the test does.

Câu follow-up nên chuẩn bị: *"Why does each frame have only one parent?"* → gợi ý: vì các frame là một cây: từ gốc map tới mỗi frame chỉ có đúng một đường, nên tf2 ghép các phép biến đổi dọc đường đó và ra một kết quả duy nhất; nếu một frame có hai parent thì vị trí của nó không còn xác định.

### (d) IELTS Speaking — bài mẫu band 7 (chủ đề: chỉ đường và bản đồ)

Band 7 cần: trả lời dài, tự nhiên, có ví dụ; dùng được vài từ ít phổ biến (*landmarks, orientation, confidently*); câu phức (*when, so, because, who*); sai sót nhỏ không làm khó hiểu. Không cần giọng bản xứ, cần **rõ** và **liền mạch**.

**Part 1**

> **Q: Do you often use maps?**
> Almost every day, but only on my phone. I can't remember the last time I opened a paper map. When I'm somewhere new, I check the route before I leave, so I don't have to stop and look at the screen while I'm moving.
>
> **Q: Are you good at giving directions?**
> Reasonably good, I think. The trick is to give landmarks rather than distances, like "turn left after the pharmacy", because nobody really knows what two hundred metres looks like.

**Part 2** — cue card (1 phút chuẩn bị, nói 1,5–2 phút)

*Describe a time when you got lost. You should say: where you were, why you got lost, what you did, and how you felt about it.*

> I'd like to talk about the first time I visited a large industrial site. I was a young engineer then.
>
> The site had dozens of identical buildings. The map I'd been given used a different orientation from the one I expected. So north on the map wasn't the direction I thought it was.
>
> I walked confidently for ten minutes in completely the wrong direction. In the end, I asked a security guard, who turned the map round for me and laughed.
>
> I felt embarrassed at the time, but it taught me something. I still use it today: before trusting any map, check which way it is facing.

**Part 3** (thảo luận, trả lời 4–5 câu)

> **Q: Has technology made people worse at finding their way?**
> To some extent, yes. When a phone tells us every turn, we stop building a picture of the place in our heads. That said, it has made travel much less stressful, so I'd call it a trade-off rather than a loss.

**Từ/cụm band 7:** landmarks rather than distances · a different orientation · walked confidently · in completely the wrong direction · it taught me something · to some extent · building a picture in our heads · a trade-off rather than a loss.

### (e) IELTS Writing Task 2 — bài mẫu band 7 (~270 từ, 40 phút)

*Đề:* **Some people think that relying on navigation apps makes people worse at finding their own way. Others believe these apps have made travel easier and safer. Discuss both views and give your own opinion.**

> Navigation apps have changed the way most people move around cities. Some argue that relying on them weakens our ability to find our own way. Others believe they have made travel easier and safer. In my view, both claims are true, but the benefits outweigh the costs. This is true as long as people keep some basic skills.
>
> Those who worry about these apps have a reasonable point. Today, a phone announces every turn. Travellers no longer need to notice street names or landmarks. As a result, they never build a mental picture of the area. If the battery dies or the signal is lost, they may have no idea where they are. Take, for example, a driver who has always followed spoken directions. Without them, that driver may struggle to find a familiar road.
>
> On the other hand, these apps solve real problems. They help visitors reach unfamiliar places without stopping to ask for help. They can also warn drivers about traffic jams or closed roads. For people with a poor sense of direction, this removes a great deal of stress. Moreover, people can share a live location with friends or family. They can see where someone is, which makes travelling alone safer.
>
> Personally, I believe the solution is not to give up the technology. The answer is to use it more actively. Check the route on a map before leaving, rather than simply following the voice. This keeps our own sense of direction working.
>
> In conclusion, navigation apps make travel easier. But users should still understand where they are going. They should never trust the screen blindly.

**Vì sao band 7 (để học theo):**

- **Task Response:** quan điểm rõ ngay mở bài ("both claims are true, but the benefits outweigh the costs"), giữ đến kết bài; bàn đủ cả hai phe.
- **Coherence:** mỗi đoạn một ý (lo ngại / lợi ích / ý kiến); nối ý bằng *As a result / On the other hand / Moreover / Personally / In conclusion*.
- **Lexical:** *weakens, a mental picture, a poor sense of direction, a great deal of stress, blindly*.
- **Grammar:** câu điều kiện (*if the battery dies…*), mệnh đề quan hệ (*which makes travelling alone safer*), *rather than* + V-ing.
- Ví dụ cụ thể ở đoạn 2 (tài xế quen nghe chỉ đường); muốn lên band 8: thêm một ví dụ có số liệu hoặc trải nghiệm thật ở đoạn 3.
