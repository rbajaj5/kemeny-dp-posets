"""Certify all finite first-loss comparisons up to a specified horizon.

Uses NumPy and Numba with ordinary binary64 arithmetic (no fast-math).
See notes/EFFECTIVE_CROSSOVERS.md for the rounding and trimming bounds.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit


@njit(nogil=True)
def _hits(radius, limit, kh, sign):
    # fair coin reference mass sets the trimming threshold only.
    zero = np.zeros(limit + 2)
    one = np.zeros_like(zero)
    cumulative = np.zeros_like(zero)
    discarded = np.zeros_like(zero)
    stay = np.empty_like(zero)
    flip = np.empty_like(zero)
    for j in range(1, limit + 2):
        stay[j] = (j - 1) / (2 * j)
        flip[j] = (j + 1) / (2 * j)
    one[1] = 1.
    lo = hi = 1
    lost = total = 0.
    tol = 2. ** (-radius - 88)
    for t in range(2, limit + 1):
        if kh:
            for k in range(hi, lo - 1, -1):
                a, b = zero[k], one[k]
                p, q = stay[k + 1], flip[k + 1]
                zero[k] = p * a + q * b
                one[k + 1] = q * a + p * b
        else:
            p, q = stay[t - 1], flip[t - 1]
            for k in range(hi, lo - 1, -1):
                a, b = zero[k], one[k]
                zero[k] = p * a + q * b
                one[k + 1] = q * a + p * b
        one[lo] = 0.
        hi += 1
        if t >= radius and (t - radius) % 2 == 0:
            k = (t + sign * radius) // 2
            edge = one if sign == 1 else zero
            total += edge[k]
            edge[k] = 0.
            if t > radius:
                tol *= (t * (t - 1)) / (t * t - radius * radius)
        while lo < hi and zero[lo] + one[lo] < tol:
            lost += zero[lo] + one[lo]
            zero[lo] = one[lo] = 0.
            lo += 1
        while hi > lo and zero[hi] + one[hi] < tol:
            lost += zero[hi] + one[hi]
            zero[hi] = one[hi] = 0.
            hi -= 1
        cumulative[t] = total
        discarded[t] = lost
    return cumulative, discarded


@njit(nogil=True)
def _intervals(radius, limit, kh):
    a, da = _hits(radius, limit, kh, 1)
    b, db = _hits(radius, limit, kh, -1)
    for t in range(radius, limit + 1, 2):
        value = .5 * (a[t] + b[t])
        lost = .5 * (da[t] + db[t])
        # Enclose all rounding of retained and discarded paths, even
        # when rounding a result outward itself uses nearest rounding.
        e = t * 2. ** -46
        a[t] = value * (1 - e) - 2. ** -950
        b[t] = (value + lost) * (1 + e) + 2. ** -950
    return a, b


@njit(nogil=True)
def _changes(radius, limit):
    bl, bu = _intervals(radius, limit, False)
    kl, ku = _intervals(radius, limit, True)
    changes = [0]
    previous = 0
    for t in range(radius, limit + 1, 2):
        if kl[t] > bu[t]:
            s = 1
        elif bl[t] > ku[t]:
            s = -1
        else:
            return [-t]
        if not previous:
            changes[0] = s
        elif s != previous:
            changes.append(t)
        previous = s
    return changes


def certify(radius, limit):
    if not 2 <= radius <= 820 or not radius <= limit <= 2**24:
        raise ValueError("unsupported radius or horizon")
    result = _changes(radius, limit)
    if result[0] < 0:
        raise ArithmeticError(f"R={radius}: intervals overlap at {-result[0]}")
    if result[0] != 1:
        raise ArithmeticError("unexpected initial ordering")
    return {"radius": radius, "through": limit, "changes": result[1:]}


def cutoff(radius):
    if not 31 <= radius <= 820:
        raise ValueError("finite part requires 31 <= radius <= 820")
    if radius < 50:
        return 250_000
    if radius < 200:
        return 150_000
    if radius < 500:
        return 2 * radius**2
    return 10 * radius


def check_one(radius):
    horizon = cutoff(radius)
    result = certify(radius, horizon)
    if len(result["changes"]) != 1:
        raise ArithmeticError(f"expected one change before the tail, found {result}")
    return radius, horizon, result["changes"][0]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jobs", type=int, default=6, help="parallel worker threads")
    cli.add_argument("--output", type=Path, help="write a new CSV instead of comparing")
    args = cli.parse_args()
    if args.jobs < 1:
        cli.error("jobs must be positive")
    # Warm up both recurrences before starting the parallel loop.
    rows = [check_one(31)]
    with ThreadPoolExecutor(args.jobs) as pool:
        for row in pool.map(check_one, range(32, 821)):
            rows.append(row)
            if row[0] in (49, 199, 299, 399, 499, 820):
                print(f"Checked every radius from 31 through {row[0]}", flush=True)

    report = "radius,checked_through,first_crossover\n"
    report += "".join(f"{r},{h},{turn}\n" for r, h, turn in rows)
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        path = Path(__file__).resolve().parents[1] / "results" / "first_crossovers.csv"
        if path.read_text(encoding="utf-8") != report:
            raise ArithmeticError("computed results differ from first_crossovers.csv")
        print("All 790 prefixes have one strict reversal and agree with first_crossovers.csv.")


if __name__ == "__main__":
    main()
