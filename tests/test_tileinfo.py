"""Host tests for nbte/c/nbte_tileinfo.h: the live line of a Home tile, its expiry and the names it accepts.

Run: python3 -m unittest discover -s tests (from sdk/)
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipUnless(CC, "no C compiler")
class TileInfoHeader(unittest.TestCase):
    """The header's writer and reader, compiled for the host with the folder in a temporary place."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.dir = os.path.join(cls.tmp, "tile")
        os.mkdir(cls.dir)
        cls.bin = os.path.join(cls.tmp, "tileinfo_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        f'-DNBTE_TILE_INFO_DIR="{cls.dir}"', "-I", str(SDK), str(HERE / "tileinfo_host.c"),
                        "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_host(self, *args):
        return subprocess.run([self.bin, *map(str, args)], check=True, capture_output=True,
                              text=True).stdout.strip()

    def test_write_read_clear(self):
        self.assertEqual(self.run_host("write", "Weather", "12\u00b0C, Overcast", 60), "1")
        self.assertEqual(self.run_host("read", "Weather"), "[12\u00b0C, Overcast]")
        self.run_host("write", "Weather", "9\u00b0C", 60)          # a shorter line leaves no tail
        self.assertEqual(self.run_host("read", "Weather"), "[9\u00b0C]")
        self.run_host("clear", "Weather")
        self.assertEqual(self.run_host("read", "Weather"), "[]")

    def test_newline_becomes_space(self):
        self.run_host("write", "PlayNav", "Turn left\nin 200 m", 60)
        self.assertEqual(self.run_host("read", "PlayNav"), "[Turn left in 200 m]")

    def test_long_line_cut_between_characters(self):
        self.run_host("write", "Long", "a" + "\u00e9" * 40, 60)       # 81 bytes: 63 = "a" + 31 x 2 bytes
        self.assertEqual(self.run_host("read", "Long"), "[a" + "\u00e9" * 31 + "]")

    def test_expired_line_is_dropped(self):
        self.assertEqual(self.run_host("parse", "100 old\n", 101), "[]")
        self.assertEqual(self.run_host("parse", "100 still\n", 100), "[still]")
        self.assertEqual(self.run_host("parse", "garbage", 1), "[]")

    def test_bad_names_refused(self):
        for name in ("", "../x", ".hidden", "a/b", "x" * 33):
            self.assertEqual(self.run_host("write", name, "t", 60), "0", name)


if __name__ == "__main__":
    unittest.main()
