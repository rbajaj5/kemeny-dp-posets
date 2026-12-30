"""Exact power-lift certificates for notes/POWER_POSET.md.

The certificate factors only the blocks offered as squarefree, plus m and bc.
The separate audit factors every block for comparison. Use small inputs.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from math import gcd, prod
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from scripts.run_iut_abc_audit import ANALYZER, ABC, BCA, CAB, SPACE, factors
from kemeny_dp import invert_upper_set_probabilities, upper_set_probabilities


def divisors(m: int) -> tuple[int, ...]:
    if type(m) is not int or m < 1:
        raise ValueError("expected a positive integer")
    result = [1]
    for p, e in factors(m).items():
        result = [t * p**j for t in result for j in range(e + 1)]
    return tuple(sorted(result))


def blocks(b: int, c: int, m: int) -> dict[int, int]:
    """Compute homogeneous cyclotomic values by exact divisor cancellation."""
    if type(b) is not int or type(c) is not int or not 0 < b < c or gcd(b, c) != 1:
        raise ValueError("expected coprime integers 0 < b < c")
    out = {}
    for d in divisors(m):
        previous = prod(f for t, f in out.items() if d % t == 0)
        out[d], rem = divmod(c**d - b**d, previous)
        if rem or out[d] <= 0:
            raise ArithmeticError("inexact cyclotomic decomposition")
    return out


def minimum_cover(m: int, required) -> tuple[int, tuple[int, ...]]:
    """Pay t to cover all required indices dividing t. Always include rank 1."""
    candidates = divisors(m)
    need = frozenset(required) | {1}
    if any(type(d) is not int or d not in candidates for d in need):
        raise ValueError("required indices must divide the exponent")

    @lru_cache(maxsize=None)
    def best(todo):
        if not todo:
            return 0, ()
        pivot = max(todo)
        choices = []
        for t in candidates:
            if t % pivot == 0:
                cost, cover = best(frozenset(d for d in todo if t % d))
                choices.append((t + cost, tuple(sorted((t,) + cover))))
        return min(choices)

    return best(need)


def overlap(b: int, c: int, m: int) -> int:
    """Repeated support across distinct blocks. Only m is factored here."""
    return prod(p**e for p, e in factors(m).items() if pow(c, m, p) == pow(b, m, p))


def certify(b: int, c: int, m: int, epsilon: Fraction, unresolved) -> dict:
    """Return a sufficient test for c^m <= R_m^(1+epsilon).

    An inconclusive result makes no assertion about the target inequality.
    No factorization of an unresolved block or of the lifted radical is used.
    """
    if not isinstance(epsilon, Fraction) or epsilon <= 0:
        raise ValueError("epsilon must be a positive Fraction")
    fs = blocks(b, c, m)
    unknown = frozenset(unresolved) | {1}
    cost, cover = minimum_cover(m, unknown)
    for d, value in fs.items():
        if d not in unknown and any(e > 1 for e in factors(value).values()):
            raise ValueError(f"uncovered claim of squarefreeness fails at {d}")
    h = overlap(b, c, m)
    base = prod(factors(b*c))
    p, q = epsilon.numerator, epsilon.denominator
    # Upper bound for c^m / R_m, before computing R_m.
    bound = Fraction(h * c**cost, base)
    return dict(required=tuple(sorted(unknown)), cover=cover, cost=cost, overlap=h,
                bound=bound, certified=bound**(p+q) <= c**(m*p))


def audited_factors(b: int, c: int, m: int) -> dict[int, dict[int, int]]:
    """Recover the valuation of each block by the repository's poset transform.

    Reverse the divisor coordinates so d | t means state(d) >= state(t).
    The p-adic valuation of U_t divided by that of U_m is an upper-set mass.
    """
    fs = blocks(b, c, m)
    decomposition = {d: factors(f) for d, f in fs.items()}
    axes = factors(m)
    states = {}
    for d in fs:
        ds = factors(d)
        # m=1 has one divisor and no prime axes. Represent it by a singleton.
        states[d] = tuple(e - ds.get(p, 0) for p, e in axes.items()) or (0,)
    box = tuple(states.values())
    primes = set().union(*decomposition.values())
    for p in primes:
        total = sum(f.get(p, 0) for f in decomposition.values())
        upper = {}
        for d, state in states.items():
            value, e = c**d - b**d, 0
            while value % p == 0:
                value //= p
                e += 1
            upper[state] = Fraction(e, total)
        mass = invert_upper_set_probabilities(box, upper)
        expected = {states[d]: Fraction(f.get(p, 0), total) for d, f in decomposition.items()}
        if mass != expected or upper_set_probabilities(box, expected) != upper:
            raise ArithmeticError(f"incorrect divisor mass at prime {p}")
    if prod(primes) * overlap(b, c, m) != prod(prod(f) for f in decomposition.values()):
        raise ArithmeticError("incorrect radical overlap")
    return decomposition


def inspect_lift(b: int, c: int, m: int, epsilon: Fraction, k: int = 1) -> dict:
    """Audit all blocks and the actual Kemeny height, independently of a cover."""
    if type(k) is not int or k < 1:
        raise ValueError("expected positive integer precision")
    decomposition = audited_factors(b, c, m)
    bad = tuple(d for d, row in decomposition.items() if any(e > 1 for e in row.values()))
    cert = certify(b, c, m, epsilon, bad)
    ra = prod(set().union(*decomposition.values()))
    rb, rc = prod(factors(b)), prod(factors(c))
    r = ra * rb * rc
    x, y, z = ((n**k).bit_length()-1 for n in (ra, rb, c**m // rc))
    weights = {ABC: x, BCA: y, CAB: z}
    profile = tuple(weights.get(v, 0) for v in SPACE.rankings)
    height = ANALYZER.incumbent_height(profile, CAB)
    excess = max(0, height - min(x, y))
    ratio = Fraction(c**m, r)
    if ratio > cert["bound"] or excess != max(0, z-x-y):
        raise ArithmeticError("cover or height mismatch")
    if not Fraction(2)**(excess-2) < max(1, ratio)**k < Fraction(2)**(excess+1):
        raise ArithmeticError("rounding mismatch")
    p, q = epsilon.numerator, epsilon.denominator
    actual = c**(m*q) <= r**(p+q)
    if cert["certified"] and not actual:
        raise ArithmeticError("false positive")
    if cert["certified"] and Fraction(2)**(q*(excess-2)) >= r**(p*k):
        raise ArithmeticError("corrected radius bound failed")
    return dict(**cert, bad=bad, radical=r, actual=actual, excess=excess, k=k)


def cubic_pair(n: int) -> tuple[int, int]:
    """Return 0 < b < c with c^2+cb+b^2 = 7^n using an integer recurrence."""
    if type(n) is not int or n < 1:
        raise ValueError("expected a positive integer exponent")
    u, v = 1, 0
    for _ in range(n):
        u, v = 2*u - v, u + 3*v
    b, c = sorted((abs(u), abs(v)))
    if u*v < 0:
        b, c = sorted((b, c-b))
    return b, c


def main() -> None:
    epsilon = Fraction(1, 5)
    print("epsilon = 1/5. A failed certificate is inconclusive.")
    for b, c, m in ((1, 3, 60), (1, 3, 5), (1, 26049, 6), (13, 243, 2)):
        row = inspect_lift(b, c, m, epsilon)
        print(f"b={b} c={c} m={m}  {row}")
    count = certified = false_negatives = 0
    for c in range(2, 11):
        for b in range(1, c):
            if gcd(b, c) == 1:
                for m in range(2, 11):
                    row = inspect_lift(b, c, m, epsilon)
                    count += 1
                    certified += row["certified"]
                    false_negatives += row["actual"] and not row["certified"]
    print(f"{count} lifts, {certified} certified, {false_negatives} true but uncertified, "
          f"{count-certified-false_negatives} fail the unit-multiplier test")


if __name__ == "__main__":
    main()
