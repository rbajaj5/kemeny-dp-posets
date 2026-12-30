import unittest
from collections import Counter
from itertools import combinations_with_replacement, permutations

from kemeny_dp import (
    exact_kemeny_stability_subset_dp,
    exact_kemeny_stability_subset_dp_counts,
    exact_kemeny_subset_dp,
    exact_kemeny_subset_dp_counts,
)


class SubsetDPCountsTests(unittest.TestCase):
    def test_all_three_candidate_profiles_through_five_ballots(self):
        rankings = tuple(permutations(range(3)))
        for size in range(1, 6):
            for ballots in combinations_with_replacement(rankings, size):
                counts = Counter(ballots)
                self.assertEqual(
                    exact_kemeny_subset_dp_counts(counts),
                    exact_kemeny_subset_dp(ballots),
                )
                self.assertEqual(
                    exact_kemeny_stability_subset_dp_counts(counts),
                    exact_kemeny_stability_subset_dp(ballots),
                )

    def test_ten_trillion_ballots_and_witness(self):
        abc, bac = (0, 1, 2), (1, 0, 2)
        half = 5 * 10**12
        counts = {abc: half + 1, bac: half - 1, (2, 0, 1): 0}
        cert = exact_kemeny_stability_subset_dp_counts(counts)
        self.assertEqual(cert.solution, exact_kemeny_subset_dp_counts(counts))
        self.assertEqual(cert.solution.optimum_cost, half - 1)
        self.assertEqual(cert.solution.selected_ranking, abc)
        self.assertEqual(cert.uniqueness_radius, 2)
        self.assertEqual(cert.destabilizing_ranking, bac)
        counts[bac] += cert.added_witness_copies
        self.assertEqual(exact_kemeny_subset_dp_counts(counts).optimum_count, 2)

    def test_exact_unit_gap_above_machine_word_size(self):
        n = 10**30
        counts = {(0, 1): n, (1, 0): n + 1}
        cert = exact_kemeny_stability_subset_dp_counts(counts)
        self.assertEqual(cert.solution.optimum_cost, n)
        self.assertEqual(cert.solution.selected_ranking, (1, 0))
        self.assertEqual(cert.uniqueness_radius, 1)

    def test_single_candidate(self):
        self.assertEqual(
            exact_kemeny_subset_dp_counts({(0,): 7}),
            exact_kemeny_subset_dp([(0,)] * 7),
        )
        with self.assertRaises(ValueError):
            exact_kemeny_stability_subset_dp_counts({(0,): 7})

    def test_invalid_histograms(self):
        for counts in (
            {},
            {(): 1},
            {(0, 1): 0},
            {(0, 1): -1},
            {(0, 1): True},
            {(0, 1): 1.0},
            {(0, 1): 1, (1, 1): 0},
            {(0, 1): 1, (0,): 0},
            {(0, 2): 1},
            {(False, 1): 1},
        ):
            with self.subTest(counts=counts):
                with self.assertRaises(ValueError):
                    exact_kemeny_subset_dp_counts(counts)
                with self.assertRaises(ValueError):
                    exact_kemeny_stability_subset_dp_counts(counts)
