import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from selfcontained import make_self_contained

PLUMBING = "module Plumbing\nexport set_physics_theme!\nend\n"


def code_cell(*lines):
    return {"cell_type": "code", "metadata": {}, "outputs": [],
            "execution_count": None,
            "source": [l + "\n" for l in lines[:-1]] + [lines[-1]]}


def nb_with(*cells):
    return {"cells": list(cells), "metadata": {}, "nbformat": 4, "nbformat_minor": 5}


class TestSelfContained(unittest.TestCase):
    def test_replaces_setup_cell(self):
        setup = code_cell("#| label: setup", "#| echo: false",
                          "using CairoMakie, Plumbing", "set_physics_theme!()")
        other = code_cell("x = 1")
        nb = make_self_contained(nb_with(setup, other), PLUMBING)
        src = "".join(nb["cells"][0]["source"])
        self.assertIn("Pkg.activate(; temp = true)", src)
        self.assertIn('Pkg.add("CairoMakie")', src)
        self.assertIn("module Plumbing", src)
        self.assertIn("using .Plumbing", src)
        self.assertIn("set_physics_theme!()", src)
        self.assertNotIn("using CairoMakie, Plumbing", src)
        self.assertNotIn("echo: false", src)
        # order: Pkg setup, then module, then using
        self.assertLess(src.index("Pkg.add"), src.index("module Plumbing"))
        self.assertLess(src.index("module Plumbing"), src.index("using .Plumbing"))

    def test_other_cells_untouched(self):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        other = code_cell("x = 1")
        md = {"cell_type": "markdown", "metadata": {}, "source": ["hello"]}
        original = nb_with(setup, md, other)
        nb = make_self_contained(copy.deepcopy(original), PLUMBING)
        self.assertEqual(nb["cells"][1], original["cells"][1])
        self.assertEqual(nb["cells"][2], original["cells"][2])

    def test_using_plumbing_rewritten_in_other_cells(self):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        a = code_cell("using Plumbing", "x = 1")
        b = code_cell("using CairoMakie, Plumbing", "set_physics_theme!()")
        c = code_cell("# Plumbing is the book's module", 's = "using Plumbing"', "y = 2")
        nb = make_self_contained(nb_with(setup, a, b, c), PLUMBING)
        self.assertEqual(nb["cells"][1]["source"], ["using .Plumbing\n", "x = 1"])
        self.assertEqual(nb["cells"][2]["source"],
                         ["using CairoMakie, .Plumbing\n", "set_physics_theme!()"])
        self.assertEqual(nb["cells"][3]["source"],
                         ["# Plumbing is the book's module\n", 's = "using Plumbing"\n', "y = 2"])
        setup_src = "".join(nb["cells"][0]["source"])
        self.assertEqual(setup_src.count("using .Plumbing"), 1)
        self.assertNotIn("using ..Plumbing", setup_src)

    def test_only_first_setup_cell(self):
        a = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        b = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        nb = make_self_contained(nb_with(a, b), PLUMBING)
        self.assertIn("Pkg.activate", "".join(nb["cells"][0]["source"]))
        self.assertNotIn("Pkg.activate", "".join(nb["cells"][1]["source"]))

    def test_missing_setup_cell_raises(self):
        with self.assertRaises(ValueError):
            make_self_contained(nb_with(code_cell("x = 1")), PLUMBING)

    def test_outputs_cleared(self):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        setup["outputs"] = [{"output_type": "stream", "name": "stdout", "text": ["hi"]}]
        nb = make_self_contained(nb_with(setup), PLUMBING)
        self.assertEqual(nb["cells"][0]["outputs"], [])


if __name__ == "__main__":
    unittest.main()
