# Fact check: Consistent Hashing Explained: Add a Server, Keep Your Cache

Reviewed-by:
Date: 2027-01-05
Narration: 2d3798c552f1
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 2b76acb; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line and
ran the script again the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson hash-ring.md. Every page below was opened on 2026-12-28. `hash_ring.py` was run on the same day with Python 3.12.3, and
its output equals hash_ring.expected.

How it is new: no earlier sample explains consistent hashing. The videos on hash tables (2026-12-31) and rate limiters (2027-01-04) do not
name it.

Read these first:

- The 10,000 keys are made up, and each counts once. The video says so.
- "80 percent" is exact by hand (16 of 20). The run gives 7,962 of 10,000. "21" is the run: 2,088. The expected value is 20 %.
- The step from 10 to 100 points brings nothing in this run. It is one draw with these names. The video says it.
- "A database on fire" is a picture, not a measured result. No cache and no database was run.
- The second agent opened the paper of 1997 (the copy on the page of its first author). It has the idea and several points for each server, but it
  uses a line from 0 to 1 and the closest point, not a circle and the next point clockwise. So the video says "published the idea".
- The picture uses the real places of the five servers with one point each.

- [x] Code cards: hash_ring.py lines 15-21 and 24-31, shown unchanged - source: hash_ring.py:15
- [x] Output cards: hash_ring.expected lines 1-3, 5-9, 11-13, 11-16, 18-20 and 18-21 equal a fresh run - source: hash_ring.expected:1
- [x] Four servers become five: 7,962 of 10,000 keys move with modulo, 2,088 on the ring; a fair share for the new server is 2,000 - source: hash_ring.expected:2-3
- [x] 5,926 keys move between old servers with modulo, 0 on the ring - source: hash_ring.expected:2-3
- [x] By hand: the remainders by 4 and by 5 are the same for 0, 1, 2 and 3 of the numbers 0 to 19, so 20 % stay - source: arithmetic; Cassandra says the same in words: https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html ("adding a single node might invalidate almost all of the mappings")
- [x] From 49 to 50 servers, 98 % move - source: hash_ring.expected:9
- [x] From 4 to 8 servers, half of the keys stay, and each old server gives half of its keys to one new one - source: run on 2026-12-28, not stored: 4,969 of 10,000 move; arithmetic: a remainder r by 4 is r or r + 4 by 8
- [x] The ring: servers and keys get a place on a circle, and a key belongs to the next server clockwise - source: https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html ("walking the ring clockwise to find the first node with a position larger than the item's position")
- [x] A new server only takes keys from its neighbour - source: the same page ("departure or arrival of a node only affects its immediate neighbors")
- [x] Picture: with one point each, s5 lies between s4 and s3, and its keys came from s3 - source: ring.typ:2 and run on 2026-12-28 (716 keys move, all from s3)
- [x] David Karger and others, 1997, "Consistent hashing and random trees" - source: https://doi.org/10.1145/258533.258660 (title, year and authors read in the Crossref record, https://api.crossref.org/works/10.1145/258533.258660), the paper, section 4, https://people.csail.mit.edu/karger/Papers/web.pdf ("a special kind of hashing that we call consistent hashing"; "No items move between old buckets") and https://en.wikipedia.org/wiki/Consistent_hashing ("The term "consistent hashing" was introduced by David Karger et al. at MIT")
- [x] Python's built-in hash of a text changes with each start of Python - source: https://docs.python.org/3/reference/datamodel.html#object.__hash__ ("'salted' with an unpredictable random value"; "not predictable between repeated invocations of Python")
- [x] One point each: the smallest server has 716 keys, the largest 3,309, more than four times as many - source: hash_ring.expected:13
- [x] 100 points: the largest has 2,444, which is 22 % over 2,000; 1,000 points: 2,139, which is 7 % over - source: hash_ring.expected:15-16
- [x] From 10 to 100 points nothing gets better in this run: 2,388 against 2,444 - source: hash_ring.expected:14-15
- [x] Virtual nodes: Amazon used them in Dynamo, and Cassandra has them - source: https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html ("Dynamo uses the concept of 'virtual nodes'") and https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html ("Multiple Tokens per Physical Node (vnodes)")
- [x] 5 x 100 = 500 entries; a binary search needs at most 9 steps, because 2 to the power of 9 is 512 - source: arithmetic
- [x] Server 3 fails, one point each: its 2,610 keys all go to server 1, which had 2,311 - source: hash_ring.expected:20 and run on 2026-12-28 (server 1: 2,311 before, 4,921 after)
- [x] Server 3 fails, 100 points each: 208, 416, 547 and 553 keys for the other four - source: hash_ring.expected:21
- [x] When server 3 comes back, it gets the same keys - source: hash_ring.py:26 (the places come from the name only)
- [x] nginx: the word "consistent" at the end of the hash line - source: https://nginx.org/en/docs/http/ngx_http_upstream_module.html ("hash key [consistent];"; "only a few keys will be remapped to different servers")
- [x] Envoy has a ring hash - source: https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers ("The ring/modulo hash load balancer implements consistent hashing to upstream hosts")
- [x] Redis Cluster: 16384 fixed slots, and slots move between servers - source: https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/ ("The cluster's key space is split into 16384 slots"; "HASH_SLOT = CRC16(key) mod 16384")
- [x] One hot key stays on one server - source: hash_ring.py:29-30 (one key gives one server)
- [x] Quiz: from 9 to 10 servers, 9 numbers of 90 have the same remainder, so 10 % stay - source: arithmetic, and hash_ring.expected:7 (90 % move)
- [ ] Opinion of the author: if the number of servers is fixed for years, take the remainder; if servers come and go, use a ring with many points - source: the author; follows from the output of the script. Waiting for Nghiep
- [ ] Opinion of the author: before you add a server, count with a list of real keys how many would move; the limit is that this counts keys, not requests, so it does not show one hot key - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: he likes the even spread after a failure more than the even load as a reason for many points - source: the author; new for this video. Waiting for Nghiep
