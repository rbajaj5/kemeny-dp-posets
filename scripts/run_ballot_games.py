"""Compare the unrestricted game formulas with full backward induction."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations_with_replacement, permutations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import (
    SwitchingTurns,
    exact_kemeny_stability_subset_dp,
    exact_score_sensitivity,
    kjos_hanssen_switch,
    solve_ballot_game,
    turn_balance_distribution,
)


def switching_examples(menu, start, five, radius):
    """Compare forward turn counts with optimal play under unknown future roles."""
    rules = {
        "bajaj": SwitchingTurns(lambda i, k: Fraction(i + 1, 2 * i)),
        "kjos_hanssen_max": SwitchingTurns(kjos_hanssen_switch, "max"),
        "kjos_hanssen_min": SwitchingTurns(kjos_hanssen_switch, "min"),
        "kjos_hanssen_random": SwitchingTurns(kjos_hanssen_switch, "random"),
        "independent": SwitchingTurns(lambda i, k: Fraction(1, 2)),
    }
    report = {}
    for name, rule in rules.items():
        tails = {}
        for h in (2, 4, 6, 8, 10, 20):
            law = rule.balance_distribution(h)
            probability = sum((p for z, p in law.items() if z >= radius), Fraction())
            if h <= 4:
                value = rule.game_value(five, [menu] * h, objective="break_uniqueness")
                if probability != value:
                    raise AssertionError((name, h, probability, value))
            tails[h] = str(probability)
        report[name] = {
            "four_turn_balance": {
                k: str(v) for k, v in rule.balance_distribution(4).items()
            },
            "five_ballot_loss_by_horizon": tails,
            "one_ballot_expected_cost_three_turns": str(
                rule.game_value(start, [menu] * 3)
            ),
        }
    return report


def main() -> None:
    menu = tuple(permutations(range(3)))
    attack, defend = ("max", menu), ("min", menu)
    schedule = [attack, defend, attack, defend]
    profiles = unique = score_checks = uniqueness_checks = coin_checks = 0
    for size in range(1, 5):
        for ballots in combinations_with_replacement(menu, size):
            profiles += 1
            score = exact_score_sensitivity(ballots)
            cert = exact_kemeny_stability_subset_dp(ballots)
            unique += int(cert.solution.optimum_count == 1)
            for turns in range(len(schedule) + 1):
                play = schedule[:turns]
                game = solve_ballot_game(ballots, play)
                if game.value != score.alternating_value(turns):
                    raise AssertionError(("score", ballots, turns, game.value))
                score_checks += 1
                if cert.solution.optimum_count == 1:
                    loss = solve_ballot_game(
                        ballots, play, objective="break_uniqueness"
                    )
                    expected = turns % 2 == 1 and cert.uniqueness_radius == 1
                    if loss.value != int(expected):
                        raise AssertionError(("uniqueness", ballots, turns, loss.value))
                    uniqueness_checks += 1
                    random_loss = solve_ballot_game(
                        ballots, [("coin", menu)] * turns, objective="break_uniqueness"
                    )
                    if random_loss.value != cert.loss_probability(coin_turns=turns):
                        raise AssertionError(("coin", ballots, turns, random_loss.value))
                    coin_checks += 1

    start = [menu[0]]
    adaptive = solve_ballot_game(start, [attack, defend, attack])
    fixed = solve_ballot_game(start, [attack, attack, defend])
    five = [(0, 1, 2)] * 3 + [(1, 2, 0), (2, 0, 1)]
    radius = exact_kemeny_stability_subset_dp(five).uniqueness_radius
    switches = [Fraction(i + 1, 2 * i) for i in range(1, 4)]
    balance = turn_balance_distribution(switches)
    random_game = solve_ballot_game(
        five, [("coin", menu)] * 4, objective="break_uniqueness"
    )
    replies = []
    for ballot in menu:
        continuation = adaptive.after(adaptive.move).after(ballot)
        replies.append({
            "defender": ballot,
            "attacker_reply": continuation.move,
            "final_cost": continuation.value,
        })
    report = {
        "candidates": 3,
        "initial_ballots": [1, 2, 3, 4],
        "profiles": profiles,
        "unique_initial_optima": unique,
        "turn_counts": list(range(len(schedule) + 1)),
        "score_formula_matches": score_checks,
        "uniqueness_formula_matches": uniqueness_checks,
        "random_turn_formula_matches": coin_checks,
        "switching_examples": switching_examples(menu, start, five, radius),
        "random_turn_example": {
            "initial_ballots": five,
            "fair_turns": 4,
            "loss_probability": str(random_game.value),
            "interpolated_switches": [str(q) for q in switches],
            "interpolated_balance": {k: str(v) for k, v in balance.items()},
            "interpolated_loss_probability": str(
                sum(v for k, v in balance.items() if k >= radius)
            ),
        },
        "example": {
            "initial_ballots": start,
            "max_max_min": fixed.value,
            "max_min_max": adaptive.value,
            "adaptive_opening": adaptive.move,
            "adaptive_replies": replies,
        },
    }
    output = ROOT / "results" / "ballot_games.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Checks passed for {score_checks} scores, {uniqueness_checks} "
          f"deterministic and {coin_checks} random-turn outcomes.")


if __name__ == "__main__":
    main()
