"""Host tests for nbte/c/nbte_drive.h: CDS driving.mode parsing, the shared /dev/shmem/nbte/drive line, freshness.

Run: python3 -m unittest discover -s tests (from sdk/)
"""
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipUnless(CC, "no C compiler")
class DriveHeader(unittest.TestCase):
    """The header's reader and writer, compiled for the host."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "drive_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        "-I", str(SDK), str(HERE / "drive_host.c"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_host(self, *args):
        return subprocess.run([self.bin, *map(str, args)], check=True, capture_output=True, text=True).stdout.strip()

    def test_cds_mode(self):
        self.assertEqual(self.run_host("cds", '{"mode":4}'), "1 v=1 seq=0 t=0 mode=4 name=sport")
        self.assertEqual(self.run_host("cds", '{"mode":42}'), "1 v=1 seq=0 t=0 mode=42 name=unknown")
        self.assertEqual(self.run_host("cds", '{"other":4}'), "0 v=1 seq=0 t=0 mode=-1 name=none")
        for empty in (0, 15, 63, 255):                      # starting, or the field's "invalid"
            self.assertEqual(self.run_host("cds", '{"mode":%d}' % empty), "0 v=1 seq=0 t=0 mode=-1 name=none")

    def test_35up_has_its_own_numbers(self):
        """There SPORT is 3, which driving.mode uses for the basic mode."""
        self.assertEqual(self.run_host("35up", *range(1, 12)),
                         "dsc_off sport_plus sport comfort comfort_plus unknown eco eco eco basic unknown")

    def test_the_property_that_does_not_move_never_wins(self):
        """A property that repeats one value leaves the mode to the one that changes."""
        self.assertEqual(self.run_host("merge", "0=2", "1=3", "0=4", "1=3", "1=3"), "2 2 4 4 4")
        self.assertEqual(self.run_host("merge", "0=2", "1=2", "1=4", "0=2", "1=2"), "2 2 4 4 2")

    def test_write_read_and_sport(self):
        path = os.path.join(self.tmp, "drive")
        self.run_host("write", path, 5)
        self.assertEqual(self.run_host("read", path, 60), "5 sport_plus sport=1 calm=0")
        self.run_host("write", path, 3)
        with open(path) as f:
            self.assertTrue(f.read().endswith(" mode=3 name=basic\n"))
        self.assertEqual(self.run_host("read", path, 60), "3 basic sport=0 calm=1")
        self.run_host("write", path, 42)
        self.assertEqual(self.run_host("read", path, 60), "42 unknown sport=0 calm=0")

    def test_stale_or_missing_is_none(self):
        path = os.path.join(self.tmp, "old")
        with open(path, "w") as f:
            f.write("v=1 seq=2 t=%d mode=4 name=sport\n" % (int(time.time()) - 1000))
        self.assertEqual(self.run_host("read", path, 180), "-1 none sport=0 calm=0")
        self.assertEqual(self.run_host("read", path, 0), "4 sport sport=1 calm=0")
        self.assertEqual(self.run_host("read", os.path.join(self.tmp, "none"), 0), "-1 none sport=0 calm=0")


if __name__ == "__main__":
    unittest.main()
