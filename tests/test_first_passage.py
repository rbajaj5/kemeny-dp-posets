"""Exact finite martingale checks for first loss under both switching rules."""

import unittest
from fractions import Fraction

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch
from scripts.run_first_passage import compare, small_radii


HORIZON = 10
# A rational solution of i*a[i] + a[i+1] = 1 on the finite time interval.
A = [Fraction(0)] * (HORIZON + 1)
for i in range(HORIZON - 1, 0, -1):
    A[i] = (1 - A[i + 1]) / i


def bajaj(turn, ones):
    return Fraction(turn + 1, 2 * turn)


def martingale(switch, sign, turn, ones, bit):
    balance = sign * (2 * ones - turn)
    if switch is bajaj:
        return balance - A[turn] * sign * (2 * bit - 1)
    return balance + Fraction(2 * sign * (1 - bit), ones + 2)


def boundary_value(switch, sign, turn, radius):
    # At a first hit the last move must belong to Max.
    if switch is bajaj:
        return radius - A[turn]
    if sign == 1:
        return radius
    return radius - Fraction(4, turn - radius + 4)


class FirstPassageTests(unittest.TestCase):
    def test_constant_separation_and_nesting(self):
        proof = small_radii()
        for r, row in proof.items():
            b = tuple(map(Fraction, row["bajaj"]))
            k = tuple(map(Fraction, row["kjos_hanssen"]))
            if r == 1:
                self.assertLess(b[1], k[0])
            else:
                self.assertLess(k[1], b[0])
            for kh, tighter in ((False, b), (True, k)):
                _, coarse = compare(kh, r, 42)
                lo, hi = coarse["random"]
                self.assertLessEqual(lo, tighter[0])
                self.assertLessEqual(tighter[1], hi)

    def test_gap_generating_function(self):
        # Conditional tail of G_j on the positive integers is geometric.
        for j in range(1, 18):
            p = kjos_hanssen_switch(j, j)
            for u in (Fraction(1, 10), Fraction(1, 3)):
                z = 1 + u
                mgf = (1 - p) / z + p**2 / (1 - (1 - p) * z)
                r = 1 - 2 * u**2 / (2 + j * (1 - u))
                self.assertEqual(mgf, r / (1 - u**2))
        self.assertLess(sum(Fraction(4, j + 4) for j in range(1, 12)), 5)

    def test_one_step_conditional_expectation(self):
        for switch in (bajaj, kjos_hanssen_switch):
            for sign in (1, -1):
                for t in range(1, HORIZON):
                    for k in range(1, t + 1):
                        p = switch(t, k)
                        for bit in (0, 1):
                            current = martingale(switch, sign, t, k, bit)
                            repeat = martingale(switch, sign, t + 1, k + bit, bit)
                            other = 1 - bit
                            flip = martingale(switch, sign, t + 1, k + other, other)
                            self.assertEqual((1 - p) * repeat + p * flip, current)

    def test_stopped_mean_from_hits_and_surviving_paths(self):
        for switch in (bajaj, kjos_hanssen_switch):
            for player, sign in (("max", 1), ("min", -1)):
                rule = SwitchingTurns(switch, one_player=player)
                initial = martingale(switch, sign, 1, 1, 1)
                # Each entry is one unmerged path (ones, bit, running max, mass).
                paths = [(1, 1, sign, Fraction(1))]
                for h in range(1, HORIZON + 1):
                    weighted = []
                    following = []
                    for k, bit, peak, mass in paths:
                        value = martingale(switch, sign, h, k, bit)
                        weighted.append((peak, mass * value))
                        if h == HORIZON:
                            continue
                        p = switch(h, k)
                        for b, weight in ((bit, 1 - p), (1 - bit, p)):
                            if weight:
                                balance = sign * (2 * (k + b) - h - 1)
                                following.append(
                                    (k + b, b, max(peak, balance), mass * weight)
                                )
                    paths = following
                    for radius in (1, 2, 3):
                        hits = rule.first_loss_distribution(h, radius)
                        stopped = sum(
                            mass * boundary_value(switch, sign, t, radius)
                            for t, mass in hits.items()
                        )
                        live = sum(value for peak, value in weighted if peak < radius)
                        with self.subTest(
                            rule=switch.__name__, player=player, h=h, radius=radius
                        ):
                            self.assertEqual(stopped + live, initial)


if __name__ == "__main__":
    unittest.main()
