"""The emulator's USB keyboard: a port number no other device uses, and the knob's key trace back on after typing."""
import unittest
from unittest import mock

from nbte.emu import usbkeyboard

BOOTED = """  Device 0.1, Port 1, Speed 480 Mb/s, Product QEMU USB Network Interface
  Device 1.0, Port 1, Speed 480 Mb/s, Product QEMU USB Keyboard
  Device 1.0, Port 2, Speed 480 Mb/s, Product QEMU USB Tablet
"""


class Monitor:
    """Stands in for QEMU's monitor: remembers the commands and keeps the list of USB devices."""

    def __init__(self):
        self.commands = []
        self.usb = BOOTED

    def __call__(self, line):
        if line == "info usb":
            return self.usb
        self.commands.append(line)
        if line.startswith("device_add"):
            port = line.rsplit("port=", 1)[1]
            self.usb += "  Device 0.0, Port %s, Speed 480 Mb/s, Product QEMU USB Keyboard, ID: %s\n" % (
                port, usbkeyboard.DEVICE_ID)
        if line.startswith("device_del"):
            self.usb = BOOTED
        return "unknown key: 'nokey'" if line == "sendkey nokey" else ""


@mock.patch.object(usbkeyboard.time, "sleep", lambda seconds: None)
class UsbKeyboardTest(unittest.TestCase):
    """Plugging, typing and unplugging against a stand-in monitor."""

    def test_port_is_free_on_every_bus(self):
        self.assertEqual(usbkeyboard.free_port(BOOTED), 3)
        behind_hub = BOOTED + "  Device 1.0, Port 3.1, Speed 12 Mb/s, Product QEMU USB Keyboard, ID: other\n"
        self.assertEqual(usbkeyboard.free_port(behind_hub), 4)
        behind_hub += "  Device 0.0, Port 4, Speed 480 Mb/s, Product QEMU USB Keyboard, ID: third\n"
        with self.assertRaises(RuntimeError):
            usbkeyboard.free_port(behind_hub)

    def test_plugged_once_and_unplugged(self):
        monitor = Monitor()
        keyboard = usbkeyboard.Keyboard(monitor)
        keyboard.plug()
        keyboard.plug()
        self.assertEqual(len(monitor.commands), 1)
        self.assertTrue(monitor.commands[0].endswith("bus=usb-bus.0,port=3"))
        keyboard.unplug()
        keyboard.unplug()
        self.assertEqual(monitor.commands[1:], ["device_del " + usbkeyboard.DEVICE_ID])

    def test_trace_is_back_after_a_wrong_key(self):
        monitor = Monitor()
        with self.assertRaises(RuntimeError):
            usbkeyboard.Keyboard(monitor).press(["a", "nokey", "b"])
        self.assertEqual(monitor.commands, ["trace-event input_event_key_qcode off", "sendkey a", "sendkey nokey",
                                            "trace-event input_event_key_qcode on"])


if __name__ == "__main__":
    unittest.main()
