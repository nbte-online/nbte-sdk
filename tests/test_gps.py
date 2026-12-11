"""Host tests for nbte/c/nbte_gps.h: CDS parsing, the shared /dev/shmem/nbte/gps line, freshness, rounding.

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
class GpsHeader(unittest.TestCase):
    """The header's reader and writer, compiled for the host."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "gps_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        "-I", str(SDK), str(HERE / "gps_host.c"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_host(self, *args):
        return subprocess.run([self.bin, *map(str, args)], check=True, capture_output=True, text=True).stdout.strip()

    def test_cds_position_and_extras(self):
        line = self.run_host("cds", '{"GPSPosition":{"latitude":-33.8688197,"longitude":151.2093}}',
                             '{"GPSExtendedInfo":{"altitude":58,"heading":370,"quality":1,"speed":42}}')
        self.assertEqual(line, "v=1 seq=0 t=0 fix=1 lat=-33.868819 lon=151.209300 alt=58 hdg=10 spd=42 q=1")

    def test_city_from_the_map_is_the_last_field(self):
        place = '{"currentPositionDetailedInfo":{"street":"Calle Mayor","houseNumber":"1","crossStreet":"",' \
                '"city":"San Vicente del Raspeig","country":"ES"}}'
        line = self.run_host("cds", '{"GPSPosition":{"latitude":38.54,"longitude":-0.12}}', "{}", place)
        self.assertTrue(line.endswith(" city=San Vicente del Raspeig"), line)
        self.assertNotIn("Mayor", line)                              # never the street
        path = os.path.join(self.tmp, "city")
        with open(path, "w") as f:
            f.write("v=1 seq=3 t=%d fix=1 lat=38.54 lon=-0.12 spd=5 city=K\u0438\u0457\u0432\n" % int(time.time()))
        self.assertTrue(self.run_host("read", path, 60).endswith("[K\u0438\u0457\u0432]"))

    def test_no_fix_from_cds(self):
        # the car sends ~596 deg (0xFFFFFFFF) while the receiver has no position
        line = self.run_host("cds", '{"GPSPosition":{"latitude":596.5232,"longitude":596.5232}}')
        self.assertEqual(line, "v=1 seq=0 t=0 fix=0")

    def test_write_then_read(self):
        path = os.path.join(self.tmp, "gps")
        self.run_host("write", path, 48177100, 11556200)
        with open(path) as f:
            text = f.read()
        self.assertTrue(text.startswith("v=1 seq=1 t=") and text.endswith(" spd=40\n"), text)
        self.run_host("write", path, 48177100, 11556200)            # over the old line: shorter tail cut off
        with open(path) as f:
            self.assertTrue(f.read().startswith("v=1 seq=1 t="))
        self.assertEqual(self.run_host("read", path, 60), "fresh fix=1 lat=48177100 lon=11556200 seq=1 spd=40 []")

    def test_old_or_missing_is_not_fresh(self):
        path = os.path.join(self.tmp, "old")
        with open(path, "w") as f:
            f.write("v=1 seq=9 t=%d fix=1 lat=1.5 lon=-2.25 future=7\n" % (int(time.time()) - 1000))
        self.assertTrue(self.run_host("read", path, 900).startswith("no fix=1 lat=1500000 lon=-2250000"))
        self.assertTrue(self.run_host("read", path, 0).startswith("fresh"))   # 0: any age
        self.assertTrue(self.run_host("read", os.path.join(self.tmp, "none"), 0).startswith("no fix=0"))
        with open(path, "w") as f:
            f.write("v=2 fix=1 lat=1 lon=1\n")
        self.assertTrue(self.run_host("read", path, 0).startswith("no"))

    def test_round(self):
        self.assertEqual(self.run_host("round", 48177100, 2), "4818")
        self.assertEqual(self.run_host("round", -33868819, 2), "-3387")
        self.assertEqual(self.run_host("round", 11554999, 2), "1155")


if __name__ == "__main__":
    unittest.main()
