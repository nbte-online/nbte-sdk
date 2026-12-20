"""Host tests of nbte.nav: manoeuvre records for the cluster and HUD."""
import struct
import unittest

from nbte import hudterm, nav


def polygon_points(data):
    _handle, _item, _style, count = struct.unpack_from(">HHBB", data)
    return [struct.unpack_from(">hh", data, 6 + 4 * i) for i in range(count)]


class SixWbTests(unittest.TestCase):
    def test_cluster_sequence_matches_car_tested_minimal_sequence(self):
        seq = [(fkt, data.hex()) for _inst, fkt, data in nav.show_messages("straight", "300", "m", "cluster")]
        self.assertEqual(seq[:3], [(0x220, "0020"), (0x219, "002000"), (0x21B, "002004")])
        self.assertEqual(seq[4:], [(0x20E, "001f0020"), (0x204, "002001"), (0x204, "001f00"), (0x204, "001b01"),
                                   (0x204, "001c01"), (0x210, "001b01" + b"300".hex() + "00"),
                                   (0x210, "001c01" + b"m".hex() + "00"), (0x204, "001701")])
        self.assertEqual(polygon_points(nav.show_messages("straight", "300", "m", "cluster")[3][2]),
                         nav.ARROWS["straight"])

    def test_both_sends_cluster_then_hud(self):
        instances = [inst for inst, _fkt, _data in nav.show_messages("right", "150", "m", "both")]
        self.assertEqual(instances, [hudterm.CLUSTER] * 12 + [hudterm.HEAD_UP_DISPLAY] * 12)

    def test_hud_polygons_fit_the_plane(self):
        for arrow in nav.ARROWS:
            for x, y in polygon_points(nav.show_messages(arrow, "1", "m", "hud")[3][2]):
                self.assertTrue(0 <= x < 120 and 0 <= y < 72, (arrow, x, y))

    def test_comma_becomes_decimal_point(self):
        self.assertEqual(nav.show_messages("straight", "1,5", "km", "cluster")[9][2], b"\x00\x1b\x01" + b"1.5\x00")

    def test_optional_street(self):
        args = ("right", "150", "m", "cluster")
        base = nav.show_messages(*args)
        road = "é€" + "x" * 31
        shown = [(0, 0x210, bytes.fromhex("001a01e9a4") + b"x" * 30 + b"\0"), (0, 0x204, bytes.fromhex("001a01"))]
        clear = [(0, 0x210, bytes.fromhex("001a0100")), (0, 0x204, bytes.fromhex("001a00"))]
        self.assertEqual(nav.show_messages(*args, street=road), base + shown)
        self.assertEqual(nav.show_messages(*args, street=""), base + clear)
        self.assertEqual(nav.hide_messages("cluster", street=True), nav.hide_messages("cluster") + clear)
        hud = nav.show_messages("right", "150", "m", "hud", street=road)
        self.assertEqual(hud[-2:], [(2, fkt, data) for _, fkt, data in shown])
        for target in ("6wa",):
            args = ("right", "150", "m", target)
            self.assertEqual(nav.show_messages(*args, street=road), nav.show_messages(*args))
            self.assertEqual(nav.hide_messages(target, street=True), nav.hide_messages(target))

    def test_hide(self):
        self.assertEqual(nav.hide_messages("both"), [(0, 0x204, bytes.fromhex("001700")),
                                                     (2, 0x204, bytes.fromhex("001700"))])

    def test_every_message_fits_a_hudsend_argument(self):
        for arrow in nav.ARROWS:
            for message in nav.show_messages(arrow, "12345", "km", "both"):
                argument = hudterm.hudsend_argument(*message)
                self.assertEqual(hudterm.parse_hudsend_argument(argument)[3], message[2])


class SixWaTests(unittest.TestCase):
    def test_handles_and_utf16_text(self):
        seq = [(fkt, data) for _inst, fkt, data in nav.show_messages("left", "1,2", "km", "6wa")]
        self.assertEqual(seq[0], (0x220, bytes.fromhex("0005")))
        self.assertEqual(seq[4], (0x20E, bytes.fromhex("00060005")))
        self.assertEqual(seq[9], (0x210, bytes.fromhex("000300") + "1.2".encode("utf-16-be") + b"\x00\x00"))
        self.assertEqual(seq[10], (0x210, bytes.fromhex("000400") + "km".encode("utf-16-be") + b"\x00\x00"))
        self.assertEqual(seq[11], (0x204, bytes.fromhex("000101")))
        self.assertEqual(nav.hide_messages("6wa"), [(0, 0x204, bytes.fromhex("000100"))])

    def test_polygons_inside_glyph_box(self):
        for arrow in nav.ARROWS:
            for x, y in polygon_points(nav.show_messages(arrow, "1", "m", "6wa")[3][2]):
                self.assertTrue(20 <= x <= 120 and -10 <= y <= 90, (arrow, x, y))  # car-tested box

    def test_only_6wb_profiles_are_emulated(self):
        self.assertEqual({name for name, p in nav.PROFILES.items() if p.emulated}, {"6wb", "6wb-hud"})


class ValidationTests(unittest.TestCase):
    def test_unknown_target_and_arrow(self):
        with self.assertRaises(ValueError):
            nav.show_messages("straight", "1", "m", "dash")
        with self.assertRaises(ValueError):
            nav.show_messages("sideways", "1", "m")

    def test_show_args_defaults(self):
        self.assertEqual(nav.show_args([]), ["straight", "300", "m", "both"])
        self.assertEqual(nav.show_args(["left", "80"]), ["left", "80", "m", "both"])


if __name__ == "__main__":
    unittest.main()
