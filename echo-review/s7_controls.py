"""Reproduce the two seven-candidate Kemeny controls using Python 3.10+.

The target receives B - 1 votes when non-targets receive B in total.
This checks individual profiles. It does not search for new minima.
"""
from itertools import combinations, permutations

TARGET = "ABCDEFG"
PAIRS = frozenset(combinations(TARGET, 2))
W = ("GFEDCAB", "GFEDBCA", "GFECDBA", "GFDECBA", "GEFDCBA", "FGEDCBA")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def inv(v):
    """Return target pairs on which v disagrees with the target."""
    check(len(v) == 7 and set(v) == set(TARGET), f"Invalid ranking {v!r}")
    return {(a, b) for a, b in PAIRS if v.index(a) > v.index(b)}


def verify(counts):
    """Check one non-target histogram against all rivals, including ineligible voters."""
    check(TARGET not in counts, "Supply non-target counts only")
    check(all(type(n) is int and n >= 0 for n in counts.values()), "Invalid count")
    extra = set(counts) - set(W)
    check(len(extra) <= 1 and TARGET[::-1] not in extra, "Invalid extra ballot type")
    B = sum(counts.values())
    check(B >= 1, "Need at least one non-target vote")
    non_targets = [(inv(v), n) for v, n in counts.items()]
    profile = non_targets + [(set(), B - 1)]

    def cost(inversions):
        # The symmetric difference counts disagreements between two rankings.
        return sum(n * len(inversions ^ other) for other, n in profile)

    target_cost = cost(set())
    gaps = []
    for p in permutations(TARGET):
        rival = "".join(p)
        if rival == TARGET:
            continue
        I = inv(rival)
        gap = cost(I) - target_cost
        formula = 2 * sum(n * len(I - J) for J, n in non_targets) - len(I)
        check(gap == formula, f"Cost identity failed for {rival}")
        gaps.append((gap, rival))
    check(len(gaps) == 5039, "Missing rival")
    minimum, closest = min(gaps)
    check(minimum > 0, f"Target fails uniqueness against {closest}, gap {minimum}")
    return 2 * B - 1, B, target_cost, minimum, closest, len(gaps)


def main():
    # Block rotations force each baseline count when only W and the target are allowed.
    quotas = []
    for i, w in enumerate(W, 1):
        check(PAIRS - inv(w) == {(TARGET[i - 1], TARGET[i])}, "Incorrect baseline type")
        I = inv(TARGET[i:] + TARGET[:i])
        check(len(I) == i * (7 - i), "Incorrect rotation distance")
        check([len(I - inv(v)) for v in W] == [int(v == w) for v in W],
              "Unexpected rotation credits")
        quotas.append(1 + len(I) // 2)

    excluded = set(W) | {TARGET, TARGET[::-1]}
    eligible = sum("".join(p) not in excluded for p in permutations(TARGET))
    check(eligible == 5032, "Unexpected number of eligible extra types")
    print("W =", *W)
    print("rotation quotas =", quotas)
    print("eligible extra types =", eligible)
    cases = [
        (dict(zip(W, quotas)), (67, 34, 680, 2)),
        ({W[0]: 1, W[0][::-1]: 1}, (3, 2, 21, 1)),
    ]
    for counts, expected in cases:
        n, B, score, gap, closest, rivals = verify(counts)
        check((n, B, score, gap) == expected, f"Unexpected control result for {counts}")
        print(f"n = {n} | B = {B} | s cost = {score} | minimum gap = {gap}"
              f" | rivals tested = {rivals} | example rival = {closest}")


if __name__ == "__main__":
    main()
