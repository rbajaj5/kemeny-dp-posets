"""Check the weak-order transfer against direct enumeration by inversion sets."""

import csv
import io
import itertools
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def enumerate_small(n, weighted, limit):
    """Build every ideal up to the limit by adding its elements in fixed order."""
    pairs = list(itertools.combinations(range(n), 2))
    inversions = sorted(
        (frozenset((i, j) for i, j in pairs if p.index(i) > p.index(j))
         for p in itertools.permutations(range(n))),
        key=len,
    )
    # Use every strict predecessor by inclusion, independent of adjacent swaps.
    required = [sum(1 << i for i, a in enumerate(inversions) if a < b)
                for b in inversions]
    weights = [6 if weighted and min(len(b), len(pairs) - len(b)) <= len(pairs) // 4
               else 1 for b in inversions]
    counts = [0] * (limit + 1)

    def visit(start, ideal, volume):
        counts[volume] += 1
        if volume == limit:
            return
        for v in range(start, len(required)):
            if required[v] & ~ideal or volume + weights[v] > limit:
                continue
            visit(v + 1, ideal | (1 << v), volume + weights[v])

    visit(0, 0, 0)
    return counts


def coefficients(text):
    rows = csv.DictReader(io.StringIO(text))
    if rows.fieldnames != ["volume", "multiplicity"]:
        raise ValueError("wrong headers")
    counts = []
    for row in rows:
        if int(row["volume"]) != len(counts):
            raise ValueError("missing or misordered volume")
        counts.append(int(row["multiplicity"]))
    return counts


class IdealFiles(unittest.TestCase):
    def test_s5_distributions(self):
        for mode, volume, center, limit in [
            ("uniform", 120, 1_120_394_945, 11),
            ("weighted", 260, 1_110_065_543, 40),
        ]:
            with self.subTest(mode=mode):
                path = ROOT / "results" / f"all_ideals_s5_{mode}.csv"
                counts = coefficients(path.read_text())
                self.assertEqual(len(counts), volume + 1)
                self.assertEqual(counts[0], 1)
                self.assertEqual(counts, counts[::-1])
                self.assertGreaterEqual(min(counts), 0)
                self.assertEqual(sum(counts), 29_126_211_377)
                self.assertEqual(counts[volume // 2], center)
                self.assertEqual(counts[:limit + 1],
                                 enumerate_small(5, mode == "weighted", limit))


@unittest.skipUnless(shutil.which("g++"), "C++ generator requires g++")
class IdealTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.exe = Path(tmp.name) / "all_ideals"
        subprocess.run(["g++", "-O3", "-std=c++17", str(ROOT / "all_ideals.cpp"),
                        "-o", str(cls.exe)], check=True)

    def test_s4_exhaustive(self):
        for mode, volume in [("uniform", 24), ("weighted", 64)]:
            with self.subTest(mode=mode):
                text = subprocess.check_output([self.exe, "4", mode], text=True)
                counts = coefficients(text)
                self.assertEqual(counts, enumerate_small(4, mode == "weighted", volume))

    def test_regenerate_s5(self):
        for mode in ("uniform", "weighted"):
            with self.subTest(mode=mode):
                data = subprocess.check_output([self.exe, "5", mode], text=True)
                path = ROOT / "results" / f"all_ideals_s5_{mode}.csv"
                self.assertEqual(data, path.read_text())


if __name__ == "__main__":
    unittest.main()
