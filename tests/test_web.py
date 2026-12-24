"""Tests for nbte web: the checks, the archive, the one-file bundle and the local web server."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(HERE)
sys.path.insert(0, SDK)

from nbte.web import check, serve, tool  # noqa: E402

EXAMPLE = os.path.join(SDK, "examples", "tachometer", "Tachometer")


class WebToolTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def test_template_and_example_have_no_problems(self):
        app = os.path.join(self.dir, "Demo")
        tool.new(app)
        self.assertEqual(check.check_folder(app), [])
        self.assertEqual(check.check_folder(EXAMPLE), [])
        self.assertEqual(check.read_ini(app)["title"], "Demo")
        with self.assertRaises(SystemExit):
            tool.new(app)

    def test_new_syntax_is_found_with_its_line(self):
        cases = ("import a from './a.js'", "export default {}", "new Proxy(a, b)", "async function f() {}", "a?.b",
                 "a ?? b", "a ** b", "x = {...a, b: 1}", "try { a() } catch { b() }", "function f(a, b,) {}", "1_000")
        for source in cases:
            found = check.check_script("var a;\n" + source, "app.js")
            self.assertEqual(len(found), 1, (source, found))
            self.assertTrue(found[0].startswith("app.js:2:"), found)

    def test_old_syntax_and_text_are_left_alone(self):
        fine = ("var a = b ? .5 : 1;", "f(...list); [...a, 1]", "// import x\n/* a ?? b */", "'a ?? b' + \"x?.y\"",
                "var r = /\\?\\?/g;", "class A extends B { m() { return `x`; } }", "obj.import(1)", "a / b / c")
        for source in fine:
            self.assertEqual(check.check_script(source), [], source)

    def test_missing_functions_and_styles_are_hints(self):
        cases = (("a.js", "fetch('/x')"), ("a.js", "Object.entries(a)"), ("a.js", "'1'.padStart(2)"),
                 ("a.js", "document.querySelectorAll('a').forEach(f)"), ("a.css", "a { display: grid }"),
                 ("a.css", "a { gap: 4px }"), ("a.html", "<style>a { inset: 0 }</style>"),
                 ("a.html", "<script>new ResizeObserver(f)</script>"))
        for name, source in cases:
            found = check.hints_file("\n" + source, name)
            self.assertEqual(len(found), 1, (source, found))
            self.assertTrue(found[0].startswith(name + ":2:"), found)
        for name, source in (("a.js", "[].forEach(f); 'fetch(1)'"), ("a.css", "/* gap: 1 */ a { column-gap: 1px }")):
            self.assertEqual(check.hints_file(source, name), [], source)
        self.assertEqual(check.hints_folder(EXAMPLE), [])

    def test_folder_problems(self):
        app = os.path.join(self.dir, "Demo")
        tool.new(app)
        os.mkdir(os.path.join(app, "assets"))
        for name, text in (("app.ts", ""), ("index.html", '<script type="module" src="//cdn.example/x.js"></script>')):
            with open(os.path.join(app, name), "w", encoding="utf-8") as f:
                f.write(text)
        text = "\n".join(check.check_folder(app))
        for part in ("assets/", "app.ts", "module", "comes from the internet"):
            self.assertIn(part, text)
        with self.assertRaises(SystemExit):
            tool.pack(app, self.dir)

    def test_archive_is_the_same_each_time(self):
        first = open(tool.pack(EXAMPLE, self.dir), "rb").read()
        self.assertEqual(first, open(tool.pack(EXAMPLE, self.dir), "rb").read())
        with zipfile.ZipFile(os.path.join(self.dir, "Tachometer.nbtpkg")) as archive:
            self.assertIn("Tachometer/nbtapp.ini", archive.namelist())

    def test_bundle_works_without_the_sdk(self):
        one = os.path.join(self.dir, "nbteweb.pyz")
        tool.bundle(one)
        run = subprocess.run([sys.executable, "-I", one, "new", "Demo"], cwd=self.dir, capture_output=True, text=True,
                             timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(check.check_folder(os.path.join(self.dir, "Demo")), [])


class WebServerTest(unittest.TestCase):
    def setUp(self):
        self.server = serve.make_server(EXAMPLE, 0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def ask(self, path, headers=None, body=None):
        request = urllib.request.Request("http://127.0.0.1:%d%s" % (self.server.server_address[1], path), body,
                                         headers or {})
        try:
            with urllib.request.urlopen(request, timeout=10) as answer:
                return answer.status, answer.read()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read()

    def test_pages_and_what_is_refused(self):
        self.assertIn(b"tachometer.js", self.ask("/Tachometer/")[1])
        self.assertIn(b"nbte", self.ask("/nbte/nbte.js")[1])
        for path in ("/Tachometer/nbtapp.ini", "/Tachometer/../tool.py", "/Other/"):
            self.assertEqual(self.ask(path)[0], 404, path)
        self.assertEqual(self.ask("/Tachometer/", {"Host": "example.com"})[0], 403)

    def test_car_data_needs_the_header(self):
        self.assertEqual(self.ask("/nbte/car")[0], 403)
        car = json.loads(self.ask("/nbte/car", {"X-NBTE": "1"})[1])
        self.assertIn("RPMSpeed", json.loads(car["cds"]["engine.RPMSpeed"]))

    def test_drive_goes_through_the_gears(self):
        gears = {json.loads(serve.drive(second)["driving.gear"])["gear"] for second in range(40)}
        self.assertEqual(gears, {3, 5, 6, 7, 8})


if __name__ == "__main__":
    unittest.main()
