"""The newest emulator run must show no failed shader load and no HMI reset.

Reads the logs of the newest run directory, so it also catches a crash that
happened on a screen somebody opened by hand. Skips when there is no run.
"""
import glob
import os
import re
import unittest

RUNS = os.path.expanduser("~/.cache/idrive6/runs/2026*")
SHADER_FAILURE = re.compile(rb"outcome=GL_INVALID_ENUM|ANGLE_SHADER_BINARY_\w*FAIL|"
                            rb"GL_SHADER_BINARY_CAPTURE status=fail")
HMI_CRASH = re.compile(rb"\(HmiMain3D\) terminated SIG\w+")


def newest_run():
    runs = sorted(glob.glob(RUNS))
    return runs[-1] if runs else None


def matches(path, pattern):
    if not os.path.exists(path):
        return []
    with open(path, "rb") as log:
        return [line.strip()[:200].decode(errors="replace") for line in log if pattern.search(line)]


class EmulatorHealth(unittest.TestCase):
    def setUp(self):
        self.run_dir = newest_run()
        if not self.run_dir:
            self.skipTest("no emulator run directory")

    def test_every_shader_loaded(self):
        failed = matches(os.path.join(self.run_dir, "angle-server.log"), SHADER_FAILURE)
        self.assertEqual(failed, [], "shader load failed; see tools/shader_coverage.py")

    def test_hmi_did_not_crash(self):
        crashed = matches(os.path.join(self.run_dir, "serial.log"), HMI_CRASH)
        self.assertEqual(crashed, [], "HmiMain3D was terminated in this run")


if __name__ == "__main__":
    unittest.main()
