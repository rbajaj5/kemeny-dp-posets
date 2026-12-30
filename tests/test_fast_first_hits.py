"""Compare the optional compiled first-hit recursion to Python integers."""

from importlib.util import find_spec
import unittest
from unittest.mock import patch

from scripts import run_first_passage


@unittest.skipUnless(find_spec("numpy") and find_spec("numba"), "requires NumPy and Numba")
class FastFirstHitsTests(unittest.TestCase):
    def test_same_integer_arrays(self):
        from scripts import _fast_first_hits as fast

        with patch.object(run_first_passage, "SCALE", fast.SCALE):
            for radius, limit in ((1, 1), (1, 64), (2, 320), (5, 129), (15, 80), (97, 64)):
                results = fast.compute(radius, limit)
                for kh in (False, True):
                    for sign in (1, -1):
                        with self.subTest(kh=kh, sign=sign, radius=radius, limit=limit):
                            hits, lost, peak = results[kh, sign]
                            self.assertIs(type(peak), int)
                            self.assertEqual(hits.dtype, "int64")
                            self.assertEqual(lost.dtype, "int64")
                            self.assertEqual(
                                (hits.tolist(), lost.tolist(), peak),
                                run_first_passage.hit_rows(kh, sign, radius, limit, fast.SCALE),
                            )
                            pair = fast.first_hits(kh, sign, radius, limit)
                            self.assertEqual(
                                tuple(array.tolist() for array in pair),
                                run_first_passage.first_hits(kh, sign, radius, limit),
                            )

    def test_midpoint_after_absorption(self):
        from scripts import _fast_first_hits as fast

        self.assertEqual(fast.compute(2, 1)[True, 1][2], 0)
        self.assertEqual(fast.compute(1, 2)[True, 1][2], 0)
        self.assertEqual(fast.compute(1, 3)[True, -1][2], fast.SCALE)
        # At t=3 under Bajaj, the first two bits are 10. With Min
        # starting at radius 1 the path 100 hits, leaving only 101.
        self.assertEqual(fast.compute(1, 6)[False, -1][2], 3 * fast.SCALE // 4)

    def test_invalid_arguments(self):
        from scripts import _fast_first_hits as fast

        for args in (
            (False, 0, 2, 20), (False, 1, 0, 20),
            (True, -1, 2, 0), (True, 1, 2, 2**31),
        ):
            with self.assertRaises(ValueError):
                fast.first_hits(*args)
        with self.assertRaises(ValueError):
            fast.precise_compute(1, fast.PRECISE_LIMIT + 1)

    def test_precise_integer_triples(self):
        from scripts import _fast_first_hits as fast

        for radius, limit in ((1, 1), (1, 2), (2, 99), (5, 128), (19, 512), (97, 64)):
            for (kh, sign), result in fast.precise_compute(radius, limit).items():
                with self.subTest(kh=kh, sign=sign, radius=radius, limit=limit):
                    hits, discarded, peak = result
                    self.assertTrue(all(type(x) is int for x in hits + discarded + [peak]))
                    self.assertEqual(
                        result,
                        run_first_passage.hit_rows(kh, sign, radius, limit, fast.PRECISE_SCALE),
                    )

    def test_int64_bounds_at_largest_horizon(self):
        from scripts import _fast_first_hits as fast

        n = fast.PRECISE_LIMIT
        radix = fast.PRECISE_SCALE // fast.SCALE
        self.assertLess(fast.SCALE + 3 * n, 2**63)
        self.assertLess(4 * n * radix, 2**63)
        self.assertLess(3 * (n + 1) * radix + n * (n + 1) // 2, 2**63)


if __name__ == "__main__":
    unittest.main()
