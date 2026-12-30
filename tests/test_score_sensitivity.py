import math
import unittest
from random import Random

from kemeny_dp import (
    KemenyAnalyzer,
    RankingSpace,
    ScoreSensitivity,
    exact_score_sensitivity,
)
from kemeny_dp.poset import children, neighbors, parents, profiles_of_size


class ScoreSensitivityTests(unittest.TestCase):
    def assert_matches_neighbors(self, kemeny, ballots):
        profile = kemeny.space.profile_from_ballots(ballots)
        optimum = kemeny.optimum_value
        value = optimum(profile)
        addition = max(optimum(q) - value for q in children(profile))
        removal = max(value - optimum(q) for q in parents(profile))
        local = max(addition, removal)

        result = exact_score_sensitivity(ballots)
        self.assertIsInstance(result, ScoreSensitivity)
        self.assertEqual(result.optimum_value, value)
        self.assertEqual(result.max_addition, addition)
        self.assertEqual(result.max_removal, removal)
        self.assertEqual(result.local_sensitivity, local)
        added = kemeny.space.profile_from_ballots(ballots + (result.worst_addition,))
        remaining = list(ballots)
        remaining.remove(result.worst_removal)
        deleted = kemeny.space.profile_from_ballots(remaining)
        self.assertEqual(optimum(added) - value, addition)
        self.assertEqual(value - optimum(deleted), removal)

        # On small spaces check the discounted maximum by literal edge changes
        # at every neighbor, independently of the closed form.
        if kemeny.space.candidate_count <= 3:
            next_local = max(
                abs(optimum(q) - optimum(r))
                for q in neighbors(profile)
                for r in neighbors(q)
            )
            self.assertEqual(next_local, kemeny.space.diameter)
        else:
            next_local = kemeny.space.diameter
        for beta in (0.1, 2.0):
            smooth = result.smooth_sensitivity(beta)
            self.assertIsInstance(smooth, float)
            self.assertAlmostEqual(smooth, max(local, math.exp(-beta) * next_local))

    def test_all_three_candidate_profiles_through_four_ballots(self):
        space = RankingSpace.create(3)
        kemeny = KemenyAnalyzer(space)
        for size in range(1, 5):
            for profile in profiles_of_size(space, size):
                ballots = tuple(
                    ranking
                    for ranking, count in zip(space.rankings, profile)
                    for _ in range(count)
                )
                with self.subTest(profile=profile):
                    self.assert_matches_neighbors(kemeny, ballots)

    def test_reversing_an_optimum_can_miss_the_worst_addition(self):
        # ABC and BCA tie. Reversing either costs one, while CAB costs two.
        ballots = ((0, 1, 2),) * 2 + ((1, 2, 0),) * 2 + ((2, 0, 1),)
        kemeny = KemenyAnalyzer(RankingSpace.create(3))
        self.assert_matches_neighbors(kemeny, ballots)

    def test_random_larger_spaces(self):
        rng = Random(20261230)
        for m in (4, 5):
            space = RankingSpace.create(m)
            kemeny = KemenyAnalyzer(space)
            for n in (2, 3, 4, 5, 7, 11):
                ballots = tuple(rng.choice(space.rankings) for _ in range(n))
                with self.subTest(m=m, n=n):
                    self.assert_matches_neighbors(kemeny, ballots)

    def test_single_candidate(self):
        kemeny = KemenyAnalyzer(RankingSpace.create(1))
        self.assert_matches_neighbors(kemeny, ((0,),))

    def test_invalid_ballots(self):
        for ballots in ((), ((),), ((0, 0),), ((1, 2),), ((0, 1), (0,))):
            with self.subTest(ballots=ballots), self.assertRaises(ValueError):
                exact_score_sensitivity(ballots)

    def test_invalid_beta(self):
        result = exact_score_sensitivity(((0, 1),))
        for beta in (0.0, -1.0, math.nan, math.inf, -math.inf):
            with self.subTest(beta=beta), self.assertRaises(ValueError):
                result.smooth_sensitivity(beta)


if __name__ == "__main__":
    unittest.main()
