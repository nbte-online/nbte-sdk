"""Host checks for the notification file: the C header, the Python module and the shell line write the same."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nbte import notify


class NotifyTest(unittest.TestCase):
    """Use a private directory for every writer."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        directory = patch.object(notify, "DIRECTORY", self.root)
        directory.start()
        self.addCleanup(directory.stop)

    def test_write_raises_seq(self):
        self.assertEqual(notify.read("App"), (0, ""))
        for name in ("", "../App", "a.b", "A B"):
            with self.assertRaises(ValueError):
                notify.write(name, "Hi")
        for text in ("", "bad\tfield", "\u0416"):
            with self.assertRaises(ValueError):
                notify.write("App", text)
        self.assertEqual(notify.write("App", "x" * 80), 1)
        self.assertEqual(notify.read("App"), (1, "x" * 60))
        self.assertEqual(notify.write("App", "Storm warning"), 2)
        self.assertEqual(notify.read("App"), (2, "Storm warning"))
        self.assertFalse((self.root / "App.txt.tmp").exists())

    def test_parse(self):
        for text in ("", "0x\nHi", "1", "1\n", "1\nbad\tfield", "1234567890\nToo long seq", "-1\nHi"):
            self.assertEqual(notify.parse(text), (0, ""), text)
        self.assertEqual(notify.parse("7\nHello\nmore"), (7, "Hello"))
        self.assertEqual(notify.parse("7\nHello"), (7, "Hello"))

    def test_interop_with_c(self):
        program = r'''
#include "nbte_notify.h"
int main(void) {
    unsigned seq;
    char text[8];
    if (!nbte_notify("../bad", "x") || !nbte_notify("App", "") || !nbte_notify("App", "bad\tx")) return 1;
    if (nbte_notify_read("Test_1-a", &seq, text, sizeof text) || seq != 4 || strcmp(text, "From Py")) return 2;
    return nbte_notify("Test_1-a", "From C");
}
'''
        include = Path(notify.__file__).parent / "c"
        for compiler, language in (("cc", "c"), ("c++", "c++")):
            (self.root / "Test_1-a.txt").unlink(missing_ok=True)
            for _ in range(3):
                notify.write("Test_1-a", "x")
            notify.write("Test_1-a", "From Py")
            exe = self.root / "check"
            args = [compiler, "-x", language, "-I", str(include), f'-DNBTE_NOTIFY_DIR="{self.root}"']
            subprocess.run(args + ["-", "-o", str(exe)], input=program, text=True, check=True)
            subprocess.run([str(exe)], check=True)
            self.assertEqual(notify.read("Test_1-a"), (5, "From C"))

    @unittest.skipUnless(shutil.which("sh"), "no sh")
    def test_shell_line(self):
        notify.write("App", "first")
        subprocess.run(["sh", "-c", notify.shell_line("App", "it's late")], check=True)
        self.assertEqual(notify.read("App"), (2, "it's late"))
        (self.root / "Other.txt").write_text("junk\n")
        subprocess.run(["sh", "-c", notify.shell_line("Other", "fresh")], check=True)
        self.assertEqual(notify.read("Other"), (1, "fresh"))
        with self.assertRaises(ValueError):
            notify.shell_line("A;B", "x")

    def test_cli_print(self):
        with patch("builtins.print") as printed:
            self.assertEqual(notify.main(["Weather", "Rain soon", "--print"]), 0)
        self.assertIn("Weather.txt", printed.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
