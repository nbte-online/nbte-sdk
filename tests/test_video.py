"""Host test for nbte/c/nbte_video.c: the mmecli command lines, the position clock, looping, MP4 duration, frames.

Run: python3 -m unittest tests.test_video -v   (from sdk/)
"""
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SDK = HERE.parent / "nbte" / "c"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


UP = "../" * 7 + ".."   # an absolute path climbs to the root from the mediastore's mount path


@unittest.skipUnless(CC, "no C compiler")
class VideoTest(unittest.TestCase):
    """Builds video_host.c with nbte_video.c and nbte_draw.c, runs it against a fake mmecli."""

    def test_player_and_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            exe, log, fake = tmp / "video_host", tmp / "mme.txt", tmp / "mmecli"
            fake.write_text(f"#!/bin/sh\ncat >> {log}\n")
            fake.chmod(0o755)
            subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                            "-I", str(SDK), str(HERE / "video_host.c"), str(SDK / "nbte_video.c"),
                            str(SDK / "nbte_draw.c"), "-o", str(exe)], check=True)
            run = subprocess.run([str(exe), str(fake), str(log), str(tmp)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(run.stdout.strip(), "ok")
            for _ in range(50):   # the fake player writes after the pipe closes
                if log.exists() and "stop" in log.read_text():
                    break
                time.sleep(0.1)
            commands = log.read_text().splitlines()
            self.assertEqual(commands[0], 'newtrksession f "select fid from library where msid=2"')
            self.assertEqual(commands[1:3], ["settrksession %t", f"play_file 2 {UP}{tmp}/clip.mp4"])
            self.assertIn("pause", commands)
            self.assertIn("resume", commands)
            self.assertEqual(commands.count(f"play_file 2 {UP}{tmp}/clip.mp4"), 2)   # looped once
            self.assertIn("seektotime 2000", commands)
            self.assertEqual(commands[-1], "stop")


if __name__ == "__main__":
    unittest.main()
