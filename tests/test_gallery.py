"""`nbte gallery`: a small C drawing program, two states of different size, the sheet and its comparison."""
import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest

from nbte import gallery, png

SDK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAM = r"""
#include "nbte_draw.h"
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv)
{
    static uint32_t pixels[64 * 64];
    static unsigned char out[65536], work[65536];
    NbteCanvas canvas;
    int size = atoi(argv[1]), red = 0;
    if (argc != 3 || scanf("%d", &red) != 1) return 3;
    nbte_canvas_init(&canvas, pixels, size, size, 4 * size);
    nbte_clear(&canvas, NBTE_RGB(red, 0, 0));
    size_t length = nbte_png_encode(&canvas, out, sizeof out, work, sizeof work);
    FILE *file = fopen(argv[2], "wb");
    return !file || fwrite(out, 1, length, file) != length || fclose(file);
}
"""


@unittest.skipUnless(shutil.which("cc"), "no C compiler")
class GalleryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="gallery-test-")
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        with open(self.path("draw.c"), "w", encoding="utf-8") as target:
            target.write(PROGRAM)

    def path(self, name):
        return os.path.join(self.folder, name)

    def run_gallery(self, states, *arguments):
        code = os.path.join(SDK, "nbte", "c")
        config = {"sources": ["draw.c", os.path.join(code, "nbte_draw.c")], "include": [code], "states": states}
        with open(self.path("gallery.json"), "w", encoding="utf-8") as target:
            json.dump(config, target)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = gallery.main([self.path("gallery.json"), *arguments])
        return code, out.getvalue()

    def test_sheet_and_check(self):
        states = [{"name": "large", "args": ["40"], "input": ["200"]},
                  {"name": "small", "args": ["20"], "input": ["90"]}]
        sheet = self.path("sheet.png")
        self.assertEqual(self.run_gallery(states, "--out", sheet)[0], 0)
        with open(sheet, "rb") as source:
            width, height, mode, pixels = png.decode(source.read())
        self.assertEqual((width, height, mode), (40, 80, "rgb"))
        self.assertEqual(pixels[:3], bytes((200, 0, 0)))
        self.assertEqual(pixels[40 * 40 * 3:][:3], bytes((90, 0, 0)))
        self.assertEqual(pixels[-3:], bytes(3))                 # the small one is filled up with black

        rejected = self.path("rejected.png")
        self.assertEqual(self.run_gallery(states, "--check", sheet, "--out", rejected)[0], 0)
        states[1]["input"] = ["250"]
        with self.assertRaises(SystemExit) as stop:
            self.run_gallery(states, "--check", sheet, "--out", rejected)
        self.assertIn("page 2", str(stop.exception))
        self.assertTrue(os.path.exists(rejected))

    def test_names_and_a_failed_state(self):
        states = [{"name": "no input", "args": ["20"]}]
        self.assertIn("no input", self.run_gallery(states, "--list")[1])
        with self.assertRaisesRegex(RuntimeError, "no input.*failed"):
            self.run_gallery(states, "--out", self.path("sheet.png"))


if __name__ == "__main__":
    unittest.main()
