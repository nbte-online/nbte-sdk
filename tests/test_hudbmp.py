"""nbte.hudbmp: the 6WA picture format, both ways, and the messages that carry it."""
import random
import struct
import unittest

from nbte import hudbmp, hudterm
from nbte.nav_arrows import ARROWS


def five_bits(picture):
    return [[c and tuple(v & 0xF8 for v in c) for c in row] for row in picture]


class Rle16(unittest.TestCase):
    def test_known_bytes(self):
        # four blue pixels: 0x801F, swapped in the word -> 80 1F; run of 4 = 83; padded to 4; swapped again
        self.assertEqual(hudbmp.rle16([[(0, 0, 255)] * 4]), bytes([0x00, 0x1F, 0x80, 0x83]))

    def test_round_trip(self):
        rng = random.Random(1)
        colours = [None, hudbmp.BLUE, hudbmp.WHITE, (8, 16, 24)]
        for width, height in ((1, 1), (3, 5), (250, 7), (129, 4), (256, 3)):
            for _ in range(20):
                picture = [[rng.choice(colours) for _ in range(width)] for _ in range(height)]
                self.assertEqual(hudbmp.unrle16(hudbmp.rle16(picture), width, height), five_bits(picture))

    def test_refuses_damaged_data(self):
        data = hudbmp.rle16(hudbmp.arrow("left"))
        for bad in (data[:-4], data + bytes(4), b""):
            with self.assertRaises(ValueError):
                hudbmp.unrle16(bad, hudbmp.WIDTH, hudbmp.HEIGHT)


class Messages(unittest.TestCase):
    def test_every_arrow_fits_and_decodes(self):
        for name in ARROWS:
            picture, data = hudbmp.arrow(name), b""
            messages = hudbmp.bitmap_messages(picture)
            for number, (instance, function, body) in enumerate(messages, 1):
                self.assertEqual((instance, function), (0, 0xC05))
                self.assertLessEqual(len(body), hudterm.MAX_DATA)
                self.assertEqual(struct.unpack(">HHHBBBB", body[:10]), (19, 0, 0, 0x83, number, len(messages), 0))
                data += body[10:]
            self.assertEqual(struct.unpack(">HH", data[:4]), (250, 116))
            self.assertEqual(hudbmp.unrle16(data[4:], 250, 116), five_bits(picture))
            self.assertTrue(any(c and c[2] > 200 for row in picture for c in row), name)
            self.assertLessEqual(len(hudbmp.show_messages(picture)), 64, name)     # one hudsend call

    def test_refuses_what_the_cluster_would_spoil(self):
        with self.assertRaises(ValueError):
            hudbmp.bitmap_messages(hudbmp.blank(97, 60))
        noise = [[(8 * (x % 32), 8 * (y % 32), 8 * ((x + y) % 32)) for x in range(250)] for y in range(140)]
        self.assertGreater(len(hudbmp.rle16(noise)), 0xFFFF)
        with self.assertRaises(ValueError):
            hudbmp.bitmap_messages(noise)

    def test_hide_leaves_nothing_shown(self):
        self.assertEqual([(f, d.hex()) for _, f, d in hudbmp.hide_messages()],
                         [(0x204, "001300"), (0x204, "001000"), (0x220, "0013")])


if __name__ == "__main__":
    unittest.main()
