"""Host test of nbte/c/nbte_keys.c (USB keyboard reports to keys), and the unit build of the keyboard reader."""
import os
import pathlib
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = os.environ.get("CC", "cc")
SHIFT, ALT, CTRL = 0x02, 0x04, 0x01
UP = "00" * 8


def down(*codes, modifiers=0):
    """One boot report with these keys held."""
    return bytes([modifiers, 0, *codes, *[0] * (6 - len(codes))]).hex()


class KeysTest(unittest.TestCase):
    """Reports of a boot keyboard become text and named keys."""

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.program = pathlib.Path(cls.folder.name) / "keys_host"
        subprocess.run([CC, "-std=c11", "-Wall", "-Wextra", "-Werror", "-fsanitize=address,undefined", "-I", str(SDK),
                        "-o", str(cls.program), str(HERE / "keys_host.c"), str(SDK / "nbte_keys.c")], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def keys(self, *reports):
        """What the reports give, as a list."""
        out = subprocess.run([str(self.program), *reports], capture_output=True, text=True, check=True)
        return out.stdout.split()

    def row(self, first, last, *before, modifiers=0):
        """Every key from first to last pressed once."""
        reports = [r for code in range(first, last + 1) for r in (down(code, modifiers=modifiers), UP)]
        return "".join(self.keys(*before, *reports))

    def test_english(self):
        self.assertEqual(self.row(4, 39), "abcdefghijklmnopqrstuvwxyz1234567890")
        self.assertEqual(self.row(45, 56), "-=[]\\\\;'`,./")
        self.assertEqual(self.row(30, 39, modifiers=SHIFT), "!@#$%^&*()")
        self.assertEqual(self.row(45, 56, modifiers=SHIFT), "_+{}||:\"~<>?")
        self.assertEqual(self.row(84, 87) + self.row(89, 99), "/*-+1234567890.")

    def test_ukrainian(self):
        layout = (down(modifiers=ALT), down(modifiers=ALT | SHIFT), UP)
        self.assertEqual(self.row(4, 29, *layout), "фисвуапршолдьтщзйкіегмцчня")
        self.assertEqual(self.row(45, 56, *layout), "-=хїґґжє'бю.")
        self.assertEqual(self.row(4, 29, *layout, modifiers=SHIFT), "ФИСВУАПРШОЛДЬТЩЗЙКІЕГМЦЧНЯ")
        self.assertEqual(self.row(4, 4, *layout, *layout), "a")
        self.assertEqual(self.keys(*layout, down(15, modifiers=CTRL)), ["ctrl+l"])

    def test_layout_with_ctrl_space(self):
        self.assertEqual(self.keys(down(44, modifiers=CTRL), UP, down(4)), ["ф"])

    def test_caps_is_for_letters(self):
        self.assertEqual(self.keys(down(57), UP, down(4), UP, down(30), UP, down(4, modifiers=SHIFT)), ["A", "1", "a"])

    def test_named_keys(self):
        self.assertEqual(self.keys(down(40), UP, down(42), UP, down(80, modifiers=ALT)),
                         ["@enter", "@backspace", "alt+@left"])

    def test_keys_that_overlap(self):
        self.assertEqual(self.keys(down(4), down(4, 5), down(5), down(5), UP), ["a", "b"])

    def test_repeat_only_while_held(self):
        self.assertEqual(self.keys(down(4), "repeat", "repeat", UP, "repeat"), ["a", "a", "a"])
        self.assertEqual(self.keys(down(4), down(4, 5), down(4), "repeat"), ["a", "b"])

    def test_too_many_keys_are_ignored(self):
        self.assertEqual(self.keys(down(4), down(1, 1, 1, 1, 1, 1), down(4), UP), ["a"])

    def test_unknown_codes(self):
        self.assertEqual(self.keys(down(101), down(255), down(120)), [])

    def test_unit_build(self):
        for name in ("nbte_keys.c", "nbte_keyboard.c"):
            target = pathlib.Path(self.folder.name) / (name + ".o")
            script = 'source "%s/qnx-build.sh" && _qnx_compile "%s" "%s"' % (SDK, target, SDK / name)
            result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
            if result.returncode == 127 or "not found" in result.stderr:
                self.skipTest("no QNX cross compiler here")
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
