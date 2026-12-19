import math
import unittest

from vessels import bounds, companions, compare, inset, paired_counts, tablets, volume


class Vessels(unittest.TestCase):
    def test_cylinder_and_cone(self):
        self.assertAlmostEqual(volume([(4, 10), (14, 10)]), math.pi)
        self.assertAlmostEqual(volume([(4, 10), (14, 0)]), math.pi/3)
        self.assertEqual(inset([(0, 10), (10, 5)], 2), [(0, 8), (8, 4)])

    def test_bounds(self):
        data = list(bounds([{"threshold": 226, "width_px": 212, "height_px": 348}]))
        self.assertEqual(len(data), 4)
        self.assertAlmostEqual(data[0][4], 8*data[0][3], delta=.005)
        self.assertGreater(min(r[-1] for r in data), 3)

    def test_h371_excluded(self):
        held = [r for r in compare() if r[0] == "profile_L" and r[2] == "H-371"]
        self.assertEqual([r[3] for r in held], [6, 7])
        for r in held:
            self.assertEqual(r[6], round(r[3]*(121/3+283.8/7)/2, 3))

    def test_opposite_faces_and_context(self):
        forms = ["+036-700+", "+415-700-033-171+", "+415-700-033-171+", "+000+"]
        faces = [dict(site="Harappa", type="TAB:B", condition="Poor", cisi="test",
                      id=f"1.{i}", text=x) for i, x in enumerate(forms)]
        clean = [(tuple(r[1:-1].split("-")), 1) for r in forms[:2]]
        pairs = list(tablets({1: faces}, clean))
        self.assertEqual([r[6] for r in pairs], [6]*3)
        self.assertEqual([r[-2:] for r in pairs], [[1, 0], [1, 0], [0, 0]])
        self.assertEqual([r[9] for r in companions(pairs)], [1])
        frames = list(paired_counts(pairs))
        self.assertEqual([r[2] for r in frames], ["415 700 ? 171", "415 ? 171"])
        self.assertEqual([r[4:] for r in frames], [[3, 6, "1"]]*2)


if __name__ == "__main__":
    unittest.main()
