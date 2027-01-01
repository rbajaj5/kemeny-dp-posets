"""Shortest addition-only paths from a unanimous Kemeny profile."""

from dataclasses import dataclass
from math import comb, factorial


@dataclass(frozen=True)
class UnanimousLossCounts:
    """Ordered sequences of added ballots and distinct final profiles."""

    candidate_count: int
    copies: int
    path_count: int
    endpoint_count: int


def _no_common_descent(m: int, j: int) -> int:
    """Count ordered j-tuples avoiding a common reversal of adjacent labels."""
    avoid = [1]
    for n in range(1, m + 1):
        # Inclusion-exclusion by the length of the initial forced descending
        # block. Each ballot chooses its positions for that block independently.
        avoid.append(sum(
            (-1) ** (length - 1) * comb(n, length) ** j * avoid[n - length]
            for length in range(1, n + 1)
        ))
    return avoid[m]


def unanimous_loss_counts(candidate_count: int, copies: int) -> UnanimousLossCounts:
    """Count shortest paths to a tie from copies of one strict ranking.

    Require integers candidate_count >= 2 and copies >= 1, excluding booleans.
    All strict rankings may be added, with repetition. No removals are allowed.
    The first possible tie occurs after exactly copies additions, when every
    added ballot reverses the same adjacent pair of the initial ranking.

    The recurrence uses O(copies * candidate_count**2 + copies**2) summands
    with exact integers. It does not enumerate rankings or profiles.
    """
    if type(candidate_count) is not int or candidate_count < 2:
        raise ValueError("candidate_count must be an integer at least 2")
    if type(copies) is not int or copies < 1:
        raise ValueError("copies must be a positive integer")

    m, r = candidate_count, copies
    if m == 2:
        return UnanimousLossCounts(m, r, 1, 1)
    choices = factorial(m)
    if r == 1:
        return UnanimousLossCounts(m, r, choices - 1, choices - 1)

    # Count permutations of the r additions by number of cycles, using
    # coefficients of x(x+1)...(x+r-1) (unsigned Stirling numbers).
    cycles = [1]
    for i in range(r):
        cycles = [i * a + b for a, b in zip(cycles + [0], [0] + cycles)]

    # Burnside's lemma. A sequence fixed by a permutation with j cycles
    # chooses one ballot per cycle. Repetitions preserve common descents.
    fixed_sum = 0
    for j in range(1, r + 1):
        paths = choices**j - _no_common_descent(m, j)
        fixed_sum += cycles[j] * paths
    return UnanimousLossCounts(m, r, paths, fixed_sum // factorial(r))
