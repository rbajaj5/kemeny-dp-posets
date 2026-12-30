"""Independent checks for the scalar comparison and both arithmetic encodings."""

from fractions import Fraction
from itertools import combinations, permutations, product
import json
from math import gcd, prod
import unittest

from scripts import independent_iut_abc as independent
from scripts import run_iut_abc_audit as audit
from kemeny_dp import exact_kemeny_stability_subset_dp, exact_kemeny_subset_dp


def costs(votes):
    """Count inverted pairs directly, without the solver's Kendall matrix."""
    return {
        "".join(order): sum(
            vote.index(a) > vote.index(b)
            for vote in votes for a, b in combinations(order, 2)
        )
        for order in permutations("ABC")
    }


def prime_votes(a, b, c):
    return {p: audit.rank(s) for p, s in audit.prime_scores(a, b, c).items()}


class ArithmeticTests(unittest.TestCase):
    def test_committed_examples(self):
        self.assertEqual(json.loads(audit.OUTPUT.read_text(encoding="utf-8")), audit.report())

    def test_scalar_comparison(self):
        for d, mean in ((21, -14), (22, -12), (23, -10)):
            case = audit.scalar_case(d)
            self.assertEqual(sum(case["terms"]), 3 * mean)
            self.assertEqual(case["mean_at_least_minus_Q"], d >= 22)
            cert = case["certificate"]
            self.assertEqual(cert["ballots"], ["BAC", "ABC", "ACB"])
            self.assertEqual(cert["costs"], costs(cert["ballots"]))
            self.assertEqual((cert["optima"], cert["cost"], cert["radius"]), (["ABC"], 2, 1))

    def test_binary_threshold(self):
        def cut(j):
            return j - Fraction(1, j)

        for n in range(3, 1001):
            k = 2 * n // 3
            threshold = Fraction(2*n + 1, 3) - Fraction(2, n + 1)
            self.assertLess(cut(k), threshold)
            self.assertLess(threshold, cut(k + 1))
            # n=4 is a tie at composite ell=9. Include it in the general sweep.
            self.assertEqual(2*k - n > 0, n != 4)
            if n > 80 and n not in (100, 500, 1000):
                continue
            for boundary, passes in ((cut(k), False), (cut(k + 1), True)):
                x = (threshold + boundary) / 2
                terms = [j*x - j*j for j in range(1, n + 1)]
                self.assertNotIn(-1, terms)
                self.assertEqual(sum(terms) >= -n, passes)
                ballots = [(0, 1) if t > -1 else (1, 0) for t in terms]
                self.assertEqual(ballots.count((0, 1)), k)
                cert = exact_kemeny_stability_subset_dp(ballots)
                self.assertEqual(cert.uniqueness_radius, 2*k - n)

    def test_same_five_ballots(self):
        first, second = audit.report()["primitive_sums"]
        self.assertEqual(first["certificate"], second["certificate"])
        self.assertLess(243**5, 8970**6)
        self.assertGreater(59049**5, 8970**6)
        for case, passes in ((first, True), (second, False)):
            self.assertEqual(case["unit_constant_holds"], passes)
            self.assertEqual(case["radical"], 8970)
            self.assertEqual({row["p"]: row["ballot"] for row in case["primes"]},
                             {2: "ABC", 5: "ABC", 23: "ABC", 13: "BCA", 3: "CAB"})
            cert = case["certificate"]
            self.assertEqual(cert["costs"], costs(cert["ballots"]))
            self.assertEqual((cert["optima"], cert["cost"], cert["radius"]), (["ABC"], 4, 2))
            self.assertEqual((case["addition_paths"], case["endpoints"]), (7, 5))
        direct = costs(first["certificate"]["ballots"] + ["BCA", "BCA"])
        self.assertEqual({order for order, score in direct.items() if score == min(direct.values())},
                         {"ABC", "BCA"})
        votes = list(prime_votes(230, 13, 243).values()) + [audit.BCA] * 2
        after = exact_kemeny_subset_dp(votes)
        self.assertEqual((after.optimum_cost, after.optimum_count), (8, 2))

    def test_power_lifts(self):
        squares = powers = 0
        for c in range(2, 201):
            for b in range(1, c):
                if gcd(b, c) != 1:
                    continue
                start = prime_votes(c - b, b, c)
                added = {p: audit.ABC for p in audit.factors(b + c) if p != 2}
                self.assertTrue(start.keys().isdisjoint(added))
                self.assertEqual(prime_votes(c*c - b*b, b*b, c*c), start | added)
                squares += 1
                if c <= 18:
                    for m in range(2, 9):
                        same = prime_votes(c**m - b**m, b**m, c**m) == start
                        self.assertEqual(same, m == 2 and (b + c).bit_count() == 1)
                        powers += 1
        self.assertEqual((squares, powers), (12231, 707))

    def test_signed_and_clipped_heights(self):
        for x, y, z in product(range(13), repeat=3):
            ballots = [audit.ABC]*x + [audit.BCA]*y + [audit.CAB]*z
            profile = audit.SPACE.profile_from_ballots(ballots)
            height = audit.ANALYZER.incumbent_height(profile, audit.CAB)
            self.assertEqual(height, z - max(x, y))
            if height <= 0:
                # The tie and the next strict win determine the full negative height.
                tied = ballots + [audit.CAB] * (-height)
                if tied:
                    self.assertGreater(exact_kemeny_subset_dp(tied).optimum_count, 1)
                after = exact_kemeny_subset_dp(tied + [audit.CAB])
                self.assertEqual((after.optimum_count, after.selected_ranking), (1, audit.CAB))
            if not ballots:
                self.assertEqual(height, 0)
                continue
            cert = exact_kemeny_stability_subset_dp(ballots)
            cab_wins = cert.solution.optimum_count == 1 and cert.solution.selected_ranking == audit.CAB
            rho = cert.uniqueness_radius if cab_wins else 0
            self.assertEqual(rho, max(0, height))
            self.assertEqual(max(0, rho - min(x, y)), max(0, z - x - y))

    def test_rounding_by_integer_comparison(self):
        for c in range(2, 51):
            for a in range(1, c):
                b = c - a
                if gcd(a, c) != 1:
                    continue
                radical = prod(audit.factors(a * b * c))
                for k in (1, 4, 16):
                    case = audit.size_case(a, b, c, k)
                    x, y, z = case["counts_ABC_BCA_CAB"]
                    signed = case["height_CAB"] - min(x, y)
                    self.assertEqual(signed, z - x - y)
                    # -1 < signed - k log2(c/R) < 2, including negative signed values.
                    ratio = Fraction(c, radical)**k
                    self.assertLess(Fraction(2)**(signed - 2), ratio)
                    self.assertLess(ratio, Fraction(2)**(signed + 1))
                    self.assertEqual(Fraction(case["corrected_radius_over_k"]),
                                     Fraction(max(0, signed), k))

    def test_invalid_inputs(self):
        for triple in ((1, 2, 4), (2, 2, 4), (0, 1, 1), (1, 5, 6.0), (True, 2, 3)):
            with self.assertRaises(ValueError):
                audit.prime_scores(*triple)
            with self.assertRaises(ValueError):
                audit.size_case(*triple, 1)
        with self.assertRaises(ValueError):
            audit.size_case(1, 1, 2, 0)
        with self.assertRaises(ValueError):
            audit.rank((1, 1, 0))
        with self.assertRaises(ValueError):
            audit.rank((1, 2, 3, 1))

    def test_no_first_loss_at_a_tie(self):
        for triple in ((1, 2, 3), (2, 3, 5)):
            case = audit.arithmetic_case(*triple)
            cert = case["certificate"]
            self.assertEqual(len(cert["optima"]), 3)
            self.assertEqual(cert["radius"], 0)
            self.assertIsNone(cert["witness"])
            self.assertIsNone(case["addition_paths"])
            self.assertIsNone(case["endpoints"])

    def test_counterexamples_to_stronger_claims(self):
        # Global uniqueness can be positive when CAB loses.
        self.assertEqual(audit.size_case(5, 1, 6, 1)["radius_CAB"], 0)
        self.assertEqual(exact_kemeny_stability_subset_dp([audit.ABC]*2).uniqueness_radius, 2)
        # The rounded size counts do not decide the unit-constant comparison.
        for a, b, c, passes in ((1, 8, 9, False), (1, 27, 28, True)):
            self.assertEqual(audit.size_case(a, b, c, 1)["counts_ABC_BCA_CAB"], [0, 1, 1])
            self.assertEqual(c**5 <= prod(audit.factors(a*b*c))**6, passes)
        for m in range(2, 17):
            a, b, c = (2**m-1)**2, 2**(m+1)-1, 2**(2*m)
            case = audit.size_case(a, b, c, 1)
            x, y, z = case["counts_ABC_BCA_CAB"]
            self.assertLessEqual(min(x, y), m-1)
            self.assertEqual(z, 2*m-1)
            self.assertGreaterEqual(case["radius_CAB"], m-1)
            self.assertLess(prod(audit.prime_scores(a, b, c)), 2**(2*m+2))

    def test_identical_prime_votes_separated_sizes(self):
        for n in (1, 3, 9):
            c = 4**n - 1
            base, lift = (c-1, 1, c), (c*c-1, 1, c*c)
            self.assertEqual(prime_votes(*base), prime_votes(*lift))
            r, s = [audit.size_case(*t, 1)["radius_CAB"] for t in (base, lift)]
            self.assertGreater(2**(s-r+1), n)

    def test_independent_sweeps(self):
        self.assertEqual(independent.check_scalar(), 900)
        self.assertEqual(independent.check_lifts(), (285345, 124))
        self.assertEqual(independent.check_heights(), 15625)

    def test_independent_report_and_tampering(self):
        raw = audit.OUTPUT.read_text(encoding="utf-8")
        independent.check_report(json.loads(raw))
        for path, bad in (
            (("synthetic_scalar_model", 0, "mean"), "-12"),
            (("synthetic_scalar_model", 0, "certificate", "radius"), True),
            (("primitive_sums", 0, "addition_paths"), 6),
            (("primitive_sums", 0, "certificate", "witness"), "ACB"),
            (("primitive_sums", 1, "primes", 0, "scores", 0), 1),
            (("primitive_sums", 1, "sizes", 2, "counts_ABC_BCA_CAB", 0), 126),
            (("primitive_sums", 0, "sizes", 2, "height_CAB"), 0),
        ):
            with self.subTest(path=path):
                data = node = json.loads(raw)
                for key in path[:-1]:
                    node = node[key]
                node[path[-1]] = bad
                with self.assertRaises(ValueError):
                    independent.check_report(data)
