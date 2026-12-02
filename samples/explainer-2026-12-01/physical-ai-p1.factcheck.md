# Fact check: Lab to Prod: where is the sensor? Frame order in tf2

Reviewed-by:
Date: 2026-12-01
Narration: 337c90a44bb3

Source: the lab-to-prod post 2026-12-01-physical-ai-p1 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-01-physical-ai-p1/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-02): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the
lab-to-prod copy at e96530b; rigid2d.py, circle_broadcaster.py, frames.launch.py, test_rigid2d.py and test_frames.py
are files of physic-ai-for-everyone at the commit the work entry names (95922da, Apache-2.0), unchanged.
`python frames.py` was run on 2026-12-02 and its output equals frames.expected.
The lines marked "by hand" hold numbers the voice says in words (the number guard does not see them) or a claim the
guard cannot see.

- [ ] By hand: "Then it checks that both answers agree, within one millionth." - source: test_frames.py:62 (atol=1e-6) and post.md:41 ("within 1e-6")
- [ ] By hand: "These numbers are teaching values, not robot dimensions." - source: frames.launch.py:23
- [ ] By hand: the walk by hand (0.2 along x of base_link is +y in odom, so (1, 0.2) in odom and (3.0, 0.2) in map) - source: frames.py:36-40 and post.md:39
- [ ] By hand: why the reversed product lands at (1.2, 2.0): the 90 degree turn of odom_base rotates map_odom's 2.0 m shift along x into y, plus (1, 0) and then 0.2 along x - source: frames.py:36-41 (worked out from the three matrices)
- [ ] By hand: "The sensor's distance from odom's origin is the hypot of 1.0 and 0.2" at every instant, because base_link drives a circle of radius 1.0 and faces along it - source: test_frames.py:63-64, circle_broadcaster.py:33 and 49-52
- [ ] By hand: "The test reuses the stamp of the first answer" - source: test_frames.py:56-60
- [ ] By hand: "A real robot uses 3D transforms and quaternions; tf2 also tracks time" - source: https://docs.ros.org/en/rolling/Concepts/Intermediate/About-Tf2.html

- [ ] The work behind the post: pai-tf2-frames in physic-ai-for-everyone, merged 2026-11-16: A ROS 2 lesson on coordinate frames and tf2: a frame broadcaster, a 2D rigid transform helper with tests, exercises and an English and Vietnamese lesson page. - source: https://github.com/nghiep-pham-ecosys/physic-ai-for-everyone/commit/95922da34a15529a6e13ff145aeb513e75d65e24
- [ ] Code card: frames.py lines 31-33, shown unchanged - source: frames.py:31
- [ ] Code card: frames.py lines 16-24, shown unchanged - source: frames.py:16
- [ ] Code card: frames.py lines 36-41, shown unchanged - source: frames.py:36
- [ ] Output card: frames.expected lines 1-3 equal a fresh run of its script - source: frames.expected:1
- [ ] Code card: rigid2d.py lines 22-35, shown unchanged - source: rigid2d.py:22
- [ ] Code card: test_rigid2d.py lines 34-38, shown unchanged - source: test_rigid2d.py:34
- [ ] Code card: test_frames.py lines 49-62, shown unchanged - source: test_frames.py:49
- [ ] Code card: circle_broadcaster.py lines 41-55, shown unchanged - source: circle_broadcaster.py:41
- [ ] Code card: test_frames.py lines 62-64, shown unchanged - source: test_frames.py:62
- [ ] "It is part 1 of the Physical AI notes." (intro-8) - source: 1 at post.md:49
- [ ] "One order puts the sensor at 3.0, 0.2." (intro-10) - source: 3.0 at post.md:29, 0.2 at post.md:29
- [ ] "The other order puts it at 1.2, 2.0." (intro-11) - source: 1.2 at post.md:29, 2.0 at post.md:29
- [ ] "And the headline says: same three transforms, wrong order, 2.55 metres off." (intro-12) - source: 2.55 at post.md:17
- [ ] "First, the tree of frames that every ROS 2 robot keeps." (intro-14) - source: 2 at post.md:31
- [ ] "It comes from lesson 02 of a ROS 2 course, physic-ai-for-everyone." (a-tree-of-frames-2) - source: 02 at post.md:31, 2 at post.md:31
- [ ] "And lesson 02 is about coordinate frames, and tf2." (a-tree-of-frames-4) - source: 02 at post.md:31
- [ ] "tf2 is the ROS 2 library that keeps track of the frames." (a-tree-of-frames-6) - source: 2 at post.md:31
- [ ] "The frame tree of REP-105" (a-tree-of-frames panel) - source: 105 at post.md:73
- [ ] "The post follows REP-105, a ROS convention for frame names." (a-tree-of-frames-13) - source: 105 at post.md:73
- [ ] "And the bottom row is just 0, 0, 1." (one-transform-one-matrix-7) - source: 0 at post.md:73, 1 at post.md:73
- [ ] "It runs on Python 3.12 with the standard library only." (one-transform-one-matrix-14) - source: 3.12 at frames.py:10
- [ ] "First, odom is 2.0 metres along x of map." (the-toy-example-3) - source: 2.0 at post.md:35
- [ ] "The yaw is 0." (the-toy-example-5) - source: 0 at post.md:73
- [ ] "Second, base link is at 1, 0 in odom, turned 90 degrees left." (the-toy-example-6) - source: 1 at post.md:36, 0 at post.md:36, 90 at post.md:36
- [ ] "That is the pi over 2 in the code." (the-toy-example-7) - source: 2 at post.md:11
- [ ] "Third, the sensor is 0.2 metres straight ahead of base link." (the-toy-example-8) - source: 0.2 at frames.py:7
- [ ] "In base link, the sensor is 0.2 metres along x." (the-toy-example-13) - source: 0.2 at post.md:73
- [ ] "But base link is turned 90 degrees left." (the-toy-example-14) - source: 90 at post.md:36
- [ ] "Yes, and ahead means plus y. The sensor lands at 1, 0.2 in odom." (the-toy-example-18) - source: 1 at post.md:73, 0.2 at post.md:73
- [ ] "And odom is 2.0 metres along x of map." (the-toy-example-19) - source: 2.0 at post.md:35
- [ ] "So in map, the sensor is at 3.0, 0.2." (the-toy-example-20) - source: 3.0 at post.md:11, 0.2 at post.md:11
- [ ] "The comment says 3.0, 0.2, the same as our walk." (the-toy-example-24) - source: 3.0 at post.md:29, 0.2 at post.md:29
- [ ] "Root first, the sensor is at 3.0, 0.2." (the-wrong-order-7) - source: 3.0 at post.md:39, 0.2 at post.md:39
- [ ] "Reversed, it is at 1.2, 2.0." (the-wrong-order-8) - source: 1.2 at post.md:11, 2.0 at post.md:11
- [ ] "2.55 metres." (the-wrong-order-10) - source: 2.55 at post.md:17
- [ ] "It applies the 90 degree turn to the shift of odom, not to the sensor." (the-wrong-order-15) - source: 90 at post.md:11
- [ ] "So the 2 metres along x become 2 metres along y." (the-wrong-order-16) - source: 2 at post.md:73
- [ ] "That is where the 2.0 in the wrong answer comes from." (the-wrong-order-18) - source: 2.0 at post.md:31
- [ ] "It added a ROS 2 lesson on coordinate frames and tf2." (the-lesson-and-its-test-4) - source: 2 at post.md:31
- [ ] "It adds a 1 to the point, multiplies, and drops it again." (the-lesson-and-its-test-11) - source: 1 at post.md:73
- [ ] "A move of 1 along x, and a quarter turn." (the-lesson-and-its-test-13) - source: 1 at test_rigid2d.py:37
- [ ] "Move times turn sends the origin to 1, 0." (the-lesson-and-its-test-14) - source: 1 at test_rigid2d.py:37, 0 at test_rigid2d.py:37
- [ ] "Turn times move sends it to 0, 1." (the-lesson-and-its-test-15) - source: 0 at test_rigid2d.py:37, 1 at test_rigid2d.py:37
- [ ] "And this test uses ROS 2 itself." (the-lesson-and-its-test-18) - source: 2 at post.md:31
- [ ] "This node drives it around a circle, with a radius of 1.0 metre by default." (the-lesson-and-its-test-28) - source: 1.0 at circle_broadcaster.py:33
- [ ] "And the robot faces along the circle, 90 degrees ahead." (the-lesson-and-its-test-29) - source: 90 at circle_broadcaster.py:51
- [ ] "The sensor's distance from odom's origin is the hypot of 1.0 and 0.2." (the-lesson-and-its-test-32) - source: 1.0 at post.md:73, 0.2 at post.md:39
- [ ] "Because the sensor is always 0.2 ahead, along the circle." (the-lesson-and-its-test-33) - source: 0.2 at post.md:73
- [ ] "The lesson's own code uses numpy and ROS 2." (the-limits-16) - source: 2 at post.md:31
- [ ] "Root first: the sensor is at 3.0, 0.2" (recap card) - source: 3.0 at post.md:39, 0.2 at post.md:39
- [ ] "Reversed: 1.2, 2.0, 2.55 m off, no error" (recap card) - source: 1.2 at post.md:75, 2.0 at post.md:75, 2.55 at post.md:17
- [ ] "Multiply from the root down, and the sensor is at 3.0, 0.2." (recap-4) - source: 3.0 at post.md:39, 0.2 at post.md:39
- [ ] "Reverse the order, and it is at 1.2, 2.0, 2.55 metres away." (recap-5) - source: 1.2 at post.md:63, 2.0 at post.md:63, 2.55 at post.md:63
