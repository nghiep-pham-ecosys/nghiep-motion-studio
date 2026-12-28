# Excerpt of src/process_sim_lab/units/flash.py in process-sim-lab at bfbf522: lines 115-125, unchanged.
        lo, hi = 0.0, 1.0  # f(lo) > 0 > f(hi)
        while hi - lo > tol and iterations < max_iter:
            mid = 0.5 * (lo + hi)
            if mid in (lo, hi):  # bracket at float resolution
                break
            iterations += 1
            if rachford_rice(z, k, mid) > 0.0:
                lo = mid
            else:
                hi = mid
        psi, phase = 0.5 * (lo + hi), TWO_PHASE
