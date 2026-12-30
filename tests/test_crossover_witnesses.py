"""Check the integer witnesses against exact fair-start first hits."""

from fractions import Fraction
import unittest
from unittest.mock import patch

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch
from scripts import crossover_witnesses as certificate


def bajaj(turn, ones):
    return Fraction(turn + 1, 2 * turn)


class CrossoverWitnessTests(unittest.TestCase):
    def test_exact_small_radii(self):
        for radius, turns in ((2, 14), (3, 15), (4, 16), (5, 15), (6, 18)):
            with self.subTest(radius=radius):
                margin, horizon = certificate.witness(radius)
                self.assertEqual(horizon, turns)
                exact = []
                for kh, switch in ((False, bajaj), (True, kjos_hanssen_switch)):
                    hits = SwitchingTurns(switch).first_loss_distribution(turns, radius)
                    loss = sum(hits.values())
                    lo, hi = certificate.loss_bounds(kh, radius, turns)
                    self.assertLessEqual(lo, loss)
                    self.assertLessEqual(loss, hi)
                    exact.append(loss)
                self.assertGreater(margin, 0)
                self.assertLessEqual(margin, exact[0] / exact[1] - 1)

    def test_largest_radius(self):
        margin, turns = certificate.witness(255)
        self.assertEqual(turns, 765)
        self.assertGreater(margin, Fraction(2, 5))

    def test_inconclusive_bounds_fail(self):
        with patch.object(certificate, "SCALE", 1):
            with self.assertRaises(ArithmeticError):
                certificate.witness(2)


if __name__ == "__main__":
    unittest.main()
