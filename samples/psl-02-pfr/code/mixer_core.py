def mix_streams(inlets, *, temperature=None):
    if not inlets:
        raise ValueError("a mixer needs at least one inlet stream")

    if temperature is None:
        first = inlets[0].temperature
        for s in inlets[1:]:
            if not math.isclose(s.temperature, first,
                                rel_tol=1e-12, abs_tol=1e-9):
                raise ValueError(
                    f"inlet temperatures differ ({first} K and "
                    f"{s.temperature} K); "
                    "pass the outlet temperature explicitly")
        temperature = first

    flows = {}
    for s in inlets:
        for name, value in s.flows.items():
            flows[name] = flows.get(name, 0.0) + value

    pressure = min(s.pressure for s in inlets)
    return Stream(flows=flows, temperature=temperature, pressure=pressure)
