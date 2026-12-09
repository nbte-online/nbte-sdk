#!/usr/bin/env python3
"""nbte::listApps (nbte/c/nbte_apps.hpp), the scan behind the "Apps" list: compiles apps_list_host.cpp on the host
and runs it over plugin folders made in a temporary directory. Skips when there is no C++ compiler."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CXX = shutil.which("c++") or shutil.which("clang++") or shutil.which("g++")


@unittest.skipIf(CXX is None, "no C++ compiler on PATH")
class ListApps(unittest.TestCase):
    """Which folders become rows, with which titles, in which order."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.bin = os.path.join(cls.tmp, "apps_list_host")
        built = subprocess.run([CXX, "-O1", "-Wall", "-I", str(HERE.parent / "nbte" / "c"), "-o", cls.bin,
                                str(HERE / "apps_list_host.cpp")], capture_output=True, text=True)
        if built.returncode != 0:
            raise unittest.SkipTest("apps_list_host.cpp did not build on host:\n" + built.stderr)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def plugin(self, root, name, ini):
        os.makedirs(os.path.join(root, name), exist_ok=True)
        if ini is not None:
            with open(os.path.join(root, name, "nbtapp.ini"), "w", encoding="utf-8") as out:
                out.write(ini)

    def rows(self, *roots):
        run = subprocess.run([self.bin, *roots], capture_output=True, text=True, check=True)
        return [tuple(line.split("|")) for line in run.stdout.splitlines()]

    def test_opt_in_title_and_order(self):
        root = tempfile.mkdtemp(dir=self.tmp)
        self.plugin(root, "Deck", "name=Deck\ntitle=App Installer\napps_list=first\n")
        self.plugin(root, "Weather", "title=Weather\r\napps_list=yes\r\n")
        self.plugin(root, "HudTach", "# comment\ntitle=HUD Tachometer \napps_list=yes\n")
        self.plugin(root, "NoTitle", "apps_list=yes\n")
        self.plugin(root, "UiLab", "title=UI Lab\n")
        self.plugin(root, "Off", "title=Off\napps_list=no\n")
        self.plugin(root, "Bare", None)
        self.assertEqual(self.rows(root), [("Deck", "App Installer", "1"), ("HudTach", "HUD Tachometer", "0"),
                                           ("NoTitle", "NoTitle", "0"), ("Weather", "Weather", "0")])

    def test_a_plugin_in_two_roots_is_listed_once(self):
        first, second = tempfile.mkdtemp(dir=self.tmp), tempfile.mkdtemp(dir=self.tmp)
        self.plugin(first, "Timer", "title=Timer\napps_list=yes\n")
        self.plugin(second, "Timer", "title=Old Timer\napps_list=yes\n")
        self.plugin(second, "Image", "title=Image\napps_list=yes\n")
        self.assertEqual(self.rows(first, second, os.path.join(self.tmp, "missing")),
                         [("Image", "Image", "0"), ("Timer", "Timer", "0")])


if __name__ == "__main__":
    unittest.main()
