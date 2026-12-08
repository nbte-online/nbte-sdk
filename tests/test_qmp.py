"""nbte.emu.qmp against a fake QEMU monitor on a UNIX socket: greeting, events between replies, errors."""
import json
import os
import socket
import tempfile
import threading
import unittest

from nbte.emu import qmp


def fake_qemu(path, replies):
    """Serves one QMP session: greeting, then for each request an event and the next canned reply."""
    server = socket.socket(socket.AF_UNIX)
    server.bind(path)
    server.listen(1)
    seen = []

    def serve():
        link, _ = server.accept()
        stream = link.makefile("rw")
        stream.write(json.dumps({"QMP": {"version": {}}}) + "\n")
        stream.flush()
        for reply in replies:
            seen.append(json.loads(stream.readline()))
            stream.write(json.dumps({"event": "RESUME"}) + "\n" + json.dumps(reply) + "\n")
            stream.flush()
        link.close()
        server.close()

    threading.Thread(target=serve, daemon=True).start()
    return seen


class Qmp(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.path = os.path.join(self.folder, "qmp.sock")

    def tearDown(self):
        if os.path.exists(self.path):
            os.unlink(self.path)
        os.rmdir(self.folder)

    def test_command_returns_the_reply_and_skips_events(self):
        seen = fake_qemu(self.path, [{"return": {}}, {"return": {"status": "running"}}])
        self.assertEqual(qmp.command(self.path, "query-status"), {"status": "running"})
        self.assertEqual([m["execute"] for m in seen], ["qmp_capabilities", "query-status"])
        self.assertNotIn("arguments", seen[1])

    def test_hmp_sends_the_command_line(self):
        seen = fake_qemu(self.path, [{"return": {}}, {"return": "ok\r\n"}])
        self.assertEqual(qmp.hmp(self.path, "info status"), "ok\r\n")
        self.assertEqual(seen[1]["arguments"], {"command-line": "info status"})

    def test_error_reply_raises_with_qemus_text(self):
        fake_qemu(self.path, [{"return": {}}, {"error": {"class": "GenericError", "desc": "no such device"}}])
        with self.assertRaisesRegex(qmp.QmpError, "no such device"):
            qmp.command(self.path, "screendump", filename="x.png", device="nope")


if __name__ == "__main__":
    unittest.main()
