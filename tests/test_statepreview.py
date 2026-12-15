"""Offline screen preview and CLI checks."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from nbte import statepreview

APPS = Path(__file__).resolve().parents[2] / "apps"
DASH = APPS / "rcdash/res/RCDash.xml"
LAB = APPS / "uilab/res/UiLab.xml"


class PreviewTests(unittest.TestCase):
    """Exercise real apps and invalid synthetic screens."""

    def invoke(self, *args):
        """Capture both output streams and the command status."""
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = statepreview.main(list(map(str, args)))
        return status, output.getvalue()

    @unittest.skipUnless(DASH.exists(), "workspace app")
    def test_dashboard(self):
        self.assertEqual(self.invoke(DASH, "--check"), (0, ""))
        self.assertEqual(self.invoke(DASH, "--list"), (0, "300 RaceChrono Display\n320 Live data\n310 How to\n"))
        with patch.dict(sys.modules, {"PIL": None}):
            status, outline = self.invoke(DASH, "--state", 310)
        self.assertEqual(status, 0)
        self.assertIn("label 387 (180,460) 702x80", outline)
        self.assertNotIn("Live data", outline)
        self.assertEqual(self.invoke(DASH, "--state", 999)[0], 1)

    @unittest.skipUnless(LAB.exists(), "workspace app")
    def test_surface_overlay(self):
        errors = []
        _, _, boxes = statepreview.screens(LAB, "120", errors)[0]
        self.assertEqual(boxes[1], statepreview.Box("surfaceComponent 122", "", 240, 183, 378, 243))
        self.assertEqual(boxes[2].y, 142)
        self.assertEqual(errors, ["state 120: button 123 overlaps surfaceComponent 122"])
        self.assertEqual(self.invoke(LAB, "--check", "--state", 110), (0, ""))

    def test_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            xml = Path(folder) / "app.xml"
            xml.write_text("""<pluginApp><actions><hmiAction id="5" target="2"/></actions>
                <hmiStates><hmiState id="1"><components>
                <list id="9" selectAction="7"><properties><property id="3" value="false"/></properties></list>
                <image id="9" model="8" text="Long"><properties><property id="9" value="50"/></properties></image>
                </components></hmiState></hmiStates></pluginApp>""")
            out = xml.with_suffix(".png")
            status, messages = self.invoke(xml, "--check", "--out", out)
            self.assertEqual(status, 1)
            self.assertFalse(out.exists())
            self.assertNotIn("overlaps", messages)
            for problem in ("duplicate component", "unknown model", "unknown selectAction", "unknown target", "fit"):
                self.assertIn(problem, messages)

    @unittest.skipUnless(DASH.exists(), "workspace app")
    def test_png(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("optional Pillow")
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "preview.png"
            self.assertEqual(self.invoke(DASH, "--out", out, "--sheet", "--scale", 0.5)[0], 0)
            with Image.open(out) as sheet:
                self.assertEqual(sheet.size, (720, 810))
                sheet.verify()
            self.assertEqual(self.invoke(DASH, "--out", out)[0], 0)
            for key in ("300", "310", "320"):
                with Image.open(out.with_name(f"preview-{key}.png")) as frame:
                    self.assertEqual(frame.size, (1440, 540))
                    frame.verify()
