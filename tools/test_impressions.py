import unittest

from impressions import draw_count, frames, predictions


class Impressions(unittest.TestCase):
    def test_local_context_and_repeat(self):
        a = (("235", "220", "031", "002", "861"), 1, "H", "SEAL", "Good")
        b = (("220", "032", "002", "861", "416"), 2, "M", "SEAL", "Fair")
        c = (("220", "033", "002", "861"), 3, "M", "SEAL", "Poor")
        rows = [a, a, b, c]
        self.assertEqual(len(frames(rows, True)), 2)
        key = ("220", "*", "002", "861")
        self.assertEqual(frames(rows, True, True)[key], {"031": {1}, "032": {2}})
        self.assertEqual(frames(rows, False, True)[key]["033"], {3})

    def test_any_square_and_stage(self):
        rows = [dict(locus=cell, stage=stage, selected=int(i < 2)) for i, (cell, stage)
                in enumerate(zip(["4x1x1", "4x1x2", "3x1x1", "3x1x1"], "IVVV"))]
        self.assertEqual(draw_count(rows, "selected"), (4, 2, 2, 2, 6))
        self.assertEqual(draw_count(rows, "selected", True), (4, 2, 2, 1, 3))
        self.assertEqual(draw_count(rows, "selected", False, True), (4, 2, 1, 6, 6))

    def test_left_out_mass_cannot_change_estimate(self):
        discs = [dict(field=i, side_a_mm=i, side_b_mm=2, thickness_mm=3, mass_g=i*2)
                 for i in range(1, 4)]
        discs[0]["mass_g"] = 25
        a, b = list(predictions(discs, []))[:2]
        self.assertEqual((float(a[3]), float(b[3])), (5.0, 2.0))
