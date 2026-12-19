"""Study 122, small artificial cases."""
import unittest

import landscape


class LandscapeTests(unittest.TestCase):
    def test_terrain_orientation(self):
        self.assertEqual(landscape.pixel(30.5, 72.5, 0, 0), (1800, 1800))
        i, j = landscape.pixel(30.5, 72.5, 500, 500)
        self.assertLess(i, 1800)
        self.assertGreater(j, 1800)
        with self.assertRaises(ValueError):
            landscape.pixel(30.5, 72.99, 10000, 0)

    def test_relief_skips_extremes(self):
        grid = [(name, x, y, 500 if x == y == 0 else 150)
                for name, *_ in landscape.SITES for x, y in landscape.samples()]
        result = list(landscape.relief(grid))
        self.assertEqual(len(result), 9)
        self.assertTrue(all(r[-2:] == (500, 0) for r in result))
        self.assertEqual(result[2][2], 5025)
        with self.assertRaises(ValueError):
            list(landscape.relief(grid + grid[:1]))

    def test_keep_orientation_variants_and_copies_distinct(self):
        data = [(q, j, 'A', 'SEAL', g) for j, (q, g) in enumerate([
            (('460', '503'), 'Fair'), (('460', '503'), 'Good'),
            (('463', '503'), 'Poor'), (('503', '460'), 'Good'),
            (('697', '722'), 'Good'), (('615', '495'), 'Good')])]
        counts = {r[:3]: r[3:5] for r in landscape.contrasts(data)}
        self.assertEqual(counts['all', '460 463', '503'], (2, 3))
        self.assertEqual(counts['fair', '460 463', '503'], (1, 2))
        self.assertEqual(counts['all', '615', '495'], (1, 1))
