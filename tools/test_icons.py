import unittest

from icons import A, B, SINGLE, identified, mask, matches, rare_lines, scenarios, suffixes


def row(text):
    return dict(text=text, complete='Y')


class PictureTests(unittest.TestCase):
    def test_inline_fish_is_not_deleted_or_overwritten(self):
        fields = {1: [row('+520-220-415+')], 2: [row(SINGLE), row('+167-705+')]}
        modes = dict(scenarios(fields, [1, 2]))
        self.assertEqual([r['text'] for r in modes['omit_single'][2]], ['+167-705+'])
        self.assertEqual(len(modes['add_sample'][2]), 2)
        self.assertEqual([r['text'] for r in modes['add_sample'][1]], ['+520-220-415+', SINGLE])
        self.assertEqual(len(fields[1]), 1)

    def test_broken_and_unknown_are_not_templates(self):
        self.assertIsNone(identified([row(']368-817+'), row('+776-495+')]))
        self.assertIsNone(identified([row('+000-368-817+'), row('+776-495+')]))
        self.assertIsNone(identified([row('+690-368-817+')]))
        self.assertIsNone(identified([row('+690-368-817+'), row('+400/776-495+')]))

    def test_preserve_order_inside_faces(self):
        d = identified([row('+690-368-817+'), row('+400-740-776-495+')])
        self.assertEqual(matches(d), (1, 1))
        self.assertEqual(suffixes(d), suffixes(d[::-1]))
        self.assertEqual(matches([A[::-1], B]), (0, 1))
        self.assertEqual(matches([A, A]), (1, 0))

    def test_leave_one_design_out(self):
        ds = {(('200',) + A, ('300',) + B), (('201',) + A, ('301',) + B),
              (('202',) + A, ('302',) + A)}
        self.assertEqual(sorted(r[4] for r in mask(ds)), [0, 1, 1])

    def test_allocation_counts_include_alternative_lines(self):
        group = {(A, ('001',)): {('TAB:I', True)}, (B, ('002',)): {('TAB:I', False)},
                 (A, ('003',)): {('TAB:B', True)}, (B, ('004',)): {('TAB:B', False)},
                 (A, ('005',)): {('TAB:B', False), ('TAB:I', False)}}
        for lengths in (False, True):
            self.assertEqual(rare_lines(group, lengths), (2, '368 817', 2, 4))
        group[(B, ('006', '007'))] = group.pop((B, ('004',)))
        self.assertEqual(rare_lines(group, True)[2:], (1, 2))
