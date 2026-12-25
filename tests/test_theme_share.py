"""Host tests of nbte.theme_share and nbte.theme_starter: a theme as a package, a theme from a stranger's zip."""
import contextlib
import io
import os
import tempfile
import unittest
import zipfile

from nbte import png, theme, theme_package, theme_share, theme_starter


def zipped(files):
    """A zip of {name: bytes}."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as target:
        for name, data in files.items():
            target.writestr(name, data)
    return out.getvalue()


class ThemeShareTest(unittest.TestCase):
    """The starter theme on its way to a package and back."""

    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.top = holder.name
        self.folder = os.path.join(self.top, "night")

    def starter(self, name="Night Drive"):
        """A new theme on disk: (package, folder)."""
        theme_starter.write_starter(self.folder, name)
        return theme_package.read(self.folder)

    def files(self):
        """The files of the theme folder with their content."""
        found = {}
        for name in os.listdir(self.folder):
            with open(os.path.join(self.folder, name), "rb") as handle:
                found[name] = handle.read()
        return found

    def test_a_new_theme_can_be_installed_as_it_is(self):
        package, folder = self.starter()
        self.assertEqual(theme_package.check(package, folder), [])
        name, data = theme_share.pack(package, folder)
        self.assertEqual((name, theme_share.pack(package, folder)[1]), ("Theme_night_drive", data))
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = {os.path.basename(path) for path in archive.namelist()}
            info = archive.read(name + "/nbtapp.ini").decode()
        self.assertLessEqual({"night-drive--base.theme", "night-drive--pictures.tar", "version.txt"}, names)
        self.assertIn("\ntheme=night-drive\nheadless=yes\nrequires=app:Themes>=", info)
        self.assertLessEqual(max(map(len, names)), theme_package.MAX_FLAT_NAME)

    def test_a_new_theme_never_overwrites_a_folder(self):
        self.starter()
        with self.assertRaises(theme_package.ThemeError):
            theme_starter.write_starter(self.folder, "Other")

    def test_the_command_line_makes_and_packs_a_theme(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(theme.main(["new", self.folder, "--name", "Red", "--accent", "#FF0000"]), 0)
            self.assertEqual(theme.main(["pack", self.folder, "--out", self.top]), 0)
            self.assertEqual(theme.main(["new", self.folder + "2", "--name", "Red", "--accent", "red"]), 1)
        self.assertTrue(os.path.isfile(os.path.join(self.top, "Theme_red.nbtpkg")))

    def test_what_keeps_a_theme_from_being_a_package_is_named(self):
        package, folder = self.starter("A name that is far too long for the unit")
        package["version"] = "1.0; rm"
        with open(os.path.join(folder, "preview.png"), "wb") as handle:
            handle.write(png.encode(10, 10, bytes(300)))
        text = "\n".join(theme_share.share_problems(package, folder))
        for part in ("version", "name: too long, at most 19", "10x10, want 480x280"):
            self.assertIn(part, text)
        with self.assertRaises(theme_package.ThemeError):
            theme_share.pack(package, folder)

    def test_a_line_break_in_the_text_adds_no_key(self):
        package, folder = self.starter()
        package["about"] = "Nice\nrequires=app:Other"
        info = theme_share.pack_files(package, folder)["nbtapp.ini"].decode()
        self.assertIn("summary=Nice requires=app:Other\n", info)

    def test_a_zip_is_unpacked_wherever_the_theme_lies_in_it(self):
        self.starter()
        files = {"my theme/" + name: data for name, data in self.files().items()}
        files.update({"__MACOSX/my theme/._theme.json": b"x", "my theme/notes.exe": b"x", "other/run.png": b"x"})
        out = os.path.join(self.top, "out")
        theme_share.read_archive(zipped(files), out)
        self.assertEqual(sorted(os.listdir(out)), ["arrow.png", "background-floor.png", "background-sky.png",
                                                   "card.png", "preview.png", "theme.json"])
        self.assertEqual(theme_package.check(*theme_package.read(out)), [])

    def test_a_bad_zip_is_refused(self):
        sound = zipped({"theme.json": b"{}", "a.png": bytes(5000)})
        cases = {"no zip": b"hello", "cut": sound[:60], "no theme": zipped({"a.png": b"x"}),
                 "two themes": zipped({"a/theme.json": b"{}", "b/theme.json": b"{}"}),
                 "a way out": zipped({"theme.json": b"{}", "../a.png": b"x"}),
                 "a way out below": zipped({"theme.json": b"{}", "a/../../b.png": b"x"}),
                 "many": zipped({"theme.json": b"{}", **{"%d.png" % number: b"x" for number in range(70)}}),
                 "a bomb": zipped({"theme.json": b"{}", "a.png": bytes(17 << 20)})}
        for case, data in cases.items():
            with self.subTest(case), self.assertRaises(theme_package.ThemeError):
                theme_share.read_archive(data, os.path.join(self.top, case.replace(" ", "")))
        self.assertFalse(os.path.exists(os.path.join(self.top, "b.png")))

    def test_the_preview_shows_the_background_of_the_theme(self):
        package, folder = self.starter()
        width, height, mode, pixels = png.decode(theme_starter.draw_preview(package, folder))
        self.assertEqual((width, height, mode), (480, 280, "rgb"))
        self.assertNotEqual(pixels[:3], pixels[170 * 480 * 3:][:3])
        os.remove(os.path.join(folder, "card.png"))
        del package["pictures"]["tile.card"], package["colours"]["Highlighted_Active"]
        self.assertEqual(png.size(theme_starter.draw_preview(package, folder)), (480, 280))


if __name__ == "__main__":
    unittest.main()
