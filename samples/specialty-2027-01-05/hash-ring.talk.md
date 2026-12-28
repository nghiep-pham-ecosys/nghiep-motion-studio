<!-- Talk file of the narrated specialty explainer for the study lesson hash-ring.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2027-01-05/hash-ring.md --talk samples/specialty-2027-01-05/hash-ring.talk.md -->
<!-- Thumbnail: "+1 server" / "80% of keys move" -->
Title: Consistent Hashing Explained: Add a Server, Keep Your Cache
Job: en-2027-01-05-hash-ring-explainer
Lang: en
Narrator: Nghiep | @host
Hook: I added one server to four in a small Python test, and 7,962 of 10,000 keys changed their place. With a hash ring it was
  2,088. The ring has a weak spot too, and one server ended up with more than four times the keys of another.
Bullets:
- Why a remainder moves 80 percent of the keys, worked out by hand
- The hash ring in a few lines of Python, with a sorted list and a binary search
- One point per server is not enough, 716 keys against 3,309
- What happens to the neighbour when a server fails
- When I would not use a ring
SummaryVI: Thêm một server vào cụm bốn server, và 7.962 trên 10.000 khoá phải đổi chỗ nếu dùng phép chia lấy dư. Với hash ring, con
  số là 2.088. Video tính tay vì sao lại là 80%, viết hash ring bằng vài dòng Python, rồi chỉ ra điểm yếu khi mỗi server
  chỉ có một điểm trên vòng tròn, và chuyện gì xảy ra với server bên cạnh khi một server hỏng.
Sources:
- Karger and others, Consistent hashing and random trees (1997): https://doi.org/10.1145/258533.258660
- Amazon's Dynamo paper: https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html
- Cassandra, the token ring: https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html
- nginx, hash with consistent: https://nginx.org/en/docs/http/ngx_http_upstream_module.html
- Envoy, ring hash: https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers
- Redis Cluster, hash slots: https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/

## One more server, 7,962 lost keys
Short: Add 1 server, and 80% of the keys move | A remainder depends on the number of servers, so one more server changes almost everything. | Phép chia lấy dư phụ thuộc số server, nên thêm một server là gần như đổi hết.
[chart Keys that move, of 10,000 | max 7962 | Modulo = 7962 (7,962) | Hash ring = 2088 (2,088) | A fair share for one of five = 2000 (2,000) | source hash_ring.expected]
Host: You have four cache servers, and you add one more.
Host: How many keys change their server?
Host: With the usual formula, 80 percent. With a hash ring, 21.
Host: That's the difference between a quiet evening and a database on fire.
Host: Because a key that moves is not in the new cache. So the database gets the question.
Host: The ring is a few lines of Python. But the simple version has a trap.
Host: One server gets more than four times the keys of another.

## The remainder trick
[code hash_ring.py 15-21 hl 21-21 | hash_ring.py: hash the key, take the remainder]
Host: Here is the usual formula. Turn the key into a big number.
Host: Divide by the number of servers, and take the remainder.
Host: It's one line, and it spreads the keys evenly.
Host: And while the number of servers stays the same, there's nothing wrong with it.
[points By hand: 4 servers become 5 | A key stays if both remainders are the same | From 0 to 19, that's 0, 1, 2 and 3 | 4 of 20 stay: 20 % | 80 % move | source hash-ring.md]
Host: But now 4 becomes 5. Which keys may stay?
Host: Only those where both remainders are the same.
Host: Try the numbers from 0 to 19. It works for 0, 1, 2 and 3.
Host: And after that, never. The number 4 gives 0 and 4. Different servers.
Host: So 4 of 20 stay. That's 20 percent. All the others move.
[output hash_ring.expected 1-3 hl 2-2 | Four servers, then five]
Host: The script says the same: 7,962 of 10,000.
Host: And look at the number on the right.
Host: 5,926 keys move from one old server to another old one.
Host: Nobody needed that. They only move because the formula changed.
[output hash_ring.expected 5-9 hl 9-9 | More servers, and it gets worse]
Host: You might hope that this gets better with more servers.
Host: It gets worse. From 49 to 50, it's 98 percent.
Host: You add 2 percent more room, and you lose almost the whole cache.
[points The kind case: 4 servers become 8 | Half of the keys stay | Every old server gives half of its keys to one new server | But you pay for 4 new servers at once | source hash-ring.md]
Host: There is one kind case. If you double the servers, half of the keys stay.
Host: Each old server gives half of its keys to one new one.
Host: It's a neat trick. But you have to buy 4 servers, not one.

## Put the servers on a circle
Short: The hash ring in one picture | A key belongs to the next server, clockwise, so a new server only takes keys from one neighbour. | Mỗi khoá thuộc về server kế tiếp theo chiều kim đồng hồ, nên server mới chỉ lấy khoá của một hàng xóm.
[image ring.png | Five servers, one place each | source ring.typ, drawn by code from hash_ring.py]
Host: So we need a rule without the number of servers in it.
Host: Here's the idea. Think of all hash values as a circle.
Host: Hash the name of each server. That gives it a place.
Host: Hash the key. That gives it a place too.
Host: Then walk clockwise. The first server that you meet has the key.
Host: Now server 5 joins, the orange one. What changes?
Host: Only the orange part. Before, those keys walked on to server 3.
Host: Now they stop at server 5. Everybody else stays at home.
Host: David Karger and others published the idea in 1997, as consistent hashing.
[code hash_ring.py 24-31 hl 26-26, 30-30 | hash_ring.py: the ring]
Host: In code, the circle is just a sorted list.
Host: To find a server, a binary search looks for the next entry.
Host: And the remainder is back, but only for the last step.
Host: After the end of the list, you start at the front again. That closes the circle.
Host: One warning, if you write this in Python.
Host: Don't use the built-in hash function for the keys.
Host: For a text, it gives another number each time you start Python.
Host: So two programs would draw two different circles.
Host: One writes a key to server 2, and the other one looks for it on server 4.
Host: No error, no crash. Just a cache that misses most of the time.
Host: That's why the script uses SHA-256. It gives the same number everywhere.
[output hash_ring.expected 1-3 hl 3-3 | The same change, on the ring]
Host: And the result: 2,088 keys move, instead of 7,962.
Host: Every one of them goes to the new server. Between the old ones: 0.

## 716 keys here, 3,309 there
[output hash_ring.expected 11-13 hl 13-13 | One point for each server]
Host: So, are we done? Look at the picture once more.
Host: The gaps between the servers are not equal. They're random.
Host: And a big gap means many keys.
Host: A fair share would be 2,000. The smallest server has 716.
Host: The largest one has 3,309.
Host: How would you repair that, without moving the servers by hand? [pause 6]
[output hash_ring.expected 11-16 hl 15-16 | More points for each server]
Host: Give each server many places, not one.
Host: Then big gaps and small gaps even out.
Host: It's like rolling dice. One roll can be very low, or very high.
Host: But the average of many rolls is close to the middle.
Host: With 100 points each, the largest server has 2,444.
Host: That's better, but it's still 22 percent over its share.
Host: With 1,000 points, it's 7 percent.
Host: And be honest about the step from 10 to 100. Here, it brought nothing.
Host: The places are random, and this is one draw.
Host: These extra places have a name: virtual nodes.
Host: Amazon used them in Dynamo, and Cassandra has them too.
[points What it costs | 5 servers x 100 points = 500 entries | A binary search: at most 9 steps | Every client needs the same list | source hash-ring.md]
Host: What does it cost? A longer list.
Host: 5 servers with 100 points are 500 entries.
Host: A binary search needs at most 9 steps for that. So it's cheap.
Host: The harder part is the last line. Every client needs the same list.
Host: If one of them doesn't know the new server yet, it asks the wrong one for some keys.

## A server dies, who pays?
Short: One server fails, and its neighbour doubles | With one point per server, all the keys of a dead server land on a single neighbour. | Nếu mỗi server chỉ có một điểm, mọi khoá của server hỏng dồn hết vào một hàng xóm.
[output hash_ring.expected 18-20 hl 20-20 | Server 3 fails, one point each]
Host: There's a second reason for many points, and I like it more.
Host: Server 3 fails. Where do its keys go?
Host: With one point each, they all walk on to the next server.
Host: That's server 1. It gets 2,610 keys, all at once.
Host: It had 2,311 before. So its load more than doubles.
Host: And if it can't carry that, it fails too. Then the next one gets everything.
[output hash_ring.expected 18-21 hl 21-21 | Server 3 fails, 100 points each]
Host: With 100 points, server 3 has many neighbours.
Host: Everybody takes a part: 208, 416, 547 and 553.
Host: It's not equal. But nobody doubles.
Host: And when server 3 comes back, it takes back exactly the same keys.
Host: Its name is the same, so its places on the circle are the same.
Host: Nobody has to remember who had what.

## Do you need a ring at all?
[points Where you meet it | Cassandra: the token ring | nginx: hash key consistent | Envoy: ring hash | Redis Cluster takes another way: 16384 fixed slots | source the documentation of each project]
Host: Most of the time, you don't write this yourself.
Host: In nginx, it's one word at the end of a line: consistent.
Host: Cassandra and the Envoy proxy have it as well.
Host: Redis Cluster takes another way. It has 16384 fixed slots.
Host: A key belongs to one slot, forever. Only the slots move between servers.
Host: There, you decide which slots move. On a ring, the hash decides for you.
[points My view | The number of servers never changes: take the remainder | Servers come and go: a ring, with many points | Before you add a server: count the keys that move | Limit: it doesn't help with one hot key | source my own view]
Host: So when would I use a ring? When servers come and go.
Host: If the number is fixed for years, I'd take the remainder, and sleep well.
Host: But in both cases, I'd do one thing before I add a server.
Host: Take a list of real keys, and count how many would move.
Host: It's a short script. And it's better than finding out from the database.
Host: There's a limit. This counts keys, not requests.
Host: One famous key can get more traffic than a thousand others.
Host: It still lives on one server, and no ring will split it.
Host: For that, you need another idea. A copy on several servers, for example.
Host: And my keys are made up. Yours may look different.

## From nine to ten
[points Your turn | 9 servers, and you add one | You use the remainder | How many keys stay where they are?]
Host: One for you. You have 9 servers, and you add one.
Host: You use the remainder. How many keys stay at home? [pause 8]
Host: Both remainders must be the same. That's 9 numbers out of 90.
Host: So 10 percent stay, and 90 percent move.
Host: The script and the fact check are linked in the description.
Host: What does your cache use today, a remainder or a ring?
