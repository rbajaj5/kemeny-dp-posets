"""Test released list conventions separately from the growth formulas."""

from collections import Counter
from itertools import islice, product
import json
import unittest

from scripts import run_polysat_audit as audit


class PolySatAuditTests(unittest.TestCase):
    def test_release_smoke_cases(self):
        four = ((1, 2), (1, -2), (-1, 2), (-1, -2))
        for cs, sat in (((), True), (((),), False), (((1,),), True),
                        (four, False), (four[:-1], True)):
            steps = list(audit.sweep(cs))
            self.assertEqual(len(steps) - 1, sum(map(len, cs)))
            self.assertEqual(() not in steps[-1], sat)
            self.assertTrue(all(c == () for c in steps[-1]))

    def test_pivot_filter_and_multiplicity(self):
        cs = ((1, -1), (1, 1, 2), (-1, -2), (-1, -2), (3,))
        self.assertEqual(audit.eliminate(cs, 1), ((3,), (2, -2), (2, -2)))
        self.assertEqual(audit.var_list(cs), (1, 1, 1, 1, 2, 1, 2, 1, 2, 3))
        self.assertEqual(audit.eliminate(cs, 4), cs)

    def test_semantics_before_and_after_projection(self):
        # Exhaustively quantify the auxiliary variables in the input itself.
        for k in range(1, 5):
            cs = audit.tie_cnf(k)
            cut = next(islice(audit.sweep(cs), 3*k - 2, None))
            variables = set(audit.var_list(cs))
            bits = [4*i + j for i in range(k) for j in (3, 4)]
            aux = sorted(variables.difference(bits))
            self.assertEqual(len(aux), 2*k - 1)
            self.assertEqual(len({frozenset(c) for c in cut}), 2**k)
            for assignment in product((False, True), repeat=2*k):
                fixed = {v if b else -v for v, b in zip(bits, assignment)}
                expected = any(a and b for a, b in zip(assignment[::2], assignment[1::2]))
                self.assertEqual(all(fixed.intersection(c) for c in cut), expected)
                possible = False
                for values in product((False, True), repeat=len(aux)):
                    full = fixed | {v if b else -v for v, b in zip(aux, values)}
                    if all(full.intersection(c) for c in cs):
                        possible = True
                        break
                self.assertEqual(possible, expected)

    def test_growth_and_matched_control(self):
        rows = json.loads(audit.OUTPUT.read_text(encoding="utf-8"))["growth"]
        for row in rows:
            k = row["k"]
            cs = audit.tie_cnf(k)
            self.assertEqual(Counter(cs), Counter(audit.tie_cnf(k, implications_first=True)))
            self.assertEqual((len(cs), len(audit.var_list(cs))), (3*k, 7*k - 2))
            self.assertLessEqual(max(map(len, cs)), 3)
            self.assertEqual(max(Counter(audit.var_list(cs)).values()), 3)
            self.assertEqual(row["chain_first"]["sweep_fuel"], audit.predicted_fuel(k))
            self.assertEqual(row["implications_first"], audit.measure(k, implications_first=True))
            if k <= 10:
                self.assertEqual(row["chain_first"], audit.measure(k))

    def test_with_fixed_ballots(self):
        # Append units last. The large cut persists for both verdicts.
        for k in range(1, 8):
            for common in (True, False):
                units = tuple((4*i + 3,) for i in range(k))
                units += tuple(((1 if common else -1) * (4*i + 4),) for i in range(k))
                states = list(audit.sweep(audit.tie_cnf(k) + units))
                self.assertEqual(len(states[3*k - 2]), 2**k + 2*k)
                self.assertEqual(() not in states[-1], common)

    def test_kemeny_cross_check(self):
        checks = json.loads(audit.OUTPUT.read_text(encoding="utf-8"))["subset_dp_checks"]
        for m in (2, 3, 4):
            self.assertEqual(audit.profile_audit(m), checks[m-2])
        self.assertEqual(sum(row["profiles_solved"] for row in checks), 267144)
        self.assertEqual(checks[-1]["path_count"], 427479)
        self.assertEqual(checks[-1]["endpoint_count"], 214099)
