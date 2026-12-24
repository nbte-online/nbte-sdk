"""Host tests of the screen review helpers (no emulator)."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from nbte import png                                                        # noqa: E402
from nbte.emu import screens                                                # noqa: E402


def frame(width, height, colour_of_row):
    return width, height, "rgb", b"".join(bytes(colour_of_row(y)) * width for y in range(height))


class RequestScreenTests(unittest.TestCase):
    """request_screen: the file is made, then the guest waits for the app to take it."""

    def test_an_app_that_ignores_the_request_is_named(self):
        calls = []

        class FakeGuest:
            def run(self, script, failed=None):
                calls.append((script, failed))

        screens.request_screen(FakeGuest(), "/dev/shmem/demo/open")
        self.assertEqual(calls[0], (": > /dev/shmem/demo/open", None))
        self.assertIn("[ ! -f /dev/shmem/demo/open ]", calls[1][0])
        self.assertIn("did not take the request /dev/shmem/demo/open", calls[1][1])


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

    def test_an_ignore_box_can_belong_to_one_page(self):
        self.assertEqual(screens.ignore_boxes(["--ignore", "2:1,0,2,1", "x"]), [(1, 0, 2, 1, 2)])
        self.assertEqual(screens.sheet_boxes([(1, 0, 2, 1, 2)], [(4, 3, b"")] * 2), [(1, 3, 2, 4)])

    def test_a_slow_page_is_awaited_and_a_wrong_one_is_returned_after_the_timeout(self):
        full = [frame(8, screens.SCREEN_TOP + 6, lambda y, c=colour: (c, c, c)) for colour in (0, 200)]
        walk = mock.Mock()
        walk.frame.side_effect = [full[0], full[0], full[1]]
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(screens.time, "sleep"):
            golden = os.path.join(folder, "golden.png")
            pages = [screens.below_status_bar(picture) for picture in full]
            with open(golden, "wb") as target:
                target.write(screens.column(pages))
            expected = screens.golden_page(golden, 1, 2)
            self.assertEqual(screens.page_picture(walk, expected, ())[0], pages[1])
            self.assertEqual(walk.frame.call_count, 3)
            walk.frame.side_effect = None
            walk.frame.return_value = full[0]
            with mock.patch.object(screens, "PAGE_TIMEOUT_S", 0):
                self.assertEqual(screens.page_picture(walk, expected, ())[0], pages[0])


if __name__ == "__main__":
    unittest.main()
