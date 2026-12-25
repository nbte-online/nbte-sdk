"""Host tests of nbte.png, the stdlib PNG writer and reader."""
import struct
import unittest
import zlib

from nbte import png


def decode(data):
    """(width, height, colour type, raw scanlines) of a single-IDAT PNG."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    chunks, offset = {}, 8
    while offset < len(data):
        length, kind = struct.unpack_from(">I4s", data, offset)
        body = data[offset + 8:offset + 8 + length]
        crc = struct.unpack_from(">I", data, offset + 8 + length)[0]
        assert crc == zlib.crc32(kind + body)
        chunks[kind] = body
        offset += 12 + length
    width, height, _depth, colour = struct.unpack_from(">IIBB", chunks[b"IHDR"])
    return width, height, colour, zlib.decompress(chunks[b"IDAT"])


class PngTests(unittest.TestCase):
    def test_rgb_round_trip(self):
        pixels = bytes(range(2 * 2 * 3))
        width, height, colour, raw = decode(png.encode(2, 2, pixels))
        self.assertEqual((width, height, colour), (2, 2, 2))
        self.assertEqual(raw, b"\0" + pixels[:6] + b"\0" + pixels[6:])

    def test_rgba_colour_type(self):
        self.assertEqual(decode(png.encode(1, 1, b"\1\2\3\4", "rgba"))[2], 6)

    def test_short_pixels_rejected(self):
        with self.assertRaises(ValueError):
            png.encode(2, 2, b"\0" * 11)

    def test_crop(self):
        pixels = bytes(y * 4 + x for y in range(3) for x in range(4))       # 4 x 3, one byte per "pixel"
        self.assertEqual(png.crop(4, pixels, (1, 1, 3, 3), "rgb")[:2], (2, 2))
        rgb = b"".join(bytes([p] * 3) for p in pixels)
        self.assertEqual(png.crop(4, rgb, (1, 1, 3, 3))[2], bytes([5] * 3 + [6] * 3 + [9] * 3 + [10] * 3))

    def test_decode_round_trip(self):
        pixels = bytes(range(3 * 2 * 4))
        self.assertEqual(png.decode(png.encode(3, 2, pixels, "rgba")), (3, 2, "rgba", pixels))

    def test_grey_modes_survive_a_round_trip(self):
        for mode, channels in (("gray", 1), ("graya", 2)):
            pixels = bytes(range(6 * channels))
            self.assertEqual(png.decode(png.encode(3, 2, pixels, mode)), (3, 2, mode, pixels))

    def test_decode_every_filter(self):
        # 2 x 5 RGB, one scanline per filter type, each line encoding the same pixels (10, 20, 30) (40, 60, 80)
        lines = [
            bytes([0, 10, 20, 30, 40, 60, 80]),
            bytes([1, 10, 20, 30, 30, 40, 50]),                 # Sub: minus the left pixel
            bytes([2, 0, 0, 0, 0, 0, 0]),                       # Up: minus the line above
            bytes([3, 5, 10, 15, 15, 20, 25]),                  # Average of left and above
            bytes([4, 0, 0, 0, 0, 0, 0]),                       # Paeth: predictor is the line above here
        ]
        header = struct.pack(">IIBBBBB", 2, 5, 8, 2, 0, 0, 0)
        data = (b"\x89PNG\r\n\x1a\n" + png._chunk(b"IHDR", header)
                + png._chunk(b"IDAT", zlib.compress(b"".join(lines))) + png._chunk(b"IEND", b""))
        self.assertEqual(png.decode(data), (2, 5, "rgb", bytes([10, 20, 30, 40, 60, 80]) * 5))

    def test_decode_rejects_other_data(self):
        with self.assertRaises(ValueError):
            png.decode(b"GIF89a" + bytes(40))

    def test_the_size_is_read_without_unpacking(self):
        self.assertEqual(png.size(png.encode(7, 3, bytes(63))), (7, 3))

    def test_no_more_is_unpacked_than_the_header_says(self):
        swollen = png.encode(40, 400, bytes(48000)).replace(struct.pack(">II", 40, 400), struct.pack(">II", 40, 4))
        self.assertEqual(png.decode(swollen), (40, 4, "rgb", bytes(480)))

    def test_damaged_data_is_a_value_error(self):
        good = png.encode(40, 40, bytes(range(240)) * 20)
        for data in (good[:60], good[:-30]):
            with self.subTest(len(data)), self.assertRaises(ValueError):
                png.decode(data)


if __name__ == "__main__":
    unittest.main()
