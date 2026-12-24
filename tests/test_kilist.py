"""nbte.kilist: KIList payloads for the 6WB (layouts from the cluster's own parsers, meanings seen in the emulator)."""
import os
import shutil
import subprocess
import tempfile
import unittest

from nbte import kilist

HERE = os.path.dirname(os.path.abspath(__file__))
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


class KIList(unittest.TestCase):
    def test_info_layout(self):
        data = kilist.info(7, "Queue", "Phone", view=kilist.VIEW_TITLE, icon=3, flag=1, level=4, top=1, line=2)
        self.assertEqual(data[:6], bytes([7, 3, 1, 0, 4, 0]))
        self.assertEqual(data[6:18], "Queue".encode("utf-16-be") + b"\0\0")
        self.assertEqual(data[18:], b"\0" + "Phone".encode("utf-16-be") + b"\0\0" + bytes([2, 1, 2]))

    def test_content_round_trip(self):
        rows = [kilist.Row("Перша пісня", number=40), kilist.Row("Second", number=41, kind=3, extra=2, symbol=1)]
        data = kilist.content(9, rows, first=40)
        self.assertEqual(data[:3], bytes([9, 0, 40]))
        self.assertEqual(data[3:9], bytes([0, 40, 9, 0, 1, 0]))              # the row carries the list id too
        self.assertEqual(data[-2:], kilist.END_OF_ROWS)
        self.assertEqual(kilist.parse_content(data), (9, 40, rows))

    def test_empty_list_is_only_the_end_mark(self):
        self.assertEqual(kilist.content(1, []), bytes([1, 0, 0, 0xFF, 0xFF]))

    def test_long_text_is_cut_to_what_the_cluster_reads(self):
        row = kilist.parse_content(kilist.content(1, [kilist.Row("x" * 40)]))[2][0]
        self.assertEqual(row.text, "x" * kilist.MAX_TEXT)

    def test_out_of_range_numbers_are_refused(self):
        for bad in (dict(kind=4), dict(dimmed=2), dict(extra=4), dict(symbol=3)):
            with self.assertRaises(ValueError):
                kilist.content(1, [kilist.Row("a", **bad)])
        with self.assertRaises(ValueError):
            kilist.content(1, [kilist.Row("a")] * 31)
        for bad in (dict(icon=12), dict(flag=2), dict(view=5), dict(top=5), dict(line=5)):
            with self.assertRaises(ValueError):
                kilist.info(1, "t", **bad)
        with self.assertRaises(ValueError):
            kilist.position(1, 4)

    def test_position_puts_the_cursor_last(self):
        self.assertEqual(kilist.position(5, 2, 17, 300), bytes([5, 0, 17, 1, 44, 0, 2]))

    def test_window_scrolls_three_rows_to_the_current_one(self):
        texts = ["Track %d" % n for n in range(100)]
        for current, first, cursor in ((0, 0, 1), (1, 0, 2), (50, 49, 2), (99, 97, 3)):
            (_, info), (_, content), (_, position) = kilist.window(texts, current, 3, "Queue")
            list_id, start, rows = kilist.parse_content(content)
            self.assertEqual((list_id, start), (3, first))
            self.assertEqual([row.text for row in rows], texts[first:first + 3])
            self.assertEqual(position, kilist.position(3, cursor, first, 100))
            self.assertEqual((info[0], info[-3]), (3, kilist.VIEW_LIST))

    def test_window_of_a_short_list(self):
        messages = kilist.window(["a", "b"], 1)
        self.assertEqual([function for function, _ in messages], [kilist.INFO, kilist.CONTENT, kilist.POSITION])
        self.assertEqual(len(kilist.parse_content(messages[1][1])[2]), 2)
        self.assertEqual(messages[2][1][-1], 2)
        with self.assertRaises(ValueError):
            kilist.window(["a"], 1)

    def test_title_and_off_views(self):
        self.assertEqual(kilist.title(1, "Song", "Artist")[0][1][-3], kilist.VIEW_TITLE)
        self.assertEqual(kilist.title(1, "Song", waiting=True)[0][1][-3], kilist.VIEW_TITLE_WAIT)
        self.assertEqual(kilist.off()[0][1][-3], kilist.VIEW_OFF)
        for messages in (kilist.title(1, "Song"), kilist.off()):
            self.assertEqual(messages[1][1][5], messages[0][1][0])           # the ids match, so the set is taken

    def test_head_unit_command_hosts_the_fblock_and_sends_status(self):
        command = kilist.hudsend_command(kilist.window(["a", "b", "c"], 1), program="/x/hudsend")
        words = command.split()
        self.assertEqual(words[:3], ["/x/hudsend", "-H", "ca@102"])
        self.assertEqual([word[:8] for word in words[3:]], ["1:c01:c:", "1:c02:c:", "1:c03:c:"])
        self.assertEqual(bytes.fromhex(words[5].split(":")[3]), kilist.window(["a", "b", "c"], 1)[2][1])

    def test_text_limit_counts_utf16_units(self):
        self.assertEqual(len(kilist.utf16("\U0001F3B5" * 20)), 1 + 2 * 24 + 2)       # 12 pairs, not 12.5
        self.assertEqual(len(kilist.utf16("x" + "\U0001F3B5" * 20)), 1 + 2 * 25 + 2)

    def test_track_alone_is_two_lines(self):
        messages = kilist.track_messages(kilist.Track("Song", "Band", 2, 12))
        self.assertEqual(messages, kilist.title(1, "Song", "3/12 Band"))
        self.assertEqual(kilist.track_messages(kilist.Track("Song")), kilist.title(1, "Song", ""))

    def test_track_with_neighbours_is_a_list_with_the_cursor_on_it(self):
        messages = kilist.track_messages(kilist.Track("Two", "B", 1, 3, "One", "Three"))
        self.assertEqual([row.text for row in kilist.parse_content(messages[1][1])[2]], ["One", "Two", "Three"])
        self.assertEqual(messages[2][1][-1], 2)
        self.assertEqual(kilist.read_text(messages[0][1], 5)[0], "2/3")
        messages = kilist.track_messages(kilist.Track("One", "A", 0, 3, "", "Two"))
        self.assertEqual([row.text for row in kilist.parse_content(messages[1][1])[2]], ["One", "Two"])
        self.assertEqual(messages[2][1][-1], 1)

    def test_place_needs_a_usable_index_and_count(self):
        self.assertEqual(kilist.place(kilist.Track("x", index=0, count=0)), "")
        self.assertEqual(kilist.place(kilist.Track("x", index=5, count=3)), "")
        self.assertEqual(kilist.place(kilist.Track("x", index=None, count=3)), "")

    def test_no_track_gives_the_area_back(self):
        self.assertEqual(kilist.track_messages(None), kilist.off())


@unittest.skipUnless(CC, "no C compiler")
class KilistHeader(unittest.TestCase):
    """nbte/c/nbte_kilist.h builds the same hudsend arguments as this module."""

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.binary = os.path.join(cls.folder.name, "kilist_host")
        subprocess.run([CC, "-std=c11", "-D_DEFAULT_SOURCE", "-D_DARWIN_C_SOURCE", "-Wall", "-Wextra", "-Werror",
                        "-I", os.path.join(HERE, "..", "nbte", "c"), os.path.join(HERE, "kilist_host.c"),
                        "-o", cls.binary], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def arguments(self, *words):
        return subprocess.run([self.binary, *[os.fsencode(str(word)) for word in words]], check=True,
                              capture_output=True, text=True).stdout.split()

    def test_list_title_and_off(self):
        rows = ["Кава", "x" * 24 + "\U0001F3B5", "Third"]
        expected = [(kilist.INFO, kilist.info(1, "2/3", level=kilist.NO_LEVEL)),
                    (kilist.CONTENT, kilist.content(1, [kilist.Row(text) for text in rows])),
                    (kilist.POSITION, kilist.position(1, 2))]
        self.assertEqual(self.arguments(kilist.VIEW_LIST, kilist.NO_LEVEL, 4, 2, "2/3", "", *rows),
                         kilist.hudsend_command(expected).split()[3:])
        self.assertEqual(self.arguments(kilist.VIEW_TITLE, 0, 0, 0, "Song", "Band"),
                         kilist.hudsend_command(kilist.title(1, "Song", "Band")).split()[3:])
        self.assertEqual(self.arguments(kilist.VIEW_OFF, 0, 4, 0, "", ""),
                         kilist.hudsend_command(kilist.off()).split()[3:])


if __name__ == "__main__":
    unittest.main()
