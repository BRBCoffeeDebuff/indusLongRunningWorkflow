"""Study 124. Reversal, continuation, bounds, mirror symmetry and plan coordinates."""
import unittest

import band


def line(k, text, site="Harappa", medium="TAB"):
    return tuple(text.split()), k, site, medium, "Fair"


class BandTests(unittest.TestCase):
    def test_allow_exact_reversed_partner_but_no_extra_marks(self):
        rows = [line(1, "033 700"), line(1, "400 740 390 590"),
                line(2, "740 390 590 240"), line(2, "700 033 711"),
                line(3, "700 033"), line(4, "740 390 590 235"),
                line(5, "700 033"), line(5, "740 390")]
        self.assertEqual(list(band.positions(rows)), [(1, rows[1][0], ("033", "700"))])

    def test_do_not_silently_fill_or_join_a_break(self):
        for q, nxt in [("+740-390+", ["END"]), ("]000-740-390-630-032+", ["630"]),
                       ("+740-390-000[", ["000"]), ("+740-390/590+", ["open"]),
                       ("+740/390-590+", []), ("+740-405-590+", [])]:
            self.assertEqual(list(band.following(q)), nxt)

    def test_unique_line_before_counts_and_keep_end(self):
        rows = [line(1, "740 390 590"), line(2, "740 390 590", "Elsewhere"),
                line(3, "740 390"), line(4, "390 590"), line(376, "740 390 630")]
        results = {(a, b): counts for a, b, *counts in band.next_signs(rows)}
        self.assertEqual(results["all", "740"], [1, 0, 1, 1, 2])
        self.assertEqual(results["all", "other_or_start"], [1, 0, 0, 1, 1])
        self.assertEqual(results["outside_Harappa", "740"], [1, 0, 0, 1, 1])

    def test_margin_is_mirror_and_scale_invariant(self):
        a = band.gap(0, 70, 10, 30, 3, 38)
        b = band.gap(0, 140, 20, 60, 64, 134)
        self.assertEqual(a[2:], b[2:])
        self.assertAlmostEqual(a[2], 1.6)
        with self.assertRaises(ValueError):
            band.gap(0, 30, 0, 20, 7, 33)

    def test_box_contrast_is_local_to_the_preceding_signs(self):
        rows = [line(1, "460 390 590", "Other", "SEAL"),
                line(2, "463 510", "Other", "SEAL"), line(3, "740 390 590"),
                line(4, "740 390 590", "Harappa", "SEAL"),
                line(5, "740 390 590", "Other", "TAG")]
        self.assertEqual(sorted(band.boxes(rows)), [
            ["510", "peaks_463", 2, "463 510"], ["590", "other", 3, "460 390 590"]])

    def test_plan_is_column_major(self):
        self.assertEqual(band.grid("I", 11), (2, 0))
        self.assertEqual(band.grid("I", 19), (3, 3))
        self.assertEqual(band.grid("J", 4), (5, 3))
        with self.assertRaises(ValueError):
            band.grid("I", 26)

    def test_all_comparisons_for_fixed_margin(self):
        rows = band.manual("landmarks")
        self.assertEqual(len(rows), 45)
        exceed = set()
        for p in rows:
            if p["quality"] != "omit" and p["number"] != "1800":
                width, height, *_ = band.gap(*(int(p[t]) for t in "x0 x1 y0 y1 mark0 mark1".split()))
                if width * 127 >= height * 103:
                    exceed.add(int(p["number"]))
        self.assertEqual(exceed, {702, 733, 734})
