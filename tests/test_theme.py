"""Host tests of nbte.theme on a colour registry built here (no file of the head unit needed)."""
import json
import os
import tempfile
import unittest

from nbte import theme


def length_delimited(number, payload):
    """One protobuf field of wire type 2 (payloads here stay under 128 bytes)."""
    return bytes([number << 3 | 2, len(payload)]) + payload


def colour_entry(name, rgba):
    """A registry entry with a plain colour (field 3: alpha, blue, green, red)."""
    key = length_delimited(1, length_delimited(2, name.encode()))
    return length_delimited(1, key + b"\x10\x00" + b"\x1d" + theme.colour_bytes(rgba))


def rule_entry(name, *rgbas):
    """A registry entry with a rule (field 4) holding colour constants."""
    key = length_delimited(1, length_delimited(2, name.encode()))
    rule = b"\x2a\x02\x08\x12" + b"".join(b"\x1a\x07\x12\x05" + theme.RULE_CONSTANT + theme.colour_bytes(value)
                                          for value in rgbas)
    return length_delimited(1, key + b"\x10\x00" + length_delimited(4, rule))


REGISTRY = (colour_entry("Highlighted_Active", 0xFF9D00FF) + rule_entry("Status_Time_Active", 0xFFFFFFFF, 0xAAB8BDFF)
            + colour_entry("Focusable_Active", 0xFFFFFFFF))


class ThemeTest(unittest.TestCase):
    """Reading and patching the registry."""

    def test_lists_plain_and_rule_colours(self):
        listed = [(name, theme.colour_at(REGISTRY, offset)) for name, offset in theme.entries(REGISTRY)]
        self.assertEqual(listed, [("Highlighted_Active", "#FF9D00FF"), ("Status_Time_Active/1", "#FFFFFFFF"),
                                  ("Status_Time_Active/2", "#AAB8BDFF"), ("Focusable_Active", "#FFFFFFFF")])

    def test_the_file_holds_alpha_blue_green_red(self):
        self.assertEqual(theme.colour_bytes(0x11223344), b"\x44\x33\x22\x11")
        self.assertEqual(theme.colour_at(b"\x44\x33\x22\x11", 0), "#11223344")

    def test_apply_changes_only_the_colour_bytes(self):
        patched, applied, missing = theme.apply_theme(
            REGISTRY, {"Highlighted_Active": "#00E5FF", "Status_Time_Active/2": "#11223380", "Nope": "#000000"})
        self.assertEqual(applied, ["Highlighted_Active", "Status_Time_Active/2"])
        self.assertEqual(missing, ["Nope"])
        self.assertEqual(len(patched), len(REGISTRY))
        changed = [index for index in range(len(REGISTRY)) if patched[index] != REGISTRY[index]]
        self.assertLessEqual(len(changed), 8)
        colours = dict((name, theme.colour_at(patched, offset)) for name, offset in theme.entries(patched))
        self.assertEqual(colours["Highlighted_Active"], "#00E5FFFF")
        self.assertEqual(colours["Status_Time_Active/2"], "#11223380")
        self.assertEqual(colours["Focusable_Active"], "#FFFFFFFF")

    def test_rejects_bad_colours_and_files(self):
        with self.assertRaises(ValueError):
            theme.parse_colour("red")
        with self.assertRaises(theme.RegistryError):
            theme.entries(REGISTRY[:-3])

    def test_command_line_apply(self):
        with tempfile.TemporaryDirectory() as folder:
            source, theme_path, out = (os.path.join(folder, name) for name in ("in.pbc", "t.json", "out.pbc"))
            with open(source, "wb") as handle:
                handle.write(REGISTRY)
            with open(theme_path, "w") as handle:
                json.dump({"colours": {"Focusable_Active": "#FFD000"}}, handle)
            self.assertEqual(theme.main(["apply", source, theme_path, "--out", out]), 0)
            with open(out, "rb") as handle:
                patched = handle.read()
            offset = dict(theme.entries(patched))["Focusable_Active"]
            self.assertEqual(theme.colour_at(patched, offset), "#FFD000FF")
            with open(theme_path, "w") as handle:
                json.dump({"colours": {"Nope": "#FFD000"}}, handle)
            self.assertEqual(theme.main(["apply", source, theme_path, "--out", out]), 1)


if __name__ == "__main__":
    unittest.main()
