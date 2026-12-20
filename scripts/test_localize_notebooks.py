import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from localize_notebooks import localize

SETUP = ("import Pkg\n"
         "Pkg.activate(; temp = true)\n"
         'Pkg.add([Pkg.PackageSpec(name = "CairoMakie", version = "0.15.17")])\n'
         "module Plumbing\nend\n")


def nb(first_code):
    return {"cells": [{"cell_type": "markdown", "source": ["text\n"]},
                      {"cell_type": "code", "source": first_code.splitlines(keepends=True)},
                      {"cell_type": "code", "source": ["Pkg.activate(; temp = true)\n",
                                                       "Pkg.add([])\n"]}]}


class TestLocalize(unittest.TestCase):
    def test_replaces_setup_lines_in_first_code_cell(self):
        out, replaced = localize(copy.deepcopy(nb(SETUP)), "/env")
        self.assertTrue(replaced)
        src = "".join(out["cells"][1]["source"])
        self.assertIn('Pkg.activate("/env")', src)
        self.assertNotIn("temp = true", src)
        self.assertNotIn("Pkg.add", src)
        self.assertIn("module Plumbing", src)   # the rest of the cell is untouched

    def test_later_cells_are_left_alone(self):
        out, _ = localize(copy.deepcopy(nb(SETUP)), "/env")
        self.assertIn("temp = true", "".join(out["cells"][2]["source"]))

    def test_reports_when_nothing_to_replace(self):
        _, replaced = localize(copy.deepcopy(nb("x = 1\n")), "/env")
        self.assertFalse(replaced)


if __name__ == "__main__":
    unittest.main()
