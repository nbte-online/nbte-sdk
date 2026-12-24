"""nbte/c/nbte_udp.h on the host: a dead socket must not stay in the poll loop (it takes a whole CPU there)."""
import os
import socket
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HEADERS = os.path.join(os.path.dirname(HERE), "nbte", "c")


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.bind(("", 0))
        return probe.getsockname()[1]


class UdpSocketTest(unittest.TestCase):
    def test_lost_socket_is_closed_and_opened_again(self):
        with tempfile.TemporaryDirectory() as folder:
            program = os.path.join(folder, "udp_host")
            subprocess.run(["cc", "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                            "-I", HEADERS, os.path.join(HERE, "udp_host.c"), "-o", program], check=True)
            done = subprocess.run([program, str(free_port())], capture_output=True, text=True, timeout=20, check=True)
        steps = [line for line in done.stdout.splitlines() if not line.startswith("udp ")]
        self.assertEqual(["opened 1", "receives 1", "kept 1", "lost 1", "too early 1", "back 1"], steps, done.stdout)


if __name__ == "__main__":
    unittest.main()
