def split_stream(feed, fractions):
    if not fractions:
        raise ValueError("a splitter needs at least one split fraction")
    for j, s in enumerate(fractions):
        if not 0.0 <= s <= 1.0:
            raise ValueError(f"split fraction {j} must be in [0, 1], got {s}")
    total = math.fsum(fractions)
    if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError(f"split fractions must sum to 1, got {total}")

    return [
        Stream(
            flows={name: s * value for name, value in feed.flows.items()},
            temperature=feed.temperature,
            pressure=feed.pressure,
        )
        for s in fractions
    ]
