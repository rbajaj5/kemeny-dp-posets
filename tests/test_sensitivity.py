import math
import unittest

from kemeny_dp.core import KemenyAnalyzer, RankingSpace
from kemeny_dp.poset import children, neighbors, profiles_of_size
from kemeny_dp.sensitivity import SensitivityAnalyzer


class SensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.space = RankingSpace.create(3)
        cls.kemeny = KemenyAnalyzer(cls.space)
        cls.sensitivity = SensitivityAnalyzer(cls.kemeny)

    def test_optimum_global_sensitivity_bound(self):
        diameter = self.space.diameter
        for size in range(5):
            for profile in profiles_of_size(self.space, size):
                neighbor_value = (
                    self.sensitivity.local_sensitivity_optimum_value(profile)
                )
                gap_value = (
                    self.sensitivity.local_sensitivity_optimum_value_from_gaps(
                        profile
                    )
                )
                self.assertEqual(neighbor_value, gap_value)
                self.assertLessEqual(neighbor_value, diameter)

    def test_uniqueness_radius_matches_bfs(self):
        for size in range(5):
            for profile in profiles_of_size(self.space, size):
                if len(self.kemeny.optima(profile)) != 1:
                    continue
                closed_form = self.sensitivity.uniqueness_radius(profile)
                brute_force = (
                    self.sensitivity.brute_force_distance_to_loss_of_uniqueness(
                        profile, max_radius=8
                    )
                )
                self.assertEqual(closed_form, brute_force)

    def test_radius_bound_is_beta_smooth_on_covers(self):
        beta = 0.7
        for size in range(5):
            for profile in profiles_of_size(self.space, size):
                bound = self.sensitivity.smooth_upper_bound_selected_ranking(
                    profile, beta
                )
                self.assertGreaterEqual(
                    bound + 1e-12,
                    self.sensitivity.local_sensitivity_selected_ranking(profile),
                )
                for child in children(profile):
                    child_bound = (
                        self.sensitivity.smooth_upper_bound_selected_ranking(
                            child, beta
                        )
                    )
                    self.assertLessEqual(bound, math.exp(beta) * child_bound + 1e-12)
                    self.assertLessEqual(child_bound, math.exp(beta) * bound + 1e-12)

    def test_exact_scalar_smooth_sensitivity(self):
        local = self.sensitivity.local_sensitivity_optimum_value
        smooth = self.sensitivity.exact_smooth_sensitivity_optimum_value
        for size in range(5):
            for profile in profiles_of_size(self.space, size):
                # Check a literal neighbor attaining the global bound.
                winner = self.kemeny.selected_optimum(profile)
                witness = children(profile)[self.space.rankings.index(winner)]
                self.assertEqual(local(witness), self.space.diameter)
                next_max = max(local(q) for q in neighbors(profile))
                for beta in (0.1, 0.7, 1.2, 4.2):
                    result = smooth(profile, beta)
                    tail = next_max * math.exp(-beta)
                    self.assertAlmostEqual(result.value, max(local(profile), tail))
                    self.assertEqual(result.explored_radius, int(tail > local(profile)))
                    self.assertEqual(result.profiles_examined, 1)
                    self.assertLessEqual(result.unseen_tail_bound, result.value)

    def test_smooth_radius_limit_and_beta_validation(self):
        empty = self.space.empty_profile()
        smooth = self.sensitivity.exact_smooth_sensitivity_optimum_value
        with self.assertRaises(RuntimeError):
            smooth(empty, 0.5, max_radius=0)
        self.assertEqual(smooth(empty, 0.5, max_radius=1).explored_radius, 1)
        self.assertEqual(smooth(children(empty)[0], 0.5, max_radius=0).value, 3)
        for beta in (0, -0.5, math.nan, math.inf):
            with self.assertRaises(ValueError):
                smooth(empty, beta)

    def test_integer_radius_beyond_float_precision(self):
        analyzer = SensitivityAnalyzer(KemenyAnalyzer(RankingSpace.create(2)))
        self.assertEqual(analyzer.uniqueness_radius((2**53 + 1, 0)), 2**53 + 1)

    def test_four_candidate_unanimous_radius(self):
        space = RankingSpace.create(4)
        kemeny = KemenyAnalyzer(space)
        sensitivity = SensitivityAnalyzer(kemeny)
        profile = space.profile_from_ballots([(0, 1, 2, 3)] * 4)
        self.assertEqual(sensitivity.uniqueness_radius(profile), 4)

    def test_three_voter_radius_dichotomy(self):
        space = RankingSpace.create(4)
        kemeny = KemenyAnalyzer(space)
        sensitivity = SensitivityAnalyzer(kemeny)
        observed_radii = set()
        for profile in profiles_of_size(space, 3):
            if len(kemeny.optima(profile)) != 1:
                continue
            radius = sensitivity.uniqueness_radius(profile)
            is_unanimous = 3 in profile
            self.assertEqual(radius, 3 if is_unanimous else 1)
            observed_radii.add(radius)
        self.assertEqual(observed_radii, {1, 3})

    def test_nonunanimous_radius_is_at_most_n_minus_two(self):
        for size in (3, 4):
            for profile in profiles_of_size(self.space, size):
                if size in profile:
                    continue
                if len(self.kemeny.optima(profile)) != 1:
                    continue
                self.assertLessEqual(
                    self.sensitivity.uniqueness_radius(profile), size - 2
                )


if __name__ == "__main__":
    unittest.main()
