"""Host test of nbte_theme.h: the accent of a registry patched by nbte.theme is read back by the C side."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from nbte import theme

C_FOLDER = Path(__file__).resolve().parent.parent / "nbte" / "c"
CC = shutil.which("cc")
PROGRAM = r"""
#include "nbte_theme.h"
#include <stdio.h>
int main(int argc, char **argv) {
    printf("%08X\n", (unsigned)nbte_theme_accent_from(argv[argc - 1], 0x11223344u));
    return 0;
}
"""
FALLBACK = "11223344"


def entry(name, value):
    """One registry entry with a plain colour."""
    key = bytes([10, len(name) + 2, 18, len(name)]) + name.encode()
    body = key + b"\x10\x00\x1d" + theme.colour_bytes(value)
    return bytes([10, len(body)]) + body


@unittest.skipUnless(CC, "no C compiler")
class ThemeAccentTest(unittest.TestCase):
    """What an app gets for each state of the registry."""

    @classmethod
    def setUpClass(cls):
        cls.holder = tempfile.TemporaryDirectory()
        cls.folder = Path(cls.holder.name)
        subprocess.run([CC, "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-I", str(C_FOLDER), "-x", "c", "-",
                        "-o", str(cls.folder / "accent")], input=PROGRAM, text=True, check=True)

    @classmethod
    def tearDownClass(cls):
        cls.holder.cleanup()

    def accent(self, registry):
        """The accent the C side reads from these registry bytes; None = no such file."""
        path = self.folder / "registry.pbc"
        path.unlink(missing_ok=True)
        if registry is not None:
            path.write_bytes(registry)
        return subprocess.run([str(self.folder / "accent"), str(path)], capture_output=True, text=True,
                              check=True).stdout.strip()

    def test_a_theme_is_followed_and_stock_is_not(self):
        stock = entry("Focusable_Active", 0xFFFFFFFF) + entry("Highlighted_Active", 0xFF9D00FF)
        self.assertEqual(self.accent(stock), FALLBACK)
        amber, _, _ = theme.apply_theme(stock, {"Highlighted_Active": "#FFB000"})
        self.assertEqual(self.accent(amber), "FFB000FF")

    def test_an_unreadable_registry_gives_the_fallback(self):
        cut = entry("Highlighted_Active", 0xFFB000FF)[:-2]
        for registry in (None, b"", cut, entry("Highlighted_Inactive", 0xFFB000FF)):
            self.assertEqual(self.accent(registry), FALLBACK)


if __name__ == "__main__":
    unittest.main()
