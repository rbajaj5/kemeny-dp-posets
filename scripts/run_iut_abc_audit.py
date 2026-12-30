"""Reproduce the examples in notes/IUT_ABC.md using exact arithmetic."""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from math import gcd, prod
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import (
    KemenyAnalyzer, RankingSpace, SensitivityAnalyzer,
    exact_kemeny_stability_subset_dp,
)
from kemeny_dp.core import Ranking

OUTPUT = ROOT / "results" / "iut_abc.json"
SPACE = RankingSpace.create(3)
GAME = KemenyAnalyzer(SPACE)
ANALYZER = SensitivityAnalyzer(GAME)
ABC, BCA, CAB = (0, 1, 2), (1, 2, 0), (2, 0, 1)


def rank(scores: tuple[int, int, int]) -> Ranking:
    """A strict descending order. Refuse to break ties implicitly."""
    if len(scores) != 3 or len(set(scores)) != 3:
        raise ValueError("the three scores must be distinct")
    return tuple(sorted(range(3), key=scores.__getitem__, reverse=True))


def certificate(ballots: list[Ranking]) -> dict:
    profile = SPACE.profile_from_ballots(ballots)
    cert = exact_kemeny_stability_subset_dp(ballots)
    optima = GAME.optima(profile)
    return {
        "ballots": [SPACE.ranking_label(v) for v in ballots],
        "costs": dict(zip(map(SPACE.ranking_label, SPACE.rankings), GAME.scores(profile))),
        "optima": [SPACE.ranking_label(v) for v in optima],
        "cost": cert.solution.optimum_cost,
        "radius": cert.uniqueness_radius,
        "witness": SPACE.ranking_label(cert.destabilizing_ranking) if len(optima) == 1 else None,
    }


def scalar_case(d: int) -> dict:
    """Evaluate synthetic scalar inputs at ell=7."""
    q = 12
    terms = [j * d - j * j * q for j in (1, 2, 3)]
    mean = Fraction(sum(terms), len(terms))
    return {
        "D": d, "Q": q, "ell": 7, "terms": terms, "mean": str(mean),
        "mean_at_least_minus_Q": mean >= -q,
        "certificate": certificate([rank((0, t, -q)) for t in terms]),
    }


def factors(n: int) -> dict[int, int]:
    """Trial division for the small positive integers in the audit."""
    if type(n) is not int or n < 1:
        raise ValueError("expected a positive integer")
    result = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            result[p] = result.get(p, 0) + 1
            n //= p
        p += 1 if p == 2 else 2
    if n > 1:
        result[n] = 1
    return result


def validate_sum(a: int, b: int, c: int) -> None:
    if any(type(n) is not int for n in (a, b, c)):
        raise ValueError("expected integer summands and sum")
    if min(a, b) <= 0 or a + b != c or gcd(a, b) != 1:
        raise ValueError("expected a primitive positive sum")


def prime_scores(a: int, b: int, c: int) -> dict[int, tuple[int, int, int]]:
    """Return v_p(a/b), v_p(b/c), v_p(c/a) for every p dividing abc."""
    validate_sum(a, b, c)
    fs = [factors(n) for n in (a, b, c)]
    scores = {}
    for p in sorted(set().union(*fs)):
        u, v, w = (f.get(p, 0) for f in fs)
        scores[p] = (u - v, v - w, w - u)
    return scores


def size_case(a: int, b: int, c: int, k: int) -> dict:
    """Use compact profile counts even when the precision k is large."""
    validate_sum(a, b, c)
    if type(k) is not int or k < 1:
        raise ValueError("expected positive precision")
    ra, rb, rc = (prod(factors(n)) for n in (a, b, c))
    x, y, z = ((n**k).bit_length() - 1 for n in (ra, rb, c // rc))
    counts = {ABC: x, BCA: y, CAB: z}
    profile = tuple(counts.get(v, 0) for v in SPACE.rankings)
    height = ANALYZER.incumbent_height(profile, CAB)
    radius = max(0, height)
    return {
        "k": k, "counts_ABC_BCA_CAB": [x, y, z],
        "height_CAB": height, "radius_CAB": radius,
        "corrected_radius_over_k": str(Fraction(max(0, radius - min(x, y)), k)),
    }


def arithmetic_case(a: int, b: int, c: int) -> dict:
    scores = prime_scores(a, b, c)
    votes = [rank(s) for s in scores.values()]
    radical = prod(scores)
    cert = certificate(votes)
    # A first loss of uniqueness requires an initially unique optimum.
    graph = None
    if len(cert["optima"]) == 1:
        graph = ANALYZER.shortest_loss_paths(
            SPACE.profile_from_ballots(votes), additions_only=True
        )
    return {
        "triple": [a, b, c],
        "primes": [
            {"p": p, "scores": list(s), "ballot": SPACE.ranking_label(rank(s))}
            for p, s in scores.items()
        ],
        "radical": radical, "c_pow_5": c**5, "radical_pow_6": radical**6,
        "unit_constant_holds": c**5 <= radical**6,
        "certificate": cert,
        "addition_paths": graph.path_count if graph is not None else None,
        "endpoints": len(graph.endpoints) if graph is not None else None,
        "sizes": [size_case(a, b, c, k) for k in (1, 4, 16)],
    }


def report() -> dict:
    return {
        "synthetic_scalar_model": [scalar_case(d) for d in (21, 22, 23)],
        "primitive_sums": [arithmetic_case(230, 13, 243), arithmetic_case(58880, 169, 59049)],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without rewriting")
    args = parser.parse_args()
    data = json.dumps(report(), indent=2) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != data:
            raise SystemExit("results/iut_abc.json differs from the recomputed examples")
        print("Verified results/iut_abc.json")
    else:
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_text(data, encoding="utf-8")
        print("Wrote results/iut_abc.json")


if __name__ == "__main__":
    main()
