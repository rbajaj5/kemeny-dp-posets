"""Check the published probabilities and the simulation record offline."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from pathlib import Path
import unittest

from scripts import run_panel_dependence as panel


RESULTS = Path(__file__).resolve().parents[1] / "results"


class PanelDependenceTests(unittest.TestCase):
    def test_exact_report(self):
        report = panel.exact_results()
        self.assertEqual(report, json.loads((RESULTS / "panel_dependence.json").read_text()))
        self.assertEqual(report["iid"]["CAB"]["probability"], "16832/19683")
        self.assertEqual(report["iid_collapsed_duplicate_column"]["CAB"]["probability"], "1/2")
        self.assertEqual(report["whole_blocks"]["CAB"]["joint_mass_by_radius"], {"3": "1"})

    def test_all_ordered_panels_against_direct_scores(self):
        # Sum multiplicities of all 3^9 sequences, independently of multinomial weights.
        weights = Counter()
        for row in product(range(3), repeat=9):
            a, b, c = (row.count(i) for i in range(3))
            weights[a, b, c] += 2**a * 6**c
        self.assertEqual(
            {x: Fraction(w, 9**9) for x, w in weights.items()}, dict(panel.iid_profiles())
        )
        for counts in weights:
            scores = {
                panel.label(order): sum(
                    n * (vote.index(i) > vote.index(j))
                    for n, vote in zip(counts, panel.TYPES)
                    for i, j in combinations(order, 2)
                )
                for order in permutations(range(3))
            }
            winner, _ = panel.outcome(counts)
            self.assertEqual([s for s in scores if scores[s] == min(scores.values())], [winner])

    def test_recorded_multinomial_totals(self):
        data = json.loads((RESULTS / "panel_simulation.json").read_text())
        self.assertEqual(data["panels"], 10**13)
        self.assertEqual(len(data["streams"]), 4)
        total = Counter()
        for stream in data["streams"]:
            total.update(stream["winners"])
            self.assertEqual(sum(stream["winners"].values()), 10**13 // 4)
        self.assertEqual(dict(total), data["winners"])
        for winner, radii in data["counts_by_winner_and_radius"].items():
            self.assertEqual(sum(radii.values()), total[winner])
        self.assertEqual(data["kemeny_of_panel_winners"]["radius"], 2 * total["CAB"] - 10**13)
        self.assertEqual(data["kemeny_of_panel_winners"]["order"], "CAB")
