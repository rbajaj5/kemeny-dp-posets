"""Verify the finite intervals and tail constants in notes/LAST_CROSSOVER.md."""

from fractions import Fraction as F
import json
from math import isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from scripts.run_first_passage import SCALE, compare, enclose

CUTOFF = 2**15
ANCHOR = 8192
SURVIVAL_CAP = F(17, 1000)
GAP = F(144, 10000)


def tail_error():
    """Rational majorant at the left end of the decreasing error bound."""
    # log(2) < 7/10 follows from the first four terms of exp(7/10).
    x = F(7, 10)
    assert 1 + x + x**2 / 2 + x**3 / 6 > 2
    assert CUTOFF == 2**15 and 15 * x < 11 and 2 * ANCHOR <= CUTOFF
    root = isqrt(CUTOFF // 2)
    assert 2 * root**2 == CUTOFF
    # Early geometric sum. Moments of (8/9)^t, summed over t >= 1.
    m0, m1, m2 = 8, 72, 1224
    assert F(m1 + 2 * m0, 2) + F(2 * (m2 + 2 * m1), CUTOFF) < 45
    # For t >= CUTOFF/2, exp(-t/8) <= 3072/t^3 <= 1/(1000 t).
    assert 3072 * 1000 <= (CUTOFF // 2)**2
    bajaj = F(1, CUTOFF) + 2 * SURVIVAL_CAP / root
    kh_early = F(10 * (3 + 11) + 45, CUTOFF)
    kh_late = (4 * SURVIVAL_CAP + F(1, 1000)) * (1 + 11) / root
    return bajaj + kh_early + kh_late + F(2, CUTOFF)


def check_prefix(b, k):
    """Check every strict inequality, with no rounding to displayed decimals."""
    intervals = {}
    for t in range(2, CUTOFF + 1):
        # Difference of ever-loss probabilities L_K(t) - L_B(t).
        lo = b[t][0] - k[t][1]
        hi = b[t][1] - k[t][0]
        if 14 <= t < 320:
            lo, hi = -hi, -lo
        if lo <= 0:
            raise ArithmeticError(f"crossover inequality unproved at {t}")
        if t in (12, 14, 318, 320, CUTOFF):
            intervals[t] = {
                "higher_ever_probability": "bajaj" if 14 <= t < 320 else "kjos_hanssen",
                "absolute_difference": enclose((lo, hi), 15),
            }
    return intervals


def main():
    if not __debug__:
        raise RuntimeError("run the certificate with assertions enabled")
    b, a_b = compare(False, 2, CUTOFF)
    k, a_k = compare(True, 2, CUTOFF)
    b, k = b["random"], k["random"]
    assert b[0] == k[0] == b[1] == k[1] == (1, 1)
    checks = check_prefix(b, k)
    assert max(b[ANCHOR][1], k[ANCHOR][1]) < SURVIVAL_CAP
    # D_K - D_B = A_B - A_K. Use the worst compatible interval endpoints.
    diff = (a_b["random"][0] - a_k["random"][1],
            a_b["random"][1] - a_k["random"][0])
    assert diff[0] > GAP
    error = tail_error()
    assert error < F(1, 80) < GAP
    report = {
        "radius": 2, "start": "fair", "integer_scale": SCALE,
        "checked_every_turn_through": CUTOFF,
        "selected_finite_checks": checks,
        "survival_at_anchor": {
            "turns": ANCHOR, "bajaj": enclose(b[ANCHOR], 12),
            "kjos_hanssen": enclose(k[ANCHOR], 12),
        },
        "tail": {
            "even_turns_from": CUTOFF,
            "normalization": "divide probability difference by P(simple walk at 0)",
            "D_K_minus_D_B": enclose(diff, 12),
            "uniform_error_upper_bound": str(error),
            "normalized_gap_lower_bound": str(GAP - error),
            "odd_turns": "same cumulative loss as the preceding even turn",
        },
        "last_crossover": 320,
    }
    output = ROOT / "results" / "last_crossover.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Checked every turn through {CUTOFF}. Tail margin exceeds {GAP - error}.")


if __name__ == "__main__":
    main()
