<!-- Talk file of the narrated specialty explainer for the study lesson tombstones.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-31/tombstones.md --talk samples/specialty-2026-12-31/tombstones.talk.md -->
<!-- Thumbnail: "Delete 10" / "Lose 17" -->
Title: Hash Table Deletion: Why Linear Probing Uses Tombstones
Job: en-2026-12-31-tombstones-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Delete 10 from this hash table, and 17 is lost, although it never moved. The usual fix is a tombstone, and the
  tombstone brings two problems of its own: a key stored twice, and a search that looks at 1,009 slots for nothing.
Bullets:
- The puzzle: seven slots, and one delete that hides another key
- The fix: a mark that says "deleted, but walk on"
- The bug in the fix: put stores the same key twice
- Too many marks: 1 living key, and 1,009 slots to look at
- A side puzzle with quadratic probing
SummaryVI: Xoá số 10 khỏi bảng băm, và số 17 biến mất dù nó vẫn nằm yên trong bảng. Video cho thấy vì sao linear probing thường
  đánh dấu ô đã xoá (tombstone), vì sao hàm put viết vội lại lưu một khoá hai lần, và vì sao quá nhiều dấu làm việc tìm
  kiếm phải xem hết 1.009 ô cho tới khi dựng lại bảng. Có code Python chạy thật.
Sources:
- OpenDSA, hashing deletion: https://opendsa-server.cs.vt.edu/ODSA/Books/CS3/html/HashDel.html
- CPython, dictobject.c: https://github.com/python/cpython/blob/main/Objects/dictobject.c
- Linear probing: https://en.wikipedia.org/wiki/Linear_probing
- Quadratic probing: https://en.wikipedia.org/wiki/Quadratic_probing

## Seven slots, one missing key
Short: Delete 10, and 17 is gone | 17 is still in the table, but the search stops one slot too early. | Số 17 vẫn còn trong bảng, nhưng lượt tìm dừng sớm mất một ô.
[output tombstones.expected 1-4 | Seven slots. Can you spot the problem?]
Host: Here is a hash table with seven slots. It holds 3, 10 and 17.
Host: I delete the 10. I just empty its slot.
Host: Then I search for 17. The answer: not found.
Host: But look at slot 5. The 17 is still there.
Host: The empty slot told the search to stop. That's the whole bug.
Host: The usual fix is a mark in that slot, called a tombstone.
Host: And the mark has two traps of its own. We'll walk into both.

## How a key finds its slot
[points Linear probing | Home slot: the key modulo 7 | 3, 10 and 17: all want slot 3 | Slot taken? Try the next one | source tombstones.md]
Host: First, how did they get there?
Host: The home slot is the remainder after a division by 7.
Host: For 3, 10 and 17, that is always 3. All of them want the same slot.
Host: The 3 comes first, and gets it.
Host: The 10 finds slot 3 taken, and moves on to slot 4.
Host: The 17 has to walk two steps, to slot 5.
Host: This is linear probing. One key per slot, and if it's taken, try the next.
Host: After the last slot, it goes round to slot 0.
[code tombstones.py 16-23 hl 21-22 | tombstones.py: find]
Host: A search has to walk the same way.
Host: It starts at the home slot, and looks at one slot after the other.
Host: If the key is there, it's done.
Host: And if the slot is empty, it's done as well.
Host: Why? Because the key would have taken this slot, if it had come this far.
Host: That rule makes a search short. And it is only true if nobody empties a slot.
Host: Now go back to our delete. It broke exactly this rule.
Host: The 17 did walk past slot 4. But the slot now says that nobody did.

## The mark that says walk on
Short: Mark the slot, don't empty it | A tombstone says: something was here, so keep walking. | Dấu xoá nói rằng: chỗ này từng có khoá, hãy đi tiếp.
[output tombstones.expected 1-6 hl 5-6 | The same delete, with a mark]
Host: So let's delete the 10 again. This time, slot 4 gets a mark.
Host: Search for 17. Slot 3 holds the 3. Walk on.
Host: Slot 4 is marked. It's not our key, but it's not empty. Walk on.
Host: Slot 5: there it is. Found, after 3 slots.
[points Three kinds of slots | Empty: never used, the search stops | A key: compare it | A mark: deleted, walk on | source OpenDSA, hashing deletion]
Host: So a slot now has three states, not two.
Host: Empty means: no key was ever stored here.
Host: The mark means: somebody was here, so keep going.
Host: The search code did not change at all. It only stops at an empty slot.
Host: The number of slots is part of the price. The 10 is gone, but we still walk past it.
Host: Remember that price. It comes back later.
Host: Python's own dictionary does this too. It uses another probe order.
Host: But its source code has the same mark. There, it's called a dummy.

## The second bug: 17, twice
Short: The bug inside the fix | A put that grabs the first tombstone can store the same key twice. | Hàm put chiếm ngay ô đánh dấu đầu tiên có thể lưu một khoá hai lần.
[code tombstones.py 26-31 hl 29-30 | tombstones.py: put, too early]
Host: A marked slot is free. It would be a waste not to use it again.
Host: So here is a put that takes the first slot it can get.
Host: Empty, or marked, or the same key. It looks fine.
Host: Take a moment. What happens if I put 17 again?
[output tombstones.expected 5-11 hl 8-8 | Put 17 a second time]
Host: It starts at slot 3. Taken. Then slot 4. A mark, so it's free.
Host: And 17 goes in. Now 17 is in the table twice.
Host: The function never asked if 17 was further on.
[output tombstones.expected 5-11 hl 10-11 | Then delete 17]
Host: Is that bad? Delete 17, and see.
Host: The delete finds the first copy, and marks it.
Host: Now search for 17. Found, in slot 5.
Host: You deleted a key, and it came back. Good luck finding that one.
Host: A small test would not see it. Put a key, delete it, and all looks fine.
Host: You need the same key twice, with a mark before it.
Host: In a real map it can be worse. The second copy still has the old value.
[code tombstones.py 34-47 hl 39-43 | tombstones.py: put, correct]
Host: Here is the correct version.
Host: It remembers the first mark. But it does not write anything yet.
Host: It walks on, until it meets the key, or an empty slot.
Host: The key? Then there is nothing to add.
Host: An empty slot? Now we know that the key is not in the table.
Host: Only then it goes back, and uses the mark.
[output tombstones.expected 8-12 hl 9-9, 12-12 | The correct put]
Host: Put 17 again: nothing changes. That's right.
Host: Put 24, a new key with the same home slot. It lands on the mark, in slot 4.
Host: So the slot is used again, and no key is stored twice.
Host: The price is a longer walk. Even a new key has to go to the end of its row.

## A table full of ghosts
Short: 1 key in the table, 1,009 slots to search | Tombstones never leave by themselves, and one search can have to walk past them all. | Dấu xoá không tự mất đi, và có lượt tìm phải đi qua tất cả.
[code tombstones.py 63-70 hl 67-69 | tombstones.py: keys that come and go]
Host: Now the third problem. A mark never goes back to empty.
Host: This function keeps one key in the table. The others come and go.
Host: Each one leaves a mark behind.
Host: Then the script searches for a key that is not there.
[chart Slots looked at, 1 living key | max 1009 | No deletes = 1 (1) | 100 deletes = 101 (101) | 500 deletes = 501 (501) | 1008 deletes = 1009 (1,009) | source tombstones.expected, a worst case]
Host: In a fresh table, it looks at 1 slot.
Host: After 100 deletes, it looks at 101. After 500, it's 501.
Host: And at the end, it looks at the whole table. For one living key.
Host: The table is not full of data. It is full of memories.
Host: To be fair, this is a worst case. The search starts at the first mark.
Host: And did you notice? At the end, there is no empty slot left at all.
Host: A loop that waits for an empty slot would never stop.
Host: So one more delete turns a slow search into a program that hangs.
Host: The one in the script stops, because it visits each slot only once.
[code tombstones.py 50-56 hl 53-55 | tombstones.py: rebuild]
Host: The repair is simple. Make a new table, and put the living keys in.
Host: The marks stay behind. A resize does the same work.
Host: After that, the same search looks at 1 slot again.
Host: Notice that it needs no delete, and no special cases.
Host: It walks over the old table once, and skips everything that is not a key.
[points When to rebuild | Count living keys only: 1 of 1009, it looks almost empty | Count the marks as used slots too | Then the table asks for a rebuild in time | source Wikipedia, linear probing]
Host: But when? Here is a mistake that is easy to make.
Host: If you count only the living keys, this table looks almost empty.
Host: So it never grows, and it never gets cleaned.
Host: Count the marks as used slots too. Then the table asks for help in time.

## Side puzzle: slots nobody visits
[output tombstones.expected 20 | Quadratic probing, 7 slots]
Host: One short puzzle. There is another way to walk, called quadratic probing.
Host: It jumps 0, 1, 4, then 9 slots from home, and so on.
Host: In a table of seven, starting at slot 3, where does it go?
Host: 3, 4, 0, 5. And then the same ones again.
Host: Slots 1, 2 and 6 are never visited, even when they are empty.
Host: So a put can fail in a table that still has room.
Host: Linear probing can't have this problem. It visits every slot.
Host: The usual rule: a prime size, and never more than half full.

## Which one I would write
[points Before you write one | Three states: empty, key, mark | put: remember the mark, walk on | Count the marks, and rebuild | At work: use the dictionary of the language | source my own view]
Host: So, before you write one yourself.
Host: The delete is one line. The hard part is what it does to the others.
Host: If you change what a slot means, check find, put and resize again.
Host: In this video, find was fine, put was wrong, and resize was the cleaner.
Host: And for real work, I use the dictionary that the language gives me.
Host: Writing one yourself is for learning, and for interviews.
[points Limits | The script counts slots, not time | Linear probing can also delete without marks: move keys back | Chaining needs no marks | source tombstones.md]
Host: The limits. This script counts slots. It doesn't measure time.
Host: And marks are not the only way. You can also move later keys back into the gap.
Host: That works for linear probing, but it needs more care.
[points Your turn | 3, 10 and 17 in the slots 3, 4 and 5 | Empty the slot of 3 | Which keys can you still find?]
Host: Back to the first table once more: 3, 10, 17.
Host: This time, somebody empties the slot of 3. Which keys can you still find?
Host: Think of the walk for the 10, and the walk for the 17.
Host: None. Both walks start at slot 3, and it is empty.
Host: One wrong delete, and the whole table looks empty.
Host: The script and the fact check are linked in the description.
