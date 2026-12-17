# Lesson 2026-12-25: Why building a heap is O(n), and not O(n log n)

Track: data structures notes, heaps. Our own small Python code, written for this note.

The question of the lesson: **one step of a heap can cost log n swaps, and a build does such a step for about half of the
items. So why is the whole build O(n)?** Because most items sit near the bottom, where there is almost no way to go down.

The links were opened on 2026-12-17. All counts come from `heap_steps.py`.

## Concept

A max-heap is a tree in which no child is larger than its parent. It lives in a plain list: the children of position p are
at 2p + 1 and 2p + 2.

- **Sink:** move an item down, and swap it with its larger child, until no child is larger. Cost: at most the number of
  levels below it.
- **Rise:** move an item up until its parent is not smaller. Cost: at most the number of levels above it.
- **Build from the bottom:** put all items in the list, then sink each parent, starting with the last one. The leaves need
  nothing.
- **Build one by one:** add one item at a time at the end, and let it rise.

Sedgewick and Wayne: "Sink-based heap construction is linear time", with at most 2n compares and n exchanges (the second
part is an exercise on their page). https://algs4.cs.princeton.edu/24pq/
Python says the same about its own function: `heapq.heapify` turns a list into a heap "in-place, in linear time".
https://docs.python.org/3/library/heapq.html

## Worked example

### Count a tree of 15 nodes

| Level | Nodes | Most swaps down for each | Together |
|---|---|---|---|
| top | 1 | 3 | 3 |
| second | 2 | 2 | 4 |
| third | 4 | 1 | 4 |
| bottom | 8 | 0 | 0 |

In total 11 swaps for 15 nodes. The usual shortcut says 15 nodes times 3 levels = 45, and that is far too much: only one
node can fall 3 levels.

### Seven numbers, step by step

Start with the list [1, 2, 3, 4, 5, 6, 7], a worst case for a max-heap. The parents are at the positions 2, 1 and 0.

1. Sink the 3 at position 2. Its children are 6 and 7. It swaps with 7: 1 swap.
2. Sink the 2 at position 1. Its children are 4 and 5. It swaps with 5: 1 swap.
3. Sink the 1 at position 0. Its children are 5 and 7. It swaps with 7, then with 6: 2 swaps.

In total 4 swaps, and the list is [7, 5, 6, 4, 2, 1, 3]. The numbers 4, 5, 6 and 7 were leaves, and nobody had to sink them.

### The general argument

In a full tree about half of the nodes are leaves and fall 0 levels, a quarter can fall 1, an eighth can fall 2, and so on:

n x (1/4 x 1 + 1/8 x 2 + 1/16 x 3 + ...) = n x 1

The sum in the brackets never passes 1, however tall the tree is. So the build needs fewer than n swaps. For a full tree
the exact maximum is n minus the number of levels: 15 - 4 = 11.

Going up is the opposite. The bottom half of the nodes has the longest way, about log n levels. Many items times a long way
gives n log n in the worst case.

### Count it for real

Real output (the second table took a few seconds; the last part is the step-by-step list from above):

```text
level  nodes  most swaps down  nodes x swaps
    0      1                3              3
    1      2                2              4
    2      4                1              4
    3      8                0              0
total for 15 nodes: 11

input           n   from the bottom  per item  one by one  per item
rising      1,023             1,013      0.99       8,194      8.01
random      1,023               774      0.76       1,330      1.30
rising  1,048,575         1,048,555      1.00  18,874,370     18.00
random  1,048,575           779,853      0.74   1,343,310      1.28

the list                [1, 2, 3, 4, 5, 6, 7]
sink the 3: 1 swap      [1, 2, 7, 4, 5, 6, 3]
sink the 2: 1 swap      [1, 5, 7, 4, 2, 6, 3]
sink the 1: 2 swaps     [7, 5, 6, 4, 2, 1, 3]
```

- **Rising input** (0, 1, 2, ...) is a worst case for this max-heap. From the bottom: 1.00 swap per item. One by one: 18.00.
- 1,048,555 is 1,048,575 minus 20 levels, exactly the maximum from the argument above.
- 1,000 times more items: the cost per item stays at 1 from the bottom, and grows from 8 to 18 one by one.
- **Random input** is the surprise: one by one costs only 1.28 swaps per item. Adding one by one is linear on average; only
  its worst case is n log n: a random new number is usually small enough to stay near the bottom. https://en.wikipedia.org/wiki/Binary_heap

## What I take from this

When all items are there at the start, I build once, from the bottom, and I let the library do it. In Python that is
`heapq.heapify`: linear, but it builds a min-heap (`heapify_max` exists from Python 3.14). The limit: on random data the gap
is small, 0.74 against 1.28 swaps per item. I would not rewrite working code for that. The reason to prefer the build is
the worst order: rising numbers for a max-heap, falling numbers for a min-heap.

## Edge cases

- "Build is O(n), so heap sort is O(n)": no. Taking the items out again costs up to log n each, n log n in the worst case.
- Build from the top down with sink: wrong result. A parent can only sink correctly when both subtrees are heaps already.
- Items that arrive one at a time: there is nothing to build. Add each one, and pay for the rise.
- A list with 0 or 1 items is a heap already.
- Swaps are not seconds. The script counts work; it does not measure time.

## Quiz

1. A full tree has 7 nodes on 3 levels. How many swaps can the build from the bottom need at most?
   Answer: 7 - 3 = 4. The top node can fall 2 levels, the two nodes below it 1 level each.
2. Which nodes cost nothing in the build from the bottom, and how many are there?
   Answer: The leaves, about half of all nodes.
3. Why is adding rising numbers to a max-heap, one by one, so slow?
   Answer: Each new item is the largest so far, so it rises to the top. About half of the items start at the bottom level.
4. You get the numbers as a stream, one per second. Which way do you use?
   Answer: Add one by one. The build from the bottom needs all items at the start.
