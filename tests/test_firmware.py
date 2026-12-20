"""Host tests for nbte/c/nbte_firmware.hpp: a feature's fixed addresses are checked before it runs.

Run: python3 -m unittest discover -s tests (from sdk/)
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CXX = shutil.which("c++") or shutil.which("clang++") or shutil.which("g++")


@unittest.skipUnless(CXX, "no C++ compiler")
class FirmwareCheck(unittest.TestCase):
    """firmwareMismatch over a fake memory of three words (tests/firmware_host.cpp)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = str(Path(cls.tmp) / "firmware_host")
        subprocess.run([CXX, "-std=c++11", "-Wall", "-Wextra", "-Werror", "-I", str(SDK),
                        str(HERE / "firmware_host.cpp"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def first_mismatch(self, *pairs):
        args = [f"{x:x}" for pair in pairs for x in pair]
        return int(subprocess.run([self.bin, *args], check=True, capture_output=True, text=True).stdout)

    def test_all_match(self):
        self.assertEqual(self.first_mismatch((0x1000, 0xe92d4830), (0x1004, 0x00395580), (0x1008, 0xe28fc636)), 3)

    def test_other_word(self):
        self.assertEqual(self.first_mismatch((0x1000, 0xe92d4830), (0x1004, 0x00395581)), 1)

    def test_unreadable_address_is_other_firmware(self):
        self.assertEqual(self.first_mismatch((0x2000, 0)), 0)

    def test_unaligned_address_is_never_read(self):
        self.assertEqual(self.first_mismatch((0x1002, 0x48300039)), 0)

    def test_empty_table_matches(self):
        self.assertEqual(self.first_mismatch(), 0)


if __name__ == "__main__":
    unittest.main()
