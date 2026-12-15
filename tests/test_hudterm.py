"""Host tests of nbte.hudterm: MOST HUDTerminal messages for the cluster and HUD."""
import unittest

from nbte import hudterm


class HudSendArgumentTests(unittest.TestCase):
    def test_argument_is_lowercase_hex(self):
        self.assertEqual(hudterm.hudsend_argument(2, 0x204, b"\x00\x17\x01"), "2:204:001701")

    def test_command_keeps_order(self):
        command = hudterm.hudsend_command([(0, 0x220, b"\x00\x20"), (2, 0x204, b"")], program="/dev/shmem/hudsend")
        self.assertEqual(command, "/dev/shmem/hudsend 0:220:0020 2:204:")

    def test_parse_round_trip_defaults_to_start_result_ack(self):
        self.assertEqual(hudterm.parse_hudsend_argument("2:204:001701"),
                         (2, 0x204, hudterm.OP_START_RESULT_ACK, b"\x00\x17\x01"))

    def test_parse_explicit_operation(self):
        self.assertEqual(hudterm.parse_hudsend_argument("0:210:1:00"), (0, 0x210, 1, b"\x00"))

    def test_parse_rejects_malformed_and_out_of_range(self):
        for text in ("", "0:204", "0:204:0", "x:204:00", "100:204:00", "0:1000:00", "0:204:" + "00" * 245):
            with self.assertRaises(ValueError, msg=text):
                hudterm.parse_hudsend_argument(text)

    def test_max_data_accepted(self):
        self.assertEqual(len(hudterm.parse_hudsend_argument("0:204:" + "ab" * hudterm.MAX_DATA)[3]), hudterm.MAX_DATA)


if __name__ == "__main__":
    unittest.main()
