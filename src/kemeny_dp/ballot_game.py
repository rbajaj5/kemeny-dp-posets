"""Finite perfect-information games of adversarial ballot addition."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from functools import cache
from typing import Literal

from .core import Ranking
from .subset_dp import SubsetDPResult, exact_kemeny_subset_dp

Turn = tuple[Literal["max", "min", "coin"], Sequence[Ranking]]


def turn_balance_distribution(
    switch_probabilities: Sequence[Fraction | int],
) -> dict[int, Fraction]:
    """Exact law of Max turns minus Min turns under a fair initial draw.

    Entry i is the independent switch probability after turn i+1.
    Thus an empty sequence represents one turn. A sequence of ones gives
    strict alternation, and halves give independent fair turns.
    """
    half = Fraction(1, 2)
    states = {(1, 1): half, (-1, -1): half}
    for switch in switch_probabilities:
        if type(switch) not in (int, Fraction) or not 0 <= switch <= 1:
            raise ValueError("use integer or Fraction probabilities in [0, 1]")
        updated: dict[tuple[int, int], Fraction] = defaultdict(Fraction)
        for (balance, last), mass in states.items():
            if switch < 1:
                updated[balance + last, last] += mass * (1 - switch)
            if switch > 0:
                updated[balance - last, -last] += mass * switch
        states = updated
    law: dict[int, Fraction] = defaultdict(Fraction)
    for (balance, _), mass in states.items():
        law[balance] += mass
    return dict(sorted(law.items()))


def _best_reply(
    choices: tuple[tuple[Ranking, BallotGameResult], ...], player: str
) -> tuple[Ranking, BallotGameResult]:
    if player not in ("max", "min") or not choices:
        raise ValueError("a legal move and a player ('max' or 'min') are required")
    choose = max if player == "max" else min
    return choose(choices, key=lambda pair: pair[1].value)


@dataclass(frozen=True)
class BallotGameResult:
    """Optimal play from a state, with continuations for every legal move.

    The response is the terminal Kemeny solution if no coin toss remains.
    On a coin turn, move is None. Use move_for after observing the toss.
    Tied moves are resolved in the order given in that turn's menu.
    """

    value: int | Fraction
    move: Ranking | None
    response: SubsetDPResult | None
    continuations: tuple[tuple[Ranking, BallotGameResult], ...] = field(repr=False)

    def move_for(self, player: Literal["max", "min"]) -> Ranking:
        """Best available ballot if the specified player gets this move."""
        return _best_reply(self.continuations, player)[0]

    def after(self, ballot: Ranking) -> BallotGameResult:
        """Follow any legal reply, including one outside the optimal line."""
        for action, child in self.continuations:
            if action == tuple(ballot):
                return child
        raise ValueError("ballot is not available at this turn")


def solve_ballot_game(
    ballots: Sequence[Ranking],
    turns: Sequence[Turn],
    *,
    objective: Literal["score", "break_uniqueness"] = "score",
) -> BallotGameResult:
    """Solve a small sequential game by backward induction and subset DP.

    Each turn specifies a player and a nonempty menu of complete ballots.
    That player observes all earlier additions and appends one ballot.
    A "coin" turn awards the move by an independent fair toss just before
    the choice. Its value is the exact mean of the two optimal continuations.
    The terminal payoff is the optimal cost or, for break_uniqueness, one
    if the initially unique optimum is no longer the sole optimum at the end.
    Menus can differ and players can have consecutive turns.

    Retains every reachable multiset state. For unrestricted alternating
    score games starting with Max, ScoreSensitivity.alternating_value avoids
    this exponential game tree.
    """
    if objective not in ("score", "break_uniqueness"):
        raise ValueError("unknown game objective")
    initial = tuple(tuple(ballot) for ballot in ballots)
    baseline = exact_kemeny_subset_dp(initial)
    if objective == "break_uniqueness" and baseline.optimum_count != 1:
        raise ValueError("break_uniqueness requires a unique initial optimum")
    candidates = set(baseline.selected_ranking)
    schedule: list[Turn] = []
    for player, menu in turns:
        if player not in ("max", "min", "coin"):
            raise ValueError("turn player must be 'max', 'min' or 'coin'")
        choices = tuple(dict.fromkeys(tuple(ballot) for ballot in menu))
        if not choices or any(
            len(b) != len(candidates) or set(b) != candidates for b in choices
        ):
            raise ValueError("each turn needs a nonempty menu of valid ballots")
        schedule.append((player, choices))

    @cache
    def solve(added: tuple[Ranking, ...]) -> BallotGameResult:
        if len(added) == len(schedule):
            result = exact_kemeny_subset_dp(initial + added) if added else baseline
            value = result.optimum_cost
            if objective == "break_uniqueness":
                value = int(
                    result.optimum_count != 1
                    or result.selected_ranking != baseline.selected_ranking
                )
            return BallotGameResult(value, None, result, ())

        player, choices = schedule[len(added)]
        # At a fixed depth the remaining menus depend only on the schedule.
        # Histories reaching the same multiset therefore have the same game.
        children = tuple(
            (ballot, solve(tuple(sorted(added + (ballot,)))))
            for ballot in choices
        )
        if player == "coin":
            high = _best_reply(children, "max")[1].value
            low = _best_reply(children, "min")[1].value
            return BallotGameResult(Fraction(high + low, 2), None, None, children)
        move, best = _best_reply(children, player)
        return BallotGameResult(best.value, move, best.response, children)

    return solve(())
