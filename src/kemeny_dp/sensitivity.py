"""Local, smooth, and cover-distance sensitivity calculations."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import permutations
from math import comb, exp, isfinite

from .core import KemenyAnalyzer, Profile, Ranking, _normalize_and_count_preferences
from .poset import children, neighbors


def _discounted_diameter(diameter: int, beta: float) -> float:
    if not isfinite(beta) or beta <= 0:
        raise ValueError("beta must be finite and positive")
    return diameter * exp(-beta)


@dataclass(frozen=True)
class ScoreSensitivity:
    """Exact scalar cost and largest one-ballot changes. These are private data."""

    optimum_value: int
    max_addition: int
    max_removal: int
    diameter: int
    worst_addition: Ranking
    worst_removal: Ranking

    @property
    def local_sensitivity(self) -> int:
        return max(self.max_addition, self.max_removal)

    def smooth_sensitivity(self, beta: float) -> float:
        """Evaluate the exact formula for any finite positive beta."""
        tail = _discounted_diameter(self.diameter, beta)
        return max(float(self.local_sensitivity), tail)

    def alternating_value(self, turns: int) -> int:
        """Final optimal cost under unrestricted alternating ballot additions.

        Max plays first. Start with worst_addition, then reverse each Min
        move. Min can match this bound by reversing early Max moves and
        playing a current optimum on a final unpaired Min turn.
        """
        if type(turns) is not int or turns < 0:
            raise ValueError("turns must be a nonnegative integer")
        if turns == 0:
            return self.optimum_value
        return self.optimum_value + self.max_addition + (turns - 1) // 2 * self.diameter


def exact_score_sensitivity(ballots: Sequence[Ranking]) -> ScoreSensitivity:
    """Compute score sensitivity without an all-pairs Kendall distance table.

    Supply at least one complete ranking of range(m). For n ballots, the
    algorithm uses O((n + m!) m^2) time and O(n m + m m!) space, including
    tuple operations. It still enumerates all rankings, so use small m.
    See section 5 of notes/RESULTS.md for the distance transform.
    """
    normalized, m, counts = _normalize_and_count_preferences(ballots)
    diameter = comb(m, 2)
    # Each pair contributes the number of voters preferring the later item.
    costs = {
        ranking: sum(
            counts[later][earlier]
            for i, later in enumerate(ranking)
            for earlier in ranking[:i]
        )
        for ranking in permutations(range(m))
    }
    optimum = min(costs.values())

    # Start each vertex at its score gap. A zero-gap vertex can reach every
    # vertex within D adjacent swaps, so larger initial labels never matter.
    # Process integer distances in order and reuse the table for final labels.
    buckets: list[list[Ranking]] = [[] for _ in range(diameter)]
    for ranking, cost in costs.items():
        gap = min(cost - optimum, diameter)
        costs[ranking] = gap
        if gap < diameter:
            buckets[gap].append(ranking)

    for distance, layer in enumerate(buckets):
        for ranking in layer:
            if costs[ranking] != distance:  # Improved by an earlier layer.
                continue
            order = list(ranking)
            for i in range(m - 1):
                order[i], order[i + 1] = order[i + 1], order[i]
                neighbor = tuple(order)
                order[i], order[i + 1] = order[i + 1], order[i]
                if distance + 1 < costs[neighbor]:
                    costs[neighbor] = distance + 1
                    buckets[distance + 1].append(neighbor)

    # Final label A(r) is the cost of adding r above the current optimum.
    # Removing r reduces the cost by D - A(reverse(r)).
    addition = max(costs, key=costs.__getitem__)
    removal = min(normalized, key=lambda r: costs[r[::-1]])
    return ScoreSensitivity(
        optimum_value=optimum,
        max_addition=costs[addition],
        max_removal=diameter - costs[removal[::-1]],
        diameter=diameter,
        worst_addition=addition,
        worst_removal=removal,
    )


@dataclass(frozen=True)
class SmoothSensitivityResult:
    """Smallest maximizing radius, profiles evaluated, and bound beyond it."""

    value: float
    explored_radius: int
    profiles_examined: int
    unseen_tail_bound: float


@dataclass(frozen=True)
class LossPaths:
    """All shortest paths to losing a unique incumbent, grouped by edit count.

    Edges point away from the initial profile. In the undirected model
    they may add or remove a ballot. Counts distinguish orders of edits,
    never identities of voters casting the same ballot.
    """

    layers: tuple[tuple[Profile, ...], ...]
    edges: tuple[tuple[Profile, Profile], ...]
    endpoint_counts: tuple[int, ...]

    @property
    def radius(self) -> int:
        return len(self.layers) - 1

    @property
    def endpoints(self) -> tuple[Profile, ...]:
        """Boundary profiles, in the same order as endpoint_counts."""
        return self.layers[-1]

    @property
    def path_count(self) -> int:
        return sum(self.endpoint_counts)


class SensitivityAnalyzer:
    """Sensitivity calculations sharing a memoized Kemeny analyzer."""

    def __init__(self, kemeny: KemenyAnalyzer):
        self.kemeny = kemeny
        self.space = kemeny.space
        self._local_opt_cache: dict[Profile, int] = {}
        self._local_ranking_cache: dict[Profile, int] = {}

    def local_sensitivity_optimum_value(self, profile: Profile) -> int:
        """Exact local sensitivity of the scalar optimal Kemeny cost."""
        cached = self._local_opt_cache.get(profile)
        if cached is not None:
            return cached
        value = self.kemeny.optimum_value(profile)
        sensitivity = max(
            (
                abs(value - self.kemeny.optimum_value(adjacent))
                for adjacent in neighbors(profile)
            ),
            default=0,
        )
        self._local_opt_cache[profile] = sensitivity
        return sensitivity

    def local_sensitivity_optimum_value_from_gaps(self, profile: Profile) -> int:
        """Compute the same scalar local sensitivity from one score landscape.

        This is the closed form proved in ``notes/RESULTS.md`` and avoids
        solving a fresh Kemeny problem at every neighboring profile.
        """
        scores = self.kemeny.scores(profile)
        optimum = min(scores)
        gaps = tuple(score - optimum for score in scores)

        largest_addition_change = max(
            min(
                gap + self.space.distances[ballot_index][output_index]
                for output_index, gap in enumerate(gaps)
            )
            for ballot_index in range(self.space.ranking_count)
        )

        removal_changes = [
            max(
                self.space.distances[ballot_index][output_index] - gap
                for output_index, gap in enumerate(gaps)
            )
            for ballot_index, count in enumerate(profile)
            if count
        ]
        largest_removal_change = max(removal_changes, default=0)
        return max(largest_addition_change, largest_removal_change)

    def local_sensitivity_selected_ranking(self, profile: Profile) -> int:
        """Exact Kendall-metric local sensitivity of lexicographic Kemeny."""
        cached = self._local_ranking_cache.get(profile)
        if cached is not None:
            return cached
        selected = self.kemeny.selected_optimum(profile)
        selected_index = self.space.rankings.index(selected)
        sensitivity = max(
            (
                self.space.distances[selected_index][
                    self.space.rankings.index(
                        self.kemeny.selected_optimum(adjacent)
                    )
                ]
                for adjacent in neighbors(profile)
            ),
            default=0,
        )
        self._local_ranking_cache[profile] = sensitivity
        return sensitivity

    def uniqueness_radius(self, profile: Profile) -> int:
        """Exact cover distance until a unique optimum can lose uniqueness.

        Requires at least two candidates. Returns zero on a tie.
        """
        _, optima = self.kemeny.optimum(profile)
        if len(optima) != 1:
            return 0
        return self.incumbent_height(profile, optima[0])

    def incumbent_height(self, profile: Profile, incumbent: Ranking) -> int:
        """Signed margin in cover steps for one fixed ranking.

        Positive values are the distance to loss. At nonpositive values,
        1 - height is the distance to restoring sole optimality. An upward
        cover adding the incumbent raises height by one, and adding its
        reverse lowers height by one, even after a change of winner.
        """
        if self.space.candidate_count < 2:
            raise ValueError("a finite loss distance needs at least two candidates")
        try:
            index = self.space.rankings.index(tuple(incumbent))
        except ValueError as error:
            raise ValueError("incumbent is not in this ranking space") from error
        scores = self.kemeny.scores(profile)
        # ceil(gap/d) = -floor(-gap/d), including negative gaps.
        return min(
            -((scores[index] - score) // distance)
            for score, distance in zip(scores, self.space.distances[index])
            if distance
        )

    def shortest_loss_paths(
        self, profile: Profile, *, additions_only: bool = False
    ) -> LossPaths:
        """Trace all shortest paths that tie or displace the unique optimum.

        Keep exactly the covers that lower the original incumbent's height
        by one. A reverse ballot always extends such a prefix to the boundary.
        Each profile appears once even when many paths lead to it. The graph
        itself can still be large. Use uniqueness_radius for distance alone.
        """
        if type(additions_only) is not bool:
            raise ValueError("additions_only must be a boolean")
        optima = self.kemeny.optima(profile)
        if len(optima) != 1:
            raise ValueError("shortest loss paths require a unique initial optimum")
        incumbent = optima[0]
        radius = self.incumbent_height(profile, incumbent)
        adjacent = children if additions_only else neighbors
        layers = [(profile,)]
        edges = []
        paths = {profile: 1}
        for target in range(radius - 1, -1, -1):
            following: dict[Profile, int] = {}
            rejected: set[Profile] = set()
            for source, count in paths.items():
                for dest in adjacent(source):
                    if dest in rejected:
                        continue
                    if dest not in following:
                        if self.incumbent_height(dest, incumbent) != target:
                            rejected.add(dest)
                            continue
                        following[dest] = 0
                    edges.append((source, dest))
                    following[dest] += count
            layers.append(tuple(following))
            paths = following
        return LossPaths(tuple(layers), tuple(edges), tuple(paths.values()))

    def smooth_upper_bound_selected_ranking(
        self, profile: Profile, beta: float
    ) -> float:
        """A beta-smooth upper bound derived from the uniqueness radius."""
        if not isfinite(beta) or beta <= 0:
            raise ValueError("beta must be finite and positive")
        if self.space.diameter == 0:
            self.space.validate_profile(profile)
            return 0.0
        radius = self.uniqueness_radius(profile)
        exponent = max(radius - 1, 0)
        return self.space.diameter * exp(-beta * exponent)

    def exact_smooth_sensitivity_optimum_value(
        self,
        profile: Profile,
        beta: float,
        *,
        max_radius: int = 64,
    ) -> SmoothSensitivityResult:
        """Compute exact beta-smooth sensitivity of the scalar optimum.

        Adding an optimum leaves the score unchanged. Adding its reverse
        next increases every cost by the diameter. Thus a neighbor always
        attains the global bound. Only the input profile needs scoring.
        The legacy max_radius limit still applies to the maximizing radius.
        """
        diameter = self.space.diameter
        tail = _discounted_diameter(diameter, beta)
        local = self.local_sensitivity_optimum_value_from_gaps(profile)
        radius = int(tail > local)
        if radius > max_radius:
            raise RuntimeError("increase max_radius to include the maximizing profile")
        return SmoothSensitivityResult(
            max(float(local), tail), radius, 1, diameter * exp(-beta * (radius + 1))
        )

    def brute_force_distance_to_loss_of_uniqueness(
        self, profile: Profile, *, max_radius: int = 16
    ) -> int:
        """BFS oracle used to check the closed-form radius on small inputs."""
        if self.space.candidate_count < 2:
            raise ValueError("a finite loss distance needs at least two candidates")
        _, optima = self.kemeny.optimum(profile)
        if len(optima) != 1:
            return 0
        optimum: Ranking = optima[0]
        seen = {profile}
        frontier = {profile}
        for radius in range(1, max_radius + 1):
            next_frontier: set[Profile] = set()
            for candidate in frontier:
                for adjacent in neighbors(candidate):
                    if adjacent in seen:
                        continue
                    seen.add(adjacent)
                    next_frontier.add(adjacent)
                    if self.kemeny.optima(adjacent) != (optimum,):
                        return radius
            frontier = next_frontier
        raise RuntimeError("instability not found inside max_radius")
