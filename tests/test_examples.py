"""The plugin examples in examples/: each is a complete app folder whose source, XML, manifest and nbtapp.ini agree.

With the QNX toolchain and the extracted firmware on this machine (see nbte/c/qnx-build.sh) every example is also
built and its imports are checked against the firmware; elsewhere that part is skipped.
"""
import glob
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
import xml.etree.ElementTree as ElementTree

from nbte import bus, hudterm, nav

SDK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(SDK, "examples")
TOOLCHAIN = os.path.join(SDK, "nbte", "c", ".toolchain", "clang")
FIRMWARE_LIBS = glob.glob(os.path.expanduser("~/.cache/idrive6/firmware/.generations/*/rootfs/opt/hmi/ID5/lib"))


def plugin_examples():
    """(folder, app name) of every example that is an HMI plugin, i.e. has res/<App>.xml."""
    found = []
    for xml in sorted(glob.glob(os.path.join(EXAMPLES, "*", "res", "*.xml"))):
        found.append((os.path.dirname(os.path.dirname(xml)), os.path.basename(xml)[:-4]))
    return found


def source_of(folder):
    """All C++ source of one example as one text."""
    text = ""
    for path in sorted(glob.glob(os.path.join(folder, "src", "*.cpp"))):
        with open(path, encoding="utf-8") as source:
            text += source.read()
    return text


class ExampleFiles(unittest.TestCase):
    """Source, XML, manifest and nbtapp.ini of each example describe the same app."""

    def test_there_are_examples(self):
        names = {name for _, name in plugin_examples()}
        for name in ("Minimal", "Bus", "CarData", "List", "Attention"):
            self.assertIn(name, names)

    def test_files_and_names_agree(self):
        for folder, name in plugin_examples():
            with self.subTest(example=name):
                for part in ("build.sh", "res/%s.manifest" % name, "res/nbtapp.ini"):
                    self.assertTrue(os.path.isfile(os.path.join(folder, part)), part)
                self.assertIn('NBTE_PLUGIN("%s"' % name, source_of(folder))
                manifest = ElementTree.parse(os.path.join(folder, "res", name + ".manifest")).getroot()
                self.assertEqual(manifest.findtext("name"), name)
                self.assertEqual(manifest.findtext("file"), "{pluginDir}/" + name)
                self.assertEqual(manifest.findtext("config/parameters/DescFile"), "{pluginDir}/%s.xml" % name)
                with open(os.path.join(folder, "res", "nbtapp.ini"), encoding="utf-8") as ini:
                    self.assertIn("title=%s\n" % name, ini.read())

    def test_ids_in_source_exist_in_xml(self):
        for folder, name in plugin_examples():
            with self.subTest(example=name):
                root = ElementTree.parse(os.path.join(folder, "res", name + ".xml")).getroot()
                xml_ids = {element.get("id") for element in root.iter() if element.get("id")}
                source_ids = re.findall(r"const unsigned k(?:Act|Model|State)\w* = (\d+);", source_of(folder))
                self.assertTrue(source_ids)
                for number in source_ids:
                    self.assertIn(number, xml_ids)

    def test_each_example_is_a_row_of_the_apps_list(self):
        # Listed by Apps (nbte_apps.hpp): opt-in in nbtapp.ini, no row of its own, a focusEvent Apps can trigger.
        focus_ids = []
        for folder, name in plugin_examples():
            with self.subTest(example=name):
                with open(os.path.join(folder, "res", "nbtapp.ini"), encoding="utf-8") as ini:
                    text = ini.read()
                self.assertIn("apps_list=yes\n", text)
                self.assertIn("requires=apps-menu\n", text)
                root = ElementTree.parse(os.path.join(folder, "res", name + ".xml")).getroot()
                entry = root.find("pluginApp")
                self.assertEqual((entry.get("applicationType"), entry.get("insertStateID")), ("Custom", "3"))
                focus_ids.append(entry.get("entryButtonFocusID"))
                event = re.search(r"NBTE_OPEN_SCREEN\(nbte::app\(\), (\d+)\)", source_of(folder)).group(1)
                self.assertIn(event, [e.get("id") for e in root.iter("focusEvent")])
        self.assertEqual(len(focus_ids), len(set(focus_ids)))

    def test_component_ids_are_unique(self):
        # A component id used twice crashes the HMI at the next unload of the plugin (nbte/labels.py).
        for folder, name in plugin_examples():
            with self.subTest(example=name):
                root = ElementTree.parse(os.path.join(folder, "res", name + ".xml")).getroot()
                ids = [c.get("id") for state in root.iter("hmiState") for c in state.find("components")]
                self.assertEqual(len(ids), len(set(ids)))


class HudExample(unittest.TestCase):
    """The example sends the same 6WB HUD hint as PlayNav."""

    def test_hudsend_messages(self):
        self.assertIn("Hud", [name for _, name in plugin_examples()])
        source = re.sub(r'"\n\s*"', "", source_of(os.path.join(EXAMPLES, "hud")))      # a long string in two halves
        show, hide = source.split("char g_hide[]")
        for code, messages in ((show, nav.show_messages("right", "150", "m", "hud")),
                               (hide, nav.hide_messages("hud"))):
            args = re.findall(r'"(2:[0-9a-f]+:[0-9a-f]+)"', code)
            self.assertEqual(args, hudterm.hudsend_command(messages).split()[1:])


@unittest.skipUnless(shutil.which("cc"), "no host C compiler")
class BusExample(unittest.TestCase):
    """Run the native daemon on a private loopback port with a temporary capability directory."""

    def test_calls_and_counter(self):
        with tempfile.TemporaryDirectory() as folder, socket.socket() as listener:
            binary = os.path.join(folder, "busd")
            source = os.path.join(EXAMPLES, "bus", "src", "busd.c")
            subprocess.run(["cc", "-Wall", "-Wextra", "-I", os.path.join(SDK, "nbte", "c"),
                            source, "-o", binary], check=True, timeout=30)
            listener.bind(("127.0.0.1", 0))
            listener.listen(4)
            port = listener.getsockname()[1]
            fd = listener.fileno()
            with subprocess.Popen([binary, str(fd)], pass_fds=(fd,), env={"NBTE_CAPS": folder}) as daemon:
                try:
                    self.assertEqual(bus.call(port, "ping"), "pong")
                    self.assertEqual(bus.call(port, "add", {"a": 2, "b": 3}), 5)
                    self.assertEqual(bus.call(port, "add", {"b": 2, "a": -7}), -5)
                    for method, args in [("other", {}), ("add", {"b": 1}), ("add", {"a": 2.5, "b": 1})]:
                        with self.assertRaises(bus.BusError):
                            bus.call(port, method, args)
                    path = os.path.join(folder, "bus-example")
                    method, state = bus.read_state(path)
                    self.assertEqual(method, "bus-example")
                    deadline = time.monotonic() + 3
                    while time.monotonic() < deadline:
                        latest = bus.read_state(path)
                        if latest and latest[1]["counter"] > state["counter"]:
                            break
                        time.sleep(0.05)
                    else:
                        self.fail("counter did not advance")
                finally:
                    daemon.terminate()


@unittest.skipUnless(os.path.exists(TOOLCHAIN) and FIRMWARE_LIBS, "no QNX toolchain or extracted firmware here")
class ExampleBuilds(unittest.TestCase):
    """Each example builds and every symbol it imports exists in the firmware."""

    def test_build(self):
        for folder, name in plugin_examples():
            with self.subTest(example=name):
                done = subprocess.run(["bash", "build.sh"], cwd=folder, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, timeout=300)
                output = done.stdout.decode(errors="replace")
                self.assertEqual(done.returncode, 0, output)
                self.assertIn("RESULT: all symbols resolve", output)
                warnings = [line for line in output.splitlines()
                            if "warning: " in line and "-Wunused-command-line-argument" not in line]
                self.assertEqual(warnings, [])   # the nix wrapper's own notes are not the code's


if __name__ == "__main__":
    unittest.main()
