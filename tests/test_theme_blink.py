"""Host tests of nbte.theme_blink: only the parts that differ are stored, and both frames can be put back."""
import struct
import unittest

from nbte import png, theme_blink

WIDTH, HEIGHT = 40, 20


def frame(spots, mode="rgb"):
    """A black picture with white pixels at the given places."""
    size = {"rgb": 3, "rgba": 4}[mode]
    pixels = bytearray(WIDTH * HEIGHT * size)
    for x, y in spots:
        at = (y * WIDTH + x) * size
        pixels[at:at + size] = b"\xff" * size
    return png.encode(WIDTH, HEIGHT, bytes(pixels), mode)


def read(data):
    """The pictures of a file as (width, height, channels, runs)."""
    magic, version, count = struct.unpack_from("<4s2I", data)
    assert (magic, version) == (theme_blink.MAGIC, theme_blink.VERSION)
    at, pictures = 12, []
    for _ in range(count):
        width, height, channels, runs = struct.unpack_from("<4I", data, at)
        at, found = at + 16, []
        for _ in range(runs):
            x, y, across, down = struct.unpack_from("<4H", data, at)
            size, at = across * down * channels, at + 8
            found.append((x, y, across, down, data[at:at + size], data[at + size:at + 2 * size]))
            at += 2 * size
        pictures.append((width, height, channels, found))
    assert at == len(data)
    return pictures


class ThemeBlinkTest(unittest.TestCase):
    """Two small frames with a few lights."""

    def test_only_the_changed_tiles_are_stored_bottom_up(self):
        (width, height, channels, runs), = read(theme_blink.pack([(frame([]), frame([(0, 0), (39, 19)]))]))
        self.assertEqual((width, height, channels), (WIDTH, HEIGHT, 3))
        self.assertEqual([run[:4] for run in runs], [(32, 0, 8, 16), (0, 16, 16, 4)])
        self.assertEqual(runs[0][5][7 * 3:8 * 3], b"\xff" * 3)              # the last row of the PNG is the first here
        self.assertFalse(any(runs[0][4]))

    def test_neighbour_tiles_make_one_run(self):
        runs = read(theme_blink.pack([(frame([]), frame([(3, 19), (20, 19)]))]))[0][3]
        self.assertEqual([run[:4] for run in runs], [(0, 0, 32, 16)])

    def test_frames_that_do_not_fit_are_refused(self):
        for second in (frame([]), frame([(0, 0)], "rgba")):
            with self.assertRaises(theme_blink.BlinkError):
                theme_blink.pack([(frame([]), second)])


if __name__ == "__main__":
    unittest.main()
