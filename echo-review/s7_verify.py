"""Check all 5,032 rows with integer arithmetic, without importing either solver."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from itertools import permutations
from pathlib import Path

from s7_oracle import closest, TARGET as S

W = "GFEDCAB GFEDBCA GFECDBA GFDECBA GEFDCBA FGEDCBA".split()
DOMAINS = {"".join(p) for p in permutations(S)} - set(W) - {S, S[::-1]}
COUNTS = "x1 x2 x3 x4 x5 x6 xv".split()
HEAD = ["v", "n", *COUNTS, "target_count", "target_cost", "gap", "rival"]
FIELDS = HEAD + ["nearest_count", "lower1", "lower2"]
HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def distance(order, ballot):
    """Number of adjacent swaps needed to pull each letter into place."""
    remaining = list(ballot)
    total = 0
    for a in order:
        i = remaining.index(a)
        total += i
        remaining.pop(i)
    return total


@lru_cache(maxsize=None)
def target_distance(t):
    return distance(t, S)


@lru_cache(maxsize=None)
def support(t):
    require("".join(sorted(t)) == S and t != S, "Invalid lower-bound rival")
    d = target_distance(t)
    coefficients = [distance(t, w) + d - target_distance(w) for w in W]
    require(set(coefficients) <= {0, 2} and 2 in coefficients, "Bad baseline column")
    return {i for i, c in enumerate(coefficients) if c == 2}


def inequality(v, group):
    """Aggregate strict gap inequalities. Each W count can enter at most once."""
    rivals = group.split()
    require(1 <= len(rivals) <= 6, "Empty or oversized rival family")
    used = set()
    intercept, slope = 0, 1
    for t in rivals:
        cuts = support(t)
        require(used.isdisjoint(cuts), "Repeated cut in a lower-bound family")
        used.update(cuts)
        d = target_distance(t)
        doubled = distance(t, v) + d - target_distance(v)
        require(doubled >= 0 and doubled % 2 == 0, "Invalid extra coefficient")
        intercept += d // 2 + 1
        slope -= doubled // 2
    return intercept, slope


def verify_row(row, lower=True):
    v = row["v"]
    require(v in DOMAINS, "Ineligible extra type")
    x = [int(row[k]) for k in COUNTS]
    B = sum(x)
    require(min(x) >= 0 and 1 <= B <= 34, "Invalid multiplicities")
    require(int(row["n"]) == 2 * B - 1 and int(row["target_count"]) == B - 1,
            "Inconsistent size or deficit")
    profile = dict(zip(W + [v], x))
    profile[S] = B - 1
    cost, second, rival, ties = closest(profile)
    require(cost < second, "Not a unique win")
    require((cost, second - cost, rival) ==
            (int(row["target_cost"]), int(row["gap"]), row["rival"]),
            "Cost, gap or first rival mismatch")
    if lower:
        require(ties == int(row["nearest_count"]), "Rival multiplicity mismatch")
        lines = [inequality(v, row["lower1"])]
        if row["lower2"]:
            lines.append(inequality(v, row["lower2"]))
        # A smaller panel has non-target mass < B and some extra count z < B.
        for z in range(B):
            require(max(a + m * z for a, m in lines) >= B,
                    f"Lower certificate leaves z={z} open")
    return 2 * B - 1


def certify(rows, lower=True):
    values = {}
    for row in rows:
        v = row["v"]
        require(v not in values, f"Duplicate extra type {v}")
        try:
            values[v] = verify_row(row, lower)
        except (ValueError, KeyError, TypeError) as e:
            raise ValueError(f"{v}: {e}") from e
    require(set(values) == DOMAINS and len(values) == 5032, "Incomplete census")
    # Reversing both the ranking and alphabet leaves the target unchanged.
    for v, n in values.items():
        mirror = v[::-1].translate(str.maketrans(S, S[::-1]))
        require(values[mirror] == n, "Reflection mismatch")
    return values


def read_rows(path, fields):
    with path.open(encoding="utf-8", newline="") as f:
        data = csv.DictReader(f)
        require(data.fieldnames == fields, "Unexpected CSV header")
        rows = list(data)
    require(all(None not in r and None not in r.values() for r in rows), "Malformed CSV row")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", nargs="?", type=Path, default=HERE / "s7_certificates.csv")
    p.add_argument("--compare", type=Path, help="CSV from s7_independent.cpp")
    args = p.parse_args()
    rows = read_rows(args.csv, FIELDS)
    values = certify(rows)
    freq = Counter(values.values())
    print(f"PASS | {len(values)} unique domains | DP costs, ties, lower bounds and reflection")
    print("Lower certificate family counts", dict(sorted(Counter(1 + bool(r["lower2"]) for r in rows).items())))
    print("n,domains")
    for n, count in sorted(freq.items()):
        print(f"{n},{count}")
    print("Missing odd sizes from 3 through 59", sorted(set(range(3, 60, 2)) - set(freq)))
    if args.compare:
        other = certify(read_rows(args.compare, HEAD), lower=False)
        require(values == other, "Independent minima disagree")
        print(f"PASS | {len(values)} C++ witnesses verified and minima agree by extra ranking")


if __name__ == "__main__":
    main()
