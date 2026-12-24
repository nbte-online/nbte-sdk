"""Host tests for nbte.emu.tiles: the picture logic of the tile review, without an emulator."""
import os
import tempfile
import unittest
from unittest import mock

from nbte import png
from nbte.emu import tiles

WIDTH, HEIGHT = 1440, 540


def frame(marks=()):
    """A black screen with a white 8 x 8 mark at each (x, y)."""
    pixels = bytearray(WIDTH * HEIGHT * 3)
    for left, top in marks:
        for y in range(top, top + 8):
            start = (y * WIDTH + left) * 3
            pixels[start:start + 24] = b"\xff" * 24
    return WIDTH, HEIGHT, "rgb", bytes(pixels)


class ChangedSlotTests(unittest.TestCase):
    def test_same_frame_has_no_slot(self):
        self.assertIsNone(tiles.changed_slot(frame(), frame()))

    def test_status_bar_change_is_ignored(self):
        self.assertIsNone(tiles.changed_slot(frame(), frame([(1300, 10)])))      # the clock

    def test_slot_of_the_changed_tile(self):
        for slot in range(3):
            x = tiles.TILE_LEFT + slot * tiles.TILE_PITCH + 150
            self.assertEqual(tiles.changed_slot(frame(), frame([(x, 200)])), slot)

    def test_slot_with_most_changes_wins(self):
        second = tiles.TILE_LEFT + tiles.TILE_PITCH + 100
        after = frame([(tiles.TILE_LEFT + 50, 200), (second, 200), (second + 40, 300)])
        self.assertEqual(tiles.changed_slot(frame(), after), 1)

    def test_neighbours_cut_off_at_the_edges_are_ignored(self):
        self.assertIsNone(tiles.changed_slot(frame(), frame([(20, 200), (1420, 200)])))


class PickOrderTests(unittest.TestCase):
    def test_entries_are_tried_nearest_to_the_hint_first(self):
        self.assertEqual(tiles.nearest_first(2, 5), [2, 1, 3, 0, 4])
        self.assertEqual(tiles.nearest_first(0, 3), [0, 1, 2])

    def test_menu_path_winds_up_before_counting_down(self):
        steps = tiles.CONTENTS_MENU.split()
        self.assertLess(steps.index("wheel:up"), steps.index("wheel:down"))
        self.assertEqual(steps[-2], "wheel:up")                             # the contents list starts from its top


class PictureTests(unittest.TestCase):
    def test_crop_is_the_slot_with_its_margin(self):
        width, height, pixels = tiles.crop_slot(frame(), 1)
        self.assertEqual((width, height), (tiles.TILE_WIDTH + 2 * tiles.TILE_MARGIN,
                                           tiles.TILE_BOTTOM - tiles.TILE_TOP))
        self.assertEqual(len(pixels), width * height * 3)

    def test_sheet_grid(self):
        tile = (4, 2, bytes([9]) * 24)
        width, height, mode, pixels = png.decode(tiles.sheet([tile] * 5))
        self.assertEqual((width, height, mode), (16, 4, "rgb"))
        self.assertEqual(pixels[:12], bytes([9]) * 12)
        self.assertEqual(pixels[-36:], bytes(36))                           # three empty cells in the last row

    def test_different_share(self):
        plain = (10, 10, "rgb", bytes(300))
        nearly = (10, 10, "rgb", bytes([tiles.CHECK_CHANNEL_SLACK]) * 300)
        marked = (10, 10, "rgb", b"\xff" * 30 + bytes(270))
        self.assertEqual(tiles.different_share(plain, plain), 0.0)
        self.assertEqual(tiles.different_share(plain, nearly), 0.0)
        self.assertAlmostEqual(tiles.different_share(plain, marked), 0.1)
        self.assertEqual(tiles.different_share(plain, (5, 20, "rgb", bytes(300))), 1.0)

    def test_ignored_box_is_not_compared(self):
        plain = (10, 10, "rgb", bytes(300))
        marked = (10, 10, "rgb", b"\xff" * 30 + bytes(270))                 # pixels 0..9 of row 0 differ
        self.assertEqual(tiles.different_share(plain, marked, [(0, 0, 10, 1)]), 0.0)
        self.assertAlmostEqual(tiles.different_share(plain, marked, [(0, 0, 5, 1)]), 0.05 / 0.95)
        self.assertEqual(tiles.different_share(plain, marked, [(0, 0, 10, 10)]), 0.0)   # whole picture ignored

    def test_a_page_of_a_long_sheet_has_to_match_by_itself(self):
        plain = (10, 100, "rgb", bytes(3000))
        marked = (10, 100, "rgb", bytes(1500) + b"\xff" * 30 + bytes(1470))    # one row of the sixth page
        self.assertEqual(tiles.page_shares(plain, marked), [0.01])
        self.assertEqual(tiles.page_shares(plain, marked, page_height=10), [0.0] * 5 + [0.1] + [0.0] * 4)
        self.assertEqual(max(tiles.page_shares(plain, marked, [(0, 50, 10, 51)], 10)), 0.0)

    def test_ignored_box_is_clipped_to_the_picture(self):
        self.assertEqual(tiles.ignored_pixels(4, 2, [(2, 1, 99, 99)]), {6, 7})

    def test_check_passes_when_only_an_ignored_box_differs(self):
        golden = (20, 20, "rgb", bytes(20 * 20 * 3))
        changed = bytearray(golden[3])
        for y in range(2, 6):                                                # a "version label" in a 10 x 4 box
            changed[(y * 20 + 2) * 3:(y * 20 + 12) * 3] = b"\xff" * 30
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "golden.png")
            with open(path, "wb") as target:
                target.write(png.encode(20, 20, bytes(golden[3])))
            tiles.check(png.encode(20, 20, bytes(changed)), path, os.path.join(folder, "rejected.png"),
                        ignore=[(0, 0, 14, 8)])
            with self.assertRaises(SystemExit):
                tiles.check(png.encode(20, 20, bytes(changed)), path, os.path.join(folder, "rejected.png"))


class GoHomeTests(unittest.TestCase):
    """go_home: the overview (small tiles, nothing where the title bars are) is closed with one more press."""

    WIDTH, HEIGHT = 1440, 540

    def screen(self, title_row):
        pixels = bytearray(self.WIDTH * self.HEIGHT * 3)
        at = (title_row * self.WIDTH + 200) * 3
        pixels[at:at + 300] = b"\xff" * 300
        return self.WIDTH, self.HEIGHT, "rgb", bytes(pixels)

    def presses(self, title_row):
        sent = []
        with mock.patch.object(tiles, "grab", lambda scratch: self.screen(title_row)), \
                mock.patch.object(tiles, "drive", sent.append):
            tiles.go_home("")
        return len(sent)

    def test_main_menu_needs_one_press(self):
        self.assertEqual(self.presses(tiles.TITLE_TOP), 1)

    def test_overview_is_closed(self):
        self.assertEqual(self.presses(180), 2)


if __name__ == "__main__":
    unittest.main()
