"""Rational interval check for the bounds in notes/EFFECTIVE_MIDDLE.md."""

from fractions import Fraction as F
from math import ceil, isqrt, prod

RADIUS = 500
PREFIX = 25
MESH = 600


def log_lower(x):
    """Use log(2) and log(x / 2**k), each with atanh argument at most 1/3."""
    assert 1 <= x <= 10000
    k = (x // 1).bit_length() - 1

    def series(v):
        z = (v - 1) / (v + 1)
        return 2 * sum(z**j / j for j in range(1, 14, 2))

    return k * series(F(2)) + series(x / 2**k)


def log_upper(x):
    return log_lower(x) + F(1, 10**6)


def exp_upper(x):
    """Bound exp(x) by (1-x/4096)**(-4096), rounding each square up."""
    assert x < 4096
    unit = 10**12
    y = ceil(unit / (1 - x / 4096))
    for _ in range(12):
        y = (y * y + unit - 1) // unit
    return F(y, unit)


def bajaj_prefix(y):
    mass = unpaired = F(1)
    for i in range(1, PREFIX):
        mass -= (1 - y) * unpaired / i
        unpaired = mass - y * unpaired / i
    return mass


def interval_margin(lo, hi):
    """Lower bound for the normalized difference L_B - L_K on lo <= R/n <= hi."""
    n, upper_n = RADIUS / hi, RADIUS / lo
    y = 1 - hi**2
    mu = log_upper(upper_n) + F(1, 2)
    penalty = max(128 * hi**2 / (49 * n * y), 256 / (n * (n - 16)))
    retained = 1 - 2 * mu / n - penalty * (mu**2 - 1)
    assert retained > 0 and n * lo**2 > 1 - lo**2 and 3 * n * y > 1
    margin = (bajaj_prefix(y) * retained * (1 - (1 - lo**2) / (n * lo**2))
              * (1 - 1 / (3 * n * y)))
    power = hi**2 * log_upper(upper_n / (PREFIX - 1))
    for sign in (1, -1):
        small, large = sorted(((1 + sign * lo) / 2, (1 + sign * hi) / 2))
        a = n * small
        alpha = 1 / small
        beta = lo**2 / large
        delta = 4 * (1 - large) / large**2
        lam = 1 - (4 + (2 * alpha - 1) * log_upper(1 + upper_n * large**2)) / a
        assert lam >= F(1, 2) and a > PREFIX + alpha and a >= 100
        prefix = prod(1 - beta / (j + alpha) for j in range(1, PREFIX))
        factor = exp_upper(power - beta * log_lower(a / (PREFIX + alpha)))
        integral = large * (1 + 1 / lam) / 2 * (1 + 1 / (delta * a * lam)) + 1 / n
        k = RADIUS if sign == 1 else max(F(100), a / 2)
        margin -= prefix * factor * integral / (1 - F(6, 5) / k)
        if sign == -1:
            margin -= hi * (isqrt(upper_n // 1) + 1) * exp_upper(
                power - (lo**2 + lo**4 / 2) * (a - k)
            )
    return margin


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    assert MESH % 30 == 0
    indices = range(MESH // 10, 2 * MESH // 3)
    margin, i = min((interval_margin(F(i, MESH), F(i + 1, MESH)), i) for i in indices)
    if margin < F(16022, 10**6):
        raise ArithmeticError(f"stated margin unproved near u = {i}/{MESH}")
    print(f"Checked {len(indices)} intervals for R >= {RADIUS}.")
    print(f"Minimum certified normalized margin >= {margin * 10**6 // 1}/1000000"
          f" on [{i}/{MESH}, {i + 1}/{MESH}].")


if __name__ == "__main__":
    main()
