"""Host tests for nbte/c/nbte_vehicle.h: CDS fuel and odometer parsing, the shared /dev/shmem/nbte/vehicle line.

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
FUEL = '{"fuel":{"range":542,"reserve":0,"tanklevel":46}}'      # as the emulator's HMI answers sensors.fuel


@unittest.skipUnless(CC, "no C compiler")
class VehicleHeader(unittest.TestCase):
    """The header's reader and writer, compiled for the host."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "vehicle_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        "-I", str(SDK), str(HERE / "vehicle_host.c"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_host(self, *args):
        return subprocess.run([self.bin, *map(str, args)], check=True, capture_output=True, text=True).stdout.strip()

    def test_values_come_from_two_cds_names(self):
        self.assertEqual(self.run_host("cds", FUEL, '{"odometer":123456}'),
                         "1 1 v=1 seq=0 t=0 fuel=46 range=542 odometer=123456")

    def test_error_answer_keeps_what_is_known(self):
        self.assertEqual(self.run_host("cds", FUEL, '{"error":400}'), "1 0 v=1 seq=0 t=0 fuel=46 range=542 odometer=-1")

    def test_impossible_values_are_unknown(self):
        self.assertEqual(self.run_host("cds", '{"fuel":{"range":65535,"tanklevel":-1}}', '{"odometer":16777215}'),
                         "1 1 v=1 seq=0 t=0 fuel=-1 range=-1 odometer=-1")

    def test_write_and_read(self):
        path = os.path.join(self.tmp, "vehicle")
        self.run_host("write", path, FUEL)
        self.assertEqual(self.run_host("read", path, 180), "1 fuel=46 range=542 odometer=-1")

    def test_stale_or_missing_is_unknown(self):
        path = os.path.join(self.tmp, "old")
        with open(path, "w") as f:
            f.write("v=1 seq=2 t=%d fuel=46 range=542 odometer=9\n" % (int(time.time()) - 1000))
        self.assertEqual(self.run_host("read", path, 180), "0 fuel=-1 range=-1 odometer=-1")
        self.assertEqual(self.run_host("read", path, 0), "1 fuel=46 range=542 odometer=9")
        self.assertEqual(self.run_host("read", os.path.join(self.tmp, "none"), 0), "0 fuel=-1 range=-1 odometer=-1")


if __name__ == "__main__":
    unittest.main()
