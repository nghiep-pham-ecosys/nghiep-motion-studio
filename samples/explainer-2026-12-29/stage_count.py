"""Check the shortcut: count the stages one by one (McCabe-Thiele, done with arithmetic in place of a drawing).

Written for this video. Run from the root of process-sim-lab (commit a29e0a2):  PYTHONPATH=src python3 stage_count.py
Same binary case as column_demo.py: relative volatility 2, feed 0.5, top 0.99, bottom 0.01, feed at its boiling point.
Both methods assume equilibrium stages, a constant relative volatility and constant flows.
"""
from process_sim_lab import Stream
from process_sim_lab.units import shortcut_column

TOP, BOTTOM, FEED, ALPHA = 0.99, 0.01, 0.5, 2.0


def shortcut(factor):
    return shortcut_column(Stream(flows={"A": 5.0, "B": 5.0}), relative_volatilities={"A": ALPHA, "B": 1.0},
                           light_key="A", heavy_key="B", light_key_recovery=0.99, heavy_key_recovery=0.99,
                           q=1.0, reflux_factor=factor)


def count_stages(reflux):
    slope = reflux / (reflux + 1)
    at_feed = slope * FEED + TOP / (reflux + 1)  # the two operating lines meet here
    vapour, stages = TOP, 0
    while True:
        liquid = vapour / (ALPHA - (ALPHA - 1) * vapour)  # one stage: equilibrium
        stages += 1
        if liquid <= BOTTOM:
            return stages
        if liquid > FEED:  # above the feed
            vapour = slope * liquid + TOP / (reflux + 1)
        else:  # below the feed
            vapour = BOTTOM + (at_feed - BOTTOM) / (FEED - BOTTOM) * (liquid - BOTTOM)


print("R / R_min  shortcut  counted")
for factor in (3, 1.5, 1.2, 1.05, 1.01, 1.001):
    r = shortcut(factor)
    print(f"{factor:<9}  {r.stages:8.1f}  {count_stages(r.reflux_ratio):7d}")
