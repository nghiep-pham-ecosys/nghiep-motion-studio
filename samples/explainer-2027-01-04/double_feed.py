"""Double the feed of a reactor with a recycle: first in the spec only, then with every flow that has to follow.

Written for this video. Run from the root of process-sim-lab (commit a6c6287):  PYTHONPATH=src python3 double_feed.py
The flowsheet is the example of the repository. Its rate, its volume flow, its K-values and its drum data are illustrative.
"""
import json
from pathlib import Path

from process_sim_lab.flowsheet import Flowsheet, solve_flowsheet

SPEC = Path("examples/reactor_flash_recycle.json").read_text(encoding="utf-8")


def solve(feed, reactor=1.0, volume_flow=1.0):
    """Solve the example with the feed, the reactor volume and the reactor's volume flow multiplied."""
    spec = json.loads(SPEC)
    flows = spec["feeds"]["feed"]["flows"]
    for name in flows:
        flows[name] *= feed
    params = spec["units"][1]["params"]
    params["volume"] *= reactor
    params["volumetric_flow"] *= volume_flow
    return solve_flowsheet(Flowsheet.from_dict(spec))


def flow_in(result):
    return result.streams["reactor-in"].total_flow  # mol/s


EXAMPLE = solve(1)


def solve_all(feed, reactor=1.0, trace=None):
    """Repeat until the volume flow in the spec matches the stream that really enters the reactor."""
    guess = feed
    while True:
        result = solve(feed, reactor, guess)
        found = flow_in(result) / flow_in(EXAMPLE)
        if trace is not None:
            trace.append((guess, found))
        if abs(found - guess) < 1e-9 * found:
            return result
        guess = found


def row(label, r):
    enters, leaves = r.streams["reactor-in"].flows["A"], r.streams["reactor-out"].flows["A"]
    print(f"{label:<18}{100 * (1 - leaves / enters):>6.0f} %{r.streams['vapour'].total_flow:>8.1f}"
          f"{100 * r.units['drum'].sizing['diameter']:>9.1f}{r.streams['liquid'].flows['B']:>9.2f}")


if __name__ == "__main__":
    print("feed, reactor     A used  vapour  drum cm  product")
    row("1 x, 2 m3", EXAMPLE)
    row("2 x, spec only", solve(2))
    steps = []
    double = solve_all(2, trace=steps)
    row("2 x, 2 m3", double)
    row("2 x, 3 m3", solve_all(2, 1.5))
    row("2 x, 4 m3", solve_all(2, 2))
    print()
    print("2 x feed, 2 m3: the volume flow, times the example")
    for guess, found in steps[:4]:
        print(f"in the spec {guess:.2f}, needed {found:.2f}")
    print(f"after {len(steps)} runs: {steps[-1][1]:.2f}")
    stay = double.units["reactor"].sizing["space_time"]
    print(f"{flow_in(double):.1f} mol/s enter the reactor and stay {stay:.1f} s")
    print()
    print("2 m3, times the example  vapour  drum volume  product")
    for feed in (1.1, 1.2, 1.5, 2, 2.5, 3):
        r = solve_all(feed)
        vapour, drum, product = (
            new / old for new, old in (
                (r.streams["vapour"].total_flow, EXAMPLE.streams["vapour"].total_flow),
                (r.units["drum"].sizing["volume"], EXAMPLE.units["drum"].sizing["volume"]),
                (r.streams["liquid"].flows["B"], EXAMPLE.streams["liquid"].flows["B"])))
        print(f"{feed:.1f} x feed{vapour:>21.2f}{drum:>13.1f}{product:>9.2f}")
