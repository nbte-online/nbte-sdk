"""nbte.emu.appset: the saved set of plugin apps the emulator boots with (no emulator needed)."""
import os
import shutil
import tempfile
import unittest

from nbte.emu import appset


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as out:
        out.write(text)


def tree(folder):
    found = {}
    for root, _dirs, files in os.walk(folder):
        for name in files:
            path = os.path.join(root, name)
            with open(path) as source:
                found[os.path.relpath(path, folder)] = source.read()
    return found


class AppSet(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="appset-")
        self.catalog = os.path.join(self.root, "packages")
        write(os.path.join(self.catalog, "Ours", "Ours.xml"), "ours 1")
        write(os.path.join(self.catalog, "Other", "Other.xml"), "other")
        write(os.path.join(self.catalog, "_emu", "wrap.so"), "helper")
        self.store = appset.Store(os.path.join(self.root, "work", "emu-apps"), self.catalog)

    def tearDown(self):
        shutil.rmtree(self.root)

    @staticmethod
    def fetch(name, folder):
        write(os.path.join(folder, name + ".xml"), "from guest")
        write(os.path.join(folder, "res", "icon.png"), "icon")

    def test_without_a_saved_set_the_catalog_boots(self):
        self.assertEqual(self.store.compose(), (self.catalog, []))
        self.assertIsNone(self.store.names())

    def test_a_very_large_app_stays_out_of_the_boot_image(self):
        write(os.path.join(self.catalog, "Huge", "engine"), "x" * (appset.LARGE_APP_BYTES + 1))
        folder, missing = self.store.compose()
        self.assertEqual((folder, missing), (self.store.boot, []))
        self.assertEqual(sorted(os.listdir(folder)), ["Other", "Ours", "_emu"])
        self.assertEqual(self.store.too_large(), ["Huge"])
        self.assertIsNone(self.store.names())

    def test_saved_set_boots_exactly_the_installed_apps(self):
        names, copied = self.store.save(["Ours", "Foreign", "_emu", "..", "bad name"], self.fetch)
        self.assertEqual((names, copied), (["Foreign", "Ours"], ["Foreign"]))
        folder, missing = self.store.compose()
        self.assertEqual(missing, [])
        self.assertEqual(tree(folder), {"Ours/Ours.xml": "ours 1", "Foreign/Foreign.xml": "from guest",
                                        "Foreign/res/icon.png": "icon", "_emu/wrap.so": "helper"})

    def test_a_new_build_wins_over_the_composed_copy(self):
        self.store.save(["Ours"], self.fetch)
        folder, _ = self.store.compose()
        untouched = os.path.join(folder, "_emu", "wrap.so")
        os.utime(untouched, (1000, 1000))
        write(os.path.join(self.catalog, "Ours", "Ours.xml"), "ours 2")
        write(os.path.join(self.catalog, "Ours", "new.bin"), "new")
        self.store.compose()
        self.assertEqual(tree(folder), {"Ours/Ours.xml": "ours 2", "Ours/new.bin": "new", "_emu/wrap.so": "helper"})
        self.assertEqual(os.path.getmtime(untouched), 1000)                  # unchanged files are left alone

    def test_saving_again_drops_what_was_uninstalled(self):
        self.store.save(["Ours", "Foreign"], self.fetch)
        self.store.compose()
        self.store.save(["Other"], self.fetch)
        folder, _ = self.store.compose()
        self.assertEqual(sorted(os.listdir(folder)), ["Other", "_emu"])
        self.assertEqual(os.listdir(self.store.extra), [])

    def test_saved_app_without_files_is_reported(self):
        self.store.save(["Ours"], self.fetch)
        shutil.rmtree(os.path.join(self.catalog, "Ours"))
        folder, missing = self.store.compose()
        self.assertEqual((sorted(os.listdir(folder)), missing), (["_emu"], ["Ours"]))

    def test_forget_brings_the_catalog_back(self):
        self.store.save(["Foreign"], self.fetch)
        self.store.compose()
        self.store.forget()
        self.assertEqual(self.store.compose(), (self.catalog, []))
        self.assertFalse(os.path.exists(self.store.boot))

    def test_guest_listings(self):
        self.assertEqual(appset.guest_apps(".\n..\nDeck\n_emu\nWeather\n"), ["Deck", "Weather"])
        base = appset.GUEST_PLUGINS
        listing = "%s/Deck/Deck.xml\n%s/Deck/res/a-1.png\n%s/Other/x\n" % (base, base, base)
        self.assertEqual(appset.relative_files(listing, "Deck"), ["Deck.xml", "res/a-1.png"])
        for bad in ("../x", "a b", "res/../../x", "$(reboot)"):
            with self.assertRaises(ValueError):
                appset.relative_files("%s/Deck/%s\n" % (base, bad), "Deck")


if __name__ == "__main__":
    unittest.main()
