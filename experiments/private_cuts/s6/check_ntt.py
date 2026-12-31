"""Independent tests of the transform and order constraints on smaller inputs."""
from pathlib import Path
import subprocess
import tempfile
import unittest
import numpy as np
from window_ntt import HERE, integer_coefficients
from recovery import all_small, fixture


class EliminationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.exe = Path(cls.tmp.name)/'eval'
        subprocess.run(['g++', '-O3', '-std=c++17', str(HERE/'window_ntt.cpp'),
                        '-o', str(cls.exe)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_full_small_orders(self):
        for k in (3, 4):
            h, _, inv, g = fixture(k)
            rank = inv.sum(1)
            hist = np.bincount(all_small(inv, g) @ h, minlength=int(h.sum())+1)
            hist[0] = hist[-1] = 1
            for order in [list(range(len(h))), rank.argsort().tolist()[::-1]]:
                self.assertEqual(integer_coefficients(order, g, rank, h, self.exe),
                                 hist.tolist())

    def test_disconnected_large_counts(self):
        # 202 isolated vertices and two weight classes. Coefficients
        # exceed each modulus and the signed 128-bit range.
        h = [1]*101 + [2]*101
        exact = [1]
        for w in h:
            exact = [x+y for x,y in zip(exact+[0]*w, [0]*w+exact)]
        self.assertEqual(integer_coefficients(list(range(202)), [[]]*202,
                                              [0]*202, h, self.exe), exact)


if __name__ == '__main__':
    unittest.main()
