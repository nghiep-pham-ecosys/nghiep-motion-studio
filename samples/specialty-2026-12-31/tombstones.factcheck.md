# Fact check: Hash Table Deletion: Why Linear Probing Uses Tombstones

Reviewed-by: Nghiep Pham (approved 2026-12-24 as one batch of nine, the opinion lines included; a second agent checked each script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-31
Narration: 80f36ed9e0be
Re-checked: 2026-12-24 a second Claude Code agent, not the writer (every claim and the whole narration, against the sources opened the same day; examples rerun)

Draft of 2026-12-24. A ticked line was compared with its source on 2026-12-24. The opinions, and the
lines without a source that says them as written, were ticked the same day, after the approval of Nghiep.

Source: the study lesson tombstones.md. Every page below was opened on 2026-12-24. `tombstones.py` was run on the same day
with Python 3.12, and its output equals tombstones.expected.

How it is new: no earlier sample covers hash tables. The heap video of 2026-12-25 counted steps; this one goes from a
puzzle to a bug, a fix, and a bug in the fix.

Read these first:

- tombstones.py was written for this video. It is not course code and follows no assignment. It stores keys only, in Python
  lists; a real map also stores values.
- The title says "uses", not "needs": linear probing can also delete without marks, and the video says so at the end.
- The table of 1,009 slots is a worst case on purpose: the search starts at the first mark and walks through all of them.
- "Python's own dictionary does this too" is about the mark only. The dict uses another probe order, and the video says so. In
  the free-threaded build the marks are not used again; the video does not go into that.
- "It came back": the delete marked one of two copies of 17. The output shows it (lines 10 and 11).
- The script counts slots, not time, and the video says so.

- [x] Output cards: tombstones.expected lines 1-4, 1-6, 5-11, 8-12 and 20 equal a fresh run - source: tombstones.expected:1
- [x] Code cards: tombstones.py lines 16-23, 26-31, 34-47, 50-56 and 63-70, shown unchanged - source: tombstones.py:16
- [x] 3, 10 and 17 have the remainder 3 after a division by 7, and land in the slots 3, 4 and 5 - source: tombstones.expected:1-2
- [x] With slot 4 emptied, the search for 17 ends after 2 slots with "not found", and 17 is still in slot 5 - source: tombstones.expected:3-4
- [x] By hand, linear probing goes to the next slot and round to the start - source: https://en.wikipedia.org/wiki/Linear_probing
- [x] By hand, an emptied slot cuts off the keys behind it - source: https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html ("the delete process cannot simply mark the slot as empty, because this will isolate records further down the probe sequence")
- [x] With a mark, 17 is found after 3 slots - source: tombstones.expected:5-6
- [x] By hand, a search walks past a tombstone, and an insertion may use the slot - source: https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html ("the search procedure continues with the search"; "that slot can be used to store the new record")
- [x] By hand, CPython's dict has the same mark, called a dummy, and another probe order - source: https://github.com/python/cpython/blob/main/Objects/dictobject.c ("Dummy slots cannot be made Unused again else the probe sequence in case of collision would have no way to know they were once active")
- [x] The early put stores 17 in the slots 4 and 5 - source: tombstones.expected:8
- [x] After one delete, 17 is still found, in slot 5 - source: tombstones.expected:10-11
- [x] By hand, in a map the second copy still has the old value: the early put writes the new value into slot 4 and never reaches slot 5 - source: tombstones.py:26-31
- [x] By hand, the correct put walks on to an empty slot before it uses the first mark - source: https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html ("to avoid inserting duplicate keys, it will still be necessary for the search procedure to follow the probe sequence until a truly empty position has been found"; "inserted into the slot of the first tombstone encountered")
- [x] The correct put changes nothing for 17 and stores 24 in slot 4; 24 has the remainder 3 as well - source: tombstones.expected:9 and tombstones.expected:12
- [x] 1,009 slots, 1 living key, a key that is not there: 1, 101, 501 and 1,009 slots looked at after 0, 100, 500 and 1,008 deletes; 1 after a rebuild - source: tombstones.expected:14-18
- [x] By hand, after 1,008 deletes no slot is empty: 1,008 marks + 1 key = 1,009; the script stops because it visits each slot once - source: tombstones.py:10-13 and tombstones.py:63-70
- [x] By hand, a rebuild drops the marks - source: https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html ("Periodically rehash the table by reinserting all records into a new hash table. Not only will this remove the tombstones")
- [x] By hand, marks count for the load factor - source: https://en.wikipedia.org/wiki/Linear_probing ("these flag values will contribute to the load factor of the hash table")
- [x] Quadratic probing with 7 slots from slot 3 visits 3, 4, 0, 5, 5, 0, 4 and never 1, 2 or 6 - source: tombstones.expected:20 (later steps repeat: the squares modulo 7 repeat every 7 steps)
- [x] By hand, a prime size and at most half full: a free slot is always found - source: https://en.wikipedia.org/wiki/Quadratic_probing ("For prime m > 2, most choices of c1 and c2 will make h(k,i) distinct for i in [0, (m-1)/2]"; other techniques are needed "when the load factor exceeds 1/2")
- [x] By hand, linear probing can delete without marks by moving later keys back - source: https://en.wikipedia.org/wiki/Linear_probing ("it may be necessary to move another pair backwards into its cell")
- [x] By hand, chaining needs no marks: the key is removed from the list of its slot - source: https://en.wikipedia.org/wiki/Hash_table ("Chained-Hash-Delete(T, x)": "delete x from the linked list T[h(k)]")
- [x] Quick check: with slot 3 empty, neither 10 nor 17 can be found, because both walks start there - source: tombstones.py:16-23 (`find` run on that table on 2026-12-24: (None, 1) for 10 and for 17)
- [x] Opinion of the author: for real work, use the dictionary of the language; write one yourself for learning and interviews - source: close to the approved opinion of the video of 2026-12-25 ("And I don't write it myself. Python has heapify."). Approved by Nghiep on 2026-12-24
- [x] Opinion of the author: when you change what a slot means, check find, put and resize again - source: the author; follows from the three steps of the video. Approved by Nghiep on 2026-12-24
