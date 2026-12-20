"""Host tests for nbte/c/nbte_deck_rows.h's text conversions: UTF-16 for the HMI list cells, Latin-1 for char cells.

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
class DeckRowsText(unittest.TestCase):
    """nbte_utf16 and nbte_latin1, compiled for the host."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "deckrows_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-Wall", "-Wextra", "-Werror", "-I", str(SDK),
                        str(HERE / "deckrows_host.c"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def utf16(self, text, cap=120):
        out = subprocess.run([self.bin, "utf16", text, str(cap)], check=True, capture_output=True,
                             text=True).stdout.split()
        return int(out[0]), "".join(chr(int(u, 16)) for u in out[1:]), out[1:]

    def test_cyrillic_and_latin(self):
        self.assertEqual(self.utf16("Погода 12\u00b0C")[1], "Погода 12\u00b0C")

    def test_past_bmp_is_a_surrogate_pair(self):
        count, _, units = self.utf16("a\U0001F600")
        self.assertEqual((count, units), (3, ["0061", "d83d", "de00"]))

    def test_cut_at_capacity_keeps_pairs_whole(self):
        self.assertEqual(self.utf16("Привіт", 4)[1], "При")
        self.assertEqual(self.utf16("ab\U0001F600", 4)[2], ["0061", "0062"])

    def test_broken_utf8_becomes_question_mark(self):
        out = subprocess.run([self.bin, "utf16", "a\udc80b".encode("utf-8", "surrogateescape"), "10"],
                             check=True, capture_output=True, text=True).stdout.split()
        self.assertEqual(out[1:], ["0061", "003f", "0062"])

    def test_latin1_keeps_accents_drops_cyrillic(self):
        out = subprocess.run([self.bin, "latin1", "Caf\u00e9 Щ"], check=True, capture_output=True,
                             text=True).stdout.strip()
        self.assertEqual(out, "436166e9203f")


if __name__ == "__main__":
    unittest.main()
