"""Compare the exact table counter with exhaustive enumeration of small tables."""
import unittest
from collections import Counter, defaultdict
from itertools import product

from horn import distribution


class OverlapTest(unittest.TestCase):
    def test_small_tables(self):
        middles = ["003", "004", "016", "017"]
        endings = [(), ("491",), ("002", "817")]
        cells = [("390", x, *y) for x in middles for y in endings]
        expected = defaultdict(Counter)
        examples = {}
        for bits in product([0, 1], repeat=len(cells)):
            lines = {q for q, bit in zip(cells, bits) if bit}
            seen = {x: {q[2:] for q in lines if q[1] == x} for x in middles}
            rows = tuple(len(seen[x]) for x in middles)
            cols = tuple(sum(y in s for s in seen.values()) for y in endings)
            expected[rows, cols][len(seen["003"] & seen["004"])] += 1
            examples[rows, cols] = lines

        for key, counts in expected.items():
            self.assertEqual(distribution(examples[key]), counts, key)


if __name__ == "__main__":
    unittest.main()
