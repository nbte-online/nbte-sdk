"""Host tests for the `nbte` command and the workspace lookup (nbte/cli.py, nbte/workspace.py)."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nbte import cli, workspace  # noqa: E402


def make_workspace(parent):
    root = os.path.join(parent, "ws")
    for name in ("apps", "work", "tools"):
        os.makedirs(os.path.join(root, name))
    return os.path.realpath(root)


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = make_workspace(self.scratch.name)

    def test_the_variable_wins(self):
        with mock.patch.dict(os.environ, {"NBTE_WORKSPACE": self.root}):
            self.assertEqual(workspace.root(start="/"), self.root)

    def test_a_directory_inside_the_workspace_finds_it(self):
        deep = os.path.join(self.root, "apps", "Demo", "src")
        os.makedirs(deep)
        with mock.patch.dict(os.environ):
            os.environ.pop("NBTE_WORKSPACE", None)
            self.assertEqual(workspace.root(start=deep), self.root)

    def test_path_joins_inside_the_workspace(self):
        with mock.patch.dict(os.environ, {"NBTE_WORKSPACE": self.root}):
            self.assertEqual(workspace.path("work", "fonts"), os.path.join(self.root, "work", "fonts"))


class CliTests(unittest.TestCase):
    def call(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_usage_lists_every_command(self):
        code, out, _ = self.call()
        self.assertEqual(code, 0)
        for name in [*cli.TOOLS, *cli.WORKSPACE_COMMANDS, "version"]:
            self.assertIn("  " + name, out)

    def test_an_unknown_tool_is_an_error(self):
        code, _, err = self.call("no-such-tool")
        self.assertEqual(code, 2)
        self.assertIn("no tool named", err)

    def test_every_package_tool_has_a_main_that_takes_arguments(self):
        import importlib
        import inspect
        for name, (module, _) in cli.TOOLS.items():
            main = importlib.import_module(module).main
            self.assertGreaterEqual(len(inspect.signature(main).parameters), 1, name)

    def test_a_workspace_command_runs_the_workspace_script(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = make_workspace(scratch)
            marker = os.path.join(root, "ran.txt")
            with open(os.path.join(root, "tools", "test.py"), "w") as script:
                script.write("import os, sys\n"
                             "import nbte\n"
                             "open(%r, 'w').write(' '.join(sys.argv[1:]) + '|' + os.getcwd())\n"
                             "sys.exit(7)\n" % marker)
            with mock.patch.dict(os.environ, {"NBTE_WORKSPACE": root}):
                code, _, _ = self.call("test", "Weather", "--list")
            self.assertEqual(code, 7)
            arguments, cwd = open(marker).read().split("|")
            self.assertEqual(arguments, "Weather --list")
            self.assertEqual(os.path.realpath(cwd), root)

    def test_a_missing_workspace_script_is_reported(self):
        with tempfile.TemporaryDirectory() as scratch:
            with mock.patch.dict(os.environ, {"NBTE_WORKSPACE": scratch}):
                code, _, err = self.call("dev", "Weather")
        self.assertEqual(code, 2)
        self.assertIn("NBTE_WORKSPACE", err)


if __name__ == "__main__":
    unittest.main()
