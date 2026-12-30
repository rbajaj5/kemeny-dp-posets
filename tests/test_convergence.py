"""Exact finite checks for the terminal-loss asymptotics."""

import unittest
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb, factorial

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch


class ConvergenceTests(unittest.TestCase):
    def test_bajaj_first_run_bias(self):
        rule = SwitchingTurns(lambda i, k: Fraction(i + 1, 2 * i), one_player="max")
        for h in range(1, 15):
            law = rule.balance_distribution(h)
            mean = sum(z * p for z, p in law.items())
            self.assertEqual(mean, sum(Fraction((-1)**j, factorial(j)) for j in range(h)))

    def test_bajaj_odd_runs(self):
        rule = SwitchingTurns(lambda i, k: Fraction(i + 1, 2 * i))
        for h in range(4, 13):
            # Edge i either forces alternation (weight 1) or starts a fresh
            # fair run (weight i-1). Only odd-length runs contribute a sign.
            weights = defaultdict(int)
            for cuts in product((False, True), repeat=h - 1):
                start = odd = 0
                weight = 1
                for i, cut in enumerate(cuts, 1):
                    if cut:
                        odd += (i - start) % 2
                        weight *= i - 1
                        start = i
                if weight:
                    weights[odd + (h - start) % 2] += weight
            law = defaultdict(Fraction)
            for runs, weight in weights.items():
                for plus in range(runs + 1):
                    law[2 * plus - runs] += Fraction(
                        weight * comb(runs, plus), factorial(h - 1) * 2**runs
                    )
            self.assertEqual(law, rule.balance_distribution(h))

    def test_kjos_hanssen_arrival_cdf_and_base_differences(self):
        rule = SwitchingTurns(kjos_hanssen_switch, one_player="max")
        for h in range(4, 13):
            law = rule.balance_distribution(h)
            # Start at 1/(1-z). Multiply by each gap generating function
            # (n+2z)/(2n+2-nz) by matching coefficients after clearing its
            # denominator. Only terms through degree h-n-1 can be needed.
            cdf = [Fraction(1)] * h
            for n in range(1, h):
                previous, cdf = cdf, []
                ell = h - n - 1
                for j in range(ell + 1):
                    value = n * previous[j]
                    if j:
                        value += 2 * previous[j - 1] + n * cdf[-1]
                    cdf.append(value / (2 * n + 2))
                m = 2 * n + 1 - h  # signed cutoff for the (n+1)-st one
                tail = sum(p for z, p in law.items() if z >= m + 1)
                self.assertEqual(cdf[ell], tail)

                # First two backward differences of [z^ell] (2-z)^(-n).
                b, c, d = (
                    Fraction(comb(n + j - 1, j), 2**(n + j)) if j >= 0 else 0
                    for j in (ell, ell - 1, ell - 2)
                )
                self.assertEqual((b - c) / b, Fraction(m - 1, h - 2))
                self.assertEqual(
                    (b - 2 * c + d) / b,
                    Fraction((m - 1) ** 2 - (h - 2), (h - 2) * (h - 3)),
                )


if __name__ == "__main__":
    unittest.main()
