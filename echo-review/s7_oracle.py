"""Independent Kemeny check for seven candidates. No inversion masks or ballot restrictions."""
from itertools import combinations, permutations

TARGET = "ABCDEFG"
SUBSETS = tuple(s for k in range(1, 8) for s in combinations(TARGET, k))


def _best(rows):
    """Return (cost, first ranking, number tied) across disjoint sets of rankings."""
    best_cost, first, _ = min(rows)
    return best_cost, first, sum(n for c, _, n in rows if c == best_cost)


def closest(ballot_counts):
    """Return target cost, best rival cost, first such rival, and number of best rivals.

    Supply the full profile, including the actual target count if nonzero.
    The target is excluded from the rival count, even on a tie.
    """
    penalty = {a: dict.fromkeys(TARGET, 0) for a in TARGET}
    for vote, n in ballot_counts.items():
        if not isinstance(vote, str) or "".join(sorted(vote)) != TARGET:
            raise ValueError("Each ballot must be a permutation of ABCDEFG")
        if type(n) is not int or n < 0:
            raise ValueError("Counts must be nonnegative integers")
        for a, b in combinations(vote, 2):
            penalty[b][a] += n  # The ballot disagrees with ranking b before a.
    if not sum(ballot_counts.values()):
        raise ValueError("Empty panel")
    target_cost = sum(penalty[a][b] for a, b in combinations(TARGET, 2))

    # free[S] allows all orders. other[S] excludes the alphabetic order on S.
    # Prepending a costs the same for every order of the remaining candidates.
    free, other = {(): (0, "", 1)}, {}
    for s in SUBSETS:
        all_orders, rivals = [], []
        for i, a in enumerate(s):
            rest = s[:i] + s[i + 1:]
            extra = sum(penalty[a][b] for b in rest)
            cost, tail, count = free[rest]
            row = cost + extra, a + tail, count
            all_orders.append(row)
            if i:
                rivals.append(row)  # Already differs in the first position.
            elif rest in other:
                cost, tail, count = other[rest]
                rivals.append((cost + extra, a + tail, count))
        free[s] = _best(all_orders)
        if rivals:
            other[s] = _best(rivals)
    return (target_cost, *other[tuple(TARGET)])


def _direct(profile):
    """Score all 5,040 orders by moving each successive choice to the front."""
    def swaps(vote, order):
        remaining = list(vote)
        distance = 0
        for a in order:
            i = remaining.index(a)
            distance += i
            remaining.pop(i)
        return distance

    scores = {"".join(p): sum(n * swaps(v, p) for v, n in profile.items())
              for p in permutations(TARGET)}
    target = scores.pop(TARGET)
    best = min(scores.values())
    winners = [v for v, c in scores.items() if c == best]
    return target, best, min(winners), len(winners)


def self_test():
    """Use literal expected values as well as a second scoring implementation."""
    w = "GFEDCAB GFEDBCA GFECDBA GFDECBA GEFDCBA FGEDCBA".split()
    baseline = dict(zip(w, [4, 6, 7, 7, 6, 4]))
    baseline[TARGET] = 33
    cases = [
        (baseline, (680, 682, "BCDEFGA", 6)),
        ({TARGET: 1, w[0]: 1, "BACDEFG": 1}, (21, 22, "ABCDEGF", 6)),
        ({TARGET: 1, TARGET[::-1]: 1}, (21, 21, "ABCDEGF", 5039)),
        ({w[0]: 1}, (20, 0, w[0], 1)),
        ({TARGET: 2, w[0]: 0}, (0, 2, "ABCDEGF", 6)),
    ]
    # Reducing one quota and the target together preserves the deficit.
    for i, v in enumerate(w, 1):
        rotation = TARGET[i:] + TARGET[:i]
        for k, scores in [(1, (660, 660)), (2, (640, 638))]:
            p = baseline.copy()
            p[v] -= k
            p[TARGET] -= k
            cases.append((p, (*scores, rotation, 1)))
    for p, expected in cases:
        got, direct = closest(p), _direct(p)
        if got != expected or direct != expected:
            raise ValueError((p, got, direct, expected))
    print("PASS | 17 profiles x 5040 rankings | DP, swaps and expected values agree")
    print("Both controls have 6 closest rivals. The reversal control ties all 5039.")
    print("All six quota cuts yield a tie at 65 ballots and a loss at 63.")

    malformed = [{}, {TARGET: 0}, {TARGET: -1}, {TARGET: True}, {TARGET: 1.5},
                 {"AABCDEF": 1}, {"ABCDEFGH": 1}]
    for p in malformed:
        try:
            closest(p)
        except ValueError:
            continue
        raise ValueError(f"Invalid profile accepted: {p}")
    print(f"PASS | {len(malformed)} malformed profiles rejected")


if __name__ == "__main__":
    self_test()
