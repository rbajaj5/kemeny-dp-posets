import unittest
from itertools import combinations, permutations

from kemeny_dp import exact_kemeny_stability_subset_dp_counts as certify
from kemeny_dp.majority import majority_certificate


def hard_support(target):
    reverse = target[::-1]
    return (target,) + tuple(
        reverse[:i] + reverse[i:i + 2][::-1] + reverse[i + 2:]
        for i in range(len(target) - 1)
    )


class MajoritySupportTests(unittest.TestCase):
    def check_witness(self, result, target, support, h, r):
        self.assertIsNone(result.reversed_pair)
        counts = result.witness
        self.assertIsNotNone(counts)
        self.assertTrue(set(counts) <= set(support))
        m = len(target)
        mass = sum((h + r - 1) * i * (m - i) // 2 + 1 for i in range(1, m))
        self.assertEqual(sum(counts.values()), 2 * mass - h)
        self.assertEqual(sum(counts.values()) - 2 * counts[target], h)
        cert = certify(counts)
        self.assertEqual(cert.solution.selected_ranking, target)
        self.assertEqual(cert.solution.optimum_count, 1)
        self.assertGreaterEqual(cert.uniqueness_radius, r)

    def test_all_three_candidate_supports(self):
        rankings = tuple(permutations(range(3)))
        for target in rankings:
            others = tuple(p for p in rankings if p != target)
            for k in range(len(others) + 1):
                for subset in combinations(others, k):
                    support = subset + (target,)
                    result = majority_certificate(target, iter(support))
                    common = {
                        (a, b) for a, b in zip(target, target[1:])
                        if all(p.index(a) > p.index(b) for p in subset)
                    }
                    if not common:
                        self.check_witness(result, target, support, 1, 1)
                        continue
                    self.assertIn(result.reversed_pair, common)
                    self.assertIsNone(result.witness)
                    for x in range(max(0, k - 1), k + 3):
                        if x + k == 0:
                            continue
                        counts = dict.fromkeys(subset, 1)
                        counts[target] = x
                        cert = certify(counts)
                        unique = (
                            cert.solution.optimum_count == 1
                            and cert.solution.selected_ranking == target
                        )
                        self.assertEqual(unique, x > k)
                        if unique:
                            self.assertEqual(cert.uniqueness_radius, x - k)

    def test_reverse_with_one_swap(self):
        for m in range(3, 7):
            target = tuple(range(1, m)) + (0,)
            support = hard_support(target)
            for h, r in ((0, 1), (0, 3), (1, 1), (2, 2), (7, 4)):
                result = majority_certificate(target, support, deficit=h, radius=r)
                self.check_witness(result, target, support, h, r)

    def test_no_smaller_witness_for_three_candidate_hard_support(self):
        target, left, right = hard_support((0, 1, 2))
        for h, r in ((0, 1), (1, 1), (2, 3), (5, 2)):
            # With x target ballots the total is 2x+h. The bound is 3h+4r.
            for x in range(h + 2 * r):
                if 2 * x + h == 0:
                    continue
                for y in range(x + h + 1):
                    counts = {target: x, left: y, right: x + h - y}
                    cert = certify(counts)
                    if cert.solution.selected_ranking == target:
                        self.assertLess(cert.uniqueness_radius, r)

    def test_invalid_inputs(self):
        ab, ba = (0, 1), (1, 0)
        for target, support in (
            ((0,), [(0,)]), (ab, []), (ab, [ba]), (ab, [ab, (0, 0)]),
            (ab, [ab, (0, 1, 2)]), ((0, 2), [(0, 2)]),
        ):
            with self.assertRaises(ValueError):
                majority_certificate(target, support)
        for kwargs in (
            {"deficit": -1}, {"deficit": False}, {"deficit": 1.5},
            {"radius": 0}, {"radius": True}, {"radius": 1.5},
        ):
            with self.assertRaises(ValueError):
                majority_certificate(ab, [ab, ba], **kwargs)
