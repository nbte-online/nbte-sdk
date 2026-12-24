"""Host checks of the emulator's network repair: which links count as missing and what is restarted, without QEMU."""
import unittest

from nbte.emu import netfix


class NetfixTest(unittest.TestCase):
    """The decision part; the commands themselves are checked on the emulator."""

    def test_missing_links_keep_the_repair_order(self):
        """A link without an answer is missing, whatever the console prints around the answers."""
        self.assertEqual(netfix.missing_links("noise LINK-stack\nLINK-inetd"), ["usb", "address"])
        self.assertEqual(netfix.missing_links(" ".join("LINK-" + link for link in netfix.LINKS)), [])

    def test_everything_above_a_dead_link_restarts(self):
        """A new USB driver needs a new stack; a dead inetd leaves the stack alone."""
        whole = netfix.repair_commands(["usb", "inetd"])
        self.assertEqual(whole, [command for link in netfix.LINKS for command in netfix.REPAIRS[link]])
        self.assertEqual(netfix.repair_commands(["inetd"]), list(netfix.REPAIRS["inetd"]))
        self.assertEqual(netfix.repair_commands([]), [])

    def test_console_lines_stay_short(self):
        """The guest's console cuts long input lines."""
        for command in netfix.PROBES + sum(netfix.REPAIRS.values(), ()):
            self.assertLess(len(command), 130, command)


if __name__ == "__main__":
    unittest.main()
