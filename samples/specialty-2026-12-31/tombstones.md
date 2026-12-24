# Lesson 2026-12-31: Deleting from a hash table with linear probing: tombstones

Track: data structures notes, hash tables. Our own small Python code, written for this note.

The question of the lesson: **why can't you delete a key from an open-addressing hash table by emptying its slot?** Because
an empty slot means "stop searching here", and another key may be stored behind it.

The links were opened on 2026-12-24. All tables and counts come from `tombstones.py`.

## Concept

- **Open addressing:** every slot of the table holds at most one key. When the home slot of a key is taken, the key goes to
  another slot. With **linear probing** that is the next slot, then the next one, and round again from the start.
- The home slot here is the key modulo the table size. In a table of 7 slots, 3, 10 and 17 all have home slot 3.
- A search walks the same way. It ends at the key (found) or at an empty slot (not there).
- **Tombstone:** a mark in place of a deleted key. A search walks past it. An insertion may use the slot again. OpenDSA: "the
  delete process cannot simply mark the slot as empty, because this will isolate records further down the probe sequence."
  https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html
- CPython does the same in its dict, which uses another probe order. Its source calls the mark a dummy: "Dummy slots cannot be
  made Unused again else the probe sequence in case of collision would have no way to know they were once active."
  https://github.com/python/cpython/blob/main/Objects/dictobject.c

## Worked example

### The puzzle

Seven slots, numbered 0 to 6. Put 3, 10 and 17. They want slot 3, so they land in the slots 3, 4 and 5.

1. Delete 10 by emptying slot 4. Now search for 17: slot 3 holds 3, slot 4 is empty, stop. The answer is "not found" after 2
   slots. But 17 is still in slot 5.
2. Delete 10 with a mark. Search for 17: slot 3 holds 3, slot 4 is marked, walk on, slot 5 holds 17. Found after 3 slots.

### The bug in the fix

A marked slot may be used again. A first version of `put` takes the first free slot that it meets.

1. The table is 3, mark, 17 in the slots 3, 4 and 5. Now put 17 again. In a real map that would be an update.
2. The early version stops at slot 4 and stores 17 there. Now 17 is in the table 2 times, in the slots 4 and 5.
3. Delete 17. The search meets slot 4 first and marks it. Search for 17 once more: found, in slot 5. A deleted key is back.

The right `put` remembers the first mark and walks on. If it meets the key, there is nothing to add. If it meets an empty slot, the
key is not in the table, and only then it goes into the remembered mark. OpenDSA says it like this: "to avoid inserting duplicate
keys, it will still be necessary for the search procedure to follow the probe sequence until a truly empty position has been
found". So 24, which also has home slot 3, goes into slot 4.

### Too many marks

A table with 1,009 slots and 1 living key. Other keys come and go, one after the other. Then the script searches for a key that is
not there, 2019, with home slot 1. That is a worst case: the walk starts at the first mark.

| Deleted keys before | Slots looked at | After a rebuild |
|---|---|---|
| 0 | 1 | 1 |
| 100 | 101 | 1 |
| 500 | 501 | 1 |
| 1008 | 1009 | 1 |

With 1008 marks and 1 living key there is no empty slot left. The search only ends because the walk visits each slot once. A
loop that waits for an empty slot would never end.

The rebuild makes a new table and puts the living keys in. The marks stay behind. A resize does the same work, so it is a clean-up too.

When to rebuild? If you count only the living keys, this table looks almost empty: 1 of 1009. So count the marks as used
slots. Wikipedia: these flag values "will contribute to the load factor of the hash table".
https://en.wikipedia.org/wiki/Linear_probing

### A side puzzle: quadratic probing

Quadratic probing jumps 0, 1, 4, 9 slots and so on, always from the home slot. In a table of 7, from home slot 3, the walk visits
3, 4, 0, 5, 5, 0, 4: only the 4 slots 0, 3, 4 and 5. The slots 1, 2 and 6 are never tried, even when they are empty. With a
prime table size that is at most half full, a free slot is always found. https://en.wikipedia.org/wiki/Quadratic_probing

## Edge cases

- Linear probing can also delete without marks: move later keys back into the gap, as long as they stay reachable. It needs
  more care. https://en.wikipedia.org/wiki/Linear_probing
- A search for a key that is there gets slower too, when marks stand between its home slot and its place.
- In a language with null or None as the empty value, the mark must be a different value.
- Chaining (a list in each slot) needs no marks: a key is just removed from its list.
- The script counts slots, not time.
- In the script a table entry is only a key. A real map also stores a value, and `put` on an existing key replaces it.

## Quiz

1. The slots 3, 4 and 5 hold 3, 10 and 17. Key 3 is deleted by emptying its slot. Which keys can still be found?
   Answer: none. The walk for 10 and for 17 starts at slot 3, which is empty.
2. `put` meets a mark. Why must it walk on?
   Answer: the key may be stored further on. Without the walk, it would be in the table twice.
3. A table has 1,009 slots, 1 living key and 500 marks. What does a rebuild do?
   Answer: it copies the 1 living key into a new table and drops the marks.
