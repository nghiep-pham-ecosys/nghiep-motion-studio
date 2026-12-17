# Fact check: Recall@k, Precision@k and MRR for RAG, worked by hand

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-21
Narration: db32cb83ac97

Source: the study lesson rag-metrics.md.
Check each claim against its source, then tick it.

Note from the draft (2026-12-17; narrated by the owner's clone): nothing is ticked, so the gate's
fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Lines marked "by
hand" hold a claim that the number guard cannot see.

How it is new: the post of 2026-11-27 (ai-eng-p4) and its video showed the BM25 fix with one rank, 14 to 4. This one uses
that same run to explain the metrics. Lists A and B are made up.

Read these first:

- nlp.stanford.edu did not answer on 2026-12-17. Both pages of the IR book were read as copies on web.archive.org (copies of
  2024-07-25 and 2025-02-15). Open the two links again before the upload.
- The real run was repeated on 2026-12-17 in a fresh clone of claude-for-everyone-vi at 1cf954f, with `uv run` and no API
  key. It prints the same 8 lines as handbook_run.txt.
- Opinion of the author: "For RAG, I would ship list A", and "I look at recall first, with k set to the chunks I send". The
  limit is said: 2 useless passages go along.
- The quote "the least stable of the commonly used evaluation measures" (lesson file only) was read in the archive copy of
  2025-02-15.

- [x] Output card: handbook_run.txt lines 1-8 are a real run: rank 14 without and rank 4 with the title and section name in each chunk - source: handbook_run.txt:1 and https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/blob/main/en/modules/04-rag/python/02_ngu_canh.py
- [x] The handbook is made up, has 7 pages cut into 28 chunks, and the question asks how often to calibrate a pH meter - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/tree/main/en/modules/04-rag (README: 7 pages from a fictional handbook) and the run (28 chunks)
- [x] By hand, the right chunk never says "calibrate", its page title does; the question says "how often", the handbook says "frequency", and BM25 matches words, not meaning - source: the same README (section 4 and "Common traps") and modules/04-rag/data/so_tay/01_hieu_chuan_ph.md in that repository
- [x] After the fix: recall at 3 is 0 (as before), recall at 5 is 1 (was 0), reciprocal rank 0.25 (was 0.07) - source: retrieval_metrics.expected:5 (1/14 = 0.071, 1/4 = 0.25)
- [x] By hand, precision: relevant results in the top k divided by k; recall: the same count divided by all relevant passages - source: https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-unranked-retrieval-sets-1.html ("the fraction of retrieved documents that are relevant"; "the fraction of relevant documents that are retrieved") and, for a fixed k, https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html ("Precision at k")
- [x] By hand, reciprocal rank: 1 divided by the rank of the first useful result, 0 when there is none; MRR is the mean over the questions and ignores everything after the first hit - source: https://en.wikipedia.org/wiki/Mean_reciprocal_rank ("possible further relevant answers are ignored"; "the reciprocal rank is 0")
- [x] First hit at rank 2, at rank 1 and nowhere: the mean of 0.5, 1 and 0 is 0.50 - source: rag-metrics.md (1.5 / 3)
- [x] List A: precision 3 of 5 = 0.60, recall 3 of 3 = 1.00, reciprocal rank 0.50. List B: 1 of 5 = 0.20, 1 of 3 = 0.33, 1.00 - source: retrieval_metrics.expected:1
- [x] By hand, "a person in a search box often stops at the first good link": a common assumption, not a measurement - source: rag-metrics.md (reasoning); the IR book says only that typical web surfers want every result on the first page to be relevant
- [x] Code card: retrieval_metrics.py lines 10-19, shown unchanged - source: retrieval_metrics.py:10
- [x] Output cards: retrieval_metrics.expected lines 1-7 and 9-14 equal a fresh run - source: retrieval_metrics.expected:1
- [x] One pot: 5 of 7 = 0.71; per question: (1 + 0 + 0) / 3 = 0.33; score each question first, then average - source: retrieval_metrics.expected:9; the IR book describes equal weight for each information need for mean average precision (https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html)
- [x] With 1 relevant passage, precision at 5 can't pass 0.20; with 10, recall at 5 stops at 0.50 - source: rag-metrics.md (1/5 and 5/10)
- [x] By hand, a forgotten label counts as a miss, and recall has no value for a question without an answer - source: rag-metrics.md (the formula divides by the number of relevant passages)
- [x] Quiz: 3 of 4 = 0.75, 3 of 10 = 0.30; an app that sends 4 chunks reports recall at 4 - source: rag-metrics.md (quiz 1 and 3)
