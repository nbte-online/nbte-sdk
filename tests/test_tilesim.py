"""The host pre-render of the stock pad widgets (nbte.tilesim) against real emulator tiles.

tests/reference/tilesim holds tiles cropped from the emulator (devtools/tilesim/widget_probe.py + the Weather
tile_review) and the pictures that were sent to them. Needs Pillow and the HMI fonts (work/venv, work/fonts);
skipped without them. The pre-render is an approximation: the limit catches a layout that moved.
A Python without Pillow runs this file again with the repo's work/venv, so tools/test.py covers it too.
"""
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from nbte import tilesim                                                    # noqa: E402
from nbte.emu import tiles                                                  # noqa: E402

REFERENCE = os.path.join(HERE, "reference", "tilesim")
VENV_PYTHON = os.path.join(tilesim.ROOT, "work", "venv", "bin", "python")
MAX_DIFFERENT = 0.03
LONG = "Kamianets-Podilskyi Llanfairpwllgwyngyll"
SUN, CLOUD, SMALL_SUN, SMALL_CLOUD = "56010", "56014", "56030", "56034"
# real tile -> the widget and the cells that drew it (a number names a picture of the reference folder)
CASES = {
    "myv-icon-cloud": ("LT_Table_ID6L_MyV_Pad_VehicleTable", {"Vehicle_Graphic": CLOUD}),
    "myv-titleicon-cloud": ("LT_Table_ID6L_MyV_Pad_VehicleTable", {"Vehicle_Graphic": SMALL_CLOUD}),
    "cp-all": ("LT_Table_ID6L_CarPlay_Pad",
               {"Carplay_Icon": SUN, "Phone_Text": "Hxgp Kyiv 12", "Phone_battery_Icon": SMALL_SUN}),
    "cp-long": ("LT_Table_ID6L_CarPlay_Pad", {"Phone_Text": LONG}),
    "cp-swapped": ("LT_Table_ID6L_CarPlay_Pad",
                   {"Carplay_Icon": SMALL_CLOUD, "Phone_Text": " ", "Phone_battery_Icon": CLOUD}),
    "pt-text": ("LT_Table_ID6L_Pad_Title", {"Title_Text": "Hxgp Kyiv 12"}),
    "pt-long": ("LT_Table_ID6L_Pad_Title", {"Title_Text": LONG, "Title_Icon": SMALL_SUN}),
}


def picture(name):
    """A reference picture as the HMI shows it: the app zips store red and blue exchanged."""
    red, green, blue, alpha = tilesim.Image.open(os.path.join(REFERENCE, "picture-%s.png" % name)).convert(
        "RGBA").split()
    return tilesim.Image.merge("RGBA", (blue, green, red, alpha))


@unittest.skipUnless(tilesim.Image is not None and tilesim.have_fonts(), "no Pillow or no work/fonts")
class StockWidgets(unittest.TestCase):
    def test_every_widget_has_a_background(self):
        for widget in tilesim.LAYOUTS:
            self.assertEqual(tilesim.background(widget).size, tilesim.SIZE, widget)

    @unittest.skipUnless(os.path.isdir(REFERENCE), "no tests/reference: emulator crops stay in the private workspace")
    def test_prerender_matches_the_emulator(self):
        for name, (widget, cells) in CASES.items():
            cells = {param: picture(value) if value.isdigit() else value for param, value in cells.items()}
            drawn = tilesim.draw(widget, cells)
            real = tilesim.Image.open(os.path.join(REFERENCE, name + ".png")).convert("RGB")
            share = tiles.different_share((*real.size, "rgb", real.tobytes()), (*drawn.size, "rgb", drawn.tobytes()))
            self.assertLess(share, MAX_DIFFERENT, "%s: %.2f %% of pixels differ" % (name, share * 100))

    def test_a_long_title_is_reported(self):
        notes = tilesim.warnings("LT_Table_ID6L_Pad_Title", {"Title_Text": LONG})
        self.assertEqual(len(notes), 1)


@unittest.skipUnless(tilesim.Image is None and os.path.exists(VENV_PYTHON) and tilesim.have_fonts(),
                     "Pillow is here, or there is no work/venv or no work/fonts")
class WithTheRepoEnvironment(unittest.TestCase):
    def test_stock_widgets_in_the_pillow_environment(self):
        done = subprocess.run([VENV_PYTHON, os.path.abspath(__file__)], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
        self.assertEqual(done.returncode, 0, done.stdout.decode(errors="replace"))


if __name__ == "__main__":
    unittest.main()
