"""Exhaustive enumeration independent of poissonization and signed-sum DP."""
from itertools import product
import unittest

import numpy as np
from scipy.special import softmax
from scipy.stats import laplace, poisson

from sampling import _gap_law, analyze
from sample_demo import MASKS, TAU, WEIGHTS


def brute(weights, masks, n, tau, eps_h, eps_c):
    """Sum over ordered sequences rather than grouped count vectors."""
    probs = np.array(weights) / sum(weights)
    profiles = np.array(list(product(range(len(weights)), repeat=n)))
    hist = np.eye(len(weights), dtype=int)[profiles].sum(axis=1)
    mass = probs[profiles].prod(axis=1)
    pos = laplace.sf(n * tau - hist, scale=1 / eps_h)
    success = np.where(probs >= tau, pos, 1 - pos).prod(axis=1)
    signed = 2 * masks.astype(int).T - 1
    losses = abs(hist @ signed)
    opt = abs(np.array(weights) @ signed)
    cut = softmax(-eps_c * losses / 2, axis=1)[:, opt == min(opt)].sum(axis=1)
    return mass @ success, mass @ cut, mass @ (success * cut)


class SamplingTests(unittest.TestCase):
    def check_case(self, weights, masks, n, tau, h=.75, c=1.75):
        a, b, j = brute(weights, masks, n, tau, h, c)
        res = analyze(weights, masks, n, tau, h, c)
        self.assertAlmostEqual(res.cluster, a, places=11)
        for exact, lo, hi in ((b, res.cut_lower, res.cut_upper),
                              (j, res.joint_lower, res.joint_upper)):
            self.assertLessEqual(lo, exact + 1e-11)
            self.assertLessEqual(exact, hi + 1e-11)
            self.assertLessEqual(lo, hi)
            if len(masks) <= 2:
                self.assertAlmostEqual(hi, lo, places=11)

    def test_s3_and_tied_population_targets(self):
        for n in (1, 2, 4, 5):
            self.check_case(WEIGHTS, MASKS, n, TAU)
            self.check_case([1] * 6, MASKS, n, .15)
            self.check_case([2, 0, 0, 2, 0, 0], MASKS, n, .5)
            self.check_case(WEIGHTS, MASKS[[2, 6]], n, TAU)
            self.check_case(WEIGHTS, MASKS[[0, 8]], n, TAU)
            self.check_case(WEIGHTS, MASKS[:1], n, TAU)

    def test_nontrivial_shared_sample(self):
        masks = np.array([[1, 0, 0], [1, 1, 0]], bool)
        a, b, joint = brute([1, 2, 4], masks, 5, .3, 2., 4.)
        self.assertGreater(abs(joint - a * b), 1e-3)
        self.check_case([1, 2, 4], masks, 5, .3, 2., 4.)

    def test_every_gap_coefficient(self):
        n = 6
        probs = np.array([.1, .2, .4, .3])
        masks = np.array([[1, 1, 0, 0], [1, 0, 1, 0]], bool)
        rows = poisson.pmf(np.arange(n + 1), n * probs[:, None])
        # Deliberately asymmetric weights on individual cells.
        g = np.random.default_rng(82).uniform(.5, 1., size=rows.shape)
        law = _gap_law(rows * g, *masks, poisson.pmf(n, n))
        seq = np.array(list(product(range(4), repeat=n)))
        hist = np.eye(4, dtype=int)[seq].sum(axis=1)
        masses = probs[seq].prod(axis=1) * g[np.arange(4), hist].prod(axis=1)
        ref, alt = abs(hist @ (2 * masks.astype(int).T - 1)).T
        exact = np.bincount((alt - ref)//2 + n//2, weights=masses, minlength=n + 1)
        np.testing.assert_allclose(law, exact, atol=1e-13)

    def test_invalid_inputs(self):
        for weights, masks, n, tau, eps in [
            ([0] * 6, MASKS, 2, .1, 1.),
            (WEIGHTS, MASKS[[0, 0]], 4, .1, 1.),
            (WEIGHTS, MASKS, 3, .1, 0.),
            (WEIGHTS, MASKS, 1, 1.1, 1.),
            (WEIGHTS, MASKS, 0, .5, 1.),
        ]:
            with self.assertRaises(ValueError):
                analyze(weights, masks, n, tau, eps, 1.)


if __name__ == "__main__":
    unittest.main()
