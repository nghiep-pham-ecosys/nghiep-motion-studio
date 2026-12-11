from process_sim_lab import Stream
from process_sim_lab.units import (isothermal_cstr_first_order,
                                   isothermal_pfr_first_order)

feed = Stream(flows={"A": 10.0, "W": 50.0}, temperature=330.0)  # mol/s, K
args = dict(reactant="A", product="B", rate_constant=0.01,      # 1/s
            volume=2.0, volumetric_flow=0.004)                  # m3, m3/s
pfr = isothermal_pfr_first_order(feed, **args)
cstr = isothermal_cstr_first_order(feed, **args)
print(pfr.space_time, pfr.damkohler)       # 500.0 5.0
print(pfr.conversion, cstr.conversion)     # 0.99326... 0.83333...
print(pfr.outlet.flows["A"])               # 0.0674 mol/s (CSTR: 1.667)
