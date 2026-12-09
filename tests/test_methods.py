import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.stats import garch_fit, holm, kupiec, ols_hac


class MethodTests(unittest.TestCase):
    def test_holm_matches_hand_calculation(self):
        np.testing.assert_allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_ols_recovers_known_coefficients(self):
        x = np.linspace(0, 1, 200)
        X = np.column_stack([np.ones_like(x), x])
        beta, _, r2 = ols_hac(2 + 3 * x, X)
        np.testing.assert_allclose(beta, [2, 3])
        self.assertAlmostEqual(r2, 1)

    def test_kupiec_accepts_exact_breach_rate(self):
        hits = np.zeros(200, bool)
        hits[:10] = True
        self.assertAlmostEqual(kupiec(hits, 0.05), 1, places=5)

    def test_garch_recovers_simulated_persistence(self):
        rng = np.random.default_rng(1)
        h, e, out = 0.001, 0.0, []
        for _ in range(4000):
            h = 0.0001 + 0.1 * e ** 2 + 0.8 * h
            e = np.sqrt(h) * rng.standard_normal()
            out.append(e)
        _, _, alpha, beta = garch_fit(out)
        self.assertAlmostEqual(alpha + beta, 0.9, delta=0.06)


if __name__ == "__main__":
    unittest.main()
