<!-- Talk file of the narrated specialty explainer for the study lesson build-heap.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-25/build-heap.md --talk samples/specialty-2026-12-25/build-heap.talk.md -->
Title: Build heap in O(n): why it is not O(n log n)
Job: en-2026-12-25-build-heap-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Why build heap is O(n) and not O(n log n), counted swap by swap. With a million items in rising order, building from
  the bottom took 1.00 swap per item in a small script, and adding them one by one took 18.00.
Bullets:
- The picture: most nodes of a heap have almost no way to fall
- A count by hand for 15 nodes: 11 swaps, not 45
- The sum that never passes 1
- A Python script with a million items, worst case and random
- The surprise: on random data, the slow way is not slow
SummaryVI: Vì sao dựng heap chỉ tốn O(n) chứ không phải O(n log n)? Video đếm từng lần đổi chỗ. Cây 15 nút cần nhiều
  nhất 11 lần đổi. Với hơn một triệu số tăng dần, dựng từ dưới lên tốn 1,00 lần đổi mỗi số, còn thêm từng số một tốn
  18,00. Với dữ liệu ngẫu nhiên thì khoảng cách nhỏ hơn nhiều.
Sources:
- Algorithms, 4th edition (Sedgewick and Wayne), priority queues: https://algs4.cs.princeton.edu/24pq/
- Python docs, heapq: https://docs.python.org/3/library/heapq.html
- Binary heap: https://en.wikipedia.org/wiki/Binary_heap

## A tree with a heavy bottom
Short: Half of a heap has nothing to do | 8 of the 15 nodes are at the bottom, and they can't fall at all. | 8 trong 15 nút nằm ở đáy và không phải đi đâu cả.
[chart A heap with 15 nodes: how many on each level? | max 8 | Top level = 1 (1) | Second level = 2 (2) | Third level = 4 (4) | Bottom level = 8 (8)]
Host: Look at this tree. It has 15 nodes, on four levels.
Host: One at the top, then two, then four, and eight at the bottom.
Host: More than half of the nodes are at the bottom.
Host: Keep this picture in mind. It's the whole answer.
[points The question | One node can need log n swaps | There are n nodes | So n log n? | The real answer: O(n)]
Host: When you build a heap, one node can need up to log n swaps.
Host: And there are n nodes. So the build should cost n log n, right?
Host: No. It costs n. Fewer swaps than there are items.
Host: The script in this video counts it, with more than a million items.
Host: It took one swap per item. The other way took 18.
Host: Both numbers come from the same list.

## What one step costs
Short: How a number sinks in a heap | Swap it with its larger child until no child is larger, and count the swaps. | Đổi chỗ với con lớn hơn cho tới khi không còn con nào lớn hơn.
[points A max-heap in a list | No child is larger than its parent | Children of position p: 2p + 1 and 2p + 2 | Leaves have no children]
Host: A quick reminder. In a max-heap, no child is larger than its parent.
Host: It looks like a tree, but it lives in a plain list.
Host: You find the two children with a small formula.
[code heap_steps.py 10-20 | heap_steps.py: sink, and count the swaps]
Host: This is a sink function in Python. It moves one item down.
Host: It takes the larger child, and compares it with the item.
Host: If the child is larger, the two swap places.
Host: If not, the loop stops, and the function returns the number of swaps.
Host: So an item can fall only as far as there are levels below it.
Host: That is the key. The price depends on where the item starts.
[code heap_steps.py 32-34 | heap_steps.py: build from the bottom]
Host: And this is the whole build. It starts with the last parent.
Host: Then it goes back to the front, and sinks one parent after the other.
Host: Why from the bottom? A sink only works if both subtrees are heaps already.
Host: And the leaves are skipped. One item alone is always a heap.

## Seven numbers, step by step
Short: Build a heap with 7 numbers and 4 swaps | Start at the last parent, sink it, and go back to the front. | Bắt đầu từ nút cha cuối cùng, cho nó rơi xuống, rồi lùi dần về đầu danh sách.
[output heap_steps.expected 14-17 | heap_steps.py: the numbers 1 to 7]
Host: Let's follow one small build. The list has the numbers 1 to 7, in order.
Host: For a max-heap, that is a worst case. The largest number is last.
Host: The last parent is the 3, at position 2. Its children are 6 and 7.
Host: 7 is larger, so they swap. One swap.
Host: Next is the 2, at position 1. Its children are 4 and 5.
Host: It swaps with the 5. One more.
Host: Now the top. The 1 has two levels below it.
Host: It swaps with the 7, and then with the 6. Two swaps.
Host: And we are done. The 7 is at the top, after 4 swaps in total.
Host: Notice who did not move by itself: 4, 5, 6 and 7. They are the leaves.
Host: That's four of the seven numbers, and they cost nothing.

## Count it by hand
Short: 11 swaps, not 45 | Multiply each level by the way its nodes can really fall, and the total stays small. | Nhân số nút mỗi tầng với quãng đường thật sự có thể rơi, tổng vẫn nhỏ.
[output heap_steps.expected 1-6 | The script, level by level]
Host: Now we can count. The table shows the levels of our tree.
Host: The top node can fall 3 levels. But there is only 1 such node.
Host: On the next level, 2 nodes can fall 2 levels. That makes 4 swaps.
Host: Then 4 nodes can fall 1 level. That's 4 again.
Host: And the 8 nodes at the bottom can't fall at all.
Host: In total, 11 swaps for 15 nodes.
[chart Most swaps for 15 nodes | max 45 | The shortcut: 15 nodes x 3 levels = 45 (45) | The real count = 11 (11)]
Host: The usual shortcut says: 15 nodes times 3 levels, so 45.
Host: It isn't wrong as an upper limit. It's just far too high.
Host: It treats every node like the one at the top.
Host: The real count is 11, because most nodes have nowhere to go.
[points The same sum for any n | Half of the nodes fall 0 levels | A quarter can fall 1 level | An eighth can fall 2 levels | 1/4 x 1 + 1/8 x 2 + 1/16 x 3 + ... never passes 1 | So the build needs fewer than n swaps | source build-heap.md; the linear result is in Algorithms, 4th edition]
Host: Does this also work for a big tree? Yes.
Host: Half of the nodes fall zero levels. A quarter can fall one level.
Host: An eighth can fall two levels, and so on.
Host: The way gets longer, but the group gets smaller much faster.
Host: Add it all up, and the sum never passes 1. One swap per item.
Host: So the build needs fewer than n swaps. That is O of n.

## The other direction
Short: Why adding one by one can cost n log n | Going up, the big group at the bottom has the longest way. | Đi lên thì nhóm đông nhất ở đáy lại có đường dài nhất.
[points Two ways to build | From the bottom: all items are in the list, the parents sink | One by one: start with an empty heap, each new item rises]
Host: There is a second way. Start with an empty heap, and add one by one.
Host: Each new item starts at the bottom, and it rises.
[code heap_steps.py 23-29 | heap_steps.py: rise, and count the swaps]
Host: The code is even shorter than sink.
Host: While the parent is smaller, swap with it, and go one level up.
Host: There is only one parent, so there is only one comparison per level.
Host: That looks cheaper. But look at who has to walk.
[points Who has the long way? | Sink: the few nodes at the top | Rise: the many nodes at the bottom | Many items x a long way = n log n]
Host: The tree is the same. Only the direction is different.
Host: When items sink, the long way belongs to the few nodes at the top.
Host: When items rise, the long way belongs to the many at the bottom.
Host: And many items times a long way gives n log n, in the worst case.
Host: The picture is easier to keep in mind than the formula.
Host: In one case the crowd stays home. In the other, the crowd takes the stairs.

## A million items
Short: 1 swap per item, or 18 | The same million numbers in rising order, built in two ways and counted. | Cùng một triệu số tăng dần, dựng hai cách, đếm số lần đổi chỗ.
[output heap_steps.expected 8-12 | heap_steps.py: swaps, two ways, two inputs]
Host: So let's count for real. The script builds a heap in both ways.
Host: It adds up the swaps, and it checks that each result is really a heap.
Host: That check matters. A wrong heap can be very cheap.
Host: The number n is a full tree each time, so we can check the limit too.
Host: Look at the rising rows first. The numbers come in sorted order.
Host: The build needs 1.00 swap for each number.
Host: To be exact: 20 swaps fewer than items. The tree has 20 levels.
Host: The other way needs 18.00 for each number. Each new item is the largest so far.
Host: So it rises all the way to the top, every time.
[chart Swaps per item, rising input | max 18 | From the bottom, 1,023 items = 0.99 (0.99) | From the bottom, 1,048,575 items = 1 (1.00) | One by one, 1,023 items = 8.01 (8.01) | One by one, 1,048,575 items = 18 (18.00)]
Host: Now compare the small input with the large one.
Host: The large one has about a thousand times more items.
Host: From the bottom, the cost per item stays at about 1.
Host: One by one, an item of the small input costs 8.01.
Host: And an item of the large input costs 18.00.
Host: That's what n log n looks like. More items, and each one costs more.
[output heap_steps.expected 8-12 hl 10-10, 12-12 | The random rows]
Host: And now the surprise. Look at the random rows.
Host: Random numbers, added singly, need only 1.28 swaps each.
Host: That's not 18. It's close to the fast way, with 0.74.
Host: This is not luck. On average, adding one by one is linear too.
Host: A random new number is usually small enough to stay near the bottom.
Host: Only the worst case is n log n. And sorted data does happen.

## What I take from this
Short: Use heapify, but don't rewrite everything | The build wins in the worst case; on random data the gap is small. | Dựng một lần thắng ở trường hợp xấu nhất, còn dữ liệu ngẫu nhiên thì chênh ít.
[points My rule | All items are there at the start: build once | In Python: heapq.heapify, a min-heap | Items arrive one at a time: just add them | The limit: on random data, the gap is small | source my own opinion; heapify is linear in the Python docs]
Host: So here is what I take from this.
Host: If I have all the items at the start, I build the heap once.
Host: And I don't write it myself. Python has heapify.
Host: It is linear, but it builds a min-heap.
Host: The limit: on random data, the gap is small.
Host: I would not rewrite working code for it.
Host: I want the build for the bad days, when the order is the worst.
[points What if items arrive later? | All items at the start: build once | A stream of items: add each one | Both in one program: build first, then add]
Host: What if the items come in one at a time, like a stream?
Host: Then there is nothing to build. Add each one, and pay for the rise.
Host: And if you have a big list first, and a stream later, do both.
Host: Build once from the list, then add the new ones.
[points Two traps | "The build is O(n), so heap sort is too": no, taking items out costs up to log n each | Swaps are not seconds: the script counts work, not time]
Host: Two traps. Heap sort does not become linear.
Host: The build is cheap, but you still take out every item.
Host: And each time, the heap has to repair itself, with up to log n swaps.
Host: The second trap: swaps are not seconds. The script counts work, not time.
[points Quick check | A full tree: 7 nodes on 3 levels | How many swaps at most, from the bottom?]
Host: One question for you. A full tree has 7 nodes on 3 levels.
Host: How many swaps can the build need, at most?
Host: The answer is 4. Two for the top node, and one for each node below it.
Host: The other four nodes are leaves. They stay home.
[points One more | A max-heap, rising numbers, one by one | Why is it so slow?]
Host: And one more. Why is adding rising numbers to a max-heap so slow?
Host: Because each new number is the largest so far.
Host: It starts at the bottom, and has to go all the way to the top.
Host: The script and the fact check are linked in the description.
Host: The voice you heard is my own voice, cloned by a local AI model.
