from copy import deepcopy
from unittest import TestCase
from replay import EXPECTED, NOTES, compare, inbox

class ReplayTest(TestCase):
    def test_examples(self):
        self.assertEqual(compare(EXPECTED), [])

    def test_each_field_is_required(self):
        for case, row in EXPECTED.items():
            for field in row:
                with self.subTest(case=case, field=field):
                    bad = deepcopy(EXPECTED)
                    del bad[case][field]
                    self.assertTrue(compare(bad))

    def test_wrong_order(self):
        bad = deepcopy(EXPECTED)
        bad["quote"].update(available=0, pick_qty=480, original="open")
        self.assertEqual(len(compare(bad)), 3)

    def test_bool_is_not_zero(self):
        bad = deepcopy(EXPECTED)
        bad["repeat"]["confirmed_qty"] = False
        self.assertTrue(compare(bad))

    def test_quoted_text_is_identical(self):
        self.assertEqual(1, len({inbox(v)[-1]["text"].split("\n\n")[1] for v in NOTES.values()}))

    def test_empty(self):
        self.assertEqual(4, len(compare({})))
