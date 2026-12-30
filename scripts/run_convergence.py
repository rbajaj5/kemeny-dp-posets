"""Audit terminal loss at radius two with O(H²) time and O(H) memory."""

from __future__ import annotations

from fractions import Fraction
import json
from math import factorial, fsum, log, pi, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import SwitchingTurns, kjos_hanssen_switch

HORIZONS = (4, 8, 10, 20, 100, 101, 1000, 1001, 4096, 4097)
CHECK_THROUGH = 20
GAMMA = 0.5772156649015329
# The alternating series for -E_1(1) has truncation error below 1e-20.
C_B = GAMMA + fsum((-1)**n / (n * factorial(n)) for n in range(1, 21))
C_K = 2 * GAMMA - 2 * log(2) - 3


def losses(count_ones: bool) -> dict[int, tuple[float, float, float]]:
    """Return fair, Max-first and Min-first losses for a fixed first bit of 1."""
    limit = max(HORIZONS)
    # Rows are indexed by the number of ones, split by the current bit.
    zero, one = [0.0] * (limit + 1), [0.0] * (limit + 1)
    one[1] = 1.0
    # Index j-1 holds (j+1)/(2j). Bajaj uses j=h, Kjos-Hanssen uses j=k+1.
    flip = [(j + 1) / (2 * j) for j in range(1, limit + 2)]
    switch = kjos_hanssen_switch if count_ones else lambda i, k: Fraction(i + 1, 2 * i)
    rules = [SwitchingTurns(switch, player) for player in ("random", "max", "min")]
    result = {}
    for h in range(1, limit + 1):
        if h <= CHECK_THROUGH or h in HORIZONS:
            mass = [zero[k] + one[k] for k in range(h + 1)]
            if abs(fsum(mass) - 1.0) > 1e-12:
                raise ArithmeticError(f"lost probability mass at {h}")
            # 2k-h >= 2 or h-2k >= 2, depending on who controls bit 1.
            high = fsum(mass[(h + 3) // 2:])
            low = fsum(mass[:h // 2])
            values = ((high + low) / 2, high, low)
            if h <= CHECK_THROUGH:
                for rule, observed in zip(rules, values):
                    law = rule.balance_distribution(h)
                    exact = sum(p for z, p in law.items() if z >= 2)
                    if abs(observed - float(exact)) > 1e-14:
                        raise AssertionError((rule, h, observed, exact))
            if h in HORIZONS:
                result[h] = values
        if h == limit:
            break
        # Descend so that the next row can overwrite these two arrays in place.
        for k in range(h, 0, -1):
            p = flip[k if count_ones else h - 1]
            a, b = zero[k], one[k]
            zero[k] = a * (1.0 - p) + b * p
            one[k + 1] = a * p + b * (1.0 - p)
        one[1] = 0.0
    return result


def main() -> None:
    bajaj, kh = losses(False), losses(True)
    rows = []
    for h in HORIZONS:
        m = 1 + h % 2
        fair_b, first_b, second_b = bajaj[h]
        fair_k, first, second = kh[h]
        scale = sqrt(2 * pi * h) / m
        rows.append({
            "h": h,
            "bajaj_fair": round(fair_b, 12),
            "kh_fair": round(fair_k, 12),
            "bajaj_one_max": round(first_b, 12),
            "bajaj_one_min": round(second_b, 12),
            "kh_one_max": round(first, 12),
            "kh_one_min": round(second, 12),
            "bajaj_constant": round(h * (scale * (0.5 - fair_b) - 1) - log(h), 6),
            "kh_constant": round(h * (scale * (0.5 - fair_k) - 1) - 2 * log(h), 6),
        })
    report = {
        "radius": 2,
        "arithmetic": f"binary64, checked against exact fractions through {CHECK_THROUGH} turns",
        "constant": "h*(sqrt(2*pi*h)*(0.5-P_fair)/m-1)-a*log(h)",
        "a": {"bajaj": 1, "kh": 2},
        "targets": {
            parity: {
                "m": m,
                "bajaj": round(C_B - 0.25 - (m * m - 1) / 6, 6),
                "kh": round(C_K - 0.25 - (m * m - 1) / 6, 6),
            }
            for parity, m in (("even", 1), ("odd", 2))
        },
        "rows": rows,
    }
    output = ROOT / "results" / "convergence.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Checked both rules through {CHECK_THROUGH} turns. Wrote {output.name}.")


if __name__ == "__main__":
    main()
