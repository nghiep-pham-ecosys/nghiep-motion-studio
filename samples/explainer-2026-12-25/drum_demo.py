"""Size the example flash drum of process-sim-lab, change one input at a time, then look at the liquid.

Written for this video. Run from the root of process-sim-lab (commit 1bc957d):  PYTHONPATH=src python3 drum_demo.py
The drum is the example of the repository. Its molar masses, liquid density, K and H/D are illustrative.
"""
import math

from process_sim_lab import Stream
from process_sim_lab.units import size_vertical_flash_drum

KG_PER_MOL = {"A": 0.060, "I": 0.028, "B": 0.060}


def drum(flow=1.0, k=0.07, pressure=2e5):
    vapour = Stream(flows={"A": 1.25 * flow, "I": 0.75 * flow, "B": 0.5 * flow}, temperature=330.0, pressure=pressure)
    return size_vertical_flash_drum(vapour, molar_masses=KG_PER_MOL, liquid_density=800.0, souders_brown_k=k,
                                    height_to_diameter=4.0)


base = drum()
print(f"gas density {base.vapour_density:.2f} kg/m3, gas flow {base.vapour_volumetric_flow * 1000:.1f} L/s")
print(f"allowed gas speed {base.max_vapour_velocity:.2f} m/s")
print(f"drum: {base.diameter * 100:.1f} cm wide, {base.height * 100:.0f} cm high, {base.volume * 1000:.1f} L")
print()
changes = {"twice the gas flow": drum(flow=2), "half the pressure": drum(pressure=1e5), "half the K": drum(k=0.035),
           "K = 0.107": drum(k=0.107)}
for name, d in changes.items():
    print(f"{name:<20}{d.max_vapour_velocity:.2f} m/s  {d.diameter * 100:.1f} cm wide")
print()

# The liquid that leaves the same drum in the example, mol/s.
liquid = {"A": 0.75, "I": 2.25, "B": 4.5}
litres_per_s = sum(n * KG_PER_MOL[c] for c, n in liquid.items()) / 800.0 * 1000
print(f"liquid {litres_per_s:.3f} L/s: it fills the whole drum in {base.volume * 1000 / litres_per_s:.0f} s")
volume = 2 * litres_per_s * 5 * 60 / 1000  # 5 minutes of liquid in the lower half, m3
width = (volume / math.pi) ** (1 / 3)  # H = 4 D, so volume = pi D^3
print(f"5 min of liquid in the lower half: {volume * 1000:.0f} L, {width * 100:.0f} cm wide, {4 * width:.1f} m high")
area = math.pi * base.diameter**2 / 4
print(f"the same liquid in the narrow drum: a column {volume / 2 / area:.1f} m high")
