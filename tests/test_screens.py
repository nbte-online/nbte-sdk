"""Host tests of the screen review helpers (no emulator)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from nbte import png                                                        # noqa: E402
from nbte.emu import screens                                                # noqa: E402


def frame(width, height, colour_of_row):
    return width, height, "rgb", b"".join(bytes(colour_of_row(y)) * width for y in range(height))


class ScreenPictureTests(unittest.TestCase):
    def test_status_bar_is_left_out(self):
        width, height = 8, screens.SCREEN_TOP + 6
        shown = frame(width, height, lambda y: (255, 0, 0) if y < screens.SCREEN_TOP else (0, 0, 255))
        picture = screens.below_status_bar(shown)
        self.assertEqual(picture[:2], (width, 6))
        self.assertEqual(picture[2], bytes((0, 0, 255)) * width * 6)

    def test_column_stacks_pictures_in_order(self):
        first = (4, 2, bytes((10, 20, 30)) * 8)
        second = (4, 3, bytes((40, 50, 60)) * 12)
        width, height, _, pixels = png.decode(screens.column([first, second]))
        self.assertEqual((width, height), (4, 5))
        step = len(pixels) // (width * height)
        self.assertEqual(tuple(pixels[0:3]), (10, 20, 30))
        self.assertEqual(tuple(pixels[(4 * 4 + 3) * step:(4 * 4 + 3) * step + 3]), (40, 50, 60))

    def test_ignore_boxes_are_parsed_from_the_command_line(self):
        argv = ["--out", "a.png", "--ignore", "190,415,540,475", "--check", "g.png", "--ignore", "0,0,1,1"]
        self.assertEqual(screens.ignore_boxes(argv), [(190, 415, 540, 475), (0, 0, 1, 1)])
        self.assertEqual(screens.ignore_boxes(["--check", "g.png"]), [])

    def test_ignore_boxes_move_to_every_picture_of_the_column(self):
        pictures = [(4, 3, b""), (4, 3, b"")]
        self.assertEqual(screens.sheet_boxes([(1, 0, 2, 1)], pictures), [(1, 0, 2, 1), (1, 3, 2, 4)])


if __name__ == "__main__":
    unittest.main()
