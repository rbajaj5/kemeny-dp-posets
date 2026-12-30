"""Exact heat-kernel and first-loss checks for the fair radius-two game."""

import unittest
from collections import defaultdict
from fractions import Fraction
from functools import cache
from math import comb

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch
from scripts.prove_last_crossover import GAP, tail_error
from scripts.run_first_passage import compare


def bajaj(turn, ones):
    return Fraction(turn + 1, 2 * turn)


@cache
def mass(r, d):
    if abs(d) > r or (r + d) % 2:
        return Fraction(0)
    return Fraction(comb(r, (r + d) // 2), 2**r)


@cache
def survival(r, d):
    return sum(mass(r, j) for j in range(-d, d))


class LastCrossoverTests(unittest.TestCase):
    def test_corrected_potential(self):
        for n in (2, 6, 14):
            # An exact finite-horizon solution of t*a[t] + a[t+1] = 1.
            a = [Fraction(0)] * (n + 2)
            for t in range(n, 0, -1):
                a[t] = (1 - a[t + 1]) / t
            for switch in (bajaj, kjos_hanssen_switch):
                initial = survival(n, 2)
                if switch is bajaj:
                    initial += 2 * a[1] * mass(n, 2) / n
                expected = Fraction(0)
                for player, sign in (("max", 1), ("min", -1)):
                    with self.subTest(n=n, rule=switch.__name__, player=player):
                        expected += self.check_stopped(n, a, switch, player, sign) / 2
                self.assertEqual(expected, initial)

    def check_stopped(self, n, a, switch, player, sign):
        def correction(t, k, bit):
            if switch is bajaj:
                return a[t] * sign * (2 * bit - 1)
            return -sign * Fraction(2 * (1 - bit), k + 2)

        live = {(1, 1): Fraction(1)}
        total_drift = Fraction(0)
        for t in range(1, n):
            r = n - t
            following = defaultdict(Fraction)
            for (k, bit), prob in live.items():
                d = 2 - sign * (2 * k - t)
                value = survival(r, d) + correction(t, k, bit) * mass(r, d)
                p = switch(t, k)
                mean = cross = Fraction(0)
                for b, w in ((bit, 1 - p), (1 - bit, p)):
                    x = sign * (2 * b - 1)
                    c = correction(t + 1, k + b, b)
                    mean += w * (survival(r - 1, d - x) + c * mass(r - 1, d - x))
                    cross += w * c * x
                    if w and d > x:
                        following[k + b, b] += prob * w
                # At n=2 and sign=+1 the first step has d=r=1.
                drift = d * mass(r, d) * cross / r
                self.assertGreaterEqual(drift, 0)
                self.assertEqual(mean - value, drift)
                total_drift += prob * drift
            live = following

        hits = SwitchingTurns(switch, player).first_loss_distribution(n, 2)
        terminal = 1 - sum(hits.values())
        self.assertEqual(terminal, sum(live.values()))
        for t, prob in hits.items():
            k = (t + 2 * sign) // 2
            terminal += prob * correction(t, k, int(sign == 1)) * mass(n - t, 0)
        return terminal - total_drift

    def test_order_changes_at_fourteen(self):
        b = SwitchingTurns(bajaj).first_loss_distribution(15, 2)
        k = SwitchingTurns(kjos_hanssen_switch).first_loss_distribution(15, 2)
        self.assertTrue(all(t % 2 == 0 for t in b.keys() | k.keys()))
        difference = sum(b.values()) - sum(k.values())
        self.assertLess(difference - b[14] + k[14], 0)
        self.assertGreater(difference, 0)

    def test_second_reversal_and_tail_margin(self):
        b = compare(False, 2, 321)[0]["random"]
        k = compare(True, 2, 321)[0]["random"]
        # Bounds in compare are for survival. Smaller means more ever lost.
        for t in (318, 319):
            self.assertLess(b[t][1], k[t][0])
        for t in (320, 321):
            self.assertLess(k[t][1], b[t][0])
        self.assertLess(tail_error(), Fraction(1, 80))
        self.assertGreater(GAP - tail_error(), Fraction(19, 10000))


if __name__ == "__main__":
    unittest.main()
