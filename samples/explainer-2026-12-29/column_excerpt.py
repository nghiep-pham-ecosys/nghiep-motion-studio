"""Excerpts of src/process_sim_lab/units/shortcut_column.py in process-sim-lab at a29e0a2: lines 187-200, 213-217 and 109,
unchanged. Not runnable on its own."""
    def underwood(theta: float) -> float:
        return sum(alpha[c] * z[c] / (alpha[c] - theta) for c in z) - (1.0 - q)

    lo, hi = a_hk, a_lk  # underwood rises from -inf just above a_hk to +inf just below a_lk
    while True:
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi:  # bracket at float resolution
            break
        if underwood(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    theta = 0.5 * (lo + hi)
    r_min = sum(alpha[c] * d[c] / (alpha[c] - theta) for c in d) / distillate_total - 1.0

    x = (r - r_min) / (r + 1.0)
    y = molokanov_y(x)
    if not y < 1.0:  # X below about 1e-5 rounds Y to 1: infinitely many stages
        raise ValueError(f"reflux R = {r:.10g} is too close to R_min = {r_min:.10g} for a finite stage count")
    n = (n_min + y) / (1.0 - y)

    return 1.0 - math.exp((1.0 + 54.4 * x) / (11.0 + 117.2 * x) * (x - 1.0) / math.sqrt(x))
