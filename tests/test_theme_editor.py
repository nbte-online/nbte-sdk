"""Host tests of nbte.theme_editor: what the editor begins with, the names it takes, and the check of a finished zip."""
import base64
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nbte import theme_editor, theme_package  # noqa: E402


def zipped(theme, files):
    """The zip a person sends: theme.json and its pictures."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as target:
        target.writestr("theme.json", theme if isinstance(theme, str) else json.dumps(theme))
        for name, data in files.items():
            target.writestr(name, data)
    return out.getvalue()


class PartsTest(unittest.TestCase):
    """parts(): the starter theme in two colours, ready for JSON."""

    def test_colours_and_roles(self):
        """The main colour is in the theme, every picture is named, and a colour that is none becomes the usual one."""
        parts = json.loads(json.dumps(theme_editor.parts("FF0000", "not a colour")))
        self.assertEqual(parts["theme"]["marker"], "#FF0000")
        self.assertEqual(set(parts["roles"]), set(theme_package.ROLES))
        self.assertNotIn("preview", parts["theme"])
        self.assertTrue(all(base64.b64decode(data).startswith(b"\x89PNG") for data in parts["files"].values()))


class NameTest(unittest.TestCase):
    """name_problem(): only names that give a file name on the head unit."""

    def test_names(self):
        """Latin and Ukrainian letters are fine, signs alone are not, and there is a longest name."""
        self.assertEqual([theme_editor.name_problem(name) for name in ("Night drive", "Ніч", "", None)], [""] * 4)
        self.assertEqual(theme_editor.name_problem("!!!"), "letters")
        self.assertEqual(theme_editor.name_problem("a" * 60), "long")


class CheckedTest(unittest.TestCase):
    """checked(): the zip that comes back."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.theme, self.files = theme_editor.start()

    def test_the_starter_passes_and_gets_a_preview(self):
        """The two colours alone make a whole theme."""
        package, folder = theme_editor.checked(zipped(self.theme, self.files), self.folder)
        self.assertTrue(os.path.getsize(os.path.join(folder, package["preview"])) > 0)

    def test_says_what_is_wrong(self):
        """A picture of a wrong size is named; a theme.json of odd types and a file that is no zip are refused."""
        name = self.theme["pictures"]["tile.card"]
        wrong = dict(self.files, **{name: self.files[self.theme["pictures"]["button.arrow"]]})
        with self.assertRaisesRegex(theme_package.ThemeError, "tile.card"):
            theme_editor.checked(zipped(self.theme, wrong), self.folder)
        for data in (zipped('{"name": "x", "pictures": 5}', {}), zipped("[]", {}), b"no zip"):
            with tempfile.TemporaryDirectory() as folder, self.assertRaises((theme_package.ThemeError, ValueError)):
                theme_editor.checked(data, folder)


if __name__ == "__main__":
    unittest.main()
