"""Falsification tests for the independent divisor-poset bound."""

from fractions import Fraction
from itertools import combinations
from math import gcd, prod
import unittest
from unittest.mock import patch

from scripts import independent_iut_abc as independent
from scripts import power_poset as power
from scripts import run_iut_abc_audit as audit


EPS = Fraction(1, 5)


def small_radical(value):
    """Independent sieve for the small test range."""
    return prod(p for p in independent.primes(value) if value % p == 0)


def subsets(values):
    for n in range(len(values)+1):
        yield from combinations(values, n)


class PowerPosetTests(unittest.TestCase):
    def test_optimum_against_all_subsets(self):
        for m in (1, 6, 8, 12, 30):
            ds = tuple(n for n in range(1, m+1) if m % n == 0)
            self.assertEqual(power.divisors(m), ds)
            options = [(sum(t), t, {d for d in ds if any(i % d == 0 for i in t)})
                       for t in subsets(ds)]
            for need in subsets(ds):
                expected = min((cost, t) for cost, t, covered in options
                               if set(need) | {1} <= covered)
                self.assertEqual(power.minimum_cover(m, need), expected)
        # An index outside the requirements can beat summing the maximal ones.
        self.assertEqual(power.minimum_cover(60, (6, 10, 15)), (30, (30,)))

    def test_cover_does_not_factor_unresolved_blocks(self):
        def guarded(value):
            self.assertNotIn(value, {4, 121, 3**60-1})
            return audit.factors(value)

        with patch.object(power, "factors", side_effect=guarded):
            cert = power.certify(1, 3, 60, EPS, {2, 5})
        self.assertEqual((cert["cover"], cert["bound"], cert["overlap"]),
                         ((2, 5), Fraction(14580), 20))
        self.assertTrue(cert["certified"])
        for missing in (2, 5):
            with self.assertRaises(ValueError):
                power.certify(1, 3, 60, EPS, {2, 5} - {missing})

    def test_direct_small_sieve(self):
        for c in range(2, 8):
            for b in range(1, c):
                if gcd(b, c) != 1:
                    continue
                for m in range(1, 6):
                    ra, rb, rc = map(small_radical, (c**m-b**m, b, c))
                    for k in (1, 4, 16):
                        row = power.inspect_lift(b, c, m, EPS, k)
                        self.assertEqual(row["radical"], ra*rb*rc)
                        x, y, z = [independent.floor_log(t**k) for t in (ra, rb, c**m//rc)]
                        self.assertEqual(row["excess"], max(0, z-x-y))
                        self.assertEqual(row["actual"], c**(5*m) <= (ra*rb*rc)**6)

    def test_sweep_and_rounding(self):
        summary = {(True, True): 0, (False, True): 0, (False, False): 0, (True, False): 0}
        for c in range(2, 11):
            for b in range(1, c):
                if gcd(b, c) == 1:
                    for m in range(2, 11):
                        row = power.inspect_lift(b, c, m, EPS)
                        summary[row["certified"], row["actual"]] += 1
        self.assertEqual(list(summary.values()), [224, 44, 11, 0])

    def test_overlap_and_first_occurrence(self):
        self.assertEqual(power.overlap(1, 3, 8), 8)
        self.assertEqual(power.overlap(1, 2, 6), 3)
        self.assertEqual(power.audited_factors(1, 3, 5)[5], {11: 2})
        row = power.inspect_lift(1, 3, 5, EPS)
        self.assertEqual((row["radical"], row["actual"]), (66, False))
        self.assertEqual(power.inspect_lift(13, 243, 2, EPS)["radical"], 8970)

    def test_crt_saturation(self):
        row = power.inspect_lift(1, 26049, 6, EPS)
        self.assertEqual(row["bad"], (1, 2, 3, 6))
        self.assertEqual(row["cost"], 6)
        self.assertFalse(row["certified"])
        self.assertTrue(row["actual"])
        for j in range(10):
            fs = power.blocks(1, 26049 + j*4*25*49*169, 6)
            for d, p in zip((1, 2, 3, 6), (2, 5, 7, 13)):
                self.assertEqual(fs[d] % (p*p), 0)

    def test_cubic_family(self):
        for n in range(1, 101):
            b, c = power.cubic_pair(n)
            self.assertTrue(0 < b < c)
            self.assertEqual(gcd(b, c), 1)
            self.assertEqual(c*c+b*c+b*b, 7**n)
            self.assertEqual(gcd(7, b*c*(c-b)), 1)
            if n <= 10:
                base = prod(audit.prime_scores(c-b, b, c))
                self.assertEqual(power.inspect_lift(b, c, 3, EPS)["radical"], 7*base)

    def test_relaxed_recurrence(self):
        # These are deliberately nonadditive triples.
        for n in range(3, 13):
            c = 2**n
            for d in range(1, 5):
                a = (c**d-1)//(c-1)
                self.assertNotEqual(a+1, c**d)
                self.assertEqual((c-1)*a+1, c**d)
                if d == 2:
                    x = independent.floor_log(prod(audit.factors(a)))
                    self.assertGreaterEqual(2*n-1-x, n-1)
                for m in (2, 3, 4):
                    lifted = (c**(d*m)-1)//(c-1)
                    self.assertEqual(lifted, a*((c**(d*m)-1)//(c**d-1)))
                    rest = lifted
                    while (common := gcd(rest, a)) > 1:
                        rest //= common
                    self.assertGreater(rest, 1)

    def test_bad_inputs(self):
        for triple in ((2, 4, 3), (0, 2, 3), (1, 1, 2), (1, 3.0, 5), (1, 3, 0)):
            with self.assertRaises(ValueError):
                power.inspect_lift(*triple, EPS)
        for eps in (0.2, Fraction(0), -EPS):
            with self.assertRaises(ValueError):
                power.certify(1, 3, 5, eps, {5})
        with self.assertRaises(ValueError):
            power.minimum_cover(12, (5,))
