"""Host tests for nbte/pad.py."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nbte import pad                                                        # noqa: E402

WIDGET = "LT_Table_ID6L_Not_Pad"
COLUMNS = ["Notification_Icon", "Notification_Text", "NoMessageVisible", "NoMessage_Text"]


class OverlongTests(unittest.TestCase):
    def test_fitting_row(self):
        self.assertEqual(pad.overlong(WIDGET, COLUMNS, [None, " ", None, "x" * 20]), [])

    def test_long_line_is_reported_with_its_room(self):
        self.assertEqual(pad.overlong(WIDGET, COLUMNS, [None, " ", None, "x" * 21]),
                         [("NoMessage_Text", "x" * 21, 20)])

    def test_trailing_blanks_do_not_count(self):
        self.assertEqual(pad.overlong(WIDGET, COLUMNS, [None, " ", None, "x" * 20 + "   "]), [])

    def test_unmeasured_column_and_widget_pass(self):
        self.assertEqual(pad.overlong(WIDGET, COLUMNS, [None, "x" * 99, None, ""]), [])
        self.assertEqual(pad.overlong("LT_Table_Unknown", ["A"], ["x" * 99]), [])

    def test_cell_count_must_match(self):
        with self.assertRaises(ValueError):
            pad.overlong(WIDGET, COLUMNS, ["x"])


if __name__ == "__main__":
    unittest.main()
