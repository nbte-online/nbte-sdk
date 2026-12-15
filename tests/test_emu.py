"""Host tests of the emulator client (nbte.emu): guest shell, frames, menus, without a running emulator."""
import os
import socket
import tempfile
import threading
import time
import unittest
from pathlib import Path

from nbte.emu import gdb, gss, runs, sixwb


class RunsTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def make(self, name, marker, age):
        run = self.root / name
        run.mkdir()
        (run / marker).write_text("")
        stamp = time.time() - age
        os.utime(run, (stamp, stamp))
        return run

    def test_newest_runs_by_kind(self):
        self.make("20260101T000000Z", "angle-server.log", 100)
        newest = self.make("20260102T000000Z", "angle-server.log", 10)
        self.make("20260103T000000Z", "other.txt", 1)
        sixwb_run = self.make("6wb-abc", "qmp.sock", 5)
        self.make("6wb-dead", "kombi-url", 1)
        self.assertEqual(runs.head_unit_run(self.root), newest)
        self.assertEqual(runs.sixwb_run(self.root), sixwb_run)

    def test_kombi_url(self):
        run = self.make("6wb-abc", "qmp.sock", 1)
        self.assertIsNone(runs.kombi_url(self.root))
        (run / "kombi-url").write_text("http://127.0.0.1:5000\n")
        self.assertEqual(runs.kombi_url(self.root), "http://127.0.0.1:5000")

    def test_missing(self):
        self.assertIsNone(runs.sixwb_run(self.root / "nothing"))
        with self.assertRaises(SystemExit):
            runs.require(None, "6WB")


class GdbProtocolTests(unittest.TestCase):
    def test_packet_checksum(self):
        self.assertEqual(gdb.packet("g"), b"$g#67")
        self.assertEqual(gdb.packet("Z0,ffffffff80102f40,4"), b"$Z0,ffffffff80102f40,4#" +
                         b"%02x" % (sum(b"Z0,ffffffff80102f40,4") & 0xFF))

    def test_guest_address_sign_extends_and_guards(self):
        self.assertEqual(gdb.guest_address(0x80102F40), 0xFFFFFFFF80102F40)
        with self.assertRaises(ValueError):
            gdb.guest_address(0x804BD1F4)
        with self.assertRaises(ValueError):
            gdb.guest_address(0xFFFFFFFF804BD1F4)

    def test_parse_registers_takes_low_words(self):
        reply = (0x1234).to_bytes(8, "little").hex() + (0xFFFFFFFF80102F40).to_bytes(8, "little").hex()
        self.assertEqual(gdb.parse_registers(reply), [0x1234, 0x80102F40])

    def test_remote_acks_and_reads(self):
        server, client = socket.socketpair()
        stub_saw = []

        def stub():
            stub_saw.append(server.recv(64))
            server.sendall(b"+$OK#9a")
            stub_saw.append(server.recv(1))

        thread = threading.Thread(target=stub)
        thread.start()
        remote = gdb.Remote.__new__(gdb.Remote)
        remote.socket, remote.buffer, remote.timeout = client, b"", 5
        self.assertEqual(remote.command("?"), "OK")
        thread.join()
        self.assertEqual(stub_saw, [b"$?#3f", b"+"])
        client.close()
        server.close()


class FirmwareTests(unittest.TestCase):
    def setUp(self):
        load = gss.LOAD_ADDRESS
        image = bytearray(0x2000)
        name_at, function = 0x80001400, 0x80001100

        def put(address, data):
            image[address - load:address - load + len(data)] = data

        put(name_at, b"MyFunction\0")
        put(0x80001800, gss.SYMBOL_MARK + name_at.to_bytes(4, "little") + function.to_bytes(4, "little"))
        jal = 0x0C000000 | ((function >> 2) & 0x3FFFFFF)
        put(0x80001200, jal.to_bytes(4, "little"))
        put(0x80001900, function.to_bytes(4, "little"))
        self.firmware = gss.Firmware(bytes(image))
        self.function = function

    def test_symbols_and_names(self):
        self.assertEqual(self.firmware.symbols(), [(self.function, "MyFunction")])
        self.assertEqual(self.firmware.name_of(self.function + 8), "MyFunction+0x8")
        self.assertEqual(self.firmware.name_of(0x80001000), "?")

    def test_xrefs(self):
        self.assertEqual(self.firmware.calls_to(self.function), [0x80001200])
        self.assertIn(0x80001900, self.firmware.words_equal(self.function))

    def test_string(self):
        self.assertEqual(self.firmware.string(0x80001400), "MyFunction")


class RamTests(unittest.TestCase):
    def test_hud_gate_reads_little_endian(self):
        with tempfile.NamedTemporaryFile() as f:
            data = bytearray(0xA28000)
            data[0xA2713E] = 0x04
            data[0xA27158:0xA2715A] = (0x4010).to_bytes(2, "little")
            data[0xA27150:0xA27154] = (1).to_bytes(4, "little")
            f.write(data)
            f.flush()
            gate = {label: value for label, value, _hint in sixwb.hud_gate(sixwb.Ram(f.name))}
        self.assertEqual((gate["HudNaviEnable"], gate["HudSelection"], gate["HudNavi"]), (4, 0x4010, 1))


if __name__ == "__main__":
    unittest.main()
