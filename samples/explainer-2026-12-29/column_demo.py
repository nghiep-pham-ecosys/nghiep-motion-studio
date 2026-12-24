"""One separation, many columns: the shortcut method of process-sim-lab at several reflux ratios.

Written for this video. Run from the root of process-sim-lab (commit a29e0a2):  PYTHONPATH=src python3 column_demo.py
The mixture is the binary case of the repository's own tests: relative volatility 2, half and half, feed at its
boiling point, 99 % of each component to its own end. "Vapour" is R + 1, per mole of distillate: what the top of the
column has to condense, and, with this feed, also what the bottom has to boil.
"""
from process_sim_lab import Stream
from process_sim_lab.units import shortcut_column


def binary(factor):
    return shortcut_column(Stream(flows={"A": 5.0, "B": 5.0}), relative_volatilities={"A": 2.0, "B": 1.0},
                           light_key="A", heavy_key="B", light_key_recovery=0.99, heavy_key_recovery=0.99,
                           q=1.0, reflux_factor=factor)


base = binary(1.5)
print(f"fewest stages {base.minimum_stages:.2f}, smallest reflux {base.minimum_reflux:.2f}")
print("R / R_min  reflux R  vapour  stages")
for factor in (1.05, 1.1, 1.2, 1.5, 3):
    r = binary(factor)
    print(f"{factor:<9}  {r.reflux_ratio:8.2f}  {r.reflux_ratio + 1:6.2f}  {r.stages:6.1f}")
print()

vapour = {factor: binary(factor).reflux_ratio + 1 for factor in (1.05, 1.2, 3)}
print(f"17 stages in place of 38: {vapour[3] / vapour[1.05]:.2f} times the vapour")
print(f"17 stages in place of 30: {vapour[3] / vapour[1.2]:.2f} times the vapour")
print(f"38 stages in place of 30: {100 * (1 - vapour[1.05] / vapour[1.2]):.0f} % less vapour")
print()

try:
    binary(1.000001)
except ValueError as error:
    print("ValueError:", error)
print()

book = shortcut_column(Stream(flows={"benzene": 40.0, "toluene": 30.0, "cumene": 30.0}),
                       relative_volatilities={"benzene": 2.25, "toluene": 1.0, "cumene": 0.21}, light_key="toluene",
                       heavy_key="cumene", light_key_recovery=0.95, heavy_key_recovery=0.98, q=0.0, reflux_ratio=2.0)
print("textbook case")
print(f"  fewest stages    {book.minimum_stages:.4f}   by hand 4.3804")
print(f"  smallest reflux  {book.minimum_reflux:.4f}   printed 0.6663")
print(f"  benzene to top   {book.distillate_fraction['benzene']:.4f}   printed 0.9985")
