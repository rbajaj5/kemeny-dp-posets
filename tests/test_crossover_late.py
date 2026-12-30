"""Rational checks of the single-hit identities in CROSSOVER_LATE.md."""

import unittest
from collections import defaultdict
from fractions import Fraction

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch

if __package__:
    from .test_last_crossover import bajaj, mass
else:
    if __name__ == "__main__":  # The shared test module imports scripts.
        import sys
        from pathlib import Path

        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from test_last_crossover import bajaj, mass


def h(r, d):
    return d * mass(r, d) / r


def j(r, d):
    return (d * d - r) * mass(r, d) / (r * (r - 1))


def k(r, d):
    return d * (d * d - 3 * r + 2) * mass(r, d) / (r * (r - 1) * (r - 2))


def ell(r, d):
    numerator = d**4 - (6 * r - 8) * d**2 + 3 * r * (r - 2)
    return numerator * mass(r, d) / (r * (r - 1) * (r - 2) * (r - 3))


class LateCrossoverTests(unittest.TestCase):
    def test_kernel_differences(self):
        for r in range(3, 36):
            for d in range(-r - 2, r + 3):
                self.assertEqual(mass(r, d) - mass(r, d + 2), 2 * h(r + 1, d + 1))
                for x in (-1, 1):
                    self.assertEqual(h(r - 1, d - x), h(r, d) + x * j(r, d))
                    self.assertEqual(j(r - 1, d - x), j(r, d) + x * k(r, d))
                    if r >= 4:
                        self.assertEqual(k(r - 1, d - x), k(r, d) + x * ell(r, d))

    def test_stopped_identity_with_exact_endpoint(self):
        for n in range(4, 15):
            # A rational finite solution of t*a[t] + a[t+1] = 1.
            a = [Fraction()] * (n + 1)
            for t in range(n - 1, 0, -1):
                a[t] = (1 - a[t + 1]) / t
            for radius in range(1 if n % 2 else 2, n + 1, 2):
                for switch in (bajaj, kjos_hanssen_switch):
                    with self.subTest(n=n, radius=radius, rule=switch.__name__):
                        self.check_single_hit(n, radius, switch, a)

    def check_single_hit(self, n, radius, switch, a):
        def correction(t, ones, bit, sign):
            if switch is bajaj:
                return a[t] * sign * (2 * bit - 1)
            return Fraction(-2 * sign * (1 - bit), ones + 2)

        initial = h(n, radius) - (a[1] if switch is bajaj else 0) * k(n, radius)
        live = {(1, 1, sign): Fraction(1, 2) for sign in (-1, 1)}
        drift = boundary = endpoint = difference = Fraction()
        for t in range(1, n - 1):
            following = defaultdict(Fraction)
            r = n - t
            for (ones, bit, sign), prob in live.items():
                d = radius - sign * (2 * ones - t)
                b = correction(t, ones, bit, sign)
                if d == 0:
                    boundary += prob * b * mass(r, 0) / (r - 1)
                    continue
                p = switch(t, ones)
                if r == 2:
                    # Only distance two can hit in two steps. Replace the
                    # asymptotic endpoint error by the exact discrepancy.
                    endpoint += prob * (h(2, d) - b * j(2, d))
                    if d == 2:
                        attack = int(sign == 1)
                        first = 1 - p if bit == attack else p
                        second = 1 - switch(t + 1, ones + attack)
                        difference += prob * (first * second - (1 - b) / 4)
                    continue
                for next_bit, weight in ((bit, 1 - p), (1 - bit, p)):
                    x = sign * (2 * next_bit - 1)
                    c = correction(t + 1, ones + next_bit, next_bit, sign)
                    drift += prob * weight * k(r, d) * c * x
                    following[ones + next_bit, next_bit, sign] += prob * weight
            live = following
        self.assertEqual(initial - drift, boundary + endpoint)
        hits = SwitchingTurns(switch).first_loss_distribution(n, radius)
        self.assertEqual(initial - drift - boundary + difference, hits.get(n, 0))


if __name__ == "__main__":
    unittest.main()
