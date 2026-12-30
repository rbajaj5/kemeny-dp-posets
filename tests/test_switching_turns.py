import unittest
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch, solve_ballot_game


RANKINGS = tuple(permutations(range(3)))
ABC, CBA = RANKINGS[0], RANKINGS[-1]


class SwitchingTurnsTests(unittest.TestCase):
    def test_four_turn_loss_probability(self):
        votes = [ABC] * 3 + [(1, 2, 0), (2, 0, 1)]
        for player, expected in (
            ("max", Fraction(55, 144)),
            ("min", Fraction(3, 64)),
            ("random", Fraction(247, 1152)),
        ):
            rule = SwitchingTurns(kjos_hanssen_switch, one_player=player)
            law = rule.balance_distribution(4)
            self.assertEqual(sum(p for z, p in law.items() if z >= 2), expected)
            value = rule.game_value(votes, [RANKINGS] * 4, objective="break_uniqueness")
            self.assertEqual(value, expected)

    def test_balance_by_enumerating_binary_paths(self):
        orientations = (("max", (1,)), ("min", (-1,)), ("random", (-1, 1)))
        for player, signs in orientations:
            rule = SwitchingTurns(kjos_hanssen_switch, one_player=player)
            self.assertEqual(rule.balance_distribution(0), {0: Fraction(1)})
            for turns in range(1, 8):
                direct = defaultdict(Fraction)
                for tail in product((0, 1), repeat=turns - 1):
                    path = (1,) + tail
                    mass = Fraction(1, len(signs))
                    for i in range(1, turns):
                        ones = sum(path[:i])
                        switch = Fraction(ones + 2, 2 * (ones + 1))
                        mass *= switch if path[i] != path[i - 1] else 1 - switch
                    for sign in signs:
                        direct[sign * (2 * sum(path) - turns)] += mass
                self.assertEqual(rule.balance_distribution(turns), direct)

    def test_first_loss_by_enumerating_binary_paths(self):
        def bajaj(i, ones):
            return Fraction(i + 1, 2 * i)

        turns = 7
        for switch in (bajaj, kjos_hanssen_switch):
            for player, signs in (("max", (1,)), ("min", (-1,)), ("random", (-1, 1))):
                rule = SwitchingTurns(switch, one_player=player)
                expected = [defaultdict(Fraction) for _ in range(turns + 2)]
                for tail in product((0, 1), repeat=turns - 1):
                    path = (1,) + tail
                    mass = Fraction(1, len(signs))
                    for i in range(1, turns):
                        p = switch(i, sum(path[:i]))
                        mass *= p if path[i] != path[i - 1] else 1 - p
                    if not mass:
                        continue
                    for sign in signs:
                        balance = peak = 0
                        for i, bit in enumerate(path, 1):
                            balance += sign if bit else -sign
                            if balance > peak:
                                peak = balance
                                expected[peak][i] += mass
                self.assertEqual(rule.first_loss_distribution(0, 1), {})
                for radius in range(1, turns + 2):
                    hits = rule.first_loss_distribution(turns, radius)
                    self.assertEqual(hits, expected[radius])

    def test_first_loss_can_precede_recovery(self):
        rule = SwitchingTurns(lambda i, k: 1, one_player="max")
        self.assertEqual(rule.first_loss_distribution(4, 1), {1: Fraction(1)})
        self.assertEqual(rule.balance_distribution(4), {0: Fraction(1)})
        self.assertEqual(rule.first_loss_distribution(4, 2), {})

    def test_three_turn_score_with_unrevealed_future_movers(self):
        menus = [RANKINGS] * 3
        for player, expected in (
            ("max", Fraction(79, 16)),
            ("min", Fraction(53, 16)),
            ("random", Fraction(33, 8)),
        ):
            rule = SwitchingTurns(kjos_hanssen_switch, one_player=player)
            score = rule.game_value([ABC], menus)
            self.assertIsInstance(score, Fraction)
            self.assertEqual(score, expected)
        # If the schedule is announced, Max can condition the opening on it.
        revealed = Fraction()
        for bits, mass in (
            ("111", Fraction(1, 12)), ("110", Fraction(1, 6)),
            ("101", Fraction(9, 16)), ("100", Fraction(3, 16)),
        ):
            for orientation in (("min", "max"), ("max", "min")):
                turns = [(orientation[int(b)], RANKINGS) for b in bits]
                revealed += mass * solve_ballot_game([ABC], turns).value / 2
        self.assertEqual(revealed, Fraction(101, 24))
        gradual = SwitchingTurns(
            lambda turn, ones: Fraction(turn + 1, 2 * turn), one_player="random"
        )
        iid = SwitchingTurns(lambda i, n: Fraction(1, 2), one_player="random")
        self.assertEqual(gradual.game_value([ABC], menus), Fraction(9, 2))
        self.assertEqual(iid.game_value([ABC], menus), Fraction(15, 4))

    def test_arrival_times_agree_with_forward_law(self):
        # Independent calculation using runs of zeros between successive ones.
        rule = SwitchingTurns(kjos_hanssen_switch, one_player="max")
        h = 12
        law = rule.balance_distribution(h)
        arrival = {1: Fraction(1)}
        for k in range(1, h + 1):
            self.assertEqual(
                sum(arrival.values()), sum(p for z, p in law.items() if z >= 2 * k - h)
            )
            p = Fraction(k + 2, 2 * (k + 1))
            following = defaultdict(Fraction)
            for turn, mass in arrival.items():
                for zeros in range(h - turn):
                    weight = 1 - p if zeros == 0 else p**2 * (1 - p)**(zeros - 1)
                    following[turn + zeros + 1] += mass * weight
            arrival = following

    def test_restricted_second_move(self):
        rule = SwitchingTurns(kjos_hanssen_switch, one_player="max")
        self.assertEqual(rule.game_value([ABC, CBA], []), 3)
        # Max keeps the second turn with probability 1/4. Only Max picks CBA.
        score = rule.game_value([ABC], [[ABC], [ABC, CBA]])
        self.assertEqual(score, Fraction(3, 4))
        loss = rule.game_value(
            [ABC], [[CBA], [ABC, CBA]], objective="break_uniqueness"
        )
        self.assertEqual(loss, Fraction(1, 4))

    def test_invalid_inputs(self):
        for i, k in ((0, 0), (2, 3), (1, -1), (True, 1), (2, 1.0)):
            with self.assertRaises(ValueError):
                kjos_hanssen_switch(i, k)
        with self.assertRaises(ValueError):
            SwitchingTurns(kjos_hanssen_switch, one_player="other")
        rule = SwitchingTurns(kjos_hanssen_switch, one_player="max")
        for turns in (-1, True, 2.0):
            with self.assertRaises(ValueError):
                rule.balance_distribution(turns)
            with self.assertRaises(ValueError):
                rule.first_loss_distribution(turns, 1)
        for radius in (-1, 0, True, 2.0):
            with self.assertRaises(ValueError):
                rule.first_loss_distribution(0, radius)
        for p in (Fraction(-1, 2), Fraction(3, 2)):
            with self.assertRaises(ValueError):
                invalid = SwitchingTurns(lambda i, n: p, one_player="min")
                invalid.balance_distribution(2)
            with self.assertRaises(ValueError):
                invalid.first_loss_distribution(2, 2)
        for menus in ([[]], [[(0, 1)]], [[(0, 0, 2)]]):
            with self.assertRaises(ValueError):
                rule.game_value([ABC], menus)
        with self.assertRaises(ValueError):
            rule.game_value([ABC], [], objective="invalid")
        with self.assertRaises(ValueError):
            rule.game_value([ABC, CBA], [], objective="break_uniqueness")


if __name__ == "__main__":
    unittest.main()
