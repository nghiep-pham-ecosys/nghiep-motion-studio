"""The example drum with one slip: molar masses in g/mol, where the library wants kg/mol. Written for this video.

Run from the root of process-sim-lab (commit 1bc957d):  PYTHONPATH=src python3 unit_slip.py
"""
from process_sim_lab import Stream
from process_sim_lab.units import size_vertical_flash_drum

vapour = Stream(flows={"A": 1.25, "I": 0.75, "B": 0.5}, temperature=330.0, pressure=2e5)
try:
    size_vertical_flash_drum(vapour, molar_masses={"A": 60, "I": 28, "B": 60}, liquid_density=800.0,
                             souders_brown_k=0.07, height_to_diameter=4.0)
except ValueError as error:
    print("ValueError:", error)
