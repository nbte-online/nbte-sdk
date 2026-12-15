"""Compile and run the public home tile example with unittest."""
import subprocess
import tempfile
import unittest
from pathlib import Path


class HomeTile(unittest.TestCase):
    """Exercise the C++11 registry without the HMI."""

    def test_menu(self):
        """Check registration, independent choices, ordering and strict snapshot restore."""
        here = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            program = Path(folder) / "menu"
            subprocess.run(["c++", "-std=c++11", "-Wall", "-Wextra", "-Werror", "-I", here.parent / "nbte/c",
                            here / "hometile_host.cpp", "-o", program], check=True)
            subprocess.run([program], check=True)
