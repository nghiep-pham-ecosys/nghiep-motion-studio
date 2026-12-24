"""An excerpt of tests/test_shortcut_column.py in process-sim-lab at a29e0a2, lines 133-140, unchanged."""

    def test_saturated_liquid_feed(self):
        r = binary(1.0)
        self.assertAlmostEqual(r.minimum_stages, 2.0 * math.log(99.0) / math.log(2.0), delta=TOL)
        self.assertAlmostEqual(r.theta, 4.0 / 3.0, delta=TOL)
        self.assertAlmostEqual(r.minimum_reflux, 1.94, delta=TOL)
        self.assertAlmostEqual(r.reflux_ratio, 1.5 * 1.94, delta=TOL)
        self.assertAlmostEqual(r.distillate.flows["A"], 4.95, delta=TOL)
        self.assertAlmostEqual(r.distillate.flows["B"], 0.05, delta=TOL)
