"""A small standalone check for the upper end of the S7 spectrum.

No census file, optimization software or imports from the other checkers.
Test explicit profiles against all 5,039 rivals using pairwise vote counts.
"""
from collections import Counter
from itertools import combinations, permutations, product

S = "ABCDEFG"
W = "GFEDCAB GFEDBCA GFECDBA GFDECBA GEFDCBA FGEDCBA".split()
Q = [4, 6, 7, 7, 6, 4]
PAIRS = tuple(a + b for a, b in combinations(S, 2))
ADJ = tuple(S[i:i + 2] for i in range(6))
RIVALS = ["".join(p) for p in permutations(S) if "".join(p) != S]
ROT = [S[i:] + S[:i] for i in range(1, 7)]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def agree(v):
    return frozenset(a + b for a, b in PAIRS if v.index(a) < v.index(b))


A = {v: agree(v) for v in RIVALS}
ORDER = {p: v for v, p in A.items()}
INV = {v: set(PAIRS) - a for v, a in A.items()}
D = [{v for v in W if A[v] & INV[t]} for t in ROT]


def winner(panel, limit, *extras):
    """Non-target counts only. Compute weighted pairwise penalties directly."""
    check(set(panel) <= set(W) | set(extras), "Ineligible ballot in boundary panel")
    B = sum(panel.values())
    check(1 <= B <= limit and min(panel.values()) >= 0, "Bad profile size")
    ballots = {**panel, S: B - 1}
    penalty = {p: 0 for p in PAIRS + tuple(p[::-1] for p in PAIRS)}
    for v, n in ballots.items():
        for a, b in combinations(v, 2):
            penalty[b + a] += n
    def cost(t):
        return sum(penalty[a + b] for a, b in combinations(t, 2))
    target = cost(S)
    check(all(cost(t) > target for t in RIVALS), f"Non-winning panel {panel}")
    return B


def reflect(p):
    return p[::-1].translate(str.maketrans(S, S[::-1]))


def construction(v, overrides, z):
    counts = dict(zip(W, Q))
    for i, n in overrides.items():
        counts[W[i - 1]] = n
    return {**counts, v: z}


def double(v):
    # Either two separate adjacent pairs, or a length-two pair plus one adjacent pair.
    adj = [i for i, p in enumerate(ADJ, 1) if p in A[v]]
    if len(adj) == 2:
        i, j = adj
        return construction(v, {i: 0, j: 0}, max(Q[i - 1], Q[j - 1]))
    for i, z in enumerate([3, 4, 5, 4, 3], 1):
        pattern = {ADJ[i - 1], S[i - 1] + S[i + 1]}
        if A[v] == pattern:
            return construction(v, {i: 0, i + 1: Q[i] - z}, z)
        if A[reflect(v)] == pattern:
            return {reflect(u): n for u, n in double(reflect(v)).items()}
    raise ValueError(v)


def triple(v, small):
    for u, profile in small.items():
        if A[u] <= A[v]:
            return {v if t == u else t: n for t, n in profile.items()}
    # The residual cases up to reflection. Only an upper bound is needed.
    for w in (v, reflect(v)):
        p = A[w]
        if p == {"AB", "DE", "FG"}:
            panel = construction(w, {1: 0, 4: 0, 6: 0}, 7)
        elif {"AB", "AC"} <= p and len(p & set(ADJ[3:])) == 1:
            i = ADJ.index(next(iter(p & set(ADJ[3:])))) + 1
            panel = construction(w, {1: 0, 2: 3, i: 0}, Q[i - 1])
        elif p == {"AB", "AD", "CD"}:
            panel = construction(w, {1: 0, 2: 5, 3: 0}, 6)
        elif p == {"AB", "AC", "AD"}:
            panel = construction(w, {1: 0, 2: 3, 3: 5}, 3)
        else:
            continue
        return panel if w == v else {reflect(t): n for t, n in panel.items()}
    raise ValueError(v)


def pair(left, right, i, j):
    # Rotation supports {1,i} and {6,j}. The enhanced types touch AC or EG.
    x = [0, 6, 7, 7, 6, 0]
    if i == j:
        x[i - 1] = 0
        a, b = (3 if i == 2 else 4), (3 if j == 5 else 4)
    else:
        x[i - 1], x[j - 1] = (3 if i == 2 else 0), (3 if j == 5 else 0)
        a, b = (3 if i == 2 else Q[i - 1]), (3 if j == 5 else Q[j - 1])
    return {**dict(zip(W, x)), left: a, right: b}


def main():
    check(len(RIVALS) == len(ORDER) == 5039, "Ranking inventory")
    check(ORDER[frozenset()] == S[::-1], "Reverse ranking")
    check([ORDER[frozenset([p])] for p in ADJ] == W, "Single agreements")
    check(sum(len(a) == 1 for a in A.values()) == 6, "Missing singleton")
    check(D == [{w} for w in W], "Rotation supports")
    check([1 + len(INV[t]) // 2 for t in ROT] == Q, "Rotation quotas")
    winner(dict(zip(W, Q)), 34)
    small, edges = {}, {}
    for v in RIVALS:
        if len(A[v]) != 2:
            continue
        panel = double(v)
        b = winner(panel, 30, v)
        if b <= 28:
            small[v] = panel
            continue
        # Omitting the end rotation leaves a lower bound of 30.
        weights = [len(A[v] & INV[t]) for t in ROT]
        edge = tuple(i for i, k in enumerate(weights, 1) if k)
        check(b == 30 and len(edge) == 2 and edge not in edges, "Unexpected top edge")
        centers = set(edge) & {1, 6}
        check(centers and all(sum(weights) - weights[j - 1] <= 1 for j in centers),
              "Off-center rotation bound failed")
        edges[edge] = v
    check(len(small) == 11 and len(edges) == 9, "Double coverage")
    triples = [v for v in RIVALS if len(A[v]) == 3]
    check(len(triples) == 49, "Triple coverage")
    for v in triples:
        winner(triple(v, small), 28, v)
    print("PASS | 20 doubles and 49 triples | all explicit profiles win")
    larger = [v for v in RIVALS if len(A[v]) > 3]
    check(len(larger) == 4963, "Unexpected number of larger agreement sets")
    for v in larger:
        check(any(A[t] < A[v] for t in triples), f"Missing triple subset for {v}")
    print("PASS | 4963 larger agreement sets each contain a checked triple")
    check(set(edges) == ({(1, j) for j in range(2, 7)} | {(i, 6) for i in range(2, 6)}),
          "Missing endpoint edge")
    print("Nine exceptional types by rotation support")
    print(" ".join(f"{i}{j}={v}" for (i, j), v in sorted(edges.items())))
    for i, j in product(range(2, 6), repeat=2):
        left, right = edges[1, i], edges[j, 6]
        winner(pair(left, right, i, j), 28, left, right)
    print("PASS | 16 pairs outside a common endpoint star | each has B <= 28")

    # This enumerates subsets only of W, the nine high types and the reversal.
    categories = Counter()
    by_k = Counter()
    edge_list = sorted(edges)
    for flags in product((0, 1), repeat=15):
        types = [w for w, take in zip(W, flags[:6]) if take]
        chosen = [e for e, take in zip(edge_list, flags[6:]) if take]
        types.extend(edges[e] for e in chosen)
        covered = set().union(*(A[w] for w in types))
        if not set(ADJ) <= covered:
            key = "impossible"
        elif not chosen:
            key = "67"
        elif any(all(j in e for e in chosen) for j in (1, 6)):
            key = "59"
            by_k[len(types)] += 1
            by_k[len(types) + 1] += 1
        else:
            key = "at most 55"
        categories[key] += 2  # The full reverse is optional.
    check(categories == {"impossible": 37742, "67": 2, "59": 1280, "at most 55": 26512},
          "Unexpected boundary counts")
    print("PASS | 65536 residual domains |", dict(sorted(categories.items())))
    print("59-ballot domains by number of allowed non-targets", dict(sorted(by_k.items())))


if __name__ == "__main__":
    main()
