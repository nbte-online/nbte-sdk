"""Host tests for nbte/c/nbte_speller.hpp: the text on its way to a stock text field.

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
class SpellerQueue(unittest.TestCase):
    """spellerPut and spellerTake (tests/speller_host.cpp)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = str(Path(cls.tmp) / "speller_host")
        subprocess.run([CXX, "-std=c++11", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-I", str(SDK),
                        str(HERE / "speller_host.cpp"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_queue(self, *steps):
        out = subprocess.run([self.bin, *steps], check=True, capture_output=True, text=True).stdout
        return [line.strip() for line in out.splitlines()]

    def units(self, text):
        put, taken = self.run_queue(text, "-")
        self.assertEqual(put, "put 1")
        return [int(unit, 16) for unit in taken.split()]

    def test_latin_cyrillic_and_keys(self):
        text = "BMW їжак €\b\f\n"
        self.assertEqual(self.units(text), [ord(c) for c in text])

    def test_what_a_field_cannot_show_becomes_a_question_mark(self):
        self.assertEqual(self.units("a😀b"), [ord(c) for c in "a?b"])

    def test_broken_utf8(self):
        out = subprocess.run([self.bin, b"a\xd0", b"\x80z", "-"], check=True, capture_output=True, text=True).stdout
        self.assertEqual(out.splitlines()[-1].split(), ["61", "3f", "3f", "7a"])

    def test_too_long_text_is_refused_whole(self):
        self.assertEqual(self.run_queue("ab", "x" * 255, "-"), ["put 1", "put 0", "61 62"])

    def test_the_ring_goes_round(self):
        steps = self.run_queue("x" * 200, "-", "y" * 256, "-", "z", "-")
        self.assertEqual([steps[0], steps[2], steps[4]], ["put 1"] * 3)
        self.assertEqual(steps[3].split(), ["79"] * 256)
        self.assertEqual(steps[5], "7a")


if __name__ == "__main__":
    unittest.main()
