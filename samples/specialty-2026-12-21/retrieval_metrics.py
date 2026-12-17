"""Recall@k, Precision@k and reciprocal rank for ranked search results, with numbers you can check by hand.

Run: python3 retrieval_metrics.py   (standard library only)

Lists A and B and the three questions are made up. The ranks 14 and 4 of 28 are from a real run: see
handbook_run.txt next to this file.
"""


def recall_at_k(hits: list[bool], relevant: int, k: int) -> float:
    return sum(hits[:k]) / relevant


def precision_at_k(hits: list[bool], k: int) -> float:
    return sum(hits[:k]) / k


def reciprocal_rank(hits: list[bool]) -> float:
    return next((1 / rank for rank, hit in enumerate(hits, 1) if hit), 0.0)


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def ranked(text: str) -> list[bool]:
    """'.YY.Y' -> one True or False per result, best result first."""
    return [c == "Y" for c in text]


def one_hit(rank: int, total: int) -> list[bool]:
    return [r == rank for r in range(1, total + 1)]


LISTS = {"A": ranked(".YY.Y"), "B": ranked("Y....")}  # 3 relevant passages exist for this query
RUNS = {"before: rank 14": one_hit(14, 28), "after:  rank  4": one_hit(4, 28)}  # 1 right chunk
QUESTIONS = [("Q1", ranked("YYYYY"), 5), ("Q2", ranked("....."), 1), ("Q3", ranked("....."), 1)]

if __name__ == "__main__":
    print("list              P@5   R@5   RR")
    for name, hits in LISTS.items():
        print(f"{name:<16} {precision_at_k(hits, 5):.2f}  {recall_at_k(hits, 3, 5):.2f}  {reciprocal_rank(hits):.2f}")
    print()
    print("my handbook       R@3   R@5   RR")
    for name, hits in RUNS.items():
        print(f"{name:<16} {recall_at_k(hits, 1, 3):.2f}  {recall_at_k(hits, 1, 5):.2f}  {reciprocal_rank(hits):.2f}")
    print()
    print("question   found  relevant  R@5")
    for name, hits, relevant in QUESTIONS:
        print(f"{name:<10} {sum(hits[:5]):>5}  {relevant:>8}  {recall_at_k(hits, relevant, 5):.2f}")
    pooled = sum(sum(h[:5]) for _, h, _ in QUESTIONS) / sum(n for _, _, n in QUESTIONS)
    print(f"all passages in one pot:  {pooled:.2f}")
    print(f"average per question:     {mean([recall_at_k(h, n, 5) for _, h, n in QUESTIONS]):.2f}")
