"""nbte.chromeicon: tile pictures are RGBA on transparent background, lit from the upper left, with a shadow below."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nbte import chromeicon, png  # noqa: E402

SMALL = 50                         # a small render keeps the test fast; the shapes scale with the canvas


class ChromeIconTest(unittest.TestCase):
    def test_png_is_rgba_with_transparent_corner(self):
        for name in chromeicon.NAMES:
            width, height, mode, pixels = png.decode(chromeicon.picture_png(name, SMALL))
            self.assertEqual((width, height, mode), (SMALL, SMALL, "rgba"), name)
            self.assertEqual(pixels[3], 0, "%s: corner must be transparent" % name)

    def test_tube_is_lit_from_upper_left(self):
        shape = chromeicon.NAMES["apps"]
        # the left edge of the upper left square: outer side faces the light, inner side faces away
        lit = chromeicon.tube(shape, 28.0, 52.0, 3.0)
        shade = chromeicon.tube(shape, 96.0, 52.0, 3.0)   # the right edge of the same square
        self.assertGreater(sum(lit), sum(shade))

    def test_shadow_only_under_the_picture(self):
        self.assertGreater(chromeicon.shadow(100, 182), 0.5)
        self.assertEqual(chromeicon.shadow(100, 20), 0.0)

    def test_swap_rb_exchanges_red_and_blue(self):
        plain = png.decode(chromeicon.picture_png("apps", SMALL))[3]
        swapped = png.decode(chromeicon.picture_png("apps", SMALL, swap_rb=True))[3]
        self.assertEqual(plain[0::4], swapped[2::4])
        self.assertEqual(plain[1::4], swapped[1::4])


if __name__ == "__main__":
    unittest.main()
