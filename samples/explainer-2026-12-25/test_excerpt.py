"""An excerpt of tests/test_flash_drum_sizing.py in process-sim-lab at 1bc957d, lines 28-36, unchanged."""

    def test_velocity_and_dimensions(self):
        # u_max = 0.07 * sqrt((800 - 3.673774) / 3.673774) = 0.07 * sqrt(216.759735) = 1.0305934 m/s.
        # A = 0.0342971583 / 1.0305934 = 0.0332790 m2; D = sqrt(4 A / pi) = 0.2058451 m; H = 4 D = 0.8233803 m;
        # V = pi D^2 / 4 * H = 0.0274013 m3.
        self.assertAlmostEqual(self.size.max_vapour_velocity, 1.0305933741, places=9)
        self.assertAlmostEqual(self.size.diameter, 0.2058450630, places=9)
        self.assertAlmostEqual(self.size.height, 0.8233802520, places=9)
        self.assertAlmostEqual(self.size.volume, 0.0274013045, places=9)
        self.assertEqual(self.size.height_to_diameter, 4.0)
