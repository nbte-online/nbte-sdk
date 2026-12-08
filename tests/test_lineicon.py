"""nbte.lineicon: every icon is a 48 x 48 white outline on transparent background, inside the stock glyph box."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nbte import lineicon, png  # noqa: E402

GLYPH_BOX = 41                     # the stock gear is 39 px; allow the anti-aliased edge
INK = 0.35                         # the threshold the stock gear was measured with (90 of 255)
DEEP = -(lineicon.STROKE / 2 + 2 * lineicon.FEATHER)   # further inside than any outline reaches


class LineIconTest(unittest.TestCase):
    def test_png_is_white_rgba_on_transparent(self):
        for name in lineicon.NAMES:
            width, height, mode, pixels = png.decode(lineicon.icon_png(name))
            self.assertEqual((width, height, mode), (48, 48, "rgba"), name)
            self.assertEqual(pixels[3], 0, "%s: corner must be transparent" % name)
            inked = [pixels[i:i + 3] for i in range(0, len(pixels), 4) if pixels[i + 3]]
            self.assertTrue(inked, name)
            self.assertEqual(set(inked), {b"\xff\xff\xff"}, name)

    def test_glyph_fits_the_stock_box(self):
        for name in lineicon.NAMES:
            rows = lineicon.render(name)
            ys = [y for y, row in enumerate(rows) if max(row) > INK]
            xs = [x for row in rows for x, ink in enumerate(row) if ink > INK]
            self.assertLessEqual(max(ys) - min(ys) + 1, GLYPH_BOX, name)
            self.assertLessEqual(max(xs) - min(xs) + 1, GLYPH_BOX, name)

    def test_cloud_has_no_ink_inside(self):
        rows = lineicon.render("weather")
        inside = [(x, y) for y in range(48) for x in range(48)
                  if rows[y][x] > 0.05 and lineicon.cloud_shape(x + 0.5, y + 0.5) < DEEP]
        self.assertEqual(inside, [])

    def test_swap_rb_only_moves_colour(self):
        plain = png.decode(lineicon.icon_png("globe", colour=(255, 0, 0)))[3]
        swapped = png.decode(lineicon.icon_png("globe", colour=(255, 0, 0), swap_rb=True))[3]
        self.assertEqual(plain[3::4], swapped[3::4])
        self.assertIn(b"\x00\x00\xff", {swapped[i:i + 3] for i in range(0, len(swapped), 4) if swapped[i + 3]})


if __name__ == "__main__":
    unittest.main()
