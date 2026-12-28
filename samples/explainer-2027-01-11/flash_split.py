"""How much of a hot benzene and toluene mixture boils in a drum, and what is in the vapour?

Written for this video. Run from the root of process-sim-lab (commit bfbf522):  PYTHONPATH=src python3 flash_split.py
Feed: 5 + 5 mol/s. The drum is at 50 kPa. The vapour pressures are the Antoine fits of the library (NIST constants).
"""
import json
from pathlib import Path

from process_sim_lab import Stream
from process_sim_lab.agent.evaluate import parse_case, run_case
from process_sim_lab.antoine import ANTOINE, saturation_temperature, vapour_pressure
from process_sim_lab.units import isothermal_flash
from process_sim_lab.units.flash import rachford_rice

FEED = {"benzene": 5.0, "toluene": 5.0}  # mol/s
SHARE = {name: flow / sum(FEED.values()) for name, flow in FEED.items()}
PRESSURE = 50_000.0  # Pa


def k_values(temperature, pressure=PRESSURE):
    """Raoult's law: how much richer the vapour is in each substance than the liquid."""
    return {name: vapour_pressure(name, temperature) / pressure for name in FEED}


def drum(temperature, pressure=PRESSURE, k=None):
    feed = Stream(flows=FEED, temperature=temperature, pressure=pressure)
    return isothermal_flash(feed, k_values=k or k_values(temperature, pressure))


def push(liquid, temperature):
    """The pressure of the vapour above an ideal liquid mixture, in kPa."""
    return sum(x * vapour_pressure(name, temperature) for name, x in liquid.items()) / 1000


def adds_up_to(guess, k):
    """For a guessed vapour share: the sum of the liquid fractions, and the sum of the vapour fractions."""
    liquid = {name: z / (1 + guess * (k[name] - 1)) for name, z in SHARE.items()}
    vapour = {name: k[name] * x for name, x in liquid.items()}
    return sum(liquid.values()), sum(vapour.values())


def search(k, rounds):
    """The method of the library: halve the range, keep the half that holds the answer."""
    low, high = 0.0, 1.0
    for _ in range(rounds):
        guess = (low + high) / 2
        liquid, vapour = adds_up_to(guess, k)
        assert abs((vapour - liquid) - rachford_rice(SHARE, k, guess)) < 1e-12  # the library's function
        more = vapour > liquid
        print(f"{100 * guess:>8.2f} %{100 * liquid:>10.1f} %{100 * vapour:>10.1f} %   {'more' if more else 'less'} vapour")
        low, high = (guess, high) if more else (low, guess)


def flows(r):
    print("mol/s        feed   vapour   liquid")
    for name in FEED:
        print(f"{name:<9}{FEED[name]:>8.2f}{r.vapour.flows[name]:>9.2f}{r.liquid.flows[name]:>9.2f}")
    print(f"{'total':<9}{sum(FEED.values()):>8.2f}{r.vapour.total_flow:>9.2f}{r.liquid.total_flow:>9.2f}")


def crossing(rises, low, high):
    """The temperature at which `rises` goes from below zero to above zero."""
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (low, middle) if rises(middle) > 0 else (middle, high)
    return low


if __name__ == "__main__":
    T = 345.0
    r, k = drum(T), k_values(T)
    flows(r)
    print(f"benzene  {100 * SHARE['benzene']:>6.1f} %{100 * r.y['benzene']:>7.1f} %{100 * r.x['benzene']:>7.1f} %")
    print(f"vapour: {100 * r.vapour_fraction:.1f} % of the feed, liquid: {100 * (1 - r.vapour_fraction):.1f} %")
    for name in FEED:
        print(f"{name} that boils: {100 * r.vapour.flows[name] / FEED[name]:.1f} %")

    print("\nalone            boils at 50 kPa   pushes at 345 K   K at 345 K")
    for name in FEED:
        print(f"{name:<9}{saturation_temperature(name, PRESSURE):>19.1f} K{vapour_pressure(name, T) / 1000:>14.3f} kPa{k[name]:>13.3f}")
    print(f"the feed as a liquid pushes {push(SHARE, T):.1f} kPa, the liquid in the drum {push(r.x, T):.1f} kPa")

    print("\n   guess   liquid adds to   vapour adds to")
    search(k, 6)
    print(f"{r.iterations} rounds in the library: {100 * r.vapour_fraction:.2f} %")

    pure = {name: vapour_pressure(name, T) / 1000 for name in FEED}
    x = (PRESSURE / 1000 - pure["toluene"]) / (pure["benzene"] - pure["toluene"])
    y = x * k["benzene"]
    print("\nby hand, without the search")
    print(f"benzene in the liquid {100 * x:.2f} %, in the vapour {100 * y:.2f} %")
    print(f"vapour {100 * (SHARE['benzene'] - x) / (y - x):.2f} % of the feed")

    print("\n  T, K   feed pushes   vapour   benzene in liquid   in vapour")
    for t in range(342, 351):
        s = drum(float(t))
        both = s.phase == "two-phase"
        x, y = (f"{100 * v['benzene']:.1f} %" if both else "-" for v in (s.x, s.y))
        print(f"{t:>6}{push(SHARE, t):>10.1f} kPa{100 * s.vapour_fraction:>7.1f} %{x:>20}{y:>12}")
    first = crossing(lambda t: push(SHARE, t) * 1000 - PRESSURE, 342, 350)
    last = crossing(lambda t: 1 - sum(z / k_values(t)[n] for n, z in SHARE.items()), 342, 350)
    print(f"first bubble at {first:.2f} K, last drop at {last:.2f} K: {last - first:.1f} K apart")
    print(f"at 350 K the last drop would push {push(drum(350.0).x, 350.0):.1f} kPa")
    for name in FEED:
        print(f"{name}: the fit is valid from {ANTOINE[name].t_min:.2f} to {ANTOINE[name].t_max:.2f} K")

    case = parse_case(json.loads(Path("evals/cases/06-flash-ternary.json").read_text(encoding="utf-8")), "case 06")
    given, share = {"A": 5.0, "B": 1.0, "C": 1 / 3}, 0.25
    liquid = {"A": 0.1, "B": 0.3, "C": 0.6}
    print("\ncase 06, built backwards from its answer, mol/s")
    print("       liquid   vapour     feed   feed in the case")
    for n, x in liquid.items():
        low, up = 10 * (1 - share) * x, 10 * share * given[n] * x
        print(f"{n}{low:>12.2f}{up:>9.2f}{low + up:>9.2f}{case.arguments['feed']['flows'][n]:>13.2f}")
    result = run_case(case)
    print(f"{case.id}: {'PASS' if result.passed else 'FAIL'}, {len(case.expected)} checks, tolerance 1e-9")

    wrong = drum(T, k=k_values(347.0))
    print("\nthe drum at 345 K, but with the K-values of 347 K")
    flows(wrong)
    print(f"vapour: {100 * wrong.vapour_fraction:.1f} % of the feed")
    print(f"the liquid pushes {push(wrong.x, T):.1f} kPa, the drum has {PRESSURE / 1000:.1f} kPa")

    high = drum(T, pressure=55_000.0)
    print(f"\n345 K and 55 kPa: {100 * high.vapour_fraction:.1f} % vapour ({high.phase})")
