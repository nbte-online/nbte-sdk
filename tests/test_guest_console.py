"""The serial console is freed from an unfinished command before the emulator tools use it."""
import os
import socket
import tempfile
import unittest
from unittest import mock

from nbte.emu import guest


class FreeConsoleTest(unittest.TestCase):
    """guest.free_console against a socket that stands for the guest's serial port."""

    def test_sends_ctrl_c_first(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as folder, socket.socket(socket.AF_UNIX) as serial:
            path = os.path.join(folder, "s")
            serial.bind(path)
            serial.listen(1)
            with mock.patch.object(guest.runs, "SERIAL_SOCKET", path), mock.patch.object(guest.time, "sleep"):
                guest.free_console()
            with serial.accept()[0] as console:
                self.assertEqual(console.recv(16)[:1], b"\x03")


if __name__ == "__main__":
    unittest.main()
