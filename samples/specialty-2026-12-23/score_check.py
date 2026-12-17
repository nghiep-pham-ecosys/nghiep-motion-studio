"""What a similarity score says, and what it does not say: five small tests with numpy.

Run: python3 score_check.py   (numpy only; seed 7, so the output is the same on every run)

The passages are random vectors and both "models" are random linear maps to 64 numbers. The noise levels are
chosen by hand, so the output shows how the failure hides, not how large the drop is in a real system.
"""
import numpy as np

rng = np.random.default_rng(7)
PASSAGES, MEANING, DIM = 300, 128, 64


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def cosine(a, b):
    return float(unit(a) @ unit(b))


def search(index, queries):
    """Cosine scores of every query against every passage."""
    return unit(queries) @ unit(index).T


def recall_at_5(scores):
    top = np.argsort(-scores, axis=1)[:, :5]
    return np.mean([i in top[i] for i in range(len(scores))])


def median_top(scores):
    return np.median(scores.max(axis=1))


def check_manifest(index, query_side):
    wrong = [key for key in index if index[key] != query_side[key]]
    if wrong:
        raise ValueError("index and query differ in: " + ", ".join(wrong))


if __name__ == "__main__":
    q, a, b = np.array([3.0, 4.0]), np.array([6.0, 8.0]), np.array([20.0, 0.0])
    print("1. query [3, 4]       dot    cosine")
    print(f"   a = [6, 8]        {q @ a:5.1f}   {cosine(q, a):.2f}")
    print(f"   b = [20, 0]       {q @ b:5.1f}   {cosine(q, b):.2f}")

    passages = rng.normal(size=(PASSAGES, MEANING))
    questions = passages + 0.6 * rng.normal(size=passages.shape)  # the same order
    model_1 = rng.normal(size=(MEANING, DIM))
    model_2 = model_1 + 2.2 * rng.normal(size=model_1.shape)  # changed
    index = passages @ model_1
    print("2. index: model 1     shape       recall@5  median top score")
    for name, model in (("model 1", model_1), ("model 2", model_2)):
        vectors = questions @ model
        scores = search(index, vectors)
        print(f"   queries: {name}  {vectors.shape}   {recall_at_5(scores):.2f}      {median_top(scores):.2f}")

    twins = passages.copy()
    twins[1::2] = twins[::2] + 0.1 * rng.normal(size=twins[::2].shape)  # every page has an almost equal second version
    asked = twins + 0.6 * rng.normal(size=twins.shape)
    print("3. collection         median top score   first hit is right")
    for name, docs, ask in (("300 different pages", passages, questions), ("150 pages, 2 versions", twins, asked)):
        scores = search(docs @ model_1, ask @ model_1)
        right = np.mean(scores.argmax(axis=1) == np.arange(len(docs)))
        print(f"   {name:<22} {median_top(scores):.2f}               {right:.0%}")

    manifest = {"model": "toy-embed v1", "dim": DIM, "normalised": True, "metric": "cosine"}
    try:
        check_manifest(manifest, {**manifest, "model": "toy-embed v2"})
    except ValueError as error:
        print(f"4. stopped before the search: {error}")

    vague = rng.uniform(0.2, 1.8, size=(PASSAGES, 1))  # some questions are close to their page, some are far away
    scores = search(twins @ model_1, (twins + vague * rng.normal(size=twins.shape)) @ model_1)
    top, right = scores.max(axis=1), scores.argmax(axis=1) == np.arange(PASSAGES)
    print("5. score group    questions  first hit is right")
    for low, high in ((0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.0)):
        group = (top >= low) & (top < high)
        print(f"   {low:.1f} to {high:.1f}     {group.sum():>6}     {right[group].mean():.0%}")
