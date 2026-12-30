"""Bound first-passage probabilities and their leading constants by integer DP."""

from __future__ import annotations

from fractions import Fraction
import json
from math import pi, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch

SCALE = 10**22
RADIUS = 2
SMALL_CUTOFF = 512
CHECK_THROUGH = 20
HORIZONS = (2, 4, 12, 14, 20, 100, 318, 320, 1000, 4096, 4097, 8192)


def first_hits(kh: bool, sign: int, radius: int, limit: int):
    """Lower hit masses and cumulative discarded masses, in SCALE units."""
    hits, discarded, _ = hit_rows(kh, sign, radius, limit, SCALE)
    return hits, discarded


def hit_rows(kh: bool, sign: int, radius: int, limit: int, scale: int):
    """Also retain the largest live state mass after limit // 2 turns."""
    hits = [0] * (limit + 1)
    discarded = [0] * (limit + 1)
    if sign == radius:  # Max starts at radius one.
        hits[1] = scale
        return hits, discarded, 0
    zero, one = [0] * (limit + 1), [0] * (limit + 1)
    one[1] = scale
    peak = scale if limit // 2 == 1 else 0
    lo = hi = 1
    for t in range(2, limit + 1):
        lost = 0
        # Descending in k preserves the previous row until it is used.
        for k in range(hi, lo - 1, -1):
            a, b = zero[k], one[k]
            j = k + 1 if kh else t - 1
            # Switch probability (j+1)/(2j). Round both destinations down.
            zero[k] = ((j - 1) * a + (j + 1) * b) // (2 * j)
            one[k + 1] = ((j + 1) * a + (j - 1) * b) // (2 * j)
            lost += a + b - zero[k] - one[k + 1]
        one[lo] = 0
        hi += 1
        discarded[t] = discarded[t - 1] + lost
        if t >= radius and (t - radius) % 2 == 0:
            k = (t + sign * radius) // 2
            boundary = one if sign == 1 else zero
            hits[t], boundary[k] = boundary[k], 0
        if t == limit // 2:
            peak = max(max(zero), max(one))
        while lo < hi and not (zero[lo] or one[lo]):
            lo += 1
        while hi > lo and not (zero[hi] or one[hi]):
            hi -= 1
    assert sum(zero) + sum(one) + sum(hits) + discarded[-1] == scale
    return hits, discarded, peak


def constant_bounds(
    kh: bool, sign: int, radius: int, hits, discarded, *, scale: int | None = None
):
    """Outward bounds for lim sqrt(pi*n/2) P(no loss through n)."""
    scale = SCALE if scale is None else scale
    limit = len(hits) - 1
    if sign == radius:
        return Fraction(0), Fraction(0)
    if kh and sign == 1:
        return Fraction(radius - 1), Fraction(radius - 1)
    lower = upper = 0
    if kh:
        for t in range(radius, limit + 1):
            d = t - radius + 4
            lower += hits[t] * (4 * scale // d)
            upper += hits[t] * ((4 * scale + d - 1) // d)
        base_lo = base_hi = Fraction(radius + 1)
        tail = Fraction(4, limit + 1 - radius + 4)
    else:
        # a_i = (1 - a_{i+1})/i, starting with 0 <= a_{limit+1} <= 1/(limit+1).
        lo, hi = 0, (scale + limit) // (limit + 1)
        for i in range(limit, 0, -1):
            lo, hi = (scale - hi) // i, (scale - lo + i - 1) // i
            lower += hits[i] * lo
            upper += hits[i] * hi
        base_lo, base_hi = sorted(
            radius - sign * (1 - Fraction(a, scale)) for a in (lo, hi)
        )
        tail = Fraction(1, limit + 1)
    missing = Fraction(discarded[-1], scale)
    alive = 1 - missing - Fraction(sum(hits), scale)
    # Each missing path contributes at most one. Known survivors can
    # contribute at most the first possible weight after the cutoff.
    return (
        base_lo - Fraction(upper, scale**2) - missing - alive * tail,
        base_hi - Fraction(lower, scale**2),
    )


def average(left, right):
    return tuple((a + b) / 2 for a, b in zip(left, right))


def enclose(bounds, digits=9):
    """Round a nonnegative rational interval outward to fixed decimals."""
    unit = 10**digits
    low, high = bounds
    result = []
    for n in (low * unit // 1, -(-high * unit // 1)):
        result.append(f"{n // unit}.{n % unit:0{digits}d}")
    return result


def compare(kh: bool, radius: int, limit: int):
    if not 1 <= radius <= limit:
        raise ValueError("require 1 <= radius <= limit")
    laws = {}
    constants = {}
    for player, sign in (("max", 1), ("min", -1)):
        hits, discarded = first_hits(kh, sign, radius, limit)
        constants[player] = constant_bounds(kh, sign, radius, hits, discarded)
        absorbed = 0
        laws[player] = []
        for t in range(limit + 1):
            absorbed += hits[t]
            alive = SCALE - absorbed
            laws[player].append((Fraction(alive - discarded[t], SCALE), Fraction(alive, SCALE)))
    laws["random"] = [average(a, b) for a, b in zip(laws["max"], laws["min"])]
    constants["random"] = average(constants["max"], constants["min"])
    switch = kjos_hanssen_switch if kh else lambda i, k: Fraction(i + 1, 2 * i)
    for player, series in laws.items():
        rule = SwitchingTurns(switch, player)
        exact = rule.first_loss_distribution(min(limit, CHECK_THROUGH), radius)
        survival = Fraction(1)
        for t in range(1, min(limit, CHECK_THROUGH) + 1):
            survival -= exact.get(t, 0)
            lo, hi = series[t]
            assert lo <= survival <= hi
    return laws, constants


def small_radii():
    """Certify the finite part of the all-radii comparison without floats."""
    certificate = {}
    for radius in range(1, 16):
        b = compare(False, radius, SMALL_CUTOFF)[1]["random"]
        k = compare(True, radius, SMALL_CUTOFF)[1]["random"]
        gap = k[0] - b[1] if radius == 1 else b[0] - k[1]
        if gap <= 0:
            raise ArithmeticError(f"inconclusive separation at radius {radius}")
        certificate[radius] = {"bajaj": enclose(b), "kjos_hanssen": enclose(k)}
    return certificate


def main() -> None:
    limit = max(HORIZONS)
    laws, constants = {}, {}
    for name in ("bajaj", "kjos_hanssen"):
        laws[name], bounds = compare(name == "kjos_hanssen", RADIUS, limit)
        constants[name] = {key: enclose(pair) for key, pair in bounds.items()}

    # Compare all horizons, including those omitted from the displayed rows.
    changes = {}
    previous = None
    for t in range(RADIUS, limit + 1):
        b = laws["bajaj"]["random"][t]
        k = laws["kjos_hanssen"]["random"][t]
        if b[1] < k[0]:
            ahead = "bajaj"
        elif k[1] < b[0]:
            ahead = "kjos_hanssen"
        else:
            raise ArithmeticError(f"ordering undecided at {t}")
        if ahead != previous:
            changes[t] = ahead
            previous = ahead

    rows = []
    for h in HORIZONS:
        row = {"turns": h}
        for name, series in laws.items():
            lo, hi = series["random"][h]
            row[name] = {
                "ever": enclose((1 - hi, 1 - lo), 12),
                "scaled_survival_estimate": round(sqrt(pi * h / 2) * float((lo + hi) / 2), 9),
            }
        rows.append(row)
    report = {
        "radius": RADIUS,
        "scale": SCALE,
        "arithmetic": "Integer DP with discarded mass bounds and outward decimal rounding",
        "exact_prefix_checks_per_radius": 6 * CHECK_THROUGH,
        "constant": "limit of sqrt(pi * turns / 2) times probability of no loss",
        "assignment": "max or min starts, random means an equal initial draw",
        "constant_intervals": constants,
        "fair_higher_ever_probability_from_turn": changes,
        "checked_through": limit,
        "fair_rows": rows,
        "small_radius_cutoff": SMALL_CUTOFF,
        "fair_constant_intervals_by_radius": small_radii(),
    }
    output = ROOT / "results" / "first_passage.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(constants, changes)


if __name__ == "__main__":
    main()
