"""Certify one fair-start turn with greater Bajaj loss for each radius 2 to 255."""

from fractions import Fraction
from pathlib import Path
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root / "src"), str(root)]

from scripts.run_first_passage import enclose, hit_rows

SCALE = 10**36


def loss_bounds(kh: bool, radius: int, turns: int) -> tuple[Fraction, Fraction]:
    """Average the two starting assignments, allowing all discarded paths to hit."""
    lower = missing = 0
    for sign in (-1, 1):
        hits, discarded, _ = hit_rows(kh, sign, radius, turns, SCALE)
        lower += sum(hits)
        missing += discarded[-1]
    return Fraction(lower, 2 * SCALE), Fraction(lower + missing, 2 * SCALE)


def witness(radius: int) -> tuple[Fraction, int]:
    """Return a certified lower bound for L_B / L_K - 1 and its horizon."""
    turns = radius + 12 if radius <= 4 else 3 * radius
    b, _ = loss_bounds(False, radius, turns)
    _, k = loss_bounds(True, radius, turns)
    if b <= k:
        raise ArithmeticError(f"inconclusive witness at radius {radius}, turn {turns}")
    return b / k - 1, turns


def main() -> None:
    (margin, turns), radius = min((witness(r), r) for r in range(2, 256))
    lower = enclose((margin, margin), 12)[0]
    print(f"Checked radii 2 through 255 at integer scale {SCALE}.")
    print(f"Minimum certified L_B / L_K - 1 at radius {radius}, turn {turns}")
    print(f"{margin} >= {lower}")


if __name__ == "__main__":
    main()
