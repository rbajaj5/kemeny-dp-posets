import unittest
from fractions import Fraction
from itertools import combinations, permutations, product

from kemeny_dp import (
    exact_kemeny_stability_subset_dp,
    exact_score_sensitivity,
    solve_ballot_game,
)


RANKINGS = tuple(permutations(range(3)))
ABC, ACB, BAC, BCA, CAB, CBA = RANKINGS


class BallotGameTests(unittest.TestCase):
    def test_switch_law_against_all_move_sequences(self):
        from kemeny_dp import turn_balance_distribution

        for turns in range(1, 9):
            switches = [Fraction(i + 1, 2 * i) for i in range(1, turns)]
            direct = {}
            for path in product((-1, 1), repeat=turns):
                mass = Fraction(1, 2)
                for left, right, p in zip(path, path[1:], switches):
                    mass *= p if left != right else 1 - p
                if mass:
                    direct[sum(path)] = direct.get(sum(path), 0) + mass
            law = turn_balance_distribution(switches)
            self.assertEqual(law, direct)
            self.assertEqual(law, {-k: v for k, v in law.items()})

    def test_balance_endpoints_and_validation(self):
        from kemeny_dp import turn_balance_distribution as law

        self.assertEqual(law([1, 1, 1]), {0: 1})
        self.assertEqual(law([0]), {-2: Fraction(1, 2), 2: Fraction(1, 2)})
        fair = law([Fraction(1, 2)] * 3)
        self.assertEqual(fair[2] + fair[4], Fraction(5, 16))
        mixed = law([1, Fraction(3, 4), Fraction(2, 3)])
        self.assertEqual(mixed[2], Fraction(1, 6))
        for invalid in (-1, 2, 0.5, True):
            with self.assertRaises(ValueError):
                law([invalid])

    def test_adaptive_strategy_beats_precommitment(self):
        attack, defend = ("max", RANKINGS), ("min", RANKINGS)
        game = solve_ballot_game([ABC], [attack, defend, attack])
        self.assertEqual((game.value, game.move), (6, CBA))
        for ballot in RANKINGS:
            reply = game.after(CBA).after(ballot)
            self.assertEqual(reply.move, ballot[::-1])
            self.assertEqual(reply.response.optimum_count, 6)
        fixed = solve_ballot_game([ABC], [attack, attack, defend])
        self.assertEqual(fixed.value, 4)

    def test_restricted_menus_against_direct_minimax(self):
        def check(node, ballots, turns):
            if not turns:
                scores = {
                    order: sum(
                        vote.index(a) > vote.index(b)
                        for vote in ballots
                        for a, b in combinations(order, 2)
                    )
                    for order in RANKINGS
                }
                value = min(scores.values())
                winners = [r for r in RANKINGS if scores[r] == value]
                self.assertIsNone(node.move)
                self.assertEqual(node.response.selected_ranking, winners[0])
                self.assertEqual(node.response.optimum_count, len(winners))
            else:
                role, menu = turns[0]
                values = {
                    b: check(node.after(b), ballots + [b], turns[1:])
                    for b in menu
                }
                value = (max if role == "max" else min)(values.values())
                self.assertIn(node.move, menu)
                self.assertEqual(values[node.move], value)
                self.assertEqual(node.response, node.after(node.move).response)
            self.assertEqual(node.response.optimum_cost, value)
            self.assertEqual(node.value, value)
            return value

        turns = [
            ("min", [ACB, BAC]),
            ("max", (BCA, CAB, ABC)),
            ("min", [CBA, BCA]),
        ]
        check(solve_ballot_game([ABC], turns), [ABC], turns)

    def test_break_uniqueness_depends_on_the_final_profile(self):
        attack = ("max", [CBA])
        defend = ("min", [ABC, CBA])
        tied = solve_ballot_game([ABC], [attack], objective="break_uniqueness")
        self.assertEqual(tied.value, 1)
        self.assertEqual(tied.response.optimum_count, 6)
        game = solve_ballot_game(
            [ABC], [attack, defend], objective="break_uniqueness"
        )
        self.assertEqual(game.value, 0)
        self.assertEqual(game.after(CBA).move, ABC)
        displaced = game.after(CBA).after(CBA)
        self.assertEqual(displaced.value, 1)
        self.assertEqual(displaced.response.selected_ranking, CBA)
        self.assertEqual(displaced.response.optimum_count, 1)
        with self.assertRaises(ValueError):
            solve_ballot_game([ABC, CBA], [], objective="break_uniqueness")

    def test_alternating_values_include_initial_cost(self):
        turns = [("max", RANKINGS), ("min", RANKINGS), ("max", RANKINGS)]
        for ballots in ([ABC], [ABC, CBA]):
            sensitivity = exact_score_sensitivity(ballots)
            for k in range(4):
                game = solve_ballot_game(ballots, turns[:k])
                self.assertEqual(sensitivity.alternating_value(k), game.value)

    def test_coin_awards_control_instead_of_sampling_a_ballot(self):
        game = solve_ballot_game([ABC], [("coin", RANKINGS)])
        self.assertIsInstance(game.value, Fraction)
        self.assertEqual(game.value, Fraction(3, 2))
        self.assertIsNone(game.move)
        self.assertIsNone(game.response)
        for role, move, score in (("max", CBA, 3), ("min", ABC, 0)):
            self.assertEqual(game.move_for(role), move)
            self.assertEqual(game.after(move).response.optimum_cost, score)
        # The menu has scores 1, 1, 3. Each extreme gets half the weight.
        restricted = solve_ballot_game([ABC], [("coin", [ACB, BAC, CBA])])
        self.assertEqual(restricted.value, 2)
        self.assertIn(restricted.move_for("min"), (ACB, BAC))

    def test_unrestricted_loss_probability_matches_game_tree(self):
        ballots = [ABC, ABC, ABC, BCA, CAB]
        cert = exact_kemeny_stability_subset_dp(ballots)
        self.assertEqual(cert.uniqueness_radius, 2)
        for roles, expected in (
            ((), 0),
            (("max", "min", "max"), 0),
            (("max", "max", "min"), 0),
            (("max", "max", "min", "max"), 1),
            (("coin",) * 4, Fraction(5, 16)),
            (("max", "coin", "min", "coin"), Fraction(1, 4)),
            (("coin", "coin", "min", "max"), Fraction(1, 4)),
        ):
            with self.subTest(roles=roles):
                probability = cert.loss_probability(
                    max_turns=roles.count("max"),
                    min_turns=roles.count("min"),
                    coin_turns=roles.count("coin"),
                )
                self.assertIsInstance(probability, Fraction)
                self.assertEqual(probability, expected)
                turns = [(role, RANKINGS) for role in roles]
                game = solve_ballot_game(
                    ballots, turns, objective="break_uniqueness"
                )
                self.assertEqual(game.value, probability)

    def test_invalid_loss_probability_inputs(self):
        with self.assertRaises(ValueError):
            exact_kemeny_stability_subset_dp([ABC, CBA]).loss_probability()
        cert = exact_kemeny_stability_subset_dp([ABC])
        for field in ("max_turns", "min_turns", "coin_turns"):
            for k in (-1, False, 1.0):
                with self.subTest(field=field, k=k):
                    with self.assertRaises(ValueError):
                        cert.loss_probability(**{field: k})

    def test_invalid_inputs(self):
        for turn in (
            ("min", []),
            ("bad", [ABC]),
            ("max", [(0, 1)]),
            ("max", [(0, 0, 2)]),
        ):
            with self.subTest(turn=turn), self.assertRaises(ValueError):
                solve_ballot_game([ABC], [turn])
        with self.assertRaises(ValueError):
            solve_ballot_game([(0, 0)], [])
        with self.assertRaises(ValueError):
            solve_ballot_game([ABC], [], objective="unknown")
        sensitivity = exact_score_sensitivity([ABC])
        for k in (-1, True, 2.0):
            with self.subTest(k=k), self.assertRaises(ValueError):
                sensitivity.alternating_value(k)


if __name__ == "__main__":
    unittest.main()
