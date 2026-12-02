<!-- Talk file of the explainer for the lab-to-prod post 2026-12-01-physical-ai-p1 (the copy next to this file). -->
<!-- Build: just explainer samples/explainer-2026-12-01/2026-12-01-physical-ai-p1 --talk samples/explainer-2026-12-01/physical-ai-p1.talk.md -->
Title: Lab to Prod: where is the sensor? Frame order in tf2
Job: en-2026-12-01-physical-ai-p1-explainer

## Intro {classroom}
Lan: Hello, and welcome to Lab to Prod. I'm Lan.
Minh: And I'm Minh. Today we open one post and the work behind it.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[image image.png | The post of the day]
Minh: The post is called: Where is the sensor? Frame order in tf2.
Lan: It is part 1 of the Physical AI notes.
Lan: The card shows three transforms, and two ways to multiply them.
Minh: One order puts the sensor at 3.0, 0.2.
Lan: The other order puts it at 1.2, 2.0.
Minh: And the headline says: same three transforms, wrong order, 2.55 metres off.
[points Today | A tree of coordinate frames | One transform as a 3x3 matrix | The toy example: three transforms | The wrong order, and no error | The lesson's code and its test | The limits]
Minh: So what is on the menu?
Lan: First, the tree of frames that every ROS 2 robot keeps.
Minh: Then one transform, written as a small matrix.
Lan: Then the toy example, in the right order and in the wrong one.
Minh: Then the course lesson behind the post, and its test.
Lan: And at the end, what the example does not show.

## A tree of frames {cafe}
[still]
Minh: Lan, what is this post about?
Lan: It comes from lesson 02 of a ROS 2 course, physic-ai-for-everyone.
Lan: The course is written in English and in Vietnamese.
Minh: And lesson 02 is about coordinate frames, and tf2.
Lan: Right. tf2 is the ROS 2 library that keeps track of the frames.
Minh: Why does a robot need more than one frame?
Lan: Because every part of it measures from its own point of view.
Lan: A sensor sees a wall in front of the sensor, not in front of the map.
Minh: So to use that reading, we must move it into the map.
Lan: Exactly. And for that, we need to know how the frames sit inside each other.
[flow The frame tree of REP-105 | map -> odom -> base_link -> sensor]
Minh: The post follows REP-105, a ROS convention for frame names.
Lan: At the top is map, the root.
Lan: Under map is odom, and under odom is base link, the body of the robot.
Minh: And the post hangs a sensor under base link.
Lan: Each frame has one parent, except the root, map.
Minh: So the frames form a tree, not a web.
Lan: Yes. From map to any frame, there is exactly one path.
[card A transform | maps a point from the child frame | into its parent frame | a move plus a turn]
Minh: And between a parent and a child, there is a transform.
Lan: A transform maps a point from the child frame into its parent.
Minh: In the plane, that is a move and a turn.
Lan: A shift along x and y, and a rotation, the yaw.

## One transform, one matrix {desk}
[code frames.py 31-33 | frames.py: one 2D rigid transform]
Minh: Let's look at the post's script. It is called frames.py.
Lan: This function builds one transform from x, y and the yaw.
Minh: It returns a 3x3 matrix.
Lan: The top left corner holds the rotation: cosine and sine of the yaw.
Lan: The last column holds the shift, x and y.
Minh: And the bottom row is just 0, 0, 1.
Lan: That extra row lets one product do the turn and the move together.
[code frames.py 16-24 hl 22-24 | frames.py: the product of two transforms]
Minh: And how do they multiply two of them?
Lan: With the at sign, the matrix product in Python.
Lan: The class writes the product by hand, as three short loops.
Minh: So the script needs no numpy.
Lan: Right. It runs on Python 3.12 with the standard library only.
Minh: The docstring says something important, too.
Lan: Yes. It says it is a fresh version written for this post, not the lesson's code.
[card Reading a product | map-odom times odom-base | gives map-base | the inner names meet and cancel]
Minh: What does the product of two transforms mean?
Lan: Take map-odom times odom-base.
Lan: The first maps odom into map. The second maps base link into odom.
Minh: So together, they map base link straight into map.
Lan: Exactly. The odom in the middle meets itself, and drops out.

## The toy example {desk}
[code frames.py 36-41 hl 36-38 | frames.py: three transforms at one instant]
Minh: Now the three transforms of the example.
Lan: The post freezes one instant of the lesson's first exercise.
Lan: First, odom is 2.0 metres along x of map.
Minh: No turn there. The yaw is 0.
Lan: Second, base link is at 1, 0 in odom, turned 90 degrees left.
Minh: That is the pi over 2 in the code.
Lan: Third, the sensor is 0.2 metres straight ahead of base link.
Minh: So it sits on the robot's nose.
[still]
Minh: Before the code runs, can we work it out by hand?
Lan: Let's try. Start at the sensor, and walk up the tree.
Lan: In base link, the sensor is 0.2 metres along x.
Minh: But base link is turned 90 degrees left.
Lan: Right. So its x axis points along y of odom.
Minh: So the robot faces plus y.
Lan: Yes, and ahead means plus y. The sensor lands at 1, 0.2 in odom.
Minh: And odom is 2.0 metres along x of map.
Lan: So in map, the sensor is at 3.0, 0.2.
[code frames.py 36-41 hl 40 | frames.py: the root-first product]
Minh: And in the code, that is this line.
Lan: Map-odom, at odom-base, at base-sensor. Root first, from the top down.
Minh: The comment says 3.0, 0.2, the same as our walk.

## The wrong order {classroom}
[code frames.py 36-41 hl 41 | frames.py: the same three, reversed]
Minh: Now the next line. The same three transforms, in reverse.
Lan: Base-sensor, at odom-base, at map-odom.
Minh: Does Python complain?
Lan: No. Three 3x3 matrices multiply fine in any order.
[output frames.expected 1-3 hl 2-3 | python frames.py]
Minh: Let's run it.
Lan: Root first, the sensor is at 3.0, 0.2.
Lan: Reversed, it is at 1.2, 2.0.
Minh: And the distance between the two answers?
Lan: 2.55 metres.
Lan: And there is no error, and no warning. Just a wrong place.
[still]
Minh: Why is the reversed answer so far off?
Lan: Because the reversed product turns and shifts the wrong things.
Lan: It applies the 90 degree turn to the shift of odom, not to the sensor.
Minh: So the 2 metres along x become 2 metres along y.
Lan: Yes. That is where the 2.0 in the wrong answer comes from.
Minh: Matrix products do not commute. Order matters.
[points The naming rule | Write each transform as parent_child | Chain them root first | The inner names must cancel | If they do not, the order is wrong]
Minh: So how do we catch this before it reaches a robot?
Lan: The post gives a simple rule.
Lan: Name each transform parent underscore child.
Minh: Map-odom, odom-base, base-sensor.
Lan: Then read the chain. Odom meets odom, base meets base.
Minh: The inner names cancel, and we are left with map to sensor.
Lan: In the reversed chain, sensor meets odom. They do not cancel.
Minh: So the names show the bug before any number does.

## The lesson and its test {desk}
[still]
Minh: The post says this comes from a real lesson. What was merged?
Lan: A commit to the course repository, merged in November.
Lan: It added a ROS 2 lesson on coordinate frames and tf2.
Lan: A frame broadcaster, a 2D rigid transform helper with tests, and exercises.
Minh: And an English and Vietnamese lesson page.
[code rigid2d.py 22-35 | rigid2d.py: the lesson's helper]
Lan: Here is the helper. Its transform function is the same idea as the post's.
Minh: Here with numpy arrays.
Lan: And apply maps one point into the parent frame.
Minh: It adds a 1 to the point, multiplies, and drops it again.
[code test_rigid2d.py 34-38 | test_rigid2d.py: order matters]
Minh: And one of its tests is exactly the lesson of the post.
Lan: A move of 1 along x, and a quarter turn.
Lan: Move times turn sends the origin to 1, 0.
Minh: Turn times move sends it to 0, 1.
Lan: Same two transforms, two different places. The test pins that down.
[code test_frames.py 49-62 hl 54-62 | test_frames.py: tf2 against the hand-made product]
Minh: And this test uses ROS 2 itself.
Lan: It starts the lesson's frame tree, then asks tf2 for map to sensor.
Minh: That is lookup transform, from map to sensor.
Lan: tf2 walks the tree for us and returns one transform.
Lan: Then the test asks for the three steps, one parent at a time.
Minh: And it multiplies them by hand, root first.
Lan: Then it checks that both answers agree, within one millionth.
Minh: So the hand-made product and tf2 must match.
[code circle_broadcaster.py 41-55 hl 49-52 | circle_broadcaster.py: a robot that drives a circle]
Minh: Is base link fixed in that test?
Lan: No. In the running lesson, base link moves.
Lan: This node drives it around a circle, with a radius of 1.0 metre by default.
Minh: And the robot faces along the circle, 90 degrees ahead.
[code test_frames.py 62-64 hl 63-64 | test_frames.py: a check that holds at every instant]
Minh: So how can the test know where the sensor should be?
Lan: It checks a distance that does not change.
Lan: The sensor's distance from odom's origin is the hypot of 1.0 and 0.2.
Minh: Because the sensor is always 0.2 ahead, along the circle.
Lan: Right. A clever check for a moving robot.

## The limits {cafe}
[points The limits | A toy example, not real robot data | 2D only: x, y and a yaw | One frozen instant | The post's script is not the lesson's code]
Minh: What does the example not show?
Lan: The post says it plainly: it is a toy example.
Lan: The launch file says it too.
Lan: These numbers are teaching values, not robot dimensions.
Minh: And it is flat. Only x, y and a yaw.
Lan: Yes. A real robot uses 3D transforms and quaternions.
Minh: And the post freezes one instant.
Lan: Right. On a real robot, frames move, and tf2 also tracks time.
Lan: A lookup asks for a transform at a given time.
Minh: The test does that, too. It reuses the stamp of the first answer.
Lan: And the script in the post is a fresh standard-library version.
Minh: The lesson's own code uses numpy and ROS 2.
[still]
Minh: I like that the bug is silent, and the rule is so simple.
Lan: Yes. A naming rule costs nothing, and it reads like a unit check.
Minh: Like checking metres against metres in a physics formula.

## Recap {classroom}
[card Recap | Frames form a tree: map, odom, base_link, sensor | A transform maps a child point into its parent | Root first: the sensor is at 3.0, 0.2 | Reversed: 1.2, 2.0, 2.55 m off, no error | The inner names must cancel]
Lan: Let's recap.
Minh: A robot keeps a tree of frames: map, odom, base link and the sensor.
Lan: Each transform maps a point from a child frame into its parent.
Minh: Multiply from the root down, and the sensor is at 3.0, 0.2.
Lan: Reverse the order, and it is at 1.2, 2.0, 2.55 metres away.
Minh: No error, and no warning.
Lan: So name each transform parent underscore child, and check that the names cancel.
Minh: And let a test compare your hand-made product with tf2.
Lan: The script is next to the post. Run it, and try another order.
Minh: And tell us in the comments.
Minh: When a robot puts a reading in the wrong place, what do you check first?
Lan: Thanks for watching Lab to Prod. See you next time.
Minh: Bye for now.
