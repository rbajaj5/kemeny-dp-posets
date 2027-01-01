"""Counts from the existing cover graph and independent special cases."""

import unittest
from math import comb, factorial

from kemeny_dp import KemenyAnalyzer, RankingSpace, SensitivityAnalyzer
from kemeny_dp.unanimous import UnanimousLossCounts, unanimous_loss_counts


class UnanimousLossTests(unittest.TestCase):
    def test_matches_shortest_addition_graph(self):
        for m, max_copies in ((2, 4), (3, 4), (4, 2)):
            space = RankingSpace.create(m)
            analyzer = SensitivityAnalyzer(KemenyAnalyzer(space))
            for r in range(1, max_copies + 1):
                with self.subTest(m=m, r=r):
                    root = space.profile_from_ballots([space.rankings[-1]] * r)
                    graph = analyzer.shortest_loss_paths(root, additions_only=True)
                    self.assertEqual(graph.radius, r)
                    self.assertEqual(
                        unanimous_loss_counts(m, r),
                        UnanimousLossCounts(m, r, graph.path_count, len(graph.endpoints)),
                    )

    def test_three_candidates(self):
        # Three possible added ballots for each of two adjacent reversals.
        # Only the reverse ranking satisfies both.
        for r in (1, 2, 5, 32):
            counts = unanimous_loss_counts(3, r)
            self.assertEqual(counts.path_count, 2 * 3**r - 1)
            self.assertEqual(counts.endpoint_count, 2 * comb(r + 2, 2) - 1)

    def test_four_candidates_overlapping_pairs(self):
        # Of 24 rankings, 12 reverse a given adjacent pair. For two pairs,
        # the two overlapping choices admit four rankings each, the disjoint
        # choice six. All three conditions force the reverse ranking.
        r = 7
        counts = unanimous_loss_counts(4, r)
        self.assertEqual(counts.path_count, 3 * 12**r - 2 * 4**r - 6**r + 1)
        self.assertEqual(
            counts.endpoint_count,
            3 * comb(11 + r, r) - 2 * comb(3 + r, r) - comb(5 + r, r) + 1,
        )

    def test_two_additions_swap_symmetry(self):
        m = 25
        counts = unanimous_loss_counts(m, 2)
        # A repeated ballot works unless it is the incumbent.
        self.assertEqual(2 * counts.endpoint_count, counts.path_count + factorial(m) - 1)
        self.assertGreater(counts.path_count, factorial(m) ** 2 // 4)
        self.assertLess(counts.path_count, factorial(m) ** 2)
        with self.assertRaises(AttributeError):
            counts.path_count = 0

    def test_invalid_inputs(self):
        for m in (0, 1, 3.0, True, "3"):
            with self.assertRaises(ValueError):
                unanimous_loss_counts(m, 2)
        for r in (-1, 0, 2.0, True, "2"):
            with self.assertRaises(ValueError):
                unanimous_loss_counts(3, r)
