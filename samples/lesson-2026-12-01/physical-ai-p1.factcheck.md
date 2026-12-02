# Fact check: English for engineers: Where is the sensor? Frame order in tf2

Reviewed-by:
Date: 2026-12-01
Narration: 3f39151a38c4

DRAFT for Nghiep's review: nothing below is ticked yet, so the gate's fact-check fails until a person checks each
claim, ticks it and writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word
(the Vietnamese gloss on screen), the IELTS test format it uses and the story's numbers from the author's own post.
The narration hash is the one `motion-studio lesson` builds from `physical-ai-p1.lesson.md`; a changed lesson or
builder makes it stale (the gate prints the new one). Note: the study book's 01/12 lesson has no Writing Task 2, so
part (e) (the navigation-apps essay) was written for this video on the day's speaking topic; read it as new text.

- [ ] coordinate frame: a set of axes and an origin that positions are measured from ("hệ toạ độ (khung)") - source: https://en.wikipedia.org/wiki/Frame_of_reference
- [ ] parent / child frame: in a tf2 tree each frame has one parent; the child's pose is given in the parent ("khung cha / con") - source: https://docs.ros.org/en/rolling/Concepts/Intermediate/About-Tf2.html
- [ ] transform: a rotation plus a translation that maps a point from one frame into another ("phép biến đổi (dời + xoay)") - source: https://en.wikipedia.org/wiki/Rigid_transformation
- [ ] to compose: to combine two operations into one, applying one after the other ("ghép (nhân nối tiếp)") - source: https://en.wikipedia.org/wiki/Function_composition
- [ ] root: the top node of a tree, which has no parent ("gốc") - source: https://en.wikipedia.org/wiki/Tree_(data_structure)
- [ ] to face: to look or point towards a direction ("quay mặt về") - source: https://dictionary.cambridge.org/dictionary/english/face
- [ ] to cancel (in the middle): of matching terms, to remove each other ("triệt tiêu (ở giữa)") - source: https://dictionary.cambridge.org/dictionary/english/cancel
- [ ] silently: without a sound, here without an error or warning ("âm thầm, không báo lỗi") - source: https://dictionary.cambridge.org/dictionary/english/silently
- [ ] toy example: a small, simple example made up to show an idea ("ví dụ đồ chơi (nhỏ, tự dựng)") - source: https://en.wiktionary.org/wiki/toy_example
- [ ] within (1e-6): not further than that amount from a value ("sai lệch không quá") - source: https://dictionary.cambridge.org/dictionary/english/within
- [ ] The REP-105 frame tree map -> odom -> base_link, with each frame having one parent - source: https://github.com/ros-infrastructure/rep/blob/master/rep-0105.rst
- [ ] The story's numbers (odom 2.0 m along x of map, base_link at (1, 0) turned 90 degrees left, the sensor 0.2 m ahead; root first (3.0, 0.2), reversed (1.2, 2.0), 2.55 m apart; the lesson's test agrees with tf2 within 1e-6) are the author's own results - source: the post "Where is the sensor? Frame order in tf2", its script frames.py and frames.expected, and test_frames.py of physic-ai-for-everyone at https://github.com/nghiep-pham-ecosys/physic-ai-for-everyone/commit/95922da34a15529a6e13ff145aeb513e75d65e24
- [ ] IELTS Speaking Part 2: one minute to prepare with a cue card, then up to two minutes of speaking - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [ ] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 269 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [ ] The four writing criteria named on screen (task response, coherence and cohesion, lexical resource, grammatical range and accuracy) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
