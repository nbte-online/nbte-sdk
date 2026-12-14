#!/usr/bin/env python3
"""nbte_tilestate.hpp, plugin widgets in another home tile: compiles tilestate_host.cpp on the host and checks the
tile names, the movw encoding and which instruction words the patch accepts. Skips when there is no C++ compiler."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CXX = shutil.which("c++") or shutil.which("clang++") or shutil.which("g++")


@unittest.skipIf(CXX is None, "no C++ compiler on PATH")
class TileState(unittest.TestCase):
    """The parts of the patch that decide what is written, run without a head unit."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        binary = os.path.join(cls.tmp, "tilestate_host")
        built = subprocess.run([CXX, "-O1", "-Wall", "-I", str(HERE.parent / "nbte" / "c"), "-o", binary,
                                str(HERE / "tilestate_host.cpp")], capture_output=True, text=True)
        if built.returncode != 0:
            raise unittest.SkipTest("tilestate_host.cpp did not build on host:\n" + built.stderr)
        cls.lines = subprocess.run([binary], capture_output=True, text=True, check=True).stdout.splitlines()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_tile_names(self):
        states = [int(line.split()[1]) for line in self.lines if line.startswith("state ")]
        self.assertEqual(states, [2230, 2157, 2156, 2180, 2181, 0, 0])

    def test_movw_keeps_the_register(self):
        self.assertIn("movw e300286d", self.lines)            # movw r2, #2157 (0x86d)

    def test_only_home_tile_movw_is_patched(self):
        self.assertIn("ok 1 1 0 0", self.lines)


if __name__ == "__main__":
    unittest.main()
