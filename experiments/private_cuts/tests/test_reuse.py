"""Independent accuracy checks for shared Laplace noise."""

import math
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.special import gammaincc, gammaln

import reuse


class ReuseTests(unittest.TestCase):
    def test_shape_one_and_two(self):
        for x in (0, 0.01, 1, 9, 100):
            for k, expected in [(1, math.exp(-x) / 2),
                                (2, (2 + x) * math.exp(-x) / 4)]:
                self.assertTrue(math.isclose(reuse._tail(k, x), expected,
                                             rel_tol=1e-13))

    def test_tail_against_gamma_quadrature(self):
        # Direct conditioning integral, independent of the finite mixture.
        for k, x in [(3, 4), (18, 1), (720, 100)]:
            def integrand(y):
                pdf = math.exp((k - 1) * math.log(y) - y - gammaln(k))
                return pdf * gammaincc(k, x + y)
            expected = sum(quad(integrand, lo, hi, epsabs=1e-14)[0]
                           for lo, hi in [(0, k), (k, math.inf)])
            self.assertTrue(math.isclose(reuse._tail(k, x), expected,
                                         rel_tol=2e-12))

    def test_nested_two_candidates_exact(self):
        hist = [4, 3, 2]
        a, b = np.array([[1, 0, 0], [1, 1, 0]], dtype=bool)
        # Signed margins are -1 and +5. The disjoint blocks have sizes 1, 2.
        u = math.exp(-3) / 2
        v = math.exp(-2)
        p = u * (1 - v) + v * (1 - u)
        self.assertAlmostEqual(reuse.challenger_probability(hist, a, b, 1), p)
        self.assertAlmostEqual(reuse.challenger_probability(hist, b, a, 1), 1 - p)
        lo, hi = reuse.bounds(hist, [b, a], 1)
        self.assertAlmostEqual(lo, 1 - p)
        self.assertEqual(lo, hi)
        self.assertEqual(reuse.bounds(hist, [a], 1), (1.0, 1.0))

    def test_crossing_and_complement_invariance(self):
        hist = [5, 2, 3, 4]
        a, b = np.array([[1, 1, 0, 0], [1, 0, 1, 0]], dtype=bool)
        q = 3 * math.exp(-1) / 4
        for m1 in (a, ~a):
            for m2 in (b, ~b):
                self.assertAlmostEqual(
                    reuse.challenger_probability(hist, m1, m2, 1), 2 * q * (1 - q))

    def test_shared_histogram_simulation(self):
        hist = np.array([4, 3, 2])
        masks = np.eye(3, dtype=bool)
        eps = 1.45
        noise = np.random.default_rng(824).laplace(0, 1 / eps, (100000, len(hist)))
        losses = abs((noise + hist) @ (2 * masks.T - 1))
        empirical = np.mean(np.argmin(losses, axis=1) == 0)
        lo, hi = reuse.bounds(hist, masks, eps)
        self.assertLessEqual(lo - 0.01, empirical)
        self.assertLessEqual(empirical, hi + 0.01)
        for j in (1, 2):
            expected = reuse.challenger_probability(hist, masks[0], masks[j], eps)
            self.assertAlmostEqual(np.mean(losses[:, j] < losses[:, 0]), expected,
                                   delta=0.01)

    def test_large_integer_margins(self):
        masks = np.array([[1, 0, 0], [1, 1, 0]], dtype=bool)
        for h in (2**55, 2**63):
            hist = np.array([h + 2, 3, h], dtype=np.uint64)
            self.assertEqual(reuse.bounds(hist, masks, 1),
                             reuse.bounds([4, 3, 2], masks, 1))

    def test_tied_optima(self):
        masks = np.array([[1, 1, 0, 0], [1, 0, 1, 0], [1, 0, 0, 0]], dtype=bool)
        h = [1] * 4
        with self.assertRaisesRegex(ValueError, "tied"):
            reuse.bounds(h, masks, 1)
        self.assertEqual(reuse.challenger_probability(h, masks[0], masks[1], 1), 0.5)
        self.assertEqual(reuse.optimal_set_bounds(h, masks[:2], 1), (1.0, 1.0))
        p = reuse.challenger_probability(h, masks[0], masks[2], 1)
        self.assertEqual(reuse.optimal_set_bounds(h, masks, 1), (1 - p, 1.0))

    def test_invalid_inputs(self):
        a = np.array([False, True, True])
        for masks in ([a, a], [a, ~a], [np.ones(3, dtype=bool)], [a[:2]]):
            with self.assertRaises(ValueError):
                reuse.bounds([1, 2, 3], masks, 1)
        for eps in (math.inf, math.nan, 0, -0.1):
            with self.assertRaises(ValueError):
                reuse.bounds([1, 2, 3], [a], eps)
        with self.assertRaises(ValueError):
            reuse.bounds([2, -1, 1], [a], 1)


if __name__ == "__main__":
    unittest.main()
