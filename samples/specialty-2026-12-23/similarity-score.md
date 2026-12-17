# Lesson 2026-12-23: Cosine similarity, dot product, and why 0.86 is not 86%

Track: AI engineering notes, embeddings. Useful before it: the lesson on recall@k of 2026-12-21.

The question of the lesson: **a vector search shows the score 0.86 next to a result. What does that number promise?** It
says how close two vectors are. It does not say how often the result is right, and it can't tell you that the vectors came
from two different models.

The numbers come from `score_check.py` (numpy, seed 7, random data). Links were opened on 2026-12-17.

## Concept

An embedding model turns a text into a list of numbers, a vector. A search compares the vector of the question with the
vectors of the passages.

- **Dot product:** multiply the numbers pair by pair, then add. It grows with the length of the vectors.
- **Cosine similarity:** the dot product divided by both lengths. Only the angle counts. scikit-learn: "computes the
  L2-normalized dot product of vectors". https://scikit-learn.org/stable/modules/metrics.html
- **Normalised** means: every vector is scaled to length 1. Then both give the same number. The FAISS wiki says about its
  inner product: "not by itself cosine similarity, unless the vectors are normalized".
  https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances
- **A similarity is not a probability.** A score can be read as a percentage only when it is calibrated: among the results
  with a value close to 0.8, about 80% are right. https://scikit-learn.org/stable/modules/calibration.html

## Worked example

### 1. Two metrics, two winners

Question q = [3, 4]. Passage a = [6, 8] points the same way. Passage b = [20, 0] points elsewhere, but it is long.

| | Dot product | Cosine |
|---|---|---|
| a = [6, 8] | 3 x 6 + 4 x 8 = 18 + 32 = 50 | 50 / (5 x 10) = 1.00 |
| b = [20, 0] | 3 x 20 + 4 x 0 = 60 | 60 / (5 x 20) = 0.60 |

The dot product puts b first. Cosine puts a first. Same vectors, another winner. Neither metric is wrong: use the one that
the docs of your embedding model ask for. Some models of Sentence Transformers "were tuned to be used with the dot-product
similarity score". Others "produce normalized vectors of length 1", so both metrics work.
https://sbert.net/docs/sentence_transformer/pretrained_models.html

### 2. The bug without an error

300 made-up passages (random vectors) and 300 questions (the same vectors plus noise, so question 7 belongs to passage 7).
A "model" is a random matrix that maps a vector to 64 numbers. The index comes from toy model 1.

| The questions use | Shape | Recall@5 | Median top score |
|---|---|---|---|
| model 1 | (300, 64) | 1.00 | 0.86 |
| model 2, a changed version | (300, 64) | 0.79 | 0.41 |

Both models give 64 numbers, so the shape check passes and nothing crashes. About 1 question in 5 no longer finds its
passage in the top 5.

### 3. The same score, another truth

Same model, two collections. In the second one every page exists in 2 almost equal versions (think of an old and a new one).

| Collection | Median top score | First hit is right |
|---|---|---|
| 300 different pages | 0.86 | 100% |
| 150 pages, 2 versions each | 0.86 | 69% |

The score is 0.86 both times. How often the first hit is right depends on what else is in the collection.

### 4. The check

A small manifest next to the index: model name and version, dimension, normalised or not, metric. Compare it before every
search. In the script, toy-embed v2 against an index of toy-embed v1 stops with "index and query differ in: model".

Real output:

```text
1. query [3, 4]       dot    cosine
   a = [6, 8]         50.0   1.00
   b = [20, 0]        60.0   0.60
2. index: model 1     shape       recall@5  median top score
   queries: model 1  (300, 64)   1.00      0.86
   queries: model 2  (300, 64)   0.79      0.41
3. collection         median top score   first hit is right
   300 different pages    0.86               100%
   150 pages, 2 versions  0.86               69%
4. stopped before the search: index and query differ in: model
5. score group    questions  first hit is right
   0.5 to 0.6         47     64%
   0.6 to 0.7         51     71%
   0.7 to 0.8         50     60%
   0.8 to 0.9         67     76%
   0.9 to 1.0         49     82%
```

Run it: `python3 score_check.py` (numpy only).

### What the test does not show

The "models" are random linear maps and the noise is chosen by hand. The test shows that the failure is silent and that one
score can hide two hit rates. It does not say how large the drop is in a real system.
With the seeds 1 to 8 the second table stays the same in kind: 0.86 and 100% against 0.86 and 67% to 73%.

### 5. From a score to a percentage

Take questions with known right passages, group the results by score and count how often they are right. Test 5 does that
on the collection with 2 versions of each page, with 300 new questions, some clear (little noise) and
some vague (a lot of noise):

| Score group | Questions | First hit is right |
|---|---|---|
| 0.5 to 0.6 | 47 | 64% |
| 0.6 to 0.7 | 51 | 71% |
| 0.7 to 0.8 | 50 | 60% |
| 0.8 to 0.9 | 67 | 76% |
| 0.9 to 1.0 | 49 | 82% |

(The other 36 questions score under 0.5.) A score over 0.9 is right 82% of the time here, and a score of 0.5 to 0.6 is
right 64% of the time. The groups are small, about 50 questions each, so the steps are noisy: 0.7 to 0.8 does worse than
0.6 to 0.7. The counts hold for this model and this collection. Count again when one of them changes.

## What I take from this

I would never print the raw score next to the word "confident". I would keep the manifest and let the search fail
loudly when it does not match. I would still log the median top score: it fell from 0.86 to 0.41 when the model changed, so it works as an
alarm. It can miss a problem: it stayed at 0.86 when the hits fell to 69%. The other limit: a manifest catches a wrong model name, not a bad model. Only labelled questions show that.

## Edge cases

- Cosine goes from -1 to 1. A negative number is no percentage at all.
- "Both vectors have 64 numbers, so they fit": the dimension says nothing about the space they live in.
- A cut such as "ignore everything under 0.80" belongs to one model. With another model, test the cut again.
- A library may call its score "distance". Then smaller is better. Read its docs before you sort.
- Normalise both sides, the index and the question. One side alone is not cosine.

## Quiz

1. a = [1, 0] and b = [5, 0]. What are the dot product and the cosine?
   Answer: Dot product 5, cosine 1. They point the same way.
2. When do dot product and cosine give the same number?
   Answer: When both vectors are normalised to length 1.
3. You upgrade the embedding model. The new one has the same dimension. What must you do?
   Answer: Build the index again with the new model, and update the manifest.
4. A result has the score 0.86. How often is such a result right?
   Answer: You can't know from the score. Count it on labelled questions.
