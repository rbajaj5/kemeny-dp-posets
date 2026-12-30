"""Coverage, interval certificates and independent checks of the sign comparisons."""

import csv
import unittest
from contextlib import redirect_stdout
from fractions import Fraction as F
from importlib.util import find_spec
from io import StringIO
from math import comb
from pathlib import Path

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch
from scripts import effective_early, effective_late, effective_middle, radius_crossovers

ROOT = Path(__file__).resolve().parents[1]


def prefixes():
    with (ROOT / "results/first_crossovers.csv").open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        assert next(rows) == ["radius", "checked_through", "first_crossover"]
        return [tuple(map(int, row)) for row in rows]


class EffectiveCrossoverTests(unittest.TestCase):
    def test_parameter_boxes_and_late_margins(self):
        output = StringIO()
        with redirect_stdout(output):
            effective_early.main()
            effective_middle.main()
            effective_late.main()
        report = output.getvalue()
        self.assertIn("R in [821,1200]", report)
        self.assertIn("R in [100000000,infinity]", report)
        self.assertIn("Checked 340 intervals for R >= 500", report)
        self.assertIn("From radius 200 through infinity, margin > 376/1000", report)

    def test_no_missing_radius_or_turn(self):
        rows = prefixes()
        self.assertEqual([r for r, _, _ in rows], list(range(31, 821)))
        count = 0
        for r, limit, turn in rows:
            with self.subTest(radius=r):
                late = 250_000 if r < 50 else 100_000 if r < 200 else 2*r**2
                # For r >= 500 negativity persists from 10r through 2r^2.
                boundary = late if r < 500 else 10*r
                last = limit - (limit-r) % 2
                self.assertGreaterEqual(last + 2, boundary)
                self.assertTrue(r < turn <= last)
                self.assertEqual((turn-r) % 2, 0)
                count += 1 + (last-r)//2
        self.assertEqual(count, 53_411_870)
        self.assertEqual(rows[0], (31, 250_000, 49))
        self.assertEqual(rows[-1], (820, 8200, 1052))

    def test_first_changes_using_integer_bounds(self):
        # The full CSV uses binary64. Independently check selected first
        # crossings using the older downward-rounded integer algorithm.
        cases = {r: turn for r, _, turn in prefixes() if r in (31, 199, 500, 820)}
        cases[821] = 1053  # First radius covered by the uniform early argument.
        for r, turn in cases.items():
            rows = radius_crossovers.sweep(r, turn, 2**(r + 96), fast=False)
            signs, overlap = radius_crossovers.prefix_signs(rows, r, turn)
            self.assertEqual(overlap, [])
            self.assertEqual(signs, [1] * ((turn-r)//2) + [-1])

    def test_centered_moments(self):
        # Independent coefficient extraction with exact rationals.
        r, ell = 821, 140
        n = r + 2*ell
        s = F(ell, r + ell)
        scale = effective_early.SCALE

        def box(x):
            return effective_early.I(x.numerator * scale // x.denominator,
                                     -(-x.numerator * scale // x.denominator))

        # Algebraically the scaling factor L in the recurrences is arbitrary.
        L = 7
        nu, xi, rho = effective_early.moments(
            box(s), box(F(1, r)), box(F(L, r)), box(F(L*L, r))
        )

        def moment(n, ell, j):
            return sum(comb(j, i) * (-s)**(j-i) * comb(n, ell-i)
                       for i in range(j+1)) / comb(n, ell)

        for j in range(1, effective_early.K + 2):
            mu = moment(n, ell, j)
            diff = moment(n+2, ell+1, j) - mu
            for got, exact in ((nu[j], L**j * mu), (xi[j], L**(j-1) * mu / s),
                               (rho[j], r * L**(j-1) * diff)):
                self.assertLessEqual(got.lo, exact * scale)
                self.assertGreaterEqual(got.hi, exact * scale)


@unittest.skipUnless(find_spec("numpy") and find_spec("numba"), "optional binary64 verifier")
class PrefixTests(unittest.TestCase):
    def test_enclosures_against_exact_probabilities(self):
        from scripts.finite_crossovers import _intervals

        for kh in (True, False):
            game = SwitchingTurns(kjos_hanssen_switch if kh else lambda t, k: F(t+1, 2*t))
            for r in (2, 3, 5, 11, 19, 31):
                lo, hi = _intervals(r, 48, kh)
                mass = game.first_loss_distribution(48, r)
                value = F(0)
                for t in range(r, 49, 2):
                    value += mass.get(t, 0)
                    self.assertLessEqual(F(float(lo[t])), value)
                    self.assertGreaterEqual(F(float(hi[t])), value)
            for r in (500, 819, 820):
                lo, hi = _intervals(r, r, kh)
                first = F(1, r * 2**r) if kh else F(0)
                self.assertLessEqual(F(float(lo[r])), first)
                self.assertGreaterEqual(F(float(hi[r])), first)

    def test_crossings_and_horizons(self):
        from scripts.finite_crossovers import certify, cutoff

        self.assertEqual(certify(2, 322)["changes"], [14, 320])
        for r, limit, change in prefixes():
            self.assertEqual(cutoff(r), limit)
            if r in (31, 49, 50, 199, 200, 499, 500, 819, 820):
                self.assertEqual(certify(r, 3*r//2 + 10)["changes"], [change])
        for args in ((1, 3), (821, 821), (31, 30), (31, 2**24 + 1)):
            with self.assertRaises(ValueError):
                certify(*args)


if __name__ == "__main__":
    unittest.main()
