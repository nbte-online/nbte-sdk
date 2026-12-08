"""House rules of the SDK sources, checked on every test run so they do not erode.

Python (nbte/): every module and class says what it is; so does every public function of five lines or more
(main() is described by its module); no unused import; no function longer than 60 lines; no line longer than 120
characters; `module.name` between our own modules names something that exists. C side (nbte/c, native/): every
file opens with a comment that says what it is. Nowhere: a path of one developer's machine.
"""
import ast
import importlib
import importlib.util
import os
import sys
import unittest

SDK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE_LIMIT = 120
FUNCTION_LIMIT = 60
DOCUMENTED_FROM = 5                      # lines; shorter public functions are named well enough
MACHINE_PATHS = ("/Users/", "/home/", "/nix/store/")
C_SUFFIXES = (".h", ".hpp", ".c", ".cpp", ".S", ".sh")


def sources(folder, suffixes):
    for base, folders, files in os.walk(os.path.join(SDK, folder)):
        folders[:] = [name for name in folders if not name.startswith((".", "__")) and name != "build"]
        for name in sorted(files):
            if name.endswith(suffixes):
                yield os.path.join(base, name)


def read(path):
    with open(path, encoding="utf-8") as source:
        return source.read()


def short(path):
    return os.path.relpath(path, SDK)


def definitions(tree):
    """(node, is_public) for every function and class; a method of a private class is private."""
    def walk(node, public):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.ClassDef)):
                visible = public and not child.name.startswith("_")
                yield child, visible
                yield from walk(child, visible)
    return walk(tree, True)


def length(node):
    return node.end_lineno - node.lineno + 1


def unused_imports(tree, text):
    names = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                names[(alias.asname or alias.name).split(".")[0]] = node.lineno
    used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    lines = text.splitlines()
    return sorted(name for name, line in names.items() if name not in used and "noqa" not in lines[line - 1])


class PythonStyle(unittest.TestCase):
    def setUp(self):
        self.modules = [(short(path), read(path)) for path in sources("nbte", (".py",))]
        self.assertTrue(self.modules)

    def test_everything_public_says_what_it_is(self):
        missing = []
        for path, text in self.modules:
            tree = ast.parse(text)
            if not ast.get_docstring(tree):
                missing.append(path)
            for node, public in definitions(tree):
                needs = isinstance(node, ast.ClassDef) or (length(node) >= DOCUMENTED_FROM and node.name != "main")
                if public and needs and not ast.get_docstring(node):
                    missing.append("%s:%d %s" % (path, node.lineno, node.name))
        self.assertEqual(missing, [])

    def test_no_unused_imports(self):
        unused = {path: names for path, text in self.modules
                  if not path.endswith("__init__.py") and (names := unused_imports(ast.parse(text), text))}
        self.assertEqual(unused, {})

    def test_functions_stay_short(self):
        long = ["%s:%d %s (%d lines)" % (path, node.lineno, node.name, length(node))
                for path, text in self.modules for node, _ in definitions(ast.parse(text))
                if isinstance(node, ast.FunctionDef) and length(node) > FUNCTION_LIMIT]
        self.assertEqual(long, [])

    def test_lines_fit(self):
        long = ["%s:%d" % (path, number) for path, text in self.modules
                for number, line in enumerate(text.splitlines(), 1) if len(line) > LINE_LIMIT]
        self.assertEqual(long, [])


def is_module(name):
    """True when the dotted name is a module, not a function or class imported from one."""
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, AttributeError):              # the parent is a plain module, not a package
        return False


def package_aliases(tree):
    """{local name: module name} for every module of the nbte package this module imports."""
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == "nbte":
            for alias in node.names:
                candidate = "%s.%s" % (node.module, alias.name)
                if is_module(candidate):
                    aliases[alias.asname or alias.name] = candidate
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("nbte.") and alias.asname:
                    aliases[alias.asname] = alias.name
    return aliases


class CrossModuleNames(unittest.TestCase):
    """`module.name` across our own modules must name something that exists; import alone does not catch it."""

    def test_every_package_attribute_exists(self):
        sys.path.insert(0, SDK)
        broken = []
        for path in sources("nbte", (".py",)):
            tree = ast.parse(read(path))
            aliases = package_aliases(tree)
            modules = {name: importlib.import_module(module) for name, module in aliases.items()}
            for node in ast.walk(tree):
                if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                        and node.value.id in modules and not hasattr(modules[node.value.id], node.attr)):
                    broken.append("%s:%d %s.%s" % (short(path), node.lineno, node.value.id, node.attr))
        self.assertEqual(broken, [])


class NativeStyle(unittest.TestCase):
    def test_every_file_opens_with_a_comment(self):
        bare = []
        for folder in ("nbte/c", "native"):
            for path in sources(folder, C_SUFFIXES):
                lines = [line for line in read(path).splitlines() if line.strip() and not line.startswith("#!")]
                if not lines or not lines[0].lstrip().startswith(("/*", "//", "#", ";", "@")):
                    bare.append(short(path))
        self.assertEqual(bare, [])


class NoMachinePaths(unittest.TestCase):
    def test_sources_name_no_developer_machine(self):
        found = []
        for folder, suffixes in (("nbte", (".py",) + C_SUFFIXES), ("native", (".py",) + C_SUFFIXES)):
            for path in sources(folder, suffixes):
                for number, line in enumerate(read(path).splitlines(), 1):
                    if any(mark in line for mark in MACHINE_PATHS):
                        found.append("%s:%d" % (short(path), number))
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
