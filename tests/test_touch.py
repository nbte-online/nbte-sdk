"""Host test of nbte/c/nbte_touch.c (BPF touch reports): parse on the host, and the QNX freestanding build."""
import os
import pathlib
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = os.environ.get("CC", "cc")


class TouchTest(unittest.TestCase):
    """nbte_touch parses a BPF buffer into touch events and builds for the unit."""

    def test_parse_on_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = pathlib.Path(tmp) / "touch_host"
            subprocess.run([CC, "-std=c11", "-Wall", "-Wextra", "-Werror", "-I", str(SDK), "-o", str(exe),
                            str(HERE / "touch_host.c"), str(SDK / "nbte_touch.c")], check=True)
            out = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertIn("touch ok", out.stdout)

    def test_qnx_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            obj = pathlib.Path(tmp) / "touch.o"
            script = 'source "%s/qnx-build.sh" && _qnx_compile "%s" "%s"' % (SDK, obj, SDK / "nbte_touch.c")
            r = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
            if r.returncode == 127 or "not found" in r.stderr:
                self.skipTest("no QNX cross compiler here")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(obj.exists())


if __name__ == "__main__":
    unittest.main()
