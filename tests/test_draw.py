"""Host tests for apps/sdk/nbte_draw.c: PNG structure, zlib decode, exact pixels, QNX freestanding build.

Run: python3 -m unittest discover -s apps/sdk/tests -v
"""
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


def read_png(data):
    """Validates chunk framing and CRCs, returns (width, height, rows of RGBA tuples)."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad signature"
    pos, chunks = 8, []
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        assert zlib.crc32(kind + body) == crc, "bad CRC in %r" % kind
        chunks.append((kind, body))
        pos += 12 + length
    kinds = [k for k, _ in chunks]
    assert kinds[0] == b"IHDR" and kinds[-1] == b"IEND", kinds
    w, h, depth, ctype, comp, filt, interlace = struct.unpack(">IIBBBBB", chunks[0][1])
    assert (depth, ctype, comp, filt, interlace) == (8, 6, 0, 0, 0)
    raw = zlib.decompress(b"".join(b for k, b in chunks if k == b"IDAT"))
    stride = 4 * w
    assert len(raw) == h * (1 + stride), "decoded size"
    rows, prev = [], bytearray(stride)
    for y in range(h):
        f, line = raw[y * (1 + stride)], bytearray(raw[y * (1 + stride) + 1:(y + 1) * (1 + stride)])
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if f == 0:
                pred = 0
            elif f == 1:
                pred = a
            elif f == 2:
                pred = b
            elif f == 3:
                pred = (a + b) // 2
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
            else:
                raise AssertionError("filter %d" % f)
            line[i] = (line[i] + pred) & 255
        rows.append([tuple(line[x * 4:x * 4 + 4]) for x in range(w)])
        prev = line
    return w, h, rows


class DrawTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CC:
            raise unittest.SkipTest("no host C compiler")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.exe = cls.dir / "draw_host"
        build = subprocess.run(
            [CC, "-O2", "-Wall", "-Wextra", "-Werror", "-std=c11", "-D_POSIX_C_SOURCE=200809L",
             "-o", str(cls.exe), str(HERE / "draw_host.c"), str(SDK / "nbte_draw.c")],
            capture_output=True, text=True)
        if build.returncode:
            raise AssertionError("host build failed:\n" + build.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_cli(self, *args):
        out = subprocess.run([str(self.exe), *map(str, args)], capture_output=True, text=True, check=True)
        return out.stdout

    def render(self, name, *args):
        path = self.dir / name
        self.run_cli(args[0], path, *args[1:])
        return path.read_bytes()

    def test_gauge_sizes_and_modes(self):
        for w, h in ((378, 243), (800, 480)):
            packed = self.render("g.png", "gauge", w, h, 72)
            stored = self.render("gs.png", "gauge", w, h, 72, "stored")
            pw, ph, rows = read_png(packed)
            self.assertEqual((pw, ph), (w, h))
            self.assertEqual(read_png(stored)[2], rows, "deflate and stored decode differently")
            self.assertLess(len(packed), len(stored) // 5, "compression ineffective")
            self.assertEqual(rows[0][0][3], 0, "corner outside the panel must stay transparent")
            self.assertEqual(rows[h // 2][4][3], 220, "panel alpha")

    def test_gauge_value_moves_needle(self):
        _, _, low = read_png(self.render("a.png", "gauge", 378, 243, 0))
        _, _, high = read_png(self.render("b.png", "gauge", 378, 243, 100))
        self.assertNotEqual(low, high)

    def test_pattern_pixels(self):
        for mode in ((), ("stored",)):
            w, h, px = read_png(self.render("p.png", "pattern", *mode))
            self.assertEqual((w, h), (64, 32))
            self.assertEqual(px[1][1], (255, 0, 0, 255), "opaque fill")
            self.assertEqual(px[5][5], (127, 0, 128, 255), "half blue over red")
            self.assertEqual(px[10][10], (0, 0, 255, 128), "half blue over transparent")
            self.assertEqual(px[31][63], (0, 0, 0, 0), "untouched background")
            self.assertEqual(px[16][24], (0, 255, 0, 255), "disc centre")
            self.assertEqual(px[16][31][3], 0, "outside the disc")
            edge = px[16][29][3]
            self.assertTrue(0 < edge < 255, "anti-aliased disc edge, got %d" % edge)
            self.assertEqual(px[1][48], (255, 255, 255, 255), "line body")
            self.assertEqual(px[2][48], (255, 255, 255, 255), "line body")
            self.assertEqual(px[4][48][3], 0, "line has width 2")
            # Digit '8' at scale 2: top row of the glyph is .###. -> x 36..41 lit, x 34 dark.
            self.assertEqual(px[8][36], (255, 255, 0, 255))
            self.assertEqual(px[8][34][3], 0)
            # Quarter arc 0..90 degrees: lower right of (50, 22) only.
            self.assertEqual(px[22 + 6][50 + 2], (0, 255, 255, 255), "inside the quarter")
            self.assertEqual(px[22 - 7][50 + 2][3], 0, "upper half is outside the sweep")
            self.assertEqual(px[22 + 6][50 - 4][3], 0, "left half is outside the sweep")

    def test_bench_reports(self):
        lines = dict(l.split(" ", 1) for l in self.run_cli("bench", 378, 243, 3).splitlines())
        self.assertEqual(set(lines), {"draw", "stored", "deflate"})

    @unittest.skipUnless((SDK / ".toolchain" / "clang" / "bin" / "clang").exists(), "QNX toolchain not installed")
    def test_qnx_freestanding_build(self):
        obj = self.dir / "nbte_draw.o"
        script = 'source "%s/qnx-build.sh" && _qnx_compile "%s" "%s"' % (SDK, obj, SDK / "nbte_draw.c")
        build = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        nm = SDK / ".toolchain" / "llvm" / "bin" / "llvm-nm"
        undefined = subprocess.run([str(nm), "-u", str(obj)], capture_output=True, text=True, check=True).stdout.split()
        allowed = {"U", "memcpy", "memset", "__aeabi_memcpy", "__aeabi_memset", "__aeabi_memclr",
                   "__aeabi_memcpy4", "__aeabi_memset4", "__aeabi_memclr4", "__aeabi_memclr8",
                   "__aeabi_uidiv", "__aeabi_idiv", "__aeabi_uidivmod", "__aeabi_idivmod",
                   "__aeabi_uldivmod", "__aeabi_ldivmod"}
        self.assertFalse(set(undefined) - allowed, "unexpected imports: %s" % sorted(set(undefined) - allowed))


if __name__ == "__main__":
    unittest.main()
