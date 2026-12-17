# Fact check: Build heap in O(n): why it is not O(n log n)

Reviewed-by:
Date: 2026-12-25
Narration: bf3589739eae

Source: the study lesson build-heap.md.
Check each claim against its source, then tick it.

Note from the draft (written by the lane on 2026-12-17; narrated by the owner's clone): nothing is ticked, so the gate's
fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Lines marked "by
hand" hold a claim that the number guard cannot see.

How it is new: no earlier sample covers heaps.

Read these first:

- heap_steps.py was written for this video: a max-heap in a Python list that counts its swaps. It is not course code and
  follows no assignment.
- The script counts swaps, not time, and the video says so.
- "The sum never passes 1": 1/4 x 1 + 1/8 x 2 + 1/16 x 3 + ... = 1 (the sum of j / 2^j over all j is 2, and this sum is half
  of it).
- Opinion to confirm by Nghiep (a proposal, not found in a post or an ADR): "If I have all the items at the start, I build
  the heap once, and I don't write it myself. On random data the gap is small, so I would not rewrite working code for it."

- [ ] A full tree with 15 nodes has 1, 2, 4 and 8 nodes on its levels, and more than half are at the bottom - source: heap_steps.expected:1
- [ ] Output card: heap_steps.expected lines 1-6 equal a fresh run; 3 + 4 + 4 + 0 = 11 swaps at most - source: heap_steps.expected:1
- [ ] Output cards: heap_steps.expected lines 8-12 and 14-17 equal a fresh run - source: heap_steps.expected:8
- [ ] Code cards: heap_steps.py lines 10-20, 23-29 and 32-34, shown unchanged - source: heap_steps.py:10
- [ ] Children of position p are at 2p + 1 and 2p + 2 - source: https://docs.python.org/3/library/heapq.html (the same formula, with k)
- [ ] By hand, sink works only when both subtrees are heaps already, so the build starts with the last parent - source: https://algs4.cs.princeton.edu/24pq/ ("proceed from right to left, using sink() to make subheaps as we go")
- [ ] The numbers 1 to 7 in order need 1 + 1 + 2 = 4 swaps; 4, 5, 6 and 7 are the leaves - source: heap_steps.expected:14
- [ ] The shortcut 15 x 3 = 45 is a correct upper limit, only far too high - source: build-heap.md
- [ ] Half of the nodes fall 0 levels, a quarter 1, an eighth 2, and the sum stays under n swaps - source: build-heap.md; https://algs4.cs.princeton.edu/24pq/ ("Sink-based heap construction is linear time"; "at most n exchanges")
- [ ] By hand, adding one by one costs n log n in the worst case, because the many nodes at the bottom have the longest way up - source: https://en.wikipedia.org/wiki/Binary_heap (Williams' method)
- [ ] Rising input, 1,048,575 items: 1.00 swap per item from the bottom, 18.00 one by one - source: heap_steps.expected:11
- [ ] 1,048,555 swaps are 20 fewer than the items, and a full tree of that size has 20 levels - source: heap_steps.expected:11 (2^20 - 1 = 1,048,575)
- [ ] Rising input, 1,023 items: 0.99 and 8.01; "about a thousand times more items" is a factor of 1,025 - source: heap_steps.expected:9
- [ ] Random input, 1,048,575 items: 1.28 swaps per item one by one, 0.74 from the bottom - source: heap_steps.expected:12 (one shuffle, seed 7)
- [ ] By hand, on average, adding one by one is linear too - source: https://en.wikipedia.org/wiki/Binary_heap ("For a random heap, and for repeated insertions, the insertion operation has an average-case complexity of O(1)")
- [ ] By hand, Python's heapify is linear - source: https://docs.python.org/3/library/heapq.html ("in-place, in linear time")
- [ ] By hand, heap sort does not become linear: each removal costs up to log n swaps - source: https://algs4.cs.princeton.edu/24pq/ (heapsort: "fewer than 2 n lg n compare and exchanges")
- [ ] Quick check: 7 nodes on 3 levels, at most 2 + 1 + 1 = 4 swaps - source: build-heap.md (quiz 1)
