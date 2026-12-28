"""Host tests for nbte/c/nbte_power.h: the working and idle rates, the owner's file, redrawing only on change.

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
class PowerHeader(unittest.TestCase):
    """The header compiled for the host; the app under test asks for 100 ms at work, 500 idle, 300 to settle."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "power_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        "-I", str(SDK), str(HERE / "power_host.c"), "-o", cls.bin], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_host(self, *args, conf=None):
        """The program's output, with `conf` as the owner's file (None = there is none)."""
        path = Path(self.tmp, "power.conf")
        path.unlink(missing_ok=True)
        if conf is not None:
            path.write_text(conf)
        return subprocess.run([self.bin, *args], check=True, capture_output=True, text=True,
                              cwd=self.tmp).stdout.strip()

    def test_slows_down_when_idle_and_wakes_at_once(self):
        self.assertEqual(self.run_host("steps", *"100000100"), "100 100 100 500 500 500e 100 100 100")

    def test_background_full_never_slows_down(self):
        self.assertEqual(self.run_host("steps", *"000000", conf="background=full\n"), "100 100 100 100 100 100")

    def test_settle_zero_slows_down_at_once_but_not_at_work(self):
        self.assertEqual(self.run_host("steps", *"1100", conf="settle_ms=0\n"), "100 100 500 500")

    def test_the_line_for_one_app_wins(self):
        conf = ("# owner\r\ntach.background = full\r\nbackground=eco\r\nidle_ms=900\r\n"
                "other.idle_ms=7000\r\ntac.redraw=always")
        self.assertEqual(self.run_host("show", conf=conf), "full=1 always=0 active=100 idle=900 settle=300")

    def test_nonsense_keeps_the_app_s_values(self):
        conf = "idle_ms=fast\nactive_ms=\nbackground\n=5\n\nsettle_ms=-1\n"
        self.assertEqual(self.run_host("show", conf=conf), "full=0 always=0 active=100 idle=500 settle=300")

    def test_values_out_of_range_are_cut(self):
        self.assertEqual(self.run_host("show", conf="active_ms=0\nidle_ms=999999\n"),
                         "full=0 always=0 active=10 idle=10000 settle=300")
        self.assertEqual(self.run_host("show", conf="active_ms=800\nidle_ms=50\n"),
                         "full=0 always=0 active=800 idle=800 settle=300")

    def test_only_a_change_is_drawn(self):
        self.assertEqual(self.run_host("changed", "a", "a", "b", "b", "a", ""), "101011")
        self.assertEqual(self.run_host("changed", "a", "a", "a", conf="redraw=always"), "111")


if __name__ == "__main__":
    unittest.main()
