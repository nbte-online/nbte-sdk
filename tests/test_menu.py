"""Host tests of the menu walker: a fake list stands in for the HMI (no emulator)."""
import os
import sys
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from nbte.emu import menu, tiles                                            # noqa: E402


class FakeList:
    """A list of `length` entries that does not wrap; the frame is the cursor position."""

    def __init__(self, length, cursor):
        self.length, self.cursor, self.pressed = length, cursor, []

    def drive(self, step):
        if step == "wheel:up":
            self.cursor = max(0, self.cursor - 1)
        elif step == "wheel:down":
            self.cursor = min(self.length - 1, self.cursor + 1)
        elif step == "key:ret":
            self.pressed.append(self.cursor)

    def frame(self, _scratch):
        return self.cursor


class WalkerTests(unittest.TestCase):
    def setUp(self):
        self.saved = tiles.drive, tiles.grab, tiles.settled, tiles.changed_slot, menu.STEP_TIMEOUT_S
        menu.STEP_TIMEOUT_S = 0.3
        tiles.changed_slot = lambda before, after: None if before == after else 0

    def tearDown(self):
        tiles.drive, tiles.grab, tiles.settled, tiles.changed_slot, menu.STEP_TIMEOUT_S = self.saved

    def walker_on(self, fake):
        tiles.drive, tiles.grab, tiles.settled = fake.drive, fake.frame, fake.frame
        return menu.Walker()

    def test_entry_is_counted_from_the_top_wherever_the_cursor_was(self):
        fake = FakeList(length=6, cursor=4)
        with self.walker_on(fake) as walk:
            walk.choose(2)
        self.assertEqual(fake.pressed, [2])

    def test_a_list_shorter_than_the_path_fails(self):
        fake = FakeList(length=3, cursor=0)
        with self.walker_on(fake) as walk:
            with self.assertRaises(SystemExit):
                walk.choose(5)
        self.assertEqual(fake.pressed, [])

    def open_app_answer(self, answer):
        """Opens an app of ours on a fake guest that logs `answer`; the commands the guest got."""
        commands = []

        def ssh(command, **_):
            commands.append(command)
            fake.cursor += 1                                                # the screen changes
            return types.SimpleNamespace(stdout=answer)

        fake = FakeList(length=3, cursor=0)
        with patch.object(menu.guest, "ssh", ssh), \
                patch.object(tiles, "titles_shown", lambda _frame: True), self.walker_on(fake) as walk:
            walk.open(menu.APP, "HeroSwap")
        return commands

    def test_an_app_is_opened_by_its_plugin_name(self):
        self.assertIn("echo 'app HeroSwap'", self.open_app_answer("notify: app HeroSwap -> 1\n")[0])

    def test_an_app_that_did_not_open_fails(self):
        for answer in ("notify: app HeroSwap -> 0\n", ""):
            with self.assertRaises(SystemExit):
                self.open_app_answer(answer)


if __name__ == "__main__":
    unittest.main()
