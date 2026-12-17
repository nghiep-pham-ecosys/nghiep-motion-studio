"""An excerpt of src/process_sim_lab/units/flash_drum_sizing.py in process-sim-lab at 1bc957d, lines 109-129, unchanged."""

    molar_mass = mass_flow / total
    rt = GAS_CONSTANT * vapour.temperature
    vapour_density = vapour.pressure * molar_mass / rt
    if not liquid_density > vapour_density:
        raise ValueError(
            f"liquid_density {liquid_density} kg/m3 must exceed the vapour density {vapour_density:.6g} kg/m3"
        )
    volumetric_flow = total * rt / vapour.pressure
    max_velocity = souders_brown_k * math.sqrt((liquid_density - vapour_density) / vapour_density)
    diameter = math.sqrt(4.0 * volumetric_flow / (math.pi * max_velocity))
    height = height_to_diameter * diameter
    return FlashDrumSize(
        diameter=diameter,
        height=height,
        volume=math.pi * diameter**2 / 4.0 * height,
        height_to_diameter=height_to_diameter,
        vapour_molar_mass=molar_mass,
        vapour_density=vapour_density,
        vapour_volumetric_flow=volumetric_flow,
        max_vapour_velocity=max_velocity,
    )
