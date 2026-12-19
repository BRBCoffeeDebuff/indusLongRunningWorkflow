"""Small artificial collections for Study 121."""
from unittest import TestCase

import two_faces as tf


class CompareTests(TestCase):
    def test_whole_context_and_independent_repeats(self):
        q = [tuple(x) for x in ("abcx", "abcyzw", "abcyzw", "defxhi", "defyzwhi")]
        key = (("x",), tuple("yzw"))
        self.assertEqual(tf.frames(q, 3)[key], {(tuple("abc"), ()), (tuple("def"), tuple("hi"))})
        self.assertEqual(len(tf.frames(q, 3, 4)[key]), 1)
        self.assertFalse(tf.frames([tuple("abcx"), tuple("abcxyz")], 3))

    def test_exact_corners(self):
        q = {tuple(x) for x in ("ab", "abyz", "abx", "abxyz")}
        self.assertEqual(list(tf.squares(q)), [(tuple("ab"), ("x",), tuple("yz"))])
        self.assertFalse(list(tf.squares(q - {tuple("ab")})))

    def test_trial_boundaries_and_block_reuse(self):
        self.assertEqual(list(tf.trial(tuple("abxcd"), tuple("qabc"), 2, 1)),
                         [(2, 0, tuple("abqabcd")), (2, 1, tuple("ababccd"))])
        self.assertFalse(list(tf.trial(tuple("abxcd"), tuple("abx"), 2, 1)))

    def test_donor_site_and_key(self):
        rows = [(tuple(a), k, site, kind, "Good") for a, k, site, kind in
                [("abxcd", 1, "A", "TAB"), ("xyz", 1, "A", "TAB"),
                 ("def", 2, "B", "TAB"), ("abc", 2, "B", "TAB"),
                 ("abdefcd", 3, "A", "SEAL")]]
        data = {k: [{"cisi": str(k)}] for k in range(1, 4)}
        self.assertFalse([r for name, r in tf.joins(rows, data, "all") if name == "hits"])
        rows.extend([(tuple(x), 4, "A", "TAB", "Fair") for x in ("def", "abc")])
        hits = [r for name, r in tf.joins(rows, data, "all") if name == "hits" and r[1] == 2]
        self.assertEqual([r[3:6] for r in hits], [("other", 1, 4)])

    def test_only_simple_stroke_fields_count(self):
        rows = [(q, 1, "Harappa", "TAB", "Fair") for q in
                (("300", "240"), ("700", "033"), ("034", "700", "690"), ("700", "745"))]
        self.assertEqual([r[-1] for r in tf.companions(rows, {1: [{"cisi": "T", "condition": "Fair"}]})], [3])
