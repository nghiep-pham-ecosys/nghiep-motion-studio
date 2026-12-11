def test_beats_cstr_and_equals_many_cstrs_in_series(self):
    k, volume, q = 0.02, 1.0, 0.01  # tau = 100 s, Da = 2
    pfr = isothermal_pfr_first_order(self.feed, reactant="A", product="B",
        rate_constant=k, volume=volume, volumetric_flow=q)
    cstr = isothermal_cstr_first_order(self.feed, reactant="A", product="B",
        rate_constant=k, volume=volume, volumetric_flow=q)
    # Da = 2: CSTR X = 2/3, PFR X = 1 - e^-2 = 0.864664717.
    self.assertAlmostEqual(cstr.conversion, 2.0 / 3.0, places=12)
    self.assertAlmostEqual(pfr.conversion, 0.864664717, places=9)
    self.assertGreater(pfr.conversion, cstr.conversion)

    # N equal CSTRs in series tend to the PFR: X_N = 1 - (1 + Da/N)^-N.
    n = 2000
    stream = self.feed
    for _ in range(n):
        stream = isothermal_cstr_first_order(stream, reactant="A",
            product="B", rate_constant=k, volume=volume / n,
            volumetric_flow=q).outlet
    series_conversion = 1.0 - stream.flows["A"] / self.feed.flows["A"]
    self.assertLess(series_conversion, pfr.conversion)
    self.assertAlmostEqual(series_conversion, pfr.conversion, delta=2e-4)
