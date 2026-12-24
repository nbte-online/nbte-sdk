"""Host test for nbte/c/nbte_appview.c: the run file parser and the window size.

Run: python3 -m unittest tests.test_appview -v   (from sdk/)
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipUnless(CC, "no C compiler")
class AppViewTest(unittest.TestCase):
    """Builds appview_host.c with nbte_appview.c for the host and runs it."""

    def test_parse_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "appview_host"
            subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                            "-I", str(SDK), str(HERE / "appview_host.c"), str(SDK / "nbte_appview.c"),
                             str(SDK / "nbte_overlay.c"),
                            str(SDK / "nbte_screen.c"), str(SDK / "nbte_draw.c"), "-o", str(exe)],
                           check=True)
            run = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(run.stdout.strip(), "ok")


if __name__ == "__main__":
    unittest.main()
