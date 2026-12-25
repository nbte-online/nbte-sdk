#!/usr/bin/env python3
"""nbte_controller.hpp, controller keys in a plugin: compiles controller_host.cpp on the host and checks the GOT slot
search in a fake ELF image, the RTTI check of an event and the wrapper. Skips when there is no C++ compiler."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CXX = shutil.which("c++") or shutil.which("clang++") or shutil.which("g++")


@unittest.skipIf(CXX is None, "no C++ compiler on PATH")
class Controller(unittest.TestCase):
    """The parts of the hook that decide where to write and what to report, run without a head unit."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        binary = os.path.join(cls.tmp, "controller_host")
        built = subprocess.run([CXX, "-O1", "-Wall", "-I", str(HERE.parent / "nbte" / "c"), "-o", binary,
                                str(HERE / "controller_host.cpp")], capture_output=True, text=True)
        if built.returncode != 0:
            raise unittest.SkipTest("controller_host.cpp did not build on host:\n" + built.stderr)
        cls.lines = subprocess.run([binary], capture_output=True, text=True, check=True).stdout.splitlines()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_finds_both_pop_slots_by_name(self):
        self.assertIn("slots 101804 101808 0 1", self.lines)

    def test_read_only_segment_is_reported(self):
        self.assertIn("readonly 0", self.lines)

    def test_other_images_give_no_slot(self):
        self.assertIn("no magic 0", self.lines)
        self.assertIn("outside 0 101808", self.lines)
        self.assertIn("rela 0", self.lines)

    def test_controller_event_by_rtti(self):
        self.assertIn("event 1 10 1 0 0", self.lines)

    def test_wrapper_passes_events_through(self):
        self.assertIn("wrapper 1 1 1 1 10 1 0", self.lines)

    def test_idle_runs_once_before_the_pop_without_a_handler(self):
        self.assertIn("idle 1 1 1 1 1", self.lines)

    def test_firmware_function_is_found_under_the_stubs_of_plugins(self):
        self.assertIn("under 2000 2000 2000 0", self.lines)


if __name__ == "__main__":
    unittest.main()
