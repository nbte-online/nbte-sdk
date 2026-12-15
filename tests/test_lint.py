"""Host tests of nbte.lint: what it reports in small made-up files, and how the baseline lets known problems pass."""
import os
import tempfile
import unittest

from nbte import lint

LONG_C = "/* Header. */\nstatic int big(void)\n{\n" + "    x++;\n" * 70 + "}\n"


class LintTest(unittest.TestCase):
    """One temporary workspace per test; files are written into it and checked."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, name, text):
        """Write NAME with TEXT and return (rule, name) of each problem lint finds in it."""
        os.makedirs(os.path.dirname(os.path.join(self.root, name)), exist_ok=True)
        with open(os.path.join(self.root, name), "w") as handle:
            handle.write(text)
        return sorted((p.rule, p.name) for p in lint.check_file(self.root, name))

    def test_clean_files_pass(self):
        self.assertEqual(self.check("a/ok.c", "/* Header. */\nint g_count;\nstatic int one(void) { return 1; }\n"), [])
        self.assertEqual(self.check("a/ok.py", '"""Header."""\nLIMIT = 3\n\n\ndef add(a, b):\n    return a + b\n'), [])
        self.assertEqual(self.check("a/ok.sh", "#!/bin/sh\n# Header.\necho hi\n"), [])

    def test_missing_header(self):
        self.assertEqual(self.check("a/bare.c", "#include <x.h>\n"), [("no-header", "")])
        self.assertEqual(self.check("a/bare.py", "import os\n"), [("no-header", "")])

    def test_long_function_and_one_line_functions(self):
        self.assertEqual(self.check("a/big.c", LONG_C), [("long-function", "big")])
        found = lint.c_functions(["static int w(int h) { return h; }", "int main(void)", "{", "}"])
        self.assertEqual(found, [("w", 1, 1), ("main", 2, 3)])

    def test_short_names(self):
        text = "/* Header. */\nstatic int T[4];\nstatic struct {\n    int n;\n} g;\nstatic int U(int v) { return v; }\n"
        self.assertEqual(self.check("a/short.c", text), [("short-global", "T"), ("short-global", "g"),
                                                          ("short-name", "U")])

    def test_python_names(self):
        text = ('"""Header."""\nx = 1\n\n\nclass bad_name:\n'
                '    def setUp(self):\n        pass\n\n    def doIt(self):\n        pass\n')
        self.assertEqual(self.check("a/names.py", text), [("class-name", "bad_name"), ("function-name", "doIt"),
                                                           ("short-global", "x")])

    def test_long_lines_are_counted(self):
        self.assertEqual(self.check("a/wide.js", "// Header.\nvar a = '%s';\n" % ("x" * 130)), [("long-lines", "")])

    def test_baseline_lets_known_problems_pass(self):
        self.check("a/wide.c", "/* Header. */\n" + ("// %s\n" % ("x" * 130)) * 2)
        problems = lint.check_file(self.root, "a/wide.c")
        baseline = os.path.join(self.root, lint.BASELINE_NAME)
        lint.write_baseline(baseline, problems)
        known = lint.read_baseline(baseline)
        self.assertEqual(lint.new_problems(problems, known), [])
        self.check("a/wide.c", "/* Header. */\n" + ("// %s\n" % ("x" * 130)) * 3)
        grown = lint.check_file(self.root, "a/wide.c")
        self.assertEqual([p.rule for p in lint.new_problems(grown, known)], ["long-lines"])

    def test_skipped_folders(self):
        for name in ("src/main.c", "vendor/nbte/x.c", "build/out.c", "src/notes.txt"):
            self.check(name, "/* Header. */\n")
        self.assertEqual(lint.source_files(self.root, ["."]), ["src/main.c"])


if __name__ == "__main__":
    unittest.main()
