import unittest

from panels import bars, copies, dimensions, pairs, shape_scores, space


class PanelsTest(unittest.TestCase):
    def test_fields(self):
        self.assertEqual(bars(("700", "032")), 2)
        self.assertEqual(bars(("033", "700")), 3)
        for other in [("700", "003"), ("700",), ("700", "032", "001"), ("033", "033")]:
            self.assertIsNone(bars(other))

    def test_grid_is_not_filled_in(self):
        self.assertIsNone(dimensions({"confidence": "partial"}))
        self.assertEqual(dimensions(dict(confidence="tentative", left_columns=2,
                                         left_rows=5, right_columns=2, right_rows=4)), (10, 8))

    def test_area_bounds_scale_both_axes(self):
        row = dict(x0=5, x1=10, x2=30, x3=105, y1=7, y2=17)
        self.assertAlmostEqual(space(row, 20), 4)
        self.assertLess(space(row, 20, -1), 4)
        self.assertGreater(space(row, 20, 1), 4)

    def test_no_pseudoreplicated_panels(self):
        rows = [dict(area=1, cells=8, low=0, high=3, shape="square"),
                dict(area=2, cells=6, low=1, high=4, shape="bar"),
                dict(area=5, cells=8, low=4, high=6, shape="square")]
        self.assertEqual(pairs(rows, "area"), [1, 1, 1, 0])
        self.assertEqual(pairs(rows, "area", within=True), [0, 0, 1, 0])
        self.assertEqual(pairs(rows, "area", bounded=True), [0, 0, 1, 2])

    def test_leave_one_out_modes(self):
        rows = [dict(area=1, confidence="clear", grade="Good", object=str(i), left=3, right=n)
                for i, n in enumerate([3, 3, 4])]
        self.assertEqual(next(copies(rows))[4:], [1, 1, 2, "3 4", 0.5])

    def test_repeat_control_keeps_distinct_shapes_and_counts(self):
        rows = [[k, "", "J1", "room", "D", "", shape, "Good", "", "same", n, 2]
                for k, (shape, n) in enumerate([("p", 2), ("p", 2), ("c", 2), ("p", 3)])]
        full, reduced, *rest = shape_scores(rows)
        self.assertEqual(full[2], 4)
        self.assertEqual(reduced[2], 3)
        self.assertTrue(all(r[2] == 0 for r in rest))


if __name__ == "__main__":
    unittest.main()
