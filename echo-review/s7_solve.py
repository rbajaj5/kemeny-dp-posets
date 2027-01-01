"""Produce the complete one-extra-type census and lower certificates on stdout.

Python 3.10+, standard library only. Fixed to the six baseline ballots for ABCDEFG.
The run fails if any disjoint-family bound cannot be attained by a profile.
"""
import csv
from itertools import combinations, permutations
import sys

S = "ABCDEFG"
W = "GFEDCAB GFEDBCA GFECDBA GFDECBA GEFDCBA FGEDCBA".split()
PAIRS = list(combinations(S, 2))
BITS = [1 << PAIRS.index(p) for p in zip(S, S[1:])]
SINGLES = [1 << i for i in range(6)]
ALL = 63
# A disjoint family either skips the lowest bit, or uses exactly one set containing it.
GROUPS = [[j for j in range(1, mask + 1) if j & mask == j and j & (mask & -mask)]
          for mask in range(64)]


def inverted(v):
    pos = {a: i for i, a in enumerate(v)}
    return sum(1 << i for i, (a, b) in enumerate(PAIRS) if pos[a] > pos[b])


def cuts(bits):
    return sum(1 << i for i, pair in enumerate(BITS) if bits & pair)


RIVALS = []
for perm in permutations(S):
    name = "".join(perm)
    if name != S:
        bits = inverted(name)
        RIVALS.append((bits, cuts(bits), bits.bit_count(), name))


def constraints(v):
    """Rows with the same cuts and v-credit differ only in right-hand side."""
    keep = {}
    agreements = ~inverted(v)
    for bits, mask, d, rival in RIVALS:
        key = (mask, (bits & agreements).bit_count())
        q = 1 + d // 2
        if key not in keep or q > keep[key][0]:
            keep[key] = q, rival
    return [(mask, k, q, rival) for (mask, k), (q, rival) in keep.items()]


def pack(rows, z):
    """Return a lower bound on B, a set of disjoint rival rows and all demands."""
    rhs = [0] * 64
    label = [None] * 64
    for mask, k, q, rival in rows:
        need = q - z * k
        if need > rhs[mask]:
            rhs[mask], label[mask] = need, (rival, q, k)

    value, choice = [0] * 64, [0] * 64
    for mask in range(1, 64):
        value[mask] = value[mask & (mask - 1)]
        for j in GROUPS[mask]:
            score = rhs[j] + value[mask ^ j]
            if score > value[mask]:
                value[mask], choice[mask] = score, j
    selected = []
    mask = ALL
    while mask:
        j = choice[mask]
        if j:
            selected.append(label[j])
            mask ^= j
        else:
            mask &= mask - 1
    Q = sum(q for _, q, k in selected)
    K = sum(k for _, q, k in selected)
    line = (Q, 1 - K, " ".join(t for t, q, k in selected))
    return value[ALL] + z, rhs, line


def splits(total, slots):
    if slots == 1:
        yield (total,)
    else:
        for u in range(total + 1):
            for tail in splits(total - u, slots - 1):
                yield (u,) + tail


def sums(x):
    out = [0] * 64
    for mask in range(1, 64):
        out[mask] = out[mask & (mask - 1)] + x[(mask & -mask).bit_length() - 1]
    return out


def certificate(B, lines):
    """Each selection implies B >= intercept + slope*z, for every z."""
    for a, slope, group in lines:
        if min(a, a + slope * (B - 1)) >= B:
            return group, ""
    # The two sets may use the same cut across groups, never within one group.
    for a, slope, group in lines:
        if slope >= 0:
            continue
        for b, other, second in lines:
            if other == 1 and a + slope * (B - b - 1) >= B:
                return group, second
    raise ValueError("No certificate with at most two families")


def solve(v):
    rows = constraints(v)
    # A rival has at most 21 inversions. Beyond z=11 all positive-credit
    # demands vanish, so larger z cannot improve the minimum.
    bounds = [pack(rows, z) for z in range(12)]
    B = min(item[0] for item in bounds)
    families = certificate(B, [item[2] for item in bounds])
    for z, (bound, rhs, _) in enumerate(bounds):
        if bound != B:
            continue
        floor = tuple(rhs[j] for j in SINGLES)
        for added in splits(B - z - sum(floor), 6):
            x = tuple(a + b for a, b in zip(floor, added))
            credits = sums(x)
            if all(c >= r for c, r in zip(credits, rhs)):
                return x, z, families
    raise ValueError(f"Unattained lower bound for {v}")


def score(x, z, v):
    """Recover the minimum gap, first minimizing rival and multiplicity."""
    credits = sums(x)
    agreements = ~inverted(v)
    target_cost = 20 * sum(x) + z * inverted(v).bit_count()
    best, first, count = None, None, 0
    for bits, mask, d, rival in RIVALS:
        gap = 2 * (credits[mask] + z * (bits & agreements).bit_count()) - d
        if best is None or gap < best:
            best, first, count = gap, rival, 1
        elif gap == best:
            count += 1
    if best <= 0:
        raise ValueError(f"Non-winning witness for {v}")
    return target_cost, best, first, count


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("v n x1 x2 x3 x4 x5 x6 xv target_count target_cost gap rival nearest_count lower1 lower2".split())
    for _, _, _, v in RIVALS:
        if v in W or v == S[::-1]:
            continue
        x, z, groups = solve(v)
        B = sum(x) + z
        out.writerow([v, 2 * B - 1, *x, z, B - 1, *score(x, z, v), *groups])


if __name__ == "__main__":
    main()
