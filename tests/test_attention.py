"""Host checks for the shared C, C++ and Python attention file."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nbte import attention


class AttentionTest(unittest.TestCase):
    """Use a private directory for both sides of the contract."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        directory = patch.object(attention, "DIRECTORY", self.root)
        directory.start()
        self.addCleanup(directory.stop)

    def test_files(self):
        self.assertEqual(attention.read("App"), (0, ""))
        for name in ("", "../App", "a.b", "A B", "a\n"):
            with self.assertRaises(ValueError):
                attention.write(name, 1)
        attention.write("App", 120, "x" * 50)
        self.assertEqual(attention.read("App"), (99, "x" * 40))
        with self.assertRaises(ValueError):
            attention.write("App", 1, "bad\tfield")
        self.assertFalse((self.root / "App.txt.tmp").exists())
        attention.clear("App")
        self.assertEqual(attention.read("App"), (0, ""))

    def test_parse(self):
        for text in ("", "0\nOld", "-3", "2x", " 3", "1.5"):
            self.assertEqual(attention.parse(text), (0, ""))
        self.assertEqual(attention.parse("005\nSetup\nmore"), (5, "Setup"))
        self.assertEqual(attention.parse("12345\nBad\tfield"), (99, ""))

    def test_interop(self):
        program = r'''
#include "nbte_attention.h"
int main(void) {
    char reason[5];
    int n;
    if (!nbte_attention_set("../bad", 1, "Bad")) return 1;
    if (nbte_attention_read("Test_1-a", &n, reason, sizeof reason) || n != 99 || strcmp(reason, "Choo")) return 2;
    if (nbte_attention_clear("Test_1-a")) return 3;
    if (nbte_attention_read("Test_1-a", &n, 0, 0) || n) return 4;
    return nbte_attention_set("Test_1-a", 3, "Setup");
}
'''
        include = Path(attention.__file__).parent / "c"
        for compiler, language in (("cc", "c"), ("c++", "c++")):
            (self.root / "Test_1-a.txt").write_text("999\nChoose a city\n")
            exe = self.root / "check"
            args = [compiler, "-x", language, "-I", str(include), f'-DNBTE_ATTENTION_DIR="{self.root}"']
            subprocess.run(args + ["-", "-o", str(exe)], input=program, text=True, check=True)
            subprocess.run([str(exe)], check=True)
            self.assertEqual(attention.read("Test_1-a"), (3, "Setup"))
