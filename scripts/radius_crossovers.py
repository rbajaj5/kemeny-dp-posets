"""Certify the last fair first-loss crossover for any positive integer radius.

See notes/RADIUS_CROSSOVERS.md for the proof of the uniform error bound.
The optional --fast backend uses NumPy and Numba for fixed-width sweeps.
"""

from __future__ import annotations

import argparse
from fractions import Fraction as F
import json
from math import isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch
from scripts.run_first_passage import average, constant_bounds, hit_rows

INITIAL_SCALE = 4 * 10**18
RETRY_SCALE = INITIAL_SCALE * 10**8


def sweep(radius, limit, scale, fast):
    if fast and scale in (INITIAL_SCALE, RETRY_SCALE) and limit < 2**31:
        try:
            from scripts import _fast_first_hits
        except ImportError as exc:
            raise ImportError("Install NumPy and Numba or omit --fast.") from exc
        if (_fast_first_hits.SCALE, _fast_first_hits.PRECISE_SCALE) != (INITIAL_SCALE, RETRY_SCALE):
            raise ValueError("incompatible integer scale")
        if scale == RETRY_SCALE:
            return _fast_first_hits.precise_compute(radius, limit)
        return _fast_first_hits.compute(radius, limit)
    return {(kh, s): hit_rows(kh, s, radius, limit, scale)
            for kh in (False, True) for s in (1, -1)}


def tail_error(radius, limit, peak, survival):
    """Upper bound on the adverse terms for every n >= limit of hit parity."""
    if limit < max(8192, 2 * radius) or limit % 2:
        raise ValueError("need an even cutoff at least max(8192, 2R)")
    n = limit
    log_upper = F(7, 10) * (n - 1).bit_length()
    root_upper = isqrt(2 * (n + 1)) + 1
    factor = F(n + 1, n)
    early = factor * ((2 * radius + 3) * (log_upper + 3) + 11 * radius + 37) / n
    late = 10 * factor * peak + F(1, n)
    boundary = F(6, n) + F((8 if radius == 1 else 2) * root_upper, n) * survival
    return early + late + boundary


def tail_inputs(rows, radius, limit, scale):
    mid = limit // 2
    # Only the constant calculation is truncated here. Its remainder is
    # bounded separately. The sign check below still scans every horizon.
    m = min(limit, max(8192, 64 * radius**2, isqrt(limit)))
    constants = {}
    peak = survival = F(0)
    for (kh, sign), (hits, lost, cap) in rows.items():
        constants[kh, sign] = constant_bounds(
            kh, sign, radius, list(map(int, hits[:m + 1])),
            [int(lost[m])], scale=scale,
        )
        if kh == (radius >= 2):
            peak += F(cap + int(lost[mid]), 2 * scale)
        else:
            survival += F(scale - sum(map(int, hits[:mid + 1])), 2 * scale)
    b = average(constants[False, 1], constants[False, -1])
    k = average(constants[True, 1], constants[True, -1])
    # Align the difference with the eventual ordering.
    gap = b[0] - k[1] if radius >= 2 else k[0] - b[1]
    return m, gap, peak, survival


def exact_differences(radius, last):
    """Fallback for any overlapping intervals, including exact ties."""
    b = SwitchingTurns(lambda i, k: F(i + 1, 2 * i)).first_loss_distribution(last, radius)
    k = SwitchingTurns(kjos_hanssen_switch).first_loss_distribution(last, radius)
    difference = F(0)
    for t in range(radius, last + 1, 2):
        difference += k.get(t, 0) - b.get(t, 0)
        yield t, difference


def prefix_signs(rows, radius, limit):
    # In units of 1/(2*scale), track L_K - L_B using only hit-parity steps.
    hb, db, _ = rows[False, 1]
    ib, eb, _ = rows[False, -1]
    hk, dk, _ = rows[True, 1]
    ik, ek, _ = rows[True, -1]
    signs = []
    overlap = []
    diff = 0
    for t in range(radius, limit + 1, 2):
        diff += int(hk[t]) + int(ik[t]) - int(hb[t]) - int(ib[t])
        if diff > int(db[t]) + int(eb[t]):
            signs.append(1)
        elif diff < -int(dk[t]) - int(ek[t]):
            signs.append(-1)
        else:
            overlap.append(t)
            signs.append(0)
    return signs, overlap


def prefix(rows, radius, limit, scale, fast):
    signs, overlap = prefix_signs(rows, radius, limit)
    retry = {}
    if overlap and overlap[-1] > 256:
        # At long horizons, refining the integer mesh is much cheaper than
        # propagating rational numbers with rapidly growing denominators.
        last = overlap[-1]
        finer = RETRY_SCALE if scale < RETRY_SCALE else scale**2
        retry = {"precision_retry_through": last, "retry_scale": finer}
        refined, _ = prefix_signs(sweep(radius, last, finer, fast), radius, last)
        for i, sign in enumerate(refined):
            if sign and signs[i] and signs[i] != sign:
                raise ArithmeticError("two interval enclosures disagree")
            signs[i] = signs[i] or sign
        overlap = [t for t in overlap if not signs[(t - radius) // 2]]
    if overlap:
        for t, exact in exact_differences(radius, overlap[-1]):
            i = (t - radius) // 2
            exact_sign = (exact > 0) - (exact < 0)
            if signs[i] and signs[i] != exact_sign:
                raise ArithmeticError("exact and bounded probabilities disagree")
            signs[i] = exact_sign
    return signs, len(overlap), retry


def reversals(radius, signs):
    """Count a change at the first strict sign opposite the previous strict sign."""
    previous = 0
    changes, ties = [], []
    for i, sign in enumerate(signs):
        t = radius + 2 * i
        if not sign:
            ties.append(t)
        else:
            if previous and sign != previous:
                changes.append(t)
            previous = sign
    return changes, ties


def close_prefix(radius, signs):
    """Join a prefix ending at an even cutoff to the strict infinite tail."""
    eventual = 1 if radius >= 2 else -1
    if radius % 2:
        # The cutoff copies the previous turn. A final reversal at the next
        # turn is possible even when the sign is proved for the entire tail.
        signs.append(eventual)
    elif signs[-1] != eventual:
        raise ArithmeticError("finite and eventual signs disagree")
    return reversals(radius, signs)


def certify(radius: int, *, fast: bool = False) -> dict:
    """Return an independently reproducible certificate, including all reversals."""
    if type(radius) is not int or radius < 1:
        raise ValueError("radius must be a positive integer")
    # This initial work estimate affects speed only. Acceptance depends on
    # the measured gap, the uniform bound and the checked finite signs.
    limit = 8192 if radius == 1 else 14500 + 650 * radius**2 + 80 * radius**3
    scale = INITIAL_SCALE
    while True:
        rows = sweep(radius, limit, scale, fast)
        m, gap, peak, survival = tail_inputs(rows, radius, limit, scale)
        error = tail_error(radius, limit, peak, survival)
        if gap > error:
            break
        del rows
        limit *= 2
        scale = max(scale, limit**4)
    signs, count, retry = prefix(rows, radius, limit, scale, fast)
    changes, ties = close_prefix(radius, signs)
    if radius >= 2 and (signs[0] != 1 or len(changes) < 2):
        raise ArithmeticError("finite signs contradict the first and intermediate turns")
    return {
        "radius": radius,
        "last_crossover": changes[-1] if changes else None,
        "all_crossovers": changes,
        "ties_on_hit_parity_from_radius": ties,
        "eventually_higher": "kjos_hanssen" if radius >= 2 else "bajaj",
        "cutoff": limit,
        "scale": scale,
        **retry,
        "exact_fallbacks": count,
        "constant_cutoff": m,
        "peak_upper": str(peak),
        "survival_upper": str(survival),
        "gap_lower": str(gap),
        "error_upper": str(error),
    }


def last_crossover(radius: int, *, fast: bool = False) -> int | None:
    return certify(radius, fast=fast)["last_crossover"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("radius", type=int, help="first positive radius to check")
    parser.add_argument("--through", type=int, help="last radius, inclusive")
    parser.add_argument("--fast", action="store_true", help="use NumPy and Numba")
    parser.add_argument("--output", type=Path, help="also save the certificates as JSON")
    args = parser.parse_args()
    end = args.through if args.through is not None else args.radius
    if not 1 <= args.radius <= end:
        parser.error("require 1 <= radius <= through")
    results = []
    for radius in range(args.radius, end + 1):
        row = certify(radius, fast=args.fast)
        print(f"R={radius}  changes={row['all_crossovers']}  certified from {row['cutoff']}", flush=True)
        results.append(row)
    if args.output:
        args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
