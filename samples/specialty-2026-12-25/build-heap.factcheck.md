# Fact check: Build heap in O(n): why it is not O(n log n)

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-25
Narration: f78c50b80625

Source: the study lesson build-heap.md.
Check each claim against its source, then tick it.

Note from the draft (2026-12-17; narrated by the owner's clone): nothing is ticked, so the gate's
fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Lines marked "by
hand" hold a claim that the number guard cannot see.

How it is new: no earlier sample covers heaps.

Read these first:

- heap_steps.py was written for this video: a max-heap in a Python list that counts its swaps. It is not course code and
  follows no assignment.
- The script counts swaps, not time, and the video says so.
- "The sum never passes 1": 1/4 x 1 + 1/8 x 2 + 1/16 x 3 + ... = 1 (the sum of j / 2^j over all j is 2, and this sum is half
  of it).
- Opinion of the author: "If I have all the items at the start, I build the heap once. And I don't write it myself." The limit
  is said: on random data the gap is small.
- The worst order depends on the heap. Rising numbers are bad for this max-heap. For the min-heap of heapq, falling numbers
  are (65,535 pushes: 1.00 comparison per item rising, 14.00 falling; counted on 2026-12-17 with Python 3.12).

- [x] A full tree with 15 nodes has 1, 2, 4 and 8 nodes on its levels, and more than half are at the bottom - source: heap_steps.expected:1
- [x] Output card: heap_steps.expected lines 1-6 equal a fresh run; 3 + 4 + 4 + 0 = 11 swaps at most - source: heap_steps.expected:1
- [x] Output cards: heap_steps.expected lines 8-12 and 14-17 equal a fresh run - source: heap_steps.expected:8
- [x] Code cards: heap_steps.py lines 10-20, 23-29 and 32-34, shown unchanged - source: heap_steps.py:10
- [x] Children of position p are at 2p + 1 and 2p + 2 - source: https://docs.python.org/3/library/heapq.html (the same formula, with k)
- [x] By hand, sink works only when both subtrees are heaps already, so the build starts with the last parent - source: https://algs4.cs.princeton.edu/24pq/ ("proceed from right to left, using sink() to make subheaps as we go")
- [x] The numbers 1 to 7 in order are a worst case for a max-heap (4 is the maximum for 7 nodes) and need 1 + 1 + 2 = 4 swaps; 4, 5, 6 and 7 are the leaves - source: heap_steps.expected:14
- [x] The shortcut 15 x 3 = 45 is a correct upper limit, only far too high - source: build-heap.md
- [x] Half of the nodes fall 0 levels, a quarter 1, an eighth 2, and the sum stays under n swaps - source: build-heap.md; https://algs4.cs.princeton.edu/24pq/ ("Sink-based heap construction is linear time"; "at most n exchanges")
- [x] By hand, adding one by one costs n log n in the worst case, because the many nodes at the bottom have the longest way up - source: https://en.wikipedia.org/wiki/Binary_heap (Williams' method)
- [x] Rising input, 1,048,575 items: 1.00 swap per item from the bottom, 18.00 one by one - source: heap_steps.expected:11
- [x] 1,048,555 swaps are 20 fewer than the items, and a full tree of that size has 20 levels - source: heap_steps.expected:11 (2^20 - 1 = 1,048,575)
- [x] Rising input, 1,023 items: 0.99 and 8.01; "about a thousand times more items" is a factor of 1,025 - source: heap_steps.expected:9
- [x] Random input, 1,048,575 items: 1.28 swaps per item one by one, 0.74 from the bottom - source: heap_steps.expected:12 (one shuffle, seed 7)
- [x] By hand, on average, adding one by one is linear too - source: https://en.wikipedia.org/wiki/Binary_heap ("For a random heap, and for repeated insertions, the insertion operation has an average-case complexity of O(1)")
- [x] By hand, Python's heapify is linear and builds a min-heap - source: https://docs.python.org/3/library/heapq.html ("into a min-heap, in-place, in linear time"; heapify_max was added in 3.14)
- [x] By hand, heap sort does not become linear: each removal costs up to log n swaps - source: https://algs4.cs.princeton.edu/24pq/ (heapsort: "fewer than 2 n lg n compare and exchanges")
- [x] Quick check: 7 nodes on 3 levels, at most 2 + 1 + 1 = 4 swaps - source: build-heap.md (quiz 1)
