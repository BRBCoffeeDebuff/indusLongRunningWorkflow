"""Checks for Study 120."""
from unittest import TestCase
import columns as col


class ColumnTests(TestCase):
    def test_exclude_panel_and_disputed_numbers(self):
        def item(number, label, section="G. (N)"):
            return {"area": "DK", "section": section, "block": "18",
                    "cisi": label, "excavation": number}
        cat = {1: item("DK1", "<M-540  "), 2: item("DK3", "<M-1"),
               3: item("DK3", "<M-2", "G. (S)"), 4: item("DK5", "<M-3"),
               5: item("DK5", "<M-3"), 6: item("DKC6", "<M-4")}
        self.assertEqual(col.agreement(col.source_numbers(cat)), {5: ("N", "18")})

    def test_withholding_includes_entire_interval(self):
        pool = {n: ("N", "12") for n in range(99, 105)}
        pool.update({n: ("S", "9") for n in range(150, 156)})
        self.assertEqual(col.nearest(100, pool, 50), list(range(151, 156)))
        self.assertEqual(col.guess(100, pool)[1], "N")
        self.assertEqual(col.stable(100, pool), "")

    def test_copies_and_same_line(self):
        fields = {k: [{"cisi": str(k), "type": "TAB:B", "site": "site", "condition": "Fair"}] for k in range(4)}
        clean = [(seq, k, "site", "TAB", "Fair") for k in (1, 2)
                 for seq in [("700", "033"), ("151", "229")]]
        clean.append((("700", "033", "151"), 3, "site", "TAB", "Fair"))
        cases = list(col.carrier_cases(clean, fields))
        totals = {r[2]: r[3] for r in col.counts(cases) if r[1] == "151"}
        self.assertEqual(totals, {"keys": 2, "combinations": 1})

    def test_target_never_informs_medians(self):
        sample = [("A", .7, .9, .2, 2), ("B", .8, .9, .1, 2), ("M-540", 0, .3, .3, 2)]
        a, b, target = list(col.fit(sample))
        self.assertEqual((a[4], b[4], target[4]), (80, 70, 75))
