"""Finite signs, end parity and uniform comparisons for arbitrary radii."""

from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import unittest

from scripts import radius_crossovers as rc


def mass(n, d):
    if abs(d) > n or (n + d) % 2:
        return F(0)
    return F(comb(n, (n + d) // 2), 2**n)


class RadiusCrossoverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.rows = json.loads((root / "results/radius_crossovers.json").read_text(encoding="utf-8"))

    def test_hit_kernel_increment(self):
        for r in range(2, 29):
            for d in range(1, r + 4):
                h = d * mass(r, d) / r
                j = (d**2 - r) * mass(r, d) / (r * (r - 1))
                for x in (-1, 1):
                    self.assertEqual((d - x) * mass(r - 1, d - x) / (r - 1), h + x * j)

    def test_exact_prefix_both_parities_and_first_hit(self):
        for radius in (1, 2, 5, 8, 13):
            with self.subTest(radius=radius):
                rows = rc.sweep(radius, 42, rc.INITIAL_SCALE, False)
                signs, count, retry = rc.prefix(rows, radius, 42, rc.INITIAL_SCALE, False)
                exact = list(rc.exact_differences(radius, 42))
                self.assertEqual(signs, [(d > 0) - (d < 0) for _, d in exact])
                self.assertEqual(count, int(radius == 1))
                self.assertFalse(retry)
                if radius >= 2:
                    self.assertEqual(exact[0], (radius, F(1, radius * 2**radius)))

    def test_overlap_retries_at_higher_precision(self):
        # At this deliberately coarse scale most of the prefix overlaps.
        rows = rc.sweep(2, 322, 100, False)
        signs, unresolved, retry = rc.prefix(rows, 2, 322, 100, False)
        self.assertEqual(retry, {"precision_retry_through": 322, "retry_scale": rc.RETRY_SCALE})
        self.assertEqual(unresolved, 0)
        self.assertEqual(rc.close_prefix(2, signs), ([14, 320], []))

    def test_first_change_in_each_certificate_with_exact_fractions(self):
        for row in self.rows[1:]:
            r, turn = row["radius"], row["all_crossovers"][0]
            with self.subTest(radius=r):
                values = list(rc.exact_differences(r, turn))
                self.assertTrue(all(d > 0 for _, d in values[:-1]))
                self.assertEqual(values[-1][0], turn)
                self.assertLess(values[-1][1], 0)

    def test_ties_and_first_turn_in_the_tail(self):
        self.assertEqual(rc.reversals(3, [0, 1, 0, 1, 0, -1]), ([13], [3, 7, 11]))
        # For odd R the tail sign starts on N+1, even when N-1 was a tie.
        self.assertEqual(rc.close_prefix(3, [1, -1, 0]), ([5, 9], [7]))
        self.assertEqual(rc.close_prefix(1, [0, -1]), ([], [1]))
        with self.assertRaises(ArithmeticError):
            rc.close_prefix(2, [1, -1])

    def test_certified_values_and_tail_margins(self):
        self.assertEqual([row["radius"] for row in self.rows], list(range(1, 31)))
        self.assertEqual([row["last_crossover"] for row in self.rows], [
            None, 320, 493, 858, 1419, 2216, 3303, 4730, 6559, 8852, 11671,
            15086, 19165, 23982, 29607, 36118, 43591, 52104, 61737, 72574,
            84693, 98180, 113119, 129596, 147695, 167508, 189119, 212618, 238097, 265644,
        ])
        for row in self.rows:
            r, n = row["radius"], row["cutoff"]
            with self.subTest(radius=r):
                error = rc.tail_error(r, n, F(row["peak_upper"]), F(row["survival_upper"]))
                self.assertEqual(error, F(row["error_upper"]))
                self.assertGreater(F(row["gap_lower"]), error)
                changes = row["all_crossovers"]
                self.assertEqual(len(changes), 0 if r == 1 else 2)
                self.assertEqual(row["last_crossover"], changes[-1] if changes else None)
                self.assertEqual(row["ties_on_hit_parity_from_radius"], [1] if r == 1 else [])
                self.assertTrue(all(r < t <= n + 1 and (t - r) % 2 == 0 for t in changes))
                self.assertEqual(changes, sorted(set(changes)))
        self.assertEqual(self.rows[18]["precision_retry_through"], 61737)

    def test_transform_comparison_constants(self):
        # Both changes of exponential weights, after clearing fractional powers.
        self.assertLess(F(3, 2) * F(27, 32)**3, F(19, 20)**2)
        self.assertLess(F(3, 5)**5 * F(27, 20)**7, F(24, 25)**10)
        self.assertGreater((1 - F(7, 40)) * (1 - F(11, 112)) * (1 - F(5, 72)), F(69, 100))
        self.assertLess(4 * (F(19, 20)**256 + F(24, 25)**256 / 2), F(1, 1000))
        self.assertLess(F(3, 5) + F(5, 64) + F(1, 1000), F(69, 100))

    def test_invalid_inputs(self):
        for radius in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                rc.last_crossover(radius)
        for r, cutoff in ((2, 8190), (3, 8193), (4100, 8192)):
            with self.assertRaises(ValueError):
                rc.tail_error(r, cutoff, 0, 0)


if __name__ == "__main__":
    unittest.main()
