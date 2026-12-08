"""Label texts of the apps against the room of a stock label row (nbte.labels). Skipped without the width table
of the HMI font (work/fonts, see nbte.labels)."""
import glob
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from nbte import labels, tilesim                                            # noqa: E402

APP_XMLS = sorted(glob.glob(os.path.join(tilesim.ROOT, "apps", "*", "res", "*.xml")))


@unittest.skipUnless(labels.available(), "no width table of the HMI font")
class LabelTests(unittest.TestCase):
    def test_measured_texts(self):
        # both were on screen in the emulator: the first whole, the second cut (docs/img/netlink-screen-0.1.2.png)
        self.assertTrue(labels.fits("NetLink 0.1.2 - plain HTTP, read-only"))
        self.assertFalse(labels.fits("Internet: OK via /idrive (160.48.199.225)"))
        self.assertTrue(labels.fits("W" * 15))
        self.assertFalse(labels.fits("W" * 20))

    def test_an_unknown_character_counts_as_the_widest(self):
        self.assertEqual(labels.width("\u4e2d"), labels.width("W"))

    def test_trailing_spaces_take_no_room(self):
        self.assertEqual(labels.width("Kyiv   "), labels.width("Kyiv"))

    def test_static_labels_of_every_app_fit(self):
        self.assertTrue(APP_XMLS)
        for path in APP_XMLS:
            self.assertEqual(labels.clipped(path), [], path)


class RowTests(unittest.TestCase):
    """Needs no font: only the order of the rows in the app XML."""

    def hidden(self, components):
        with tempfile.NamedTemporaryFile("w", suffix=".xml") as source:
            source.write('<pluginApps><hmiState text="S"><components>%s</components></hmiState></pluginApps>'
                         % components)
            source.flush()
            return [text for _, text in labels.hidden_rows(source.name)]

    def test_labels_below_the_sixth_row_are_hidden(self):
        rows = "".join('<label text="row %d" />' % index for index in range(8))
        self.assertEqual(self.hidden(rows), ["row 6", "row 7"])

    def test_a_button_after_them_makes_them_reachable(self):
        rows = "".join('<label text="row %d" />' % index for index in range(8))
        self.assertEqual(self.hidden(rows + '<button text="More" />'), [])
        self.assertEqual(self.hidden(rows + '<button text="More" /><label text="version" />'), [])
        self.assertEqual(self.hidden(rows + '<button text="More" /><label text="a" /><label text="b" />'), ["b"])

    def test_six_rows_fit(self):
        self.assertEqual(self.hidden("".join('<label text="row %d" />' % index for index in range(6))), [])

    def test_no_app_hides_a_row(self):
        for path in APP_XMLS:
            self.assertEqual(labels.hidden_rows(path), [], path)

    def buried(self, components):
        with tempfile.NamedTemporaryFile("w", suffix=".xml") as source:
            source.write('<pluginApps><hmiState text="S"><components>%s</components></hmiState></pluginApps>'
                         % components)
            source.flush()
            return labels.buried_buttons(source.name)

    def test_a_button_below_the_first_screenful_is_buried(self):
        text = '<label text="line" />'
        self.assertEqual(self.buried(text * 6 + '<button text="Go" />'), [("S", 6)])

    def test_a_long_screen_opens_with_its_buttons(self):
        text, button = '<label text="line" />', '<button text="Go" />'
        self.assertEqual(self.buried(text * 4 + button * 3), [("S", 4)])
        self.assertEqual(self.buried(text + button * 6 + text), [])

    def test_a_screen_that_fits_may_end_with_its_button(self):
        self.assertEqual(self.buried('<label text="line" />' * 5 + '<button text="Go" />'), [])
        self.assertEqual(self.buried('<label text="line" />' * 9), [])

    def test_rows_placed_by_coordinates_do_not_count(self):
        placed = '<label text="over"><properties><property id="20" value="700"/></properties></label><image />'
        self.assertEqual(self.buried('<label text="line" />' * 4 + placed * 3 + '<button text="Go" />'), [])

    def test_no_app_buries_its_buttons(self):
        for path in APP_XMLS:
            self.assertEqual(labels.buried_buttons(path), [], path)

    def test_component_ids_are_used_once(self):
        with tempfile.NamedTemporaryFile("w", suffix=".xml") as source:
            source.write('<pluginApps><hmiState><components><label id="1" /><button id="2" /></components></hmiState>'
                         '<hmiState><components><button id="2" /></components></hmiState></pluginApps>')
            source.flush()
            self.assertEqual(labels.repeated_ids(source.name), ["2"])
        for path in APP_XMLS:
            self.assertEqual(labels.repeated_ids(path), [], path)


if __name__ == "__main__":
    unittest.main()
