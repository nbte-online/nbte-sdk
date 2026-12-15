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



@unittest.skipIf(CXX is None, "no C++ compiler on PATH")
class ListCards(ListApps):
    """nbte::listCards: the home cards the installed apps declare (card=... in nbtapp.ini)."""

    def cards(self, *roots):
        run = subprocess.run([self.bin, "cards", *roots], capture_output=True, text=True, check=True)
        return [tuple(line.split("|")) for line in run.stdout.splitlines()]

    def test_declarations_order_and_live_title(self):
        root = tempfile.mkdtemp(dir=self.tmp)
        place = os.path.join(root, "current.txt")
        self.plugin(root, "Weather", "title=Weather\ncard=Weather|950|Weather|%s:place\n"
                                     "card=Weather | 951 | Weather (picture) |%s:place\r\n" % (place, place))
        self.plugin(root, "PlayNav", "card=CarPlay|350|CarPlay route\n")
        self.plugin(root, "Apps", "card=Apps|750|Apps\ncard=Apps|0|no pad\ncard=|751|no card\ncard=Apps|752\n")
        self.plugin(root, "Plain", "title=Plain\n")
        expected = [("Apps", "Apps", "750", "Apps", "Apps"), ("PlayNav", "CarPlay", "350", "CarPlay route", "CarPlay"),
                    ("Weather", "Weather", "950", "Weather", "Weather"),
                    ("Weather", "Weather", "951", "Weather (picture)", "Weather")]
        self.assertEqual(self.cards(root), expected)
        with open(place, "w", encoding="utf-8") as out:
            out.write("temp=9 C\nplace=Kyiv\n")
        self.assertEqual(self.cards(root)[2][4], "Kyiv")
        with open(place, "w", encoding="utf-8") as out:
            out.write("place=\n")
        self.assertEqual(self.cards(root)[2][4], "Weather")


if __name__ == "__main__":
    unittest.main()
