"""Independent checks for incumbent heights and shortest profile paths."""

import unittest
from collections import Counter
from fractions import Fraction
from math import ceil

from kemeny_dp import KemenyAnalyzer, RankingSpace, SensitivityAnalyzer
from kemeny_dp.poset import (
    children, edit_counts, neighbors, parents, profiles_up_to, shortest_path_count,
)


def first_loss_walks(kemeny, root, steps):
    """Enumerate whole walks, retaining every ordering, until the first loss."""
    incumbent = kemeny.optima(root)
    walks = [(root,)]
    for _ in range(sum(root)):  # Adding reversed copies suffices by this depth.
        walks = [path + (q,) for path in walks for q in steps(path[-1])]
        losing = [path for path in walks if kemeny.optima(path[-1]) != incumbent]
        if losing:
            return losing
    raise AssertionError("no loss within the initial number of ballots")


class HassePathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.space = RankingSpace.create(3)
        cls.kemeny = KemenyAnalyzer(cls.space)
        cls.analyzer = SensitivityAnalyzer(cls.kemeny)

    def test_signed_height_on_covers(self):
        height = self.analyzer.incumbent_height
        for p in profiles_up_to(self.space, 3):
            scores = self.kemeny.scores(p)
            for i, s in enumerate(self.space.rankings):
                value = height(p, s)
                expected = min(
                    ceil(Fraction(score - scores[i], self.space.distances[i][j]))
                    for j, score in enumerate(scores) if j != i
                )
                self.assertEqual(value, expected)
                self.assertEqual(value > 0, self.kemeny.optima(p) == (s,))
                for ballot, q in zip(self.space.rankings, children(p)):
                    delta = height(q, s) - value
                    self.assertLessEqual(abs(delta), 1)
                    if ballot == s:
                        self.assertEqual(delta, 1)
                    if ballot == s[::-1]:
                        self.assertEqual(delta, -1)

    def test_merged_walks_preserve_multiplicity(self):
        analyzer = SensitivityAnalyzer(KemenyAnalyzer(RankingSpace.create(2)))
        result = analyzer.shortest_loss_paths((3, 0))
        # Each move either removes a forward vote or adds a reverse vote.
        self.assertEqual(result.radius, 3)
        self.assertEqual(result.path_count, 8)
        self.assertCountEqual(result.endpoints, [(i, i) for i in range(4)])
        additions = analyzer.shortest_loss_paths((3, 0), additions_only=True)
        self.assertEqual(additions.path_count, 1)
        with self.assertRaises(AttributeError):
            result.path_count = 0

    def test_layers_edges_and_counts_match_full_walks(self):
        profiles = [
            p for p in profiles_up_to(self.space, 3)
            if len(self.kemeny.optima(p)) == 1
        ]
        profiles.append((3, 0, 0, 1, 1, 0))  # ABC x3, BCA, CAB
        for root in profiles:
            for additions_only, steps in ((False, neighbors), (True, children)):
                with self.subTest(root=root, additions_only=additions_only):
                    paths = first_loss_walks(self.kemeny, root, steps)
                    result = self.analyzer.shortest_loss_paths(
                        root, additions_only=additions_only
                    )
                    self.assertEqual(result.radius, len(paths[0]) - 1)
                    self.assertEqual(result.path_count, len(paths))
                    self.assertEqual(len(result.layers), result.radius + 1)
                    for depth, layer in enumerate(result.layers):
                        self.assertCountEqual(layer, {path[depth] for path in paths})
                    edges = {edge for path in paths for edge in zip(path, path[1:])}
                    self.assertCountEqual(result.edges, edges)
                    self.assertEqual(result.endpoints, result.layers[-1])
                    counts = Counter(path[-1] for path in paths)
                    self.assertEqual(dict(zip(result.endpoints, result.endpoint_counts)), counts)
                    for end in result.endpoints:
                        self.assertEqual(counts[end], shortest_path_count(root, end))

                    # Each submultiset of a shortest edit sequence is a prefix.
                    edits = {edit_counts(root, x) for layer in result.layers for x in layer}
                    self.assertTrue(all(set(parents(e)) <= edits for e in edits))

    def test_interleavings(self):
        self.assertEqual(edit_counts((2, 0, 0), (0, 1, 1)), (0, 1, 1, 2, 0, 0))
        self.assertEqual(shortest_path_count((2, 0, 0), (0, 1, 1)), 12)
        self.assertEqual(shortest_path_count((0, 0), (0, 0)), 1)
        with self.assertRaises(ValueError):
            edit_counts((1,), (1, 2))
        with self.assertRaises(ValueError):
            edit_counts((1,), (-1,))

    def test_boundary_includes_ties_and_strict_displacements(self):
        space = RankingSpace.create(4)
        kemeny = KemenyAnalyzer(space)
        analyzer = SensitivityAnalyzer(kemeny)
        bdca, cabd, dcab = (1, 3, 2, 0), (2, 0, 1, 3), (3, 2, 0, 1)
        root = space.profile_from_ballots([bdca, cabd, dcab])
        self.assertEqual(kemeny.optima(root), (dcab,))
        result = analyzer.shortest_loss_paths(root, additions_only=True)
        self.assertEqual(result.radius, 1)
        winners = [kemeny.optima(q) for q in result.endpoints]
        self.assertIn((cabd,), winners)
        self.assertTrue(any(dcab in group and len(group) > 1 for group in winners))
        for q in result.endpoints:
            self.assertEqual(analyzer.incumbent_height(q, dcab), 0)
        displaced = children(root)[space.rankings.index((0, 1, 2, 3))]
        self.assertEqual(kemeny.optima(displaced), (cabd,))
        restored = children(displaced)[space.rankings.index(dcab)]
        self.assertEqual(kemeny.optima(restored), (dcab,))

    def test_recovery_distance_matches_cover_search(self):
        space = self.space
        for p in profiles_up_to(space, 3):
            s = space.rankings[0]
            if self.kemeny.optima(p) == (s,):
                continue
            height = self.analyzer.incumbent_height(p, s)
            frontier = {p}
            for distance in range(1, 2 - height):
                frontier = {q for x in frontier for q in neighbors(x)}
                recovered = any(self.kemeny.optima(q) == (s,) for q in frontier)
                self.assertEqual(recovered, distance == 1 - height)

    def test_invalid_inputs(self):
        singleton = SensitivityAnalyzer(KemenyAnalyzer(RankingSpace.create(1)))
        self.assertEqual(singleton.smooth_upper_bound_selected_ranking((1,), 0.5), 0)
        with self.assertRaises(ValueError):
            singleton.uniqueness_radius((1,))
        with self.assertRaises(ValueError):
            singleton.brute_force_distance_to_loss_of_uniqueness((1,))
        with self.assertRaises(ValueError):
            singleton.shortest_loss_paths((1,))
        with self.assertRaises(ValueError):
            singleton.incumbent_height((1,), (0,))
        with self.assertRaises(ValueError):
            self.analyzer.shortest_loss_paths((1, 0, 0, 0, 0, 1))
        with self.assertRaises(ValueError):
            self.analyzer.incumbent_height(self.space.empty_profile(), (0, 0, 1))
        for bad in ((1,), (1, 0, 0, -1, 0, 0)):
            with self.assertRaises(ValueError):
                self.analyzer.incumbent_height(bad, (0, 1, 2))
            with self.assertRaises(ValueError):
                self.analyzer.shortest_loss_paths(bad)


if __name__ == "__main__":
    unittest.main()
