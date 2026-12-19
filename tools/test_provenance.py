"""Small exact checks for Study 105."""
import unittest
from itertools import combinations

from provenance import balance, cases, controls, exchange, local, triangle


class ProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.rows = []
        self.fields = {}

    def add(self, key, text, site="Harappa", kind="TAB:B", grade="Fair"):
        q = tuple(text.split())
        self.rows.append((q, key, site, kind.split(":")[0], grade))
        self.fields.setdefault(key, []).append(dict(
            site=site, type=kind, cisi=str(key), preservation="complete", condition=grade,
            symbol="None", text="+" + "-".join(q) + "+", **{"dir.": "R/L"}))

    def test_shared_tail_stays_fixed(self):
        # 001 occurs with both prefixes. Among three exclusive tails, two
        # get the comb. Only 001, 002 and 004 occur in a short form.
        for k, s in enumerate(["400 740 001", "090 740 001", "400 740 002",
                               "400 740 003", "090 740 004", "740 001", "740 002",
                               "740 004", "400 740 003", "400 740 503"]):
            self.add(k, s)
        data, _ = cases(self.fields, self.rows, False)
        result = list(balance(list(exchange(self.fields, data, "all"))))
        exact = [1 + len(set(assignment) & {2, 4}) for assignment in combinations((2, 3, 4), 2)]
        self.assertEqual(len(result), 4)
        for r in result:
            self.assertEqual(r[3:6], [1, 3, 2])
            self.assertAlmostEqual(r[-1], sum(exact)/len(exact), places=5)
        self.assertFalse(any("503" in q for q in data))

    def test_local_control_is_for_long_form_only(self):
        self.add(1, "400 740 001")
        self.add(2, "740 001", "Lothal")
        self.add(3, "090 740 001")
        self.add(4, "090 740 002", grade="Poor")
        self.add(5, "740 002")
        for strict in (True, False):
            strings, faces = cases(self.fields, self.rows, strict)
            self.assertFalse(list(local(self.fields, strings, faces, "test")))
            for row in controls(strings, self.fields, "test"):
                self.assertEqual(row[-3], int(row[6] == "400"))
                self.assertEqual(row[-2], int(not strict))
                self.assertEqual(row[-1], int(not strict and row[6] == "400"))

    def test_incomplete_left_edge_is_retained_only_in_audit(self):
        self.add(1, "740 017 503")
        self.fields[1][0]["text"] = "]740-017-503+"
        keep = set()
        audit = list(triangle(self.fields, {}, [], keep))
        self.assertEqual(keep, {1})
        self.assertEqual(audit[0][5:8], [1, "017", 0])


if __name__ == "__main__":
    unittest.main()
