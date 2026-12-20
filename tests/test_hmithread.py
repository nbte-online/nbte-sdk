"""Host tests for nbte/c/nbte_hmithread.hpp: who may point CFocusEvent::perform to a dispatcher, and when it goes back.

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
STOCK, MINE, OTHER = 0x10CD298, 0x7801234, 0x7905678


@unittest.skipUnless(CXX, "no C++ compiler")
class HmiThreadSlot(unittest.TestCase):
    """hmiSlotAction over the word in the vtable entry (tests/hmithread_host.cpp)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = str(Path(cls.tmp) / "hmithread_host")
        subprocess.run([CXX, "-std=c++11", "-Wall", "-Wextra", "-Werror", "-I", str(SDK),
                        str(HERE / "hmithread_host.cpp"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def action(self, mode, now, mapped=True):
        args = [mode, f"{now:x}", f"{STOCK:x}", f"{MINE:x}", "1" if mapped else "0"]
        out = subprocess.run([self.bin, *args], check=True, capture_output=True, text=True).stdout.split()
        self.assertEqual(out[1], "2")   # both firmware words are checked
        return out[0]

    def test_install_over_stock(self):
        self.assertEqual(self.action("install", STOCK), "write")

    def test_install_twice_keeps(self):
        self.assertEqual(self.action("install", MINE), "keep")

    def test_another_loaded_plugin_keeps_its_hook(self):
        self.assertEqual(self.action("install", OTHER, mapped=True), "refuse")

    def test_unloaded_code_is_taken_over(self):
        self.assertEqual(self.action("install", OTHER, mapped=False), "write")

    def test_remove_own_hook(self):
        self.assertEqual(self.action("remove", MINE), "write")

    def test_remove_leaves_others_and_stock(self):
        self.assertEqual(self.action("remove", OTHER), "keep")
        self.assertEqual(self.action("remove", STOCK), "keep")


if __name__ == "__main__":
    unittest.main()
