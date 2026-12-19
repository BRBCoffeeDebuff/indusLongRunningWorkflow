import unittest

import axe


def words(txt):
    return tuple(txt.split())


class AxeTests(unittest.TestCase):
    def test_specific_form_and_both_directions(self):
        q = words("740 460 503 002 817")
        self.assertFalse(axe.fits(q, {"463"}, False, False))
        self.assertTrue(axe.fits(q, axe.PEAKS, False, False))
        self.assertTrue(axe.fits(q[::-1], None, True, True))
        self.assertFalse(axe.fits(q, None, False, True))
        self.assertFalse(axe.fits(q[:2], None, False, False))

    def test_no_count_for_a_copy_or_the_axe(self):
        q = words("740 460 503 002 817")
        rows = [(q, 2), (q, 3), (q[:-1] + ("880",), axe.AXE)]
        counts = {tuple(row[:3]): row[3:5] for row in axe.extensions(rows)}
        self.assertEqual(counts["peaks", "740_X_503", "start"], (1, 1))
        self.assertEqual(counts["463", "740_X_503", "start"], (0, 0))

    def test_unanimity_is_evaluated_without_target(self):
        rows = [words("740 007 503 002 817"), words("740 007 503 626 484"),
                words("740 460 503 002 880")]
        self.assertEqual(list(axe.neighbours(rows + rows)), [])
        tried = [r for r in axe.neighbours(rows, False) if r[3] != "-"]
        self.assertEqual(tried, [("outer", "740 007 503 626 484", 2, "002", "626", 0, 0)])

    def test_variant_and_other_field_are_different(self):
        obj = {7: [{"id": "7.2", "cisi": "Z", "text": "+463+"},
                   {"id": "7.1", "cisi": "Z", "text": "+740+"}]}
        def check(x):
            return next(axe.variants(obj, {7: {"text_code": x}}))[-1]
        self.assertEqual(check("+460+"), "substitution_only")
        self.assertEqual(check("+740+"), "other_field")
        self.assertEqual(check("+740-460+"), "more_changes")

    def test_match_by_seal_type_and_length_and_drop_multiple_fields(self):
        meta = {k: [{"type": "SEAL:S" if k != 4 else "SEAL:R"}] for k in range(7)}
        rows = [(words(q), k, axe.MD if k < 2 else "Harappa", "SEAL", "Fair")
                for k, q in enumerate(["460 503", "463 503", "460 510", "460 503 010",
                                       "460 510", "460 503", "740 460"])]
        rows.append(rows[5])
        results = {name: data for name, header, data in axe.sites(meta, rows)}
        # Two successes out of four candidates. Check only the two-sign stratum
        # since the longer non-MD pair belongs to a separate stratum.
        short = next(r for r in results["strata"] if r[:3] == ("all", "SEAL:S", 2))
        self.assertEqual(short[3:7], (4, 2, 2, 2))
        self.assertAlmostEqual(short[-1], 1/6)
        self.assertEqual(results["sites"][0][1:5], (6, 2, 3, 2))


if __name__ == "__main__":
    unittest.main()
