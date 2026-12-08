#!/usr/bin/env python3
"""Tests for nbte.bus: frame round-trip, the call pattern over loopback, error propagation, and the
atomic state pattern. No car, no emulator; sockets stay on 127.0.0.1."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nbte import bus  # noqa: E402


class TestFrame(unittest.TestCase):
    def test_roundtrip(self):
        obj = {"m": "hero", "a": {"chassis": "F36", "dry": True, "n": 3}}
        decoded, rest = bus.decode_frame(bus.encode_frame(obj))
        self.assertEqual(decoded, obj)
        self.assertEqual(rest, b"")

    def test_unicode_survives(self):
        obj = {"m": "note", "a": {"text": "привіт 378×243"}}
        self.assertEqual(bus.decode_frame(bus.encode_frame(obj))[0], obj)

    def test_short_frame_raises_until_complete(self):
        frame = bus.encode_frame({"m": "ping", "a": {}})
        with self.assertRaises(bus.BusError):
            bus.decode_frame(frame[:2])          # length not yet present
        with self.assertRaises(bus.BusError):
            bus.decode_frame(frame[:-1])         # body one byte short

    def test_trailing_bytes_are_returned(self):
        two = bus.encode_frame({"m": "a"}) + bus.encode_frame({"m": "b"})
        first, rest = bus.decode_frame(two)
        self.assertEqual(first["m"], "a")
        self.assertEqual(bus.decode_frame(rest)[0]["m"], "b")

    def test_oversize_is_rejected(self):
        with self.assertRaises(bus.BusError):
            bus.decode_frame(bus._LEN.pack(bus.MAX_FRAME + 1) + b"x")


class TestCall(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.srv = bus.serve({
            "ping": lambda _: "pong",
            "echo": lambda a: a,
            "add": lambda a: a["x"] + a["y"],
            "boom": self._boom,
        })
        self.addCleanup(self.srv.close)

    def _boom(self, _):
        self.calls.append("boom")
        raise ValueError("handler exploded")

    def test_ping(self):
        self.assertEqual(bus.call(self.srv.port, "ping"), "pong")

    def test_echo_roundtrips_args(self):
        args = {"chassis": "F36", "list": [1, 2, 3]}
        self.assertEqual(bus.call(self.srv.port, "echo", args), args)

    def test_result_value(self):
        self.assertEqual(bus.call(self.srv.port, "add", {"x": 2, "y": 40}), 42)

    def test_unknown_method_is_an_error_not_a_crash(self):
        with self.assertRaises(bus.BusError):
            bus.call(self.srv.port, "nope")

    def test_handler_exception_becomes_buserror(self):
        with self.assertRaises(bus.BusError) as ctx:
            bus.call(self.srv.port, "boom")
        self.assertIn("handler exploded", str(ctx.exception))
        # ...and the server is still alive for the next call.
        self.assertEqual(bus.call(self.srv.port, "ping"), "pong")


class TestState(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "state")

    def test_read_absent_is_none(self):
        self.assertIsNone(bus.read_state(self.path))

    def test_publish_then_read(self):
        bus.publish_state(self.path, "netlink", {"online": True, "iface": "en5"})
        self.assertEqual(bus.read_state(self.path), ("netlink", {"online": True, "iface": "en5"}))

    def test_overwrite_cuts_old_tail(self):
        bus.publish_state(self.path, "status", {"msg": "a very long first value" * 10})
        bus.publish_state(self.path, "status", {"msg": "short"})
        self.assertEqual(bus.read_state(self.path), ("status", {"msg": "short"}))
        # No stale bytes past the second frame.
        self.assertEqual(os.path.getsize(self.path), len(bus.pack_request("status", {"msg": "short"})))

    def test_partial_file_reads_as_none(self):
        with open(self.path, "wb") as f:
            f.write(bus._LEN.pack(100) + b"only-a-few-bytes")
        self.assertIsNone(bus.read_state(self.path))


class TestCapabilities(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._old = os.environ.get("NBTE_CAPS")
        os.environ["NBTE_CAPS"] = os.path.join(self.tmp, "caps")      # provide() must create it

    def tearDown(self):
        if self._old is None:
            os.environ.pop("NBTE_CAPS", None)
        else:
            os.environ["NBTE_CAPS"] = self._old

    def test_no_provider_is_none(self):
        self.assertIsNone(bus.use("internet"))

    def test_provide_then_use(self):
        path = bus.provide("internet", {"online": True, "stack": "/idrive"}, now=1000)
        self.assertEqual(os.path.basename(path), "internet")
        self.assertEqual(bus.use("internet", now=1010), {"online": True, "stack": "/idrive", "ts": 1000})

    def test_stale_provider_is_none(self):
        bus.provide("internet", {"online": True}, now=1000)
        self.assertIsNone(bus.use("internet", max_age=60, now=1061))
        self.assertIsNotNone(bus.use("internet", max_age=60, now=1059))

    def test_file_of_another_capability_is_rejected(self):
        os.makedirs(os.environ["NBTE_CAPS"])
        bus.publish_state(os.path.join(os.environ["NBTE_CAPS"], "internet"), "weather", {"ts": 1})
        self.assertIsNone(bus.use("internet", now=1))

    def test_missing_ts_is_rejected(self):
        os.makedirs(os.environ["NBTE_CAPS"])
        bus.publish_state(os.path.join(os.environ["NBTE_CAPS"], "gps"), "gps", {"lat": 1})
        self.assertIsNone(bus.use("gps"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
