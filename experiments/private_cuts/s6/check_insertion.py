"""Checks of insertion-chain elimination. Run with python3 check_insertion.py."""
import csv
from pathlib import Path
import sys
import unittest

import numpy as np

from insertion import build, plan, contract, polynomial
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from recovery import fixture, all_small


class InsertionTests(unittest.TestCase):
    def test_small_full_and_windows(self):
        for k in (3, 4):
            h, _, inv, graph = fixture(k)
            ranks = inv.sum(axis=1)
            masks = np.vstack([np.zeros(len(h), bool), all_small(inv, graph),
                               np.ones(len(h), bool)])
            D = k*(k-1)//2
            for lo, hi in [(0, D), (1, D-1), (D//2, D//2), (0, 1), (D-1, D)]:
                selected = masks[masks[:, ranks < lo].all(axis=1)
                                 & ~masks[:, ranks > hi].any(axis=1)]
                truth = np.bincount(selected @ h).tolist()
                self.assertEqual(polynomial(build(k, h, lo, hi)), truth)

    def test_s5_unrestricted(self):
        problem = build(5, fixture(5)[0])
        self.assertEqual(contract(problem, plan(problem)), 29_126_211_377)

    def test_s6_unrestricted_guard(self):
        problem = build(6, fixture(6)[0])
        order = plan(problem)
        self.assertEqual(len(problem.edges), 240)
        self.assertEqual(max(x[2] for x in order), 4_824_733_217_390_275_632_178_176)
        with self.assertRaises(MemoryError):
            contract(problem, order)

    def test_s6_window(self):
        problem = build(6, fixture(6)[0], 7, 8)
        order = plan(problem)
        self.assertEqual(max(x[2] for x in order), 354_294)
        with (HERE/'window_coefficients.csv').open() as stream:
            rows = [(int(r['volume']), int(r['multiplicity'])) for r in csv.DictReader(stream)]
        self.assertEqual([a for a, _ in rows],
                         list(range(problem.forced, problem.forced+problem.degree+1)))
        total = contract(problem, order)
        self.assertEqual(total, 23_468_969_265_890_061_353_640_243_777_751_640_340_900)
        self.assertEqual(total, sum(n for _, n in rows))
        # Check a weighted evaluation independently, in addition to the count.
        prime = 1_000_000_007
        got = contract(problem, order, bits=1, modulus=prime)
        want = sum(n*pow(2, w-problem.forced, prime) for w, n in rows) % prime
        self.assertEqual(got, want)
        print(f"S6 ranks 7-8: free-volume polynomial at 1 = {total}, "
              f"at 2 mod {prime} = {got}")


if __name__ == '__main__':
    unittest.main()
