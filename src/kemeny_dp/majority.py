"""When is a strict majority of identical ballots necessary for Kemeny?"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from .core import Ranking


@dataclass(frozen=True)
class MajorityCertificate:
    """A universally reversed adjacent pair or a counterexample in count form."""

    reversed_pair: tuple[int, int] | None
    witness: dict[Ranking, int] | None


def majority_certificate(
    target: Ranking, support: Iterable[Ranking], *, deficit: int = 1, radius: int = 1
) -> MajorityCertificate:
    """Decide the majority property on the allowed strict rankings.

    The support must contain the target. Allowed rankings can have zero count.
    A returned adjacent pair is reversed by every alternative ballot. Then
    target is the unique Kemeny ranking exactly when it has a strict majority.

    Otherwise the histogram has 'deficit' more non-target ballots than target
    ballots. The target wins uniquely with add/remove radius at least 'radius'.
    See notes/PANEL_DEPENDENCE.md for the sharp size bound.
    """
    if type(deficit) is not int or deficit < 0 or type(radius) is not int or radius < 1:
        raise ValueError("expected integer deficit >= 0 and integer radius >= 1")
    if not isinstance(target, tuple) or len(target) < 2:
        raise ValueError("target must be a tuple with at least two candidates")
    m = len(target)
    candidates = set(range(m))

    def validate(ballot: Ranking) -> None:
        if (
            not isinstance(ballot, tuple)
            or len(ballot) != m
            or any(type(x) is not int for x in ballot)
            or set(ballot) != candidates
        ):
            raise ValueError("rankings must be permutations of the same range(m)")

    validate(target)
    found = False
    preserving: dict[int, Ranking] = {}
    for ballot in support:
        validate(ballot)
        if ballot == target:
            found = True
            continue
        position = {x: j for j, x in enumerate(ballot)}
        for i in range(1, m):
            if position[target[i - 1]] < position[target[i]]:
                preserving.setdefault(i, ballot)
    if not found:
        raise ValueError("the support must contain the target")

    counts: Counter[Ranking] = Counter()
    for i in range(1, m):
        if i not in preserving:
            return MajorityCertificate((target[i - 1], target[i]), None)
        # There are i*(m-i) pairs crossing the cut after position i.
        counts[preserving[i]] += (deficit + radius - 1) * i * (m - i) // 2 + 1
    counts[target] = sum(counts.values()) - deficit
    return MajorityCertificate(None, dict(counts))
