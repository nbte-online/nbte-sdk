"""Host test for nbte/c/nbte_screen_id.c: forwards Screen calls to the next library and names new windows.

Run: python3 -m unittest tests.test_screen_id -v   (from sdk/)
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
class ScreenIdTest(unittest.TestCase):
    """Builds the shim and a fake libscreen as host libraries and drives them."""

    def build(self, out, *args):
        """Compile with warnings as errors."""
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        *args, "-o", str(out)], check=True)

    def test_names_and_forwards(self):
        with tempfile.TemporaryDirectory() as tmp:
            shim, fake, exe = Path(tmp) / "shim.so", Path(tmp) / "fake.so", Path(tmp) / "host"
            self.build(shim, "-shared", "-fPIC", str(SDK / "nbte_screen_id.c"))
            self.build(fake, "-shared", "-fPIC", str(HERE / "screen_id_fake.c"))
            self.build(exe, str(HERE / "screen_id_host.c"))
            env = dict(os.environ, NBTE_SCREEN_NEXT=str(fake), NBTE_SURFACE_ID="3421")
            run = subprocess.run([str(exe), str(shim), str(fake)], capture_output=True, text=True, env=env)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(run.stdout.strip().splitlines()[-1], "ok")
            self.assertIn("window named 3421", run.stdout)


if __name__ == "__main__":
    unittest.main()
