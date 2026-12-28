# Lesson 2027-01-05: Consistent hashing: add one cache server, and move 21 % of the keys, not 80 %

Track: data structures and system design notes, hashing. Our own small Python code, written for this note.

The question of the lesson: **four cache servers become five. How many keys change their server?** With the usual remainder, 80 %. With a
hash ring, about one in five.

The links were opened on 2026-12-28. All counts come from `hash_ring.py`, with 10,000 made-up keys.

## Concept

- **Modulo:** hash the key, divide by the number of servers, and take the remainder. It is short and it spreads the keys evenly. But the
  number of servers is part of the formula. Cassandra's documentation says about this scheme: "adding a single node might invalidate almost
  all of the mappings". https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html
- **Consistent hashing, the hash ring:** servers and keys get a place on a circle. A key belongs to the next server, clockwise. A new server only
  takes keys from its neighbour. The name comes from a paper of 1997 by David Karger and others, "Consistent hashing and random trees".
  The paper puts servers and keys on a line from 0 to 1, and a key belongs to the closest point. The circle with "next, clockwise" is the form in
  Dynamo's paper. https://doi.org/10.1145/258533.258660
- **Virtual nodes:** each server gets many places on the circle, not one. Amazon's Dynamo paper gives the reason: one random place for each node
  "leads to non-uniform data and load distribution". https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html
- Where you meet it: in Cassandra, in nginx (`hash key consistent`) and in the Envoy proxy ("ring hash").
  https://nginx.org/en/docs/http/ngx_http_upstream_module.html ,
  https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers

## Worked example

### Four servers become five

| Method | Keys that move, of 10,000 | Of these, from one old server to another |
|---|---|---|
| modulo | 7,962 | 5,926 |
| ring, 100 points per server | 2,088 | 0 |

By hand: a key keeps its server only when the remainder by 4 and the remainder by 5 are the same. Among the numbers 0 to 19 that is true for 0, 1, 2 and
3: 4 of 20. So 20 % stay, and 80 % move.

The new server needs 2,000 keys, a fair share of one in five. Modulo moves almost four times as many. For a cache, a key that moves is a miss: the new
server does not have it, so the request goes to the database.

### More servers make it worse

| Change | modulo | ring | one server's share |
|---|---|---|---|
| 4 to 5 | 80 % | 21 % | 20 % |
| 9 to 10 | 90 % | 11 % | 10 % |
| 19 to 20 | 95 % | 4 % | 5 % |
| 49 to 50 | 98 % | 2 % | 2 % |

### The ring

Hash the name of each server, and sort the results. That list is the circle. For a key, hash it too, and look for the next entry in the list with
a binary search. After the last entry comes the first one again.

With one point per server, s5 lands between s4 and s3. It takes 716 keys, all of them from s3. The other three servers do not notice.

### One point is not enough

| Points per server | Smallest server | Largest server |
|---|---|---|
| 1 | 716 | 3,309 |
| 10 | 1,715 | 2,388 |
| 100 | 1,724 | 2,444 |
| 1,000 | 1,909 | 2,139 |

A fair share is 2,000 keys. With one point, the largest server has more than four times the keys of the smallest one. With 100 points, the largest still
has 22 % more than its share. With 1,000 points it is 7 %. The step from 10 to 100 points did not help here: these are random places, and one run
is one draw.

The price is a longer list: 5 servers with 100 points are 500 entries. A binary search needs at most 9 steps for that.

### When a server fails

Server s3 fails. With one point per server, all of its 2,610 keys go to one neighbour, s1. That server had 2,311 keys, and now it has 4,921, more than double. With
100 points the keys of s3 are spread: 208, 416, 547 and 553 for the other four.

When s3 comes back, it gets the same places, because they come from its name. So it takes back the same keys as before.

## Edge cases

- The keys are made up, and each key counts the same. In real traffic one key can get more requests than a thousand others. The ring does
  not help with a hot key: it still lives on one server.
- Moving few keys is not moving none. The 2,088 keys still miss once.
- Every client needs the same list of servers and the same hash. Python's own `hash()` of a text is "salted" and changes from one run to
  the next, so the script uses SHA-256. https://docs.python.org/3/reference/datamodel.html#object.__hash__
- Another way is a fixed number of slots. Redis Cluster has 16384: a key belongs to a slot for good, and only the slots move between the servers.
  https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/
- With modulo, a change from 4 to 8 servers moves only half of the keys. Doubling is the kind case. A key with remainder 1 by 4 has
  remainder 1 or 5 by 8, so each old server shares its keys with one new server.

## Quiz

1. You go from 9 to 10 servers with modulo. How many keys stay where they are?
   Answer: about 10 %. A key stays when both remainders are the same, and that is 9 numbers of 90.
2. Why does a server get 100 points on the ring, and not one?
   Answer: the keys are spread more evenly, and when a server fails, its keys go to all the others and not to one neighbour.
3. One key gets half of all requests. Does the ring help?
   Answer: no. One key lives on one server. That needs another idea, for example a copy on several servers.
