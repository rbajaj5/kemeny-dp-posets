"""Reproduce the PolySatElim v0.3.0 audit for unanimous Kemeny ties.

No SAT dependency. Match the released list semantics even on repeated pivots.
The counters measure formula sizes and the paper's fuel, not elapsed time.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from itertools import combinations_with_replacement, islice, permutations, product
import json
from math import factorial
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import exact_kemeny_subset_dp, kendall_distance, unanimous_loss_counts


Clause = tuple[int, ...]  # Signed, one-based variable identifiers.
Formula = tuple[Clause, ...]
OUTPUT = ROOT / "results" / "polysat_audit.json"


def tie_cnf(k: int, *, implications_first: bool = False) -> Formula:
    """Two additions to two unanimous ballots, k adjacent comparisons.

    Each block reserves IDs for x, y, a, b. The last y is unused.
    Only the clause order changes in the control.
    """
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    chain, links = [], []
    for i in range(k):
        x, y, a, b = range(4 * i + 1, 4 * i + 5)
        left = (-(y - 4),) if i else ()
        right = (y,) if i + 1 < k else ()
        chain.append(left + (x,) + right)
        links.extend(((-x, a), (-x, b)))
    return tuple(links + chain if implications_first else chain + links)


def eliminate(cs: Formula, v: int) -> Formula:
    """PolySatElim.elimVar, partitioning once while preserving output order."""
    kept, pos, neg = [], [], []
    for c in cs:
        p, n = v in c, -v in c
        if not p and not n:
            kept.append(c)
        elif p != n:
            (pos if p else neg).append(tuple(a for a in c if abs(a) != v))
    # Both signs on the pivot exclude a parent. Complementary nonpivot
    # literals in a resolvent survive. Keep every copy, including empty ones.
    kept.extend(left + right for left in pos for right in neg)
    return tuple(kept)


def var_list(cs: Formula) -> tuple[int, ...]:
    return tuple(abs(lit) for c in cs for lit in c)


def sweep(cs: Formula):
    """Yield the input and each successive output in the original pool order."""
    yield cs
    for v in var_list(cs):
        cs = eliminate(cs, v)
        yield cs


def predicted_fuel(k: int) -> int:
    """Closed form for chain-first only, with all repeated pivots charged."""
    return (6 * k + 4) * 2**k + 15 * k**2 - 9 * k - 1


def measure(k: int, *, implications_first: bool = False) -> dict:
    cs = tie_cnf(k, implications_first=implications_first)
    order = var_list(cs)
    peak_m, peak_s, fuel = 0, 0, 0
    for t, state in enumerate(sweep(cs)):
        m, s = len(state), sum(map(len, state))
        peak_m, peak_s = max(peak_m, m), max(peak_s, s)
        if t < len(order):
            fuel += m + s + 1
        if not implications_first and t == 3 * k - 2:
            # The ordered product is a bijection, so comparing the whole
            # sequence detects omissions, duplicates and wrong literals.
            choices = [(4 * i + 3, 4 * i + 4) for i in range(k)]
            if m != 2**k or any(c != d for c, d in zip(state, product(*choices))):
                raise AssertionError(f"wrong projection at k={k}")
    if state != ():
        raise AssertionError("a common reversal should be possible")
    if implications_first:
        if fuel != 20 * k**2 + 9 * k - 8:
            raise AssertionError("unexpected control fuel")
        if (peak_m, peak_s) != (len(cs), len(order)):
            raise AssertionError("control grew")
    elif fuel != predicted_fuel(k):
        raise AssertionError(f"unexpected fuel at k={k}")
    return {"peak_clauses": peak_m, "peak_literals": peak_s, "sweep_fuel": fuel}


def profile_audit(m: int) -> dict:
    """Test every added pair, scoring each unordered profile just once."""
    s = tuple(range(m))
    menu = list(permutations(s))
    masks = []
    for ballot in menu:
        rank = {v: j for j, v in enumerate(ballot)}
        masks.append(sum(1 << i for i in range(m - 1) if rank[i] > rank[i + 1]))
    # Precompute the Boolean table of the actual projected clause list.
    cut = 3 * (m - 1) - 2
    projection = next(islice(sweep(tie_cnf(m - 1)), cut, None))
    table = {}
    for a, b in product(set(masks), repeat=2):
        true = {4 * i + j for i in range(m - 1)
                for j, mask in ((3, a), (4, b)) if mask & (1 << i)}
        table[a, b] = all(any(lit in true for lit in c) for c in projection)
        if table[a, b] != bool(a & b):
            raise AssertionError("projection disagrees with common descent")
    n = factorial(m)
    if len(table) != 4 ** (m - 1):
        raise AssertionError("missing adjacent patterns")
    paths = endpoints = profiles = 0
    for i, j in combinations_with_replacement(range(n), 2):
        u, v = menu[i], menu[j]
        solve = exact_kemeny_subset_dp((s, s, u, v))
        profiles += 1
        tie = table[masks[i], masks[j]]
        if (solve.optimum_cost != kendall_distance(s, u) + kendall_distance(s, v)
                or (solve.optimum_count > 1) != tie):
            raise AssertionError((m, u, v, solve))
        if tie:
            paths += 1 if i == j else 2
            endpoints += 1
    counts = unanimous_loss_counts(m, 2)
    if (counts.path_count, counts.endpoint_count) != (paths, endpoints):
        raise AssertionError((counts, paths, endpoints))
    return {**asdict(counts), "ordered_pairs": n * n, "profiles_solved": profiles,
            "adjacent_mask_pairs": len(table)}


def audit() -> dict:
    rows = []
    for k in (1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18):
        formula = tie_cnf(k)
        order = var_list(formula)
        rows.append({
            "k": k, "input_clauses": len(formula), "rounds": len(order),
            "max_input_occurrences": max(Counter(order).values()),
            "projection_after_round": 3 * k - 2, "projection_clauses": 2**k,
            "chain_first": measure(k),
            "implications_first": measure(k, implications_first=True),
        })
    return {
        "source": "https://doi.org/10.5281/zenodo.25848114",
        "version": "0.3.0",
        "method": "Python list replay, exact counts, no timing claims",
        "growth": rows,
        "subset_dp_checks": [profile_audit(m) for m in range(2, 7)],
        "recurrence_only": [asdict(unanimous_loss_counts(m, r))
                            for m, r in ((6, 3), (10, 2), (20, 5), (50, 10))],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with committed JSON")
    args = parser.parse_args()
    result = audit()
    if args.check:
        if json.loads(OUTPUT.read_text(encoding="utf-8")) != result:
            raise SystemExit("audit differs from committed results")
        print("Matched", OUTPUT)
    else:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print("Wrote", OUTPUT)
