"""Sharp count tails for small panels of k-wise independent Bernoulli votes."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb, prod


@dataclass(frozen=True)
class TailBound:
    """Extremal tail probability and an attaining count law, indexed from zero."""

    probability: Fraction
    mass: tuple[Fraction, ...]


def tail_bounds(
    n: int, k: int, p: Fraction, threshold: int
) -> tuple[TailBound, TailBound]:
    """Return the minimum and maximum probability of at least threshold votes.

    Each of n indicators has marginal p. Their sum X matches Bin(n, p) on
    polynomials through degree k. Conversely any such count law is realized
    by choosing X positions uniformly, by matching joint success moments.

    Enumerate at most C(n+1, k+1) supports. On each, the expected Lagrange
    basis gives the only possible masses. Interpolating the tail indicator
    on those same nodes gives a matching dual certificate whenever it lies
    below or above the indicator on every count. Zero masses are allowed.
    """
    if any(type(v) is not int for v in (n, k, threshold)):
        raise TypeError("n, k and threshold must be integers")
    if not (1 <= k <= n and 1 <= threshold <= n):
        raise ValueError("k and threshold must be between 1 and n")
    if not isinstance(p, Fraction) and type(p) is not int:
        raise TypeError("p must be a Fraction or integer")
    if not 0 <= p <= 1:
        raise ValueError("p must be between 0 and 1")
    p = Fraction(p)
    grid = range(n + 1)
    iid = tuple(comb(n, x) * p**x * (1 - p)**(n - x) for x in grid)
    if k == n or p in (0, 1):
        bound = TailBound(sum(iid[threshold:], Fraction()), iid)
        return bound, bound

    lower = upper = None
    for nodes in combinations(grid, k + 1):
        mass = [Fraction()] * (n + 1)
        residual = [Fraction(-int(x >= threshold)) for x in grid]
        for j in nodes:
            roots = tuple(i for i in nodes if i != j)
            denominator = prod(j - i for i in roots)
            for x in grid:
                basis = Fraction(prod(x - i for i in roots), denominator)
                mass[j] += iid[x] * basis
                if j >= threshold:
                    residual[x] += basis
            if mass[j] < 0:
                break
        else:
            bound = TailBound(sum(mass[threshold:], Fraction()), tuple(mass))
            if max(residual) <= 0:
                lower = bound
            if min(residual) >= 0:
                upper = bound
            if lower is not None and upper is not None:
                return lower, upper
    raise AssertionError("no matching primal and dual witnesses")
