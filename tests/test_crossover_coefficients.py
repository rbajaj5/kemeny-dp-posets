"""Check the terminal and conditional suffix coefficients in the crossover proofs."""

import unittest
from fractions import Fraction as F
from math import comb

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch


def multiply(series, numerator, denominator=(1,)):
    """Multiply by a rational function, retaining the original degree limit."""
    out = []
    for i in range(len(series)):
        term = sum(c * series[i - j] for j, c in enumerate(numerator[:i + 1]))
        term -= sum(c * out[i - j] for j, c in enumerate(denominator[1:i + 1], 1))
        out.append(term / denominator[0])
    return out


def paired_tail(law, radius):
    return sum(p * ((z >= radius) + (z > radius)) for z, p in law.items())


def binomial_coefficient(n, series):
    ell = len(series) - 1
    return sum(c * comb(n, ell - i) for i, c in enumerate(series)) / 2**n


def bajaj_factor(n, ell):
    # U_1, U_2 for the last position unpaired, with y = 4w/(1+w)^2.
    previous = [F(1)] + [F(0)] * ell
    unpaired = [F(0)] * (ell + 1)
    for t in range(2, n + 1):
        paired = multiply(previous, (0, 4), (1, 2, 1))
        moment = [u + p / (t - 1) for u, p in zip(unpaired, paired)]
        previous, unpaired = unpaired, [m - u / t for m, u in zip(moment, unpaired)]
    return multiply(moment, (1, 1), (1, -1))


def attacker_factor(m, ell):
    # F_+ after z = 2w/(1+w). Start with the factor 1/(1-w).
    series = [F(1)] * (ell + 1)
    for j in range(1, m + 1):
        correction = multiply(series, (1, -2, 1), (1, 1))  # beta
        correction = multiply(correction, (1,), (j + 1, 1))
        if j == m:
            correction = multiply(correction, (0, 1), (1, 1))  # (1-u)/2
        series = [x - y for x, y in zip(series, correction)]
    return series


def gap_coefficients(a, b, outer):
    # Independently compute G_{a-1}(1+z g_a)/2 and B^a D_a.
    gaps = factored = [F(1)] + [F(0)] * b
    for j in range(1, a + 1):
        denominator = (2 * j + 2, -j)
        previous, gaps = gaps, multiply(gaps, (j, 2), denominator)
        factored = multiply(factored, (1,), (2, -1))
        numerator = (2, -4, 2) if j < a else (0, 1, -2, 1)
        correction = multiply(factored, numerator, denominator)
        factored = [x - y for x, y in zip(factored, correction)]
    sums = (sum(previous) + sum(gaps[:-1])) / 2, sum(factored)
    # Outside the unit circle 1/(z-1) sums coefficients strictly above b.
    # Each full numerator has value 1 at z=1.
    return tuple(1 - total if outer else total for total in sums)


class CrossoverCoefficientTests(unittest.TestCase):
    def test_conditional_displacement_sign(self):
        # Check both conditional suffix formulas in EFFECTIVE_DIFFUSIVE
        # by propagating the bit and number of new ones independently.
        for k in (1, 5, 100):
            for bit in (0, 1):
                states = {(0, bit): F(1)}
                for t in range(1, 17):
                    updated = {}
                    for (ones, last), mass in states.items():
                        p = F(k + ones + 2, 2 * (k + ones + 1))
                        for b in (0, 1):
                            key = (ones + b, b)
                            updated[key] = updated.get(key, 0) + mass * (p if last != b else 1-p)
                    states = updated
                    if t % 2:
                        continue
                    h = t // 2
                    actual = sum(mass * ((ones > h) - (ones < h))
                                 for (ones, _), mass in states.items())
                    # 2 B^(h+1) (E_(k+h) prod q_j - 1) / (1-z)
                    base = [F(2)] * (h + 1)
                    for _ in range(h + 1):
                        base = multiply(base, (1,), (2, -1))
                    series = base
                    for j in range(k, k + h + 1):
                        num = (2, -4, 2) if j < k + h else (0, 1, -2, 1)
                        delta = multiply(series, num, (2*j + 2, -j))
                        series = [x-y for x, y in zip(series, delta)]
                    predicted = series[h] - base[h]
                    if bit == 0:
                        extra = multiply([F(2)] + [F(0)] * h, (1,), (2*k + 2, -k))
                        for j in range(k + 1, k + h):
                            extra = multiply(extra, (j, 2), (2*j + 2, -j))
                        j = k + h
                        predicted += extra[h] + multiply(extra, (j, 2), (2*j + 2, -j))[h-1]
                    self.assertEqual(actual, predicted, (k, bit, h))

    def test_bajaj_binomial_coefficient(self):
        rule = SwitchingTurns(lambda t, k: F(t + 1, 2 * t))
        for n in range(4, 14):
            law = rule.balance_distribution(n)
            for ell in range((n + 1) // 2):
                with self.subTest(n=n, ell=ell):
                    actual = binomial_coefficient(n, bajaj_factor(n, ell))
                    self.assertEqual(actual, paired_tail(law, n - 2 * ell))

    def test_gap_coefficients_and_attacker_substitution(self):
        for player in ("max", "min"):
            rule = SwitchingTurns(kjos_hanssen_switch, one_player=player)
            for n in range(4, 14):
                law = rule.balance_distribution(n)
                for ell in range((n + 1) // 2):
                    with self.subTest(player=player, n=n, ell=ell):
                        expected = paired_tail(law, n - 2 * ell) / 2
                        m = n - ell
                        if player == "max":
                            series = attacker_factor(m, ell)
                            self.assertEqual(binomial_coefficient(n, series), expected)
                            tails = gap_coefficients(m, ell, outer=False)
                        elif ell:
                            tails = gap_coefficients(ell, m, outer=True)
                        else:
                            self.assertEqual(expected, 0)  # A defense on turn one.
                            continue
                        self.assertEqual(tails, (expected, expected))


if __name__ == "__main__":
    unittest.main()
