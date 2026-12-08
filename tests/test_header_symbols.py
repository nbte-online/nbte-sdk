#!/usr/bin/env python3
"""bmw_pluginapp.hpp vs the firmware: builds tests/header_probe.cpp with the QNX cross toolchain and checks that every
imported symbol resolves in the firmware libraries (apps/sdk/check_symbols.py). Skips when the toolchain or the
extracted firmware rootfs is not on this machine."""
import glob
import os
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SDK = os.path.join(REPO, "nbte", "c")
HAVE_TOOLCHAIN = os.path.exists(os.path.join(SDK, ".toolchain", "clang", "bin", "clang"))
HAVE_FIRMWARE = bool(os.environ.get("QNX_FW_LIB") or glob.glob(
    os.path.expanduser("~/.cache/idrive6/firmware/.generations/*/rootfs/opt/hmi/ID5/lib/libAppFramework.A.so")))


@unittest.skipUnless(HAVE_TOOLCHAIN, "QNX cross toolchain (nbte/c/.toolchain) missing")
@unittest.skipUnless(HAVE_FIRMWARE, "extracted firmware rootfs missing")
class HeaderSymbolsTest(unittest.TestCase):
    def test_every_header_symbol_resolves(self):
        result = subprocess.run([sys.executable, "-m", "nbte.check_symbols"], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RESULT: all symbols resolve", result.stdout)


if __name__ == "__main__":
    unittest.main()
