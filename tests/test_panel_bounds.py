import unittest
from fractions import Fraction
from math import comb

from kemeny_dp.panel_bounds import tail_bounds


class PanelBoundsTests(unittest.TestCase):
    def test_nine_votes_and_attaining_laws(self):
        expected = [
            (Fraction(2, 5), 1),
            (Fraction(2, 3), 1),
            (Fraction(32, 45), Fraction(104, 105)),
            (Fraction(2074, 2835), Fraction(131, 135)),
            (Fraction(359, 486), Fraction(76, 81)),
            (Fraction(187, 243), Fraction(227, 243)),
            (Fraction(197, 243), Fraction(2018, 2187)),
            (Fraction(5564, 6561), Fraction(626, 729)),
            (Fraction(16832, 19683), Fraction(16832, 19683)),
        ]
        p = Fraction(2, 3)
        for k, tails in enumerate(expected, 1):
            with self.subTest(k=k):
                bounds = tail_bounds(9, k, p, 5)
                self.assertEqual(tuple(b.probability for b in bounds), tails)
                for bound in bounds:
                    self.assertEqual(len(bound.mass), 10)
                    self.assertTrue(
                        all(isinstance(w, Fraction) and w >= 0 for w in bound.mass)
                    )
                    self.assertEqual(sum(bound.mass[5:]), bound.probability)
                    for j in range(k + 1):
                        moment = sum(comb(x, j) * w for x, w in enumerate(bound.mass))
                        self.assertEqual(moment, comb(9, j) * p**j)

    def test_one_moment_and_parity_width(self):
        for n in range(2, 6):
            for t in range(1, n + 1):
                for p in (Fraction(1, 3), Fraction(1, 2), Fraction(3, 4)):
                    with self.subTest(n=n, threshold=t, p=p):
                        low, high = tail_bounds(n, 1, p, t)
                        self.assertEqual(
                            low.probability, max(0, (n * p - t + 1) / (n - t + 1))
                        )
                        self.assertEqual(high.probability, min(1, n * p / t))
                        low, high = tail_bounds(n, n - 1, p, t)
                        self.assertEqual(
                            high.probability - low.probability,
                            comb(n - 1, t - 1) * min(p, 1 - p)**(n - 1),
                        )

    def test_endpoints_and_single_vote(self):
        for p in (0, 1):
            low, high = tail_bounds(4, 2, p, 3)
            self.assertEqual(low, high)
            self.assertEqual(low.mass[4 * p], 1)
            self.assertEqual(low.probability, p)
        low, high = tail_bounds(1, 1, Fraction(1, 3), 1)
        self.assertEqual(low, high)
        self.assertEqual(low.mass, (Fraction(2, 3), Fraction(1, 3)))

    def test_validation(self):
        for args in ((True, 1, 1, 1), (2, 1.0, 1, 1), (2, 1, 1, False),
                     (2, 1, 0.5, 1), (2, 1, True, 1)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                tail_bounds(*args)
        for args in ((0, 1, 0, 1), (2, 0, 0, 1), (2, 3, 0, 1),
                     (2, 1, -1, 1), (2, 1, Fraction(3, 2), 1),
                     (2, 1, 0, 0), (2, 1, 0, 3)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                tail_bounds(*args)
