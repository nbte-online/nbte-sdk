#!/usr/bin/env python3
"""Cross-language proof that nbte/c/nbte_bus.hpp (C/C++) and nbte/bus.py (Python) speak the same
nbus wire. Compiles test_nbus.c on the host, then:
  - the C client calls a Python bus.Server (ping, echo),
  - the C side publishes a state file that Python reads,
  - Python publishes a state file that the C side reads.
Skips cleanly if no C compiler or the package is not importable. No car, no emulator, loopback only."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

try:
    from nbte import bus
except Exception:                                    # pragma: no cover - package layout changed
    bus = None

CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipIf(bus is None, "nbte.bus not importable")
@unittest.skipIf(CC is None, "no C compiler on PATH")
class TestNbusInterop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "test_nbus")
        r = subprocess.run([CC, "-O1", "-Wall", "-o", cls.bin, str(HERE / "test_nbus.c")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise unittest.SkipTest(f"test_nbus.c did not build on host:\n{r.stderr}")

    def _run(self, *args, env=None):
        return subprocess.run([self.bin, *args], capture_output=True, text=True, timeout=10, env=env)

    def test_c_client_calls_python_server(self):
        seen = {}
        with bus.serve({"ping": lambda _: "pong", "echo": lambda a: (seen.update(a) or a)}) as srv:
            out = self._run("call", str(srv.port)).stdout
        self.assertIn("ping ok=1 body=", out)
        self.assertIn("pong", out)
        self.assertIn("echo ok=1", out)
        self.assertEqual(seen, {"from": "c", "n": 7})     # Python actually received the C-built args

    def test_python_reads_c_written_state(self):
        path = os.path.join(self.tmp, "from_c")
        self.assertIn("wrote", self._run("write", path).stdout)
        self.assertEqual(bus.read_state(path), ("netlink", {"online": True, "iface": "en5"}))

    def test_c_reads_python_written_state(self):
        path = os.path.join(self.tmp, "from_py")
        bus.publish_state(path, "weather", {"tempC": -3, "sky": "snow"})
        out = self._run("read", path).stdout
        self.assertIn('"m":"weather"', out)
        self.assertIn('"tempC":-3', out)


    # ---- capabilities: names from nbtapp.ini, same file both languages ------------------------------------------

    def _caps(self):
        d = tempfile.mkdtemp(dir=self.tmp)
        return d, dict(os.environ, NBTE_CAPS=os.path.join(d, "caps"))

    def test_python_uses_c_provided_capability(self):
        d, env = self._caps()
        self.assertIn("provided", self._run("provide", "internet", '{"online":true,"stack":"/idrive"}', env=env).stdout)
        os.environ["NBTE_CAPS"] = env["NBTE_CAPS"]
        try:
            v = bus.use("internet")
        finally:
            del os.environ["NBTE_CAPS"]
        self.assertEqual((v["online"], v["stack"]), (True, "/idrive"))
        self.assertIsInstance(v["ts"], int)

    def test_c_uses_python_provided_capability(self):
        d, env = self._caps()
        os.environ["NBTE_CAPS"] = env["NBTE_CAPS"]
        try:
            bus.provide("internet", {"online": True, "stack": "default"})
        finally:
            del os.environ["NBTE_CAPS"]
        self.assertIn('"stack":"default"', self._run("use", "internet", env=env).stdout)
        self.assertEqual(self._run("inet", "-", env=env).stdout.strip(), "stack=")      # default -> "" (no SOCK)

    def test_c_degrades_without_provider_or_when_stale_or_offline(self):
        d, env = self._caps()
        self.assertEqual(self._run("inet", "-", env=env).stdout.strip(), "none")         # nothing installed
        os.environ["NBTE_CAPS"] = env["NBTE_CAPS"]
        try:
            bus.provide("internet", {"online": True, "stack": "/idrive"}, now=1000)     # provider died long ago
            self.assertIn("use error -7", self._run("use", "internet", env=env).stdout)
            bus.provide("internet", {"online": False, "stack": "/idrive"})              # alive, but offline
        finally:
            del os.environ["NBTE_CAPS"]
        self.assertEqual(self._run("inet", "-", env=env).stdout.strip(), "none")
        self.assertEqual(self._run("provide", "x", "{}", env=env).returncode, 0)         # empty object -> {"ts":N}
        self.assertIn('"a":{"ts":', self._run("use", "x", env=env).stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
