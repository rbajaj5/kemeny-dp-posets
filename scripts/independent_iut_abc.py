"""Audit results/iut_abc.json without importing the generator or the solver.

Run with python -I -S. Only small inputs are intended for the exhaustive checks.
"""

from fractions import Fraction
from itertools import combinations, permutations, product
import json
from math import gcd, prod
from pathlib import Path

REPORT = Path(__file__).resolve().parents[1] / "results" / "iut_abc.json"
ORDERS = tuple(map("".join, permutations("ABC")))


def mask(order):
    # Fix coordinates AB, AC, BC. Kendall distance is Hamming distance.
    return sum(1 << i for i, (a, b) in enumerate(combinations("ABC", 2))
               if order.index(a) < order.index(b))


DIST = {s: {t: (mask(s) ^ mask(t)).bit_count() for t in ORDERS} for s in ORDERS}


def check(actual, expected, label):
    # Python equates 1 and True, even in nested containers.
    if type(actual) is not type(expected) or actual != expected:
        raise ValueError(f"{label}: got {actual!r}, expected {expected!r}")
    if isinstance(expected, dict):
        for key in expected:
            check(actual[key], expected[key], f"{label}.{key}")
    elif isinstance(expected, list):
        for i, value in enumerate(expected):
            check(actual[i], value, f"{label}[{i}]")


def scores(counts):
    return {s: sum(n * DIST[s][t] for t, n in counts.items()) for s in ORDERS}


def optimum(cost):
    best = min(cost.values())
    return [s for s in ORDERS if cost[s] == best]


def verify_certificate(cert, votes):
    """Enumerate every shorter sequence and every first loss at minimum depth."""
    cost = scores({s: votes.count(s) for s in ORDERS})
    winners = optimum(cost)
    check(len(winners), 1, "fixture must start with a unique winner")
    incumbent = winners[0]
    for depth in range(1, len(votes) + 1):
        paths = []
        for path in product(ORDERS, repeat=depth):
            after = {s: v + sum(DIST[s][t] for t in path) for s, v in cost.items()}
            if optimum(after) != winners:
                paths.append(path)
        if paths:
            break
    if not paths:
        raise ValueError("no loss found")
    witness = cert["witness"]
    check((witness,) * depth in paths, True, "witness path")
    check(cost[witness] - cost[incumbent] <= depth * DIST[witness][incumbent],
          True, "witness catches incumbent")
    check(cert, dict(ballots=votes, costs=cost, optima=winners, cost=min(cost.values()),
                     radius=depth, witness=witness), "certificate")
    return len(paths), len({tuple(sorted(path)) for path in paths})


def primes(limit):
    sieve = [False, False] + [True] * (limit - 1)
    for p in range(2, limit + 1):
        if sieve[p]:
            yield p
            for i in range(p*p, limit + 1, p):
                sieve[i] = False


def valuation(n, p):
    power, e = p, 0
    while n % power == 0:
        power *= p
        e += 1
    return e


def order(values):
    check(len(set(values)), 3, "strict scores")
    return "".join(s for _, s in sorted(zip(values, "ABC"), reverse=True))


def floor_log(n):
    # Independent of int.bit_length(), including for n = 1 and powers of two.
    power, exponent = 1, 0
    while 2 * power <= n:
        power *= 2
        exponent += 1
    return exponent


def crossing(cost):
    """One minus the first integer shift at which CAB alone wins.

    Negative shifts add BAC, whose distances complement those of CAB.
    """
    return 1 - max((cost["CAB"] - cost[s]) // DIST[s]["CAB"] + 1
                   for s in ORDERS if s != "CAB")


def verify_sizes(rows, c, radicals):
    check([r["k"] for r in rows], [1, 4, 16], "precisions")
    ra, rb, rc = radicals
    for row in rows:
        k = row["k"]
        x, y, z = (floor_log(n**k) for n in (ra, rb, c // rc))
        cost = scores({"ABC": x, "BCA": y, "CAB": z})
        height = crossing(cost)
        # The corrected quantity also has a direct pairwise interpretation.
        excess = max(0, z - x - y)
        check(max(0, height - min(x, y)), excess, "correction")
        check(row, dict(k=k, counts_ABC_BCA_CAB=[x, y, z], height_CAB=height,
                        radius_CAB=max(0, height),
                        corrected_radius_over_k=str(Fraction(excess, k))), "sizes")
        ratio = max(1, Fraction(c, prod(radicals))) ** k
        check(Fraction(2)**(excess-2) < ratio < Fraction(2)**(excess+1),
              True, "clipped rounding interval")


def check_report(data):
    check(set(data), {"synthetic_scalar_model", "primitive_sums"}, "sections")
    scalar = data["synthetic_scalar_model"]
    check([row["D"] for row in scalar], [21, 22, 23], "inputs")
    for row in scalar:
        d = row["D"]
        terms = [d-12, 2*d-48, 3*d-108]
        verify_certificate(row["certificate"], [order((0, t, -12)) for t in terms])
        check(row, dict(D=d, Q=12, ell=7, terms=terms, mean=str(Fraction(sum(terms), 3)),
                        mean_at_least_minus_Q=sum(terms) >= -36,
                        certificate=row["certificate"]), "scalar case")

    sums = data["primitive_sums"]
    check([r["triple"] for r in sums], [[230, 13, 243], [58880, 169, 59049]], "inputs")
    for row in sums:
        a, b, c = row["triple"]
        check((a+b, gcd(a, b)), (c, 1), "primitive sum")
        support = [p for p in primes(c) if a*b*c % p == 0]
        radical = prod(support)
        radicals = [prod(p for p in support if t % p == 0) for t in (a, b, c)]
        labels = []
        for p in support:
            u, v, w = (valuation(t, p) for t in (a, b, c))
            vector = [u-v, v-w, w-u]
            labels.append(dict(p=p, scores=vector, ballot=order(vector)))
        paths, ends = verify_certificate(row["certificate"], [r["ballot"] for r in labels])
        verify_sizes(row["sizes"], c, radicals)
        check(row, dict(triple=[a, b, c], primes=labels, radical=radical,
                        c_pow_5=c**5, radical_pow_6=radical**6,
                        unit_constant_holds=c**5 <= radical**6,
                        certificate=row["certificate"], addition_paths=paths,
                        endpoints=ends, sizes=row["sizes"]), "prime case")


def check_scalar(limit=1000):
    checked = 0
    for ell in primes(2*limit + 1):
        if ell < 7:
            continue
        n = (ell-1)//2
        h = 2*n//3
        # Clear denominators in T + offset/24 and evaluate every term directly.
        q = 24*(n+1)
        reference = None
        for offset in (-1, 0, 1):
            d = 8*ell*(n+1) - 48 + offset*(n+1)
            terms = [j*(d-j*q) for j in range(1, n+1)]
            values = terms + [0, -q]
            check(len(set(values)), n+2, "strict full order")
            labels = sorted(range(n+2), key=values.__getitem__)
            if reference is None:
                reference = labels
            check(labels, reference, "fixed full order")
            check(48*(sum(terms)+n*q), offset*n*q*(n+1), "mean displacement")
            ballots = [order((0, t, -q)) for t in terms]
            cost = scores({s: ballots.count(s) for s in ORDERS})
            best = "ABC" if n == 3 else "BAC"
            check(optimum(cost), [best], "scalar winner")
            check(cost[best], 2*(n-h), "scalar cost")
            gap = min(Fraction(cost[s]-cost[best], DIST[s][best])
                      for s in ORDERS if s != best)
            check(gap, Fraction(2*h-n), "scalar minimum normalized gap")
            checked += 1
    return checked


def check_lifts(limit=250, max_power=16):
    """Strip old prime support by gcd, without factoring powers or using LTE."""
    checked = same = 0
    for c in range(2, limit+1):
        for b in range(1, c):
            if gcd(b, c) != 1:
                continue
            old = (c-b)*b*c
            for m in range(2, max_power+1):
                rest = c**m - b**m
                while (common := gcd(old, rest)) > 1:
                    rest //= common
                check(rest == 1, m == 2 and (b+c) & (b+c-1) == 0, (b, c, m))
                checked += 1
                same += rest == 1
    return checked, same


def check_heights(limit=4):
    checked = 0
    for counts in product(range(limit+1), repeat=6):
        cost = scores(dict(zip(ORDERS, counts)))
        a, b, c, d, e, f = counts
        x, y, z = a-f, d-b, e-c
        height = z - max(x, y, abs(x-y))
        # Test the transition on both sides, including negative heights.
        for shift, outcome in ((-height, False), (1-height, True)):
            vote = "CAB" if shift >= 0 else "BAC"
            after = {s: v + abs(shift)*DIST[s][vote] for s, v in cost.items()}
            winners = optimum(after)
            check("CAB" in winners, True, (counts, shift))
            check(winners == ["CAB"], outcome, (counts, shift))
        checked += 1
    return checked


if __name__ == "__main__":
    check_report(json.loads(REPORT.read_text(encoding="utf-8")))
    print("Verified scalar and arithmetic certificates, paths and sizes")
    print("Scalar inputs:", check_scalar())
    print("Power lifts (total, unchanged):", check_lifts())
    print("Six-order profiles:", check_heights())
