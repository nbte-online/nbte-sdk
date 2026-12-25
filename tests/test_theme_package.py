"""Host tests of nbte.theme_package: reading, validating and resolving a theme folder."""
import json
import os
import tarfile
import tempfile
import unittest

from nbte import png, theme, theme_package

SDK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def picture(width, height, mode="rgba"):
    """A one-colour PNG."""
    pixel = {"rgba": b"\xff\xb0\x00\x80", "rgb": b"\xff\xb0\x00"}[mode]
    return png.encode(width, height, pixel * (width * height), mode)


class ThemePackageTest(unittest.TestCase):
    """A theme folder made here and what the validator says about it."""

    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.folder = holder.name
        self.write("media.png", picture(63, 54))

    def write(self, name, data):
        """A file of the theme folder."""
        with open(os.path.join(self.folder, name), "wb") as handle:
            handle.write(data)

    def problems(self, **package):
        """What check says about a theme.json with these keys."""
        self.write("theme.json", json.dumps(package).encode())
        return theme_package.check(*theme_package.read(self.folder))

    def test_a_good_theme_has_no_problems(self):
        self.assertEqual(self.problems(name="Amber", colours={"A": "#FFB000"}, pictures={"icon.media": "media.png"},
                                       variants={"red": {"colours": {"A": "#FF0000"}}}), [])
        self.assertEqual(theme.main(["check", self.folder]), 0)

    def test_every_mistake_is_named(self):
        self.write("small.png", picture(10, 10, "rgb"))
        self.write("solid.png", picture(63, 54, "rgb"))
        found = "\n".join(self.problems(
            colour={}, colours={"A": "orange"},
            pictures={"icon.media": "small.png", "icon.none": "media.png", "icon.speed": "../media.png",
                      "icon.fuel": "absent.png", "icon.connecteddrive": "solid.png"},
            variants={"red": {"pictures": {"icon.media": "absent.png"}}}))
        for part in ("unknown key 'colour'", "not a colour", "is 10x10, want 63x54", "no transparency",
                     "unknown role icon.none", "leads out", "absent.png", "variant red", 'no "name"'):
            self.assertIn(part, found)
        self.assertEqual(theme.main(["check", self.folder]), 1)

    def test_names_that_would_break_a_line_are_refused(self):
        text = "\n".join(self.problems(name="Amber", colours={"A\tB": "#FFFFFF"},
                                       pictures={"icon.media": "a\tb.png"}))
        self.assertIn("cannot be a colour name", text)
        self.assertIn("only Latin letters", text)

    def test_a_background_loses_the_transparency_a_browser_adds(self):
        data = theme_package.stored("background.floor", picture(1440, 186))
        self.assertEqual(png.decode(data)[2:], ("rgb", b"\xff\xb0\x00" * (1440 * 186)))

    def test_the_flat_form_has_one_file_per_variant(self):
        self.write("red.png", picture(63, 54))
        self.assertEqual(self.problems(
            name="Big Amber", about="two\nlines", colours={"A": "#FFB000"}, pictures={"icon.media": "media.png"},
            variants={"red": {"pictures": {"icon.media": "red.png"}}}), [])
        out = os.path.join(self.folder, "out")
        self.assertEqual(theme.main(["flat", self.folder, "--out", out]), 0)
        self.assertEqual(sorted(os.listdir(out)),
                         ["big-amber--" + name for name in ("base.theme", "pictures.tar", "red.theme")])
        with open(os.path.join(out, "big-amber--red.theme"), encoding="utf-8") as handle:
            lines = [line.rstrip("\n").split("\t") for line in handle]
        self.assertEqual(lines, [["title", "Big Amber red"], ["about", "two lines"], ["colour", "A", "#FFB000FF"],
                                 ["pack", "big-amber--pictures.tar"],
                                 ["picture", theme_package.ROLES["icon.media"].tail, "red.png"]])
        with tarfile.open(os.path.join(out, "big-amber--pictures.tar")) as archive:
            self.assertEqual(archive.getnames(), ["media.png", "red.png"])
            self.assertEqual(archive.extractfile("red.png").read(), picture(63, 54))

    def lit(self):
        """The keys of a theme whose globe blinks and whose variant has another globe."""
        dark, light = b"\x00\x00\x00\xff", b"\xff\xff\xff\xff"
        self.write("a.png", png.encode(378, 360, dark * (378 * 360), "rgba"))
        self.write("b.png", png.encode(378, 360, light + dark * (378 * 360 - 1), "rgba"))
        role = "picture.connecteddrive"
        return {"name": "Lights", "pictures": {role: "a.png"}, "blink": {role: "b.png"},
                "variants": {"red": {"colours": {"A": "#FF0000"}}, "own": {"pictures": {role: "b.png"}}}}

    def test_second_frames_are_packed_for_every_variant_that_has_them(self):
        self.assertEqual(self.problems(**self.lit()), [])
        out = os.path.join(self.folder, "out")
        files = theme_package.write_flat(*theme_package.read(self.folder), out)
        self.assertEqual([name for name in files if name.endswith(".blink")],
                         ["lights--base.blink", "lights--red.blink"])
        with open(os.path.join(out, "lights--red.theme"), encoding="utf-8") as handle:
            self.assertIn("blink\tlights--red.blink\n", handle.read())
        with open(os.path.join(out, "lights--own.theme"), encoding="utf-8") as handle:
            self.assertNotIn("blink", handle.read())

    def test_second_frames_that_cannot_blink_are_named(self):
        role, good = "picture.connecteddrive", self.lit()
        for blink, part in (({role: "a.png"}, "look the same"), ({"icon.media": "media.png"}, "size of another role"),
                            ({"tile.card": "b.png"}, "no picture file"), ({"none": "b.png"}, "unknown role"),
                            ({role: "#FFFFFF"}, "must be a file"), ({role: "media.png"}, "want 378x360")):
            self.assertIn(part, "\n".join(self.problems(**dict(good, blink=blink))))

    def test_a_long_name_stays_installable(self):
        """The installer takes names of up to 31 characters; two long paths must still get two names."""
        names = [theme_package.flat_name({"name": "Merry Christmas"}, name)
                 for name in ("sky.png", "sidearrow-pressed.png", "ice/sidearrow-pressed.png")]
        self.assertEqual(names[0], "merry-christmas--sky.png")
        self.assertEqual(len(set(names)), 3)
        for name in names:
            self.assertLessEqual(len(name), theme_package.MAX_FLAT_NAME)
            self.assertTrue(name.startswith("merry-christmas--") and name.endswith(".png"), name)

    def test_a_ukrainian_name_gets_a_latin_id(self):
        self.assertEqual(theme_package.slug("Потужна"), "potuzhna")
        self.assertEqual(theme_package.slug("Щедрий їжак"), "shchedryi-izhak")

    def test_a_variant_is_laid_over_the_base(self):
        package = {"name": "x", "colours": {"A": "#111111", "B": "#222222"}, "pictures": {"icon.media": "a.png"},
                   "variants": {"red": {"colours": {"A": "#FF0000"}}}}
        self.assertEqual(theme_package.resolve(package, "red"),
                         ({"A": "#FF0000", "B": "#222222"}, {"icon.media": "a.png"}))
        with self.assertRaises(theme_package.ThemeError):
            theme_package.resolve(package, "blue")

    def test_the_marker_of_a_variant_wins(self):
        package = {"name": "x", "colours": {"A": "#111111"}, "marker": "#010203",
                   "variants": {"red": {"marker": "#FF0000"}, "same": {}}}
        self.assertEqual([theme_package.marker(package, name) for name in (None, "red", "same")],
                         ["#010203", "#FF0000", "#010203"])
        self.assertIn("marker\t#FF0000FF\n", theme_package.flat_text(package, "red"))
        self.assertEqual(self.problems(name="x", colours={"A": "#111111"}, marker="red"),
                         ["marker: not a colour: 'red' (want #RRGGBB or #RRGGBBAA)"])

    def test_a_picture_the_screen_brightens_is_stored_darker(self):
        """The theme holds the picture as it looks on the screen; its transparency is not touched."""
        shown = png.encode(1, 1, bytes((150, 30, 0, 200)), "rgba")
        kept = theme_package.stored("tile.card", shown)
        self.assertEqual(png.decode(kept), (1, 1, "rgba", bytes((100, 20, 0, 200))))
        self.assertEqual(theme_package.stored("tile.arrow", shown), shown)

    def test_a_colour_paints_the_picture_of_the_unit(self):
        self.assertEqual(self.problems(name="A", pictures={"icon.media": "#FF8000"}), [])
        self.assertTrue(self.problems(name="A", pictures={"icon.media": "#FF80"}))
        self.assertTrue(self.problems(name="A", pictures={"background.sky": "#FF8000"}))
        stock = png.encode(2, 1, bytes([255, 10, 51, 200]), "graya")
        self.assertEqual(png.decode(theme_package.tinted(stock, "#FF8000")),
                         (2, 1, "rgba", bytes([255, 128, 0, 10, 51, 25, 0, 200])))

    def test_a_theme_of_colours_has_no_tar(self):
        out = os.path.join(self.folder, "flat")
        os.makedirs(out)
        names = theme_package.write_flat({"name": "A", "pictures": {"icon.media": "#FF8000"}}, self.folder, out)
        self.assertEqual(names, ["a--base.theme"])
        with open(os.path.join(out, names[0]), encoding="utf-8") as flat:
            self.assertIn("tint\t%s\t#FF8000FF\n" % theme_package.ROLES["icon.media"].tail, flat.read())

    def test_the_examples_are_valid(self):
        examples = os.path.join(SDK, "examples", "themes")
        themes = [name for name in os.listdir(examples) if not name.startswith("__")]
        for name in sorted(themes):
            with self.subTest(name):
                self.assertEqual(theme_package.check(*theme_package.read(os.path.join(examples, name))), [])


if __name__ == "__main__":
    unittest.main()
