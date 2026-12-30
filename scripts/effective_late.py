"""Rational checks for the uniform late monotonicity bound."""

import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root), str(root / "src")]

from scripts.run_first_passage import SCALE, constant_bounds, first_hits


def check_moment():
    """Check t^3 E[(c_t - 2/t)^2] <= 2.7^2 by rounding upwards."""
    unit = 10**20
    zero, one = [0] * 1601, [0] * 1601
    one[1] = unit
    for t in range(1, 1600):
        upper = 0
        for k in range(t, 0, -1):
            a, b = zero[k], one[k]
            d = (k + 1) * (k + 2)
            upper += (a * t * (t * k - 2 * d)**2 + d*d - 1) // (d*d)
            upper += (b * t * (t - 2*k - 2)**2 + (k+1)**2 - 1) // (k+1)**2
            # Conditional flip probability (k+2)/(2k+2).
            zero[k] = (k*a + (k+2)*b + 2*k + 1) // (2*k + 2)
            one[k+1] = ((k+2)*a + k*b + 2*k + 1) // (2*k + 2)
        one[1] = 0
        assert 100 * upper < 729 * unit, t


def log_bounds(n):
    """Use log(n) = k log(2) + log(n/2^k), both via atanh on [0, 1/3]."""
    def series(x):
        z = (x - 1) / (x + 1)
        return 2 * sum(z**j / j for j in range(1, 24, 2))

    k = n.bit_length() - 1
    low = k * series(F(2)) + series(F(n, 2**k))
    return low, low + F(3 * (k+1), 3**25)


def margin(first, last, n):
    """Lower bound for all R in the row and every larger admissible n."""
    v = F(last**2, n) if last else F(1, 2)
    assert 0 < v <= F(1, 2)
    x = F(51, 100) * v
    coeff = F(79, 100) * (2 - v) * (1 - x + x*x/2 - x**3/6)
    low, log = log_bounds(n)
    root = isqrt(n)
    assert coeff > F(9, 10) and low > 11
    # Remaining positive slopes in log(n) have to dominate the two
    # linear error terms. All terms with inverse powers of n decrease.
    assert coeff > (3 * F(5, 1000) + F(27, 10)) * F(33, 10) / first
    mean = F(3, first) * (
        (F(13, 2)*(log+1) + 2*log*(F(13, 2)*(log+1)+81)) / root
        + 13 + F(5, 1000)*(F(33, 10)*(log+1)+26)
    )
    covariance = F(27, 10*first) * (F(33, 10)*(log+1)+27)
    ratio = F(last+7, n) if last else F(734, 1000*root)
    late = F(180, root) + 5 * (ratio * (F(123, 100)*log + 18) + F(20, root))
    boundary = F(41, 10) + F(10, first)
    return coeff * (low - F(34, 10)) - mean - covariance - late - boundary


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    check_moment()
    lower, _ = constant_bounds(True, -1, 31, *first_hits(True, -1, 31, 512), scale=SCALE)
    assert (32 - lower) / 2 < F(5, 1000)
    h = sum(F(1, j) for j in range(1, 101))
    assert log_bounds(101)[1] + F(57, 100) < h < log_bounds(100)[0] + F(59, 100)
    for first, last, n in (
        (31, 49, 250000), (50, 79, 100000), (80, 119, 100000),
        (120, 159, 100000), (160, 199, 100000), (200, None, 80000),
    ):
        result = margin(first, last, n)
        assert result > 0, (first, last)
        print(f"From radius {first} through {last or 'infinity'}, margin > {result*1000//1}/1000")


if __name__ == "__main__":
    main()
