"""Study 123. Guard against counting copies or silently changing a reading."""
import unittest

import tree


def line(k, text, grade="Fair"):
    return (tuple(text.split()), k, "Harappa", "TAB", grade)


def records(*labels):
    return {i: [{"type": "TAB:B", "symbol": tag, "cisi": str(i)}]
            for i, tag in enumerate(labels, 1)}


class TreeTests(unittest.TestCase):
    def test_target_can_be_on_second_field(self):
        f = records("Phyt", "None", "Phyt", "Phyt")
        clean = [line(1, "700 033"), line(1, "400 740 463 495"),
                 line(2, "400 740 463 495"), line(3, "740 798 460 015", "Poor"),
                 line(4, "700 032")]
        r = tree.primary(f, clean, True)
        self.assertEqual(set(r), {1, 2})
        self.assertEqual(tree.count(list(tree.cases(f, r, "design")), tree.PEAKS),
                         [1, 0, 1, 1, 0, 1, "1 2"])

    def test_same_fields_reordered_and_unknown_label(self):
        f = records("Phyt", "Phyt", "-", "None")
        clean = [line(1, "740 752 070"), line(1, "740 752 463"),
                 line(2, "740 752 463"), line(2, "740 752 070"),
                 line(3, "520 463 510"), line(4, "520 697 510")]
        rows = tree.primary(f, clean)
        self.assertEqual(tree.count(list(tree.cases(f, rows, "record")), tree.PEAKS)[:5],
                         [3, 2, 2, 2, 2])
        self.assertEqual(tree.count(list(tree.cases(f, rows, "design")), tree.PEAKS)[:5],
                         [2, 1, 1, 1, 1])

    def test_do_not_learn_from_the_other_face(self):
        f = records("Phyt", "None")
        clean = [line(1, "740 752 463 495 240"), line(1, "520 463 495"),
                 line(2, "520 460 495 002")]
        self.assertTrue(all(r[6] == "none" for r in tree.exchange(clean, f, False, False)))
        self.assertEqual([(r[2], r[6]) for r in tree.exchange(clean, f, False, True)],
                         [("460 495", "continues"), ("460 495 240", "none")])

    def test_exact_ending_and_extra_signs_are_separate(self):
        clean = [line(1, "740 752 070 255 832"), line(2, "520 070 255 832"),
                 line(3, "740 752 463 495 240 415"), line(4, "520 460 495"),
                 line(5, "520 460 495"), line(6, "740 752 460 510"),
                 line(7, "520 463 510", "Poor")]
        def result(high, merge):
            return next(r[4:6] for r in tree.alternatives(clean, high, merge)
                        if r[2:4] == ["740 752", "520"])
        self.assertEqual(result(False, False), [1, 1])
        self.assertEqual(result(False, True), [2, 3])
        self.assertEqual(result(True, True), [1, 2])
