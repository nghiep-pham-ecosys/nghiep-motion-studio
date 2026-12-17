# Fact check: Cosine similarity vs dot product: why 0.86 is not 86%

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-23
Narration: 13e311ad8bf4

Source: the study lesson similarity-score.md.
Check each claim against its source, then tick it.

Note from the draft (2026-12-17; narrated by the owner's clone): nothing is ticked, so the gate's
fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Lines marked "by
hand" hold a claim that the number guard cannot see.

How it is new: no earlier sample covers embeddings, cosine or score calibration.

Read these first:

- All measurements are from score_check.py: random vectors, random linear maps as "models", noise levels chosen by hand
  (0.6 for the questions, 2.2 for model 2). The video says that the size of the drop is not real.
- Test 3 was also run with the seeds 1 to 8: 0.86 and 100% every time, against 0.86 and 67% to 73%.
- Opinion of the author: "I would never print 'confident' next to a raw score", keep a label next to the index, and log the
  median top score: "a bad percentage, and a good alarm". The limits are said.

- [x] Output cards: score_check.expected lines 4-6, 7-9, 1-10 and 11-16 equal a fresh run - source: score_check.expected:1
- [x] Code cards: score_check.py lines 36-39 and 48-52, shown unchanged - source: score_check.py:36
- [x] "About one answer in five was gone": recall at 5 falls from 1.00 to 0.79 - source: score_check.expected:5
- [x] Both query sets have the shape 300 by 64, so a size check passes - source: score_check.expected:5
- [x] By hand, dot product: multiply in pairs, then add; cosine: divide that by both lengths - source: https://scikit-learn.org/stable/modules/metrics.html ("computes the L2-normalized dot product of vectors")
- [x] [3, 4] and [6, 8]: 18 + 32 = 50, cosine 1.00; [3, 4] and [20, 0]: 60, cosine 0.60; so the winners differ - source: score_check.expected:1
- [x] By hand, with normalised vectors the dot product is the cosine, and both sides must be normalised - source: https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances ("not by itself cosine similarity, unless the vectors are normalized"; "By normalizing query and database vectors beforehand")
- [x] By hand, some models are trained for the dot product - source: https://sbert.net/docs/sentence_transformer/pretrained_models.html ("were tuned to be used with the dot-product similarity score")
- [x] The same median top score, 0.86, with the first hit right 100% of the time for 300 different pages and 69% for 150 pages in 2 versions - source: score_check.expected:7
- [x] Calibrated: among the results with a value near 0.8, about 80% are right; a raw similarity makes no such promise - source: https://scikit-learn.org/stable/modules/calibration.html ("close to, say, 0.8, approximately 80% actually belong to the positive class"); the second half is the author's conclusion, shown by test 3
- [x] By hand, cosine can be negative - source: similarity-score.md (the cosine of an angle over 90 degrees)
- [x] The label check stops version 2 against an index of version 1: "index and query differ in: model" - source: score_check.expected:10
- [x] Test 5: the collection of test 3 with new questions, and a different amount of noise for each one (0.2 to 1.8) - source: score_check.py:74
- [x] By score group: over 0.9 the first hit is right 82% of the time, from 0.5 to 0.6 it is 64%, and 0.7 to 0.8 (60%) does worse than the group below (71%); about 50 questions per group (47 to 67) - source: score_check.expected:11
- [x] By hand, "that is noise": with other seeds the order of the middle groups changes - source: score_check.py, run with the seeds 1 to 5 on 2026-12-17
- [x] By hand, a cut such as 0.80 belongs to one model; with a distance, smaller is better - source: similarity-score.md (the median falls to 0.41 with model 2) and https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances ("It is a similarity, not a distance")
- [x] With the wrong model the median top score fell from 0.86 to 0.41, but it stayed at 0.86 when the first hit was right only 69% of the time - source: score_check.expected:5 and score_check.expected:9
- [x] Quick check: [1, 0] and [5, 0] give a dot product of 5 and a cosine of 1 - source: similarity-score.md (quiz 1)
- [x] By hand, after a model upgrade the index must be built again, also with the same dimension - source: similarity-score.md (test 2)
