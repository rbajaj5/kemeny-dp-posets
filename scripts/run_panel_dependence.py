"""Exact resampling and dependence checks, with an optional NumPy simulation."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import comb, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import exact_kemeny_stability_subset_dp_counts
from kemeny_dp.majority import majority_certificate
from kemeny_dp.panel_bounds import tail_bounds


ABC, BAC, CAB = (0, 1, 2), (1, 0, 2), (2, 0, 1)
TYPES = (ABC, BAC, CAB)
BLOCKS = ((ABC, CAB, CAB), (BAC, CAB, CAB), (ABC, CAB, CAB))


def label(ranking):
    return "".join("ABC"[x] for x in ranking)


def iid_profiles(weights=(2, 1, 6)):
    """All count vectors of nine independent draws in ABC, BAC, CAB order."""
    u, v, w = weights
    for a in range(10):
        for b in range(10 - a):
            c = 9 - a - b
            ways = comb(9, a) * comb(9 - a, b) * u**a * v**b * w**c
            yield (a, b, c), Fraction(ways, sum(weights)**9)


def block_profiles():
    """Resample three whole rows with replacement. Keep duplicate rows."""
    for rows in product(BLOCKS, repeat=3):
        counts = Counter(v for row in rows for v in row)
        yield tuple(counts[t] for t in TYPES), Fraction(1, 27)


def outcome(counts):
    cert = exact_kemeny_stability_subset_dp_counts(dict(zip(TYPES, counts)))
    winner = cert.solution.selected_ranking
    if cert.solution.optimum_count != 1 or (winner == CAB) != (counts[2] >= 5):
        raise AssertionError("unexpected winner or tie")
    if winner == CAB and cert.uniqueness_radius != 2 * counts[2] - 9:
        raise AssertionError("unexpected target radius")
    return label(winner), cert.uniqueness_radius


def distribution(profiles):
    law = Counter()
    for counts, probability in profiles:
        law[outcome(counts)] += probability
    if sum(law.values()) != 1:
        raise AssertionError("distribution lost mass")
    return law


def summarize(law):
    return {
        winner: {
            "probability": str(sum(w for (s, _), w in law.items() if s == winner)),
            "joint_mass_by_radius": {
                str(r): str(w) for (s, r), w in sorted(law.items()) if s == winner
            },
        }
        for winner in sorted({s for s, _ in law})
    }


def exact_results():
    pair = majority_certificate(CAB, TYPES).reversed_pair
    if pair is None:
        raise AssertionError("expected a shared reversal")
    intervals = {}
    for k in range(1, 10):
        endpoints = tail_bounds(9, k, Fraction(2, 3), 5)
        intervals[str(k)] = [
            {
                "probability": str(b.probability),
                "count_law": {str(x): str(q) for x, q in enumerate(b.mass) if q},
            }
            for b in endpoints
        ]
    return {
        "blocks": [[label(t) for t in row] for row in BLOCKS],
        "shared_reversed_pair_in_target_order": label(pair),
        "iid": summarize(distribution(iid_profiles())),
        "iid_collapsed_duplicate_column": summarize(distribution(iid_profiles((2, 1, 3)))),
        "whole_blocks": summarize(distribution(block_profiles())),
        "CAB_probability_bounds_by_independence_order": intervals,
    }


def simulate():
    """Generate aggregate profile counts only. No calls to any model or service."""
    import numpy as np

    algorithms = (np.random.PCG64DXSM, np.random.Philox, np.random.SFC64, np.random.MT19937)
    seed = 20261230
    batch_size, batches = 10**8, 25_000
    total = batch_size * batches * len(algorithms)
    # Leave the largest cell last to absorb floating-point normalization error.
    cells = sorted(iid_profiles(), key=lambda entry: entry[1])
    probabilities = [float(mass) for _, mass in cells]
    profiles = [outcome(counts) for counts, _ in cells]
    winners, records, joint = Counter(), [], Counter()
    seeds = np.random.SeedSequence(seed).spawn(len(algorithms))
    for bitgen, child in zip(algorithms, seeds):
        rng = np.random.Generator(bitgen(child))
        histogram = np.zeros(len(cells), dtype=np.int64)
        for start in range(0, batches, 1000):
            size = min(1000, batches - start)
            draws = rng.multinomial(batch_size, probabilities, size=size)
            histogram += draws.sum(axis=0, dtype=np.int64)
        local = Counter()
        for (winner, radius), count in zip(profiles, histogram.tolist()):
            local[winner] += count
            joint[winner, radius] += count
        if sum(local.values()) != batch_size * batches:
            raise AssertionError("incorrect panel count")
        winners.update(local)
        records.append({
            "generator": bitgen.__name__, "spawn_key": child.spawn_key,
            "winners": dict(local),
        })

    cert = exact_kemeny_stability_subset_dp_counts({t: winners[label(t)] for t in TYPES})
    exact = distribution(iid_profiles())
    expected = float(sum(p for (w, _), p in exact.items() if w == "CAB"))
    return {
        "method": "multinomial histograms of iid nine-ballot panels",
        "numpy": np.__version__, "seed": seed, "batch_size": batch_size,
        "batches_per_generator": batches, "panels": total, "streams": records,
        "winners": dict(winners),
        "counts_by_winner_and_radius": {
            w: {str(r): v for (s, r), v in sorted(joint.items()) if s == w}
            for w in winners
        },
        "CAB_standardized_error": (winners["CAB"] - total * expected)
        / sqrt(total * expected * (1 - expected)),
        "kemeny_of_panel_winners": {
            "order": label(cert.solution.selected_ranking),
            "cost": cert.solution.optimum_cost,
            "optimum_count": cert.solution.optimum_count,
            "radius": cert.uniqueness_radius,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate", action="store_true", help="also sample 10^13 panels (NumPy)")
    args = parser.parse_args()
    reports = {"panel_dependence": exact_results()}
    if args.simulate:
        reports["panel_simulation"] = simulate()
    for name, result in reports.items():
        path = ROOT / "results" / (name + ".json")
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
