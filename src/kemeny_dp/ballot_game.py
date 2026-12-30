"""Finite perfect-information games of adversarial ballot addition."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from functools import cache
from typing import Literal

from .core import Ranking
from .subset_dp import SubsetDPResult, exact_kemeny_subset_dp

Turn = tuple[Literal["max", "min", "coin"], Sequence[Ranking]]
Objective = Literal["score", "break_uniqueness"]
Menu = Sequence[Ranking]
_BitMass = dict[tuple[int, int], Fraction]  # (number of ones, current bit)


def _prepare_game(
    ballots: Sequence[Ranking], menus: Sequence[Menu], objective: Objective
) -> tuple[
    tuple[tuple[Ranking, ...], ...],
    Callable[[tuple[Ranking, ...]], tuple[int, SubsetDPResult]],
]:
    """Validate all legal actions and share the terminal subset-DP oracle."""
    if objective not in ("score", "break_uniqueness"):
        raise ValueError("unknown game objective")
    initial = tuple(tuple(ballot) for ballot in ballots)
    baseline = exact_kemeny_subset_dp(initial)
    if objective == "break_uniqueness" and baseline.optimum_count != 1:
        raise ValueError("break_uniqueness requires a unique initial optimum")
    candidates = set(baseline.selected_ranking)
    normalized = []
    for menu in menus:
        choices = tuple(dict.fromkeys(tuple(ballot) for ballot in menu))
        if not choices or any(
            len(b) != len(candidates) or set(b) != candidates for b in choices
        ):
            raise ValueError("each turn needs a nonempty menu of valid ballots")
        normalized.append(choices)

    @cache
    def terminal(added: tuple[Ranking, ...]) -> tuple[int, SubsetDPResult]:
        result = exact_kemeny_subset_dp(initial + added) if added else baseline
        value = result.optimum_cost
        if objective == "break_uniqueness":
            value = int(
                result.optimum_count != 1
                or result.selected_ranking != baseline.selected_ranking
            )
        return value, result

    return tuple(normalized), terminal


def kjos_hanssen_switch(turn: int, ones: int) -> Fraction:
    """Probability of switching after turn i with k ones (MathOverflow 191373)."""
    if (
        type(turn) is not int or type(ones) is not int
        or turn < 1 or not 0 <= ones <= turn
    ):
        raise ValueError("require a positive turn and an integer count from 0 to turn")
    return Fraction(ones + 2, 2 * (ones + 1))


@dataclass(frozen=True)
class SwitchingTurns:
    """Public binary turn process starting with bit 1.

    switch(i, k) is the conditional flip probability after i turns containing
    k ones. The player assigned bit 1 is fixed for the game. 'random' draws
    this assignment once, fairly, before play. Future bits stay unknown.
    """

    switch: Callable[[int, int], Fraction | int]
    one_player: Literal["max", "min", "random"] = "random"

    def __post_init__(self) -> None:
        if self.one_player not in ("max", "min", "random"):
            raise ValueError("one_player must be 'max', 'min' or 'random'")

    def _probability(self, turn: int, ones: int) -> Fraction:
        p = self.switch(turn, ones)
        if type(p) not in (int, Fraction) or not 0 <= p <= 1:
            raise ValueError("use integer or Fraction probabilities in [0, 1]")
        return Fraction(p)

    def _orientations(self) -> tuple[int, ...]:
        if self.one_player == "random":
            return (1, -1)
        return (1,) if self.one_player == "max" else (-1,)

    def _advance(self, turn: int, states: _BitMass) -> _BitMass:
        """Propagate the supplied mass by one step without renormalizing."""
        updated: _BitMass = defaultdict(Fraction)
        for (ones, bit), mass in states.items():
            p = self._probability(turn, ones)
            if p < 1:
                updated[ones + bit, bit] += mass * (1 - p)
            if p > 0:
                updated[ones + 1 - bit, 1 - bit] += mass * p
        return updated

    def balance_distribution(self, turns: int) -> dict[int, Fraction]:
        """Forward probabilities for Max moves minus Min moves."""
        if type(turns) is not int or turns < 0:
            raise ValueError("turns must be a nonnegative integer")
        if turns == 0:
            return {0: Fraction(1)}
        states = {(1, 1): Fraction(1)}
        for i in range(1, turns):
            states = self._advance(i, states)
        law: dict[int, Fraction] = defaultdict(Fraction)
        signs = self._orientations()
        for (ones, _), mass in states.items():
            for sign in signs:
                law[sign * (2 * ones - turns)] += mass / len(signs)
        return dict(sorted(law.items()))

    def first_loss_distribution(self, turns: int, radius: int) -> dict[int, Fraction]:
        """Exact first loss of uniqueness under unrestricted optimal play.

        Start with a unique winner at the given positive Hasse radius.
        Max adds its reverse and Min adds the winner, so the first loss
        occurs when the excess of Max turns first reaches the radius.
        Keys are turns with positive first-hit mass. The missing mass is
        the probability of retaining the unique lead through all turns.
        """
        if type(turns) is not int or turns < 0:
            raise ValueError("turns must be a nonnegative integer")
        if type(radius) is not int or radius < 1:
            raise ValueError("radius must be a positive integer")
        if turns < radius:
            return {}
        hits: dict[int, Fraction] = defaultdict(Fraction)
        signs = self._orientations()
        for sign in signs:
            states = {(1, 1): Fraction(1, len(signs))}
            for i in range(1, turns + 1):
                # A first hit must be a Max step landing exactly at the
                # boundary sign * (2 * ones - i) = radius.
                if i >= radius and (i - radius) % 2 == 0:
                    ones = (i + sign * radius) // 2
                    mass = states.pop((ones, int(sign == 1)), None)
                    if mass is not None:
                        hits[i] += mass
                if not states or i == turns:
                    break
                states = self._advance(i, states)
        return dict(sorted(hits.items()))

    def game_value(
        self,
        ballots: Sequence[Ranking],
        menus: Sequence[Menu],
        *,
        objective: Objective = "score",
    ) -> Fraction:
        """Optimal expected payoff with only the current and past roles known.

        Small games only. Each player chooses one ballot from the current
        menu before learning whether control will change hands.
        """
        choices, terminal = _prepare_game(ballots, menus, objective)
        if not choices:
            return Fraction(terminal(())[0])

        @cache
        def value(
            added: tuple[Ranking, ...], ones: int, bit: int, sign: int
        ) -> Fraction:
            turn = len(added) + 1
            choose = max if sign * (2 * bit - 1) == 1 else min
            last = turn == len(choices)
            p = Fraction(0) if last else self._probability(turn, ones)
            payoffs = []
            for ballot in choices[turn - 1]:
                child = tuple(sorted(added + (ballot,)))
                if last:
                    payoffs.append(Fraction(terminal(child)[0]))
                    continue
                # Average the two possible futures *before* comparing actions.
                payoff = Fraction(0)
                if p < 1:
                    payoff += (1 - p) * value(child, ones + bit, bit, sign)
                if p > 0:
                    payoff += p * value(child, ones + 1 - bit, 1 - bit, sign)
                payoffs.append(payoff)
            return choose(payoffs)

        signs = self._orientations()
        return sum(value((), 1, 1, sign) for sign in signs) / len(signs)


def turn_balance_distribution(
    switch_probabilities: Sequence[Fraction | int],
) -> dict[int, Fraction]:
    """Exact law of Max turns minus Min turns under a fair initial draw.

    Entry i is the independent switch probability after turn i+1.
    Thus an empty sequence represents one turn. A sequence of ones gives
    strict alternation, and halves give independent fair turns.
    """
    probabilities = tuple(switch_probabilities)
    rule = SwitchingTurns(lambda i, _: probabilities[i - 1])
    return rule.balance_distribution(len(probabilities) + 1)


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
    objective: Objective = "score",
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
    schedule = tuple(turns)
    players = tuple(player for player, _ in schedule)
    if any(player not in ("max", "min", "coin") for player in players):
        raise ValueError("turn player must be 'max', 'min' or 'coin'")
    menus, terminal = _prepare_game(ballots, [menu for _, menu in schedule], objective)

    @cache
    def solve(added: tuple[Ranking, ...]) -> BallotGameResult:
        if len(added) == len(menus):
            value, result = terminal(added)
            return BallotGameResult(value, None, result, ())

        player, choices = players[len(added)], menus[len(added)]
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
