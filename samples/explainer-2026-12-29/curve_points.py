"""The curve of the pictures: R / R_min and stages, as CSV. Run from the root of process-sim-lab (commit a29e0a2):
PYTHONPATH=src python3 curve_points.py > curve_points.csv"""
from process_sim_lab import Stream
from process_sim_lab.units import shortcut_column

for k in range(80):
    factor = 1.02 + 0.05 * k
    r = shortcut_column(Stream(flows={"A": 5.0, "B": 5.0}), relative_volatilities={"A": 2.0, "B": 1.0},
                        light_key="A", heavy_key="B", light_key_recovery=0.99, heavy_key_recovery=0.99,
                        q=1.0, reflux_factor=factor)
    print(f"{factor:.2f},{r.stages:.3f}")
