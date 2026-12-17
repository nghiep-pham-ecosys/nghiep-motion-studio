# Lesson 2026-12-21: Recall@k, Precision@k and MRR for RAG retrieval

Track: AI engineering notes, retrieval. Follows the BM25 note of 2026-11-27 (a search fix measured on one question).

The question of the lesson: **I changed one thing in my search and the right chunk moved from rank 14 to rank 4. Is the
search fixed?** Recall@3 says no, recall@5 says yes, and the reciprocal rank says "a bit". The answer depends on how many
chunks the model gets to read.

The definitions were checked on 2026-12-17 against the pages linked next to them. Lists A and B and the three-question
test set are made up. The ranks 14 and 4 of 28 are a real run ([handbook_run.txt](handbook_run.txt)).

## Concept

A search returns a ranked list. `k` is how many results from the top you look at.

| Number | Question it answers | Formula |
|---|---|---|
| Precision@k | How much of the list is useful? | relevant results in the top k / k |
| Recall@k | How much of what exists did we find? | relevant results in the top k / all relevant passages |
| Reciprocal rank | How far down is the first useful result? | 1 / rank of the first relevant result, 0 when there is none |
| MRR | The same, over many questions | average of the reciprocal ranks |

- Precision is "the fraction of retrieved documents that are relevant", recall is "the fraction of relevant documents that
  are retrieved". https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-unranked-retrieval-sets-1.html
- The reciprocal rank looks only at the first relevant result and ignores the others.
  https://en.wikipedia.org/wiki/Mean_reciprocal_rank
- Recall never goes down when k grows. Precision usually goes down. Retrieve everything and recall is 1.
- Who reads the list decides which number counts. A web surfer wants a good first page. A RAG model reads every passage
  you send, and it can only ground its answer in those passages.

## Worked example

One question. The collection holds 3 relevant passages. Two retrievers return 5 results each (Y = relevant).

- A: no, Y, Y, no, Y
- B: Y, no, no, no, no

| | Precision@5 | Recall@5 | Reciprocal rank |
|---|---|---|---|
| A | 3 / 5 = 0.60 | 3 / 3 = 1.00 | 1 / 2 = 0.50 |
| B | 1 / 5 = 0.20 | 1 / 3 = 0.33 | 1 / 1 = 1.00 |

The reciprocal rank picks B. Recall picks A. For RAG I would ship A: it hands the model all 3 passages. B hands over 1 of
the 3, and no prompt brings the other two back.

### The real run

My handbook module has 7 made-up pages in 28 chunks, searched with BM25. One question, one right chunk. Before the fix it
was at rank 14. With the page title and section name copied into every chunk it was at rank 4. The right chunk never says
"calibrate", and its page title does.

| | Recall@3 | Recall@5 | Reciprocal rank |
|---|---|---|---|
| before, rank 14 of 28 | 0.00 | 0.00 | 1 / 14 = 0.07 |
| after, rank 4 of 28 | 0.00 | 1.00 | 1 / 4 = 0.25 |

With one right chunk, recall@k is a yes or no question: is it in the top k? If the app sends 3 chunks, the fix changed
nothing for the user. If it sends 5, the fix is everything. So: **set k to the number of chunks you really send.**

### Averaging over a test set

One question is an anecdote. Three made-up questions, top 5 results each:

| Question | Found | Relevant | Recall@5 |
|---|---|---|---|
| Q1 | 5 | 5 | 1.00 |
| Q2 | 0 | 1 | 0.00 |
| Q3 | 0 | 1 | 0.00 |

- All passages in one pot: 5 of 7 = 0.71.
- Average per question: (1.00 + 0.00 + 0.00) / 3 = 0.33.

Two of the three users got nothing, and 0.71 hides it. Score each question first, then average. The IR book describes the
same choice for mean average precision: each information need gets equal weight, however many relevant documents it has.
https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html

MRR works the same way. First relevant result at rank 2, at rank 1 and nowhere: (0.5 + 1 + 0) / 3 = 1.5 / 3 = 0.50.

### A test set of your own

Write down questions that people really ask, in their words. Mark every passage that answers each one. Add a few questions
that have no answer in the collection and score them apart. Run the script after every change and compare question by
question, not only the average.

Run it: `python3 retrieval_metrics.py` (standard library only). It prints exactly `retrieval_metrics.expected`.

## What I take from this

For RAG I look at recall@k first, with k = the number of chunks I send. The limit: high
recall has a price. A's list carries 2 irrelevant passages, which take up context and add noise. So the next step is to
keep the recall and push the relevant passages up.

## Edge cases

- Precision@5 with 1 relevant passage can never pass 1 / 5 = 0.20, even when the search is perfect. Do not read that as a
  bad search.
- The IR book calls precision at k "the least stable of the commonly used evaluation measures": the number of relevant
  documents per question has a strong influence on it.
- 10 relevant passages and k = 5: recall@5 stops at 0.50. Write the counts next to the score.
- "MRR went up, so the answers got better": MRR moves from rank 14 to rank 4, but the model may still not see the chunk.
- A question that has no answer in the collection has no recall (you would divide by 0). Test it apart: the right result is
  a refusal.
- Somebody has to mark which passages are relevant. A missed label looks like a missed result.

## Quiz

1. 4 relevant passages exist, and 3 of them are in the top 10. What are recall@10 and precision@10?
   Answer: Recall 3 / 4 = 0.75, precision 3 / 10 = 0.30.
2. The first relevant result is at rank 2, 1 and nowhere for three questions. What is the MRR?
   Answer: (0.5 + 1 + 0) / 3 = 0.50.
3. Your app sends 4 chunks to the model. Which k do you report?
   Answer: 4. Recall@10 would count passages that the model never sees.
4. Recall@5 is 0.71 over all passages and 0.33 per question. What happened?
   Answer: One question with many relevant passages did well and covers for questions that found nothing.
