import copy
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from selfcontained import make_self_contained, detect_packages, manifest_versions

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
        self.assertIn('Pkg.add(["CairoMakie"])', src)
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

    def add_line(self, *cells):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        nb = make_self_contained(nb_with(setup, *cells), PLUMBING)
        src = "".join(nb["cells"][0]["source"])
        return next(l for l in src.split("\n") if l.startswith("Pkg.add("))

    def test_stdlib_only_adds_cairomakie_only(self):
        line = self.add_line(code_cell("using LinearAlgebra, Statistics", "import Random", "using Printf: @printf"))
        self.assertEqual(line, 'Pkg.add(["CairoMakie"])')

    def test_fftw_and_statistics(self):
        line = self.add_line(code_cell("using FFTW", "using Statistics"))
        self.assertEqual(line, 'Pkg.add(["CairoMakie", "FFTW"])')

    def test_import_with_names(self):
        self.assertEqual(detect_packages(nb_with(code_cell("import FFTW: fft"))), ["FFTW"])
        self.assertEqual(detect_packages(nb_with(code_cell("using Zed: x, y"))), ["Zed"])

    def test_dotted_root(self):
        self.assertEqual(detect_packages(nb_with(code_cell("using Foo.Bar"))), ["Foo"])

    def test_comment_ignored(self):
        nb = nb_with(code_cell("# using Bar", "x = 1  # import Baz", "using Qux  # note"))
        self.assertEqual(detect_packages(nb), ["Qux"])

    def test_relative_and_builtin_ignored(self):
        nb = nb_with(code_cell("using .Plumbing", "using .Local", "using Base.Threads", "using Core, Main"))
        self.assertEqual(detect_packages(nb), [])

    def test_setup_cell_lines_scanned_but_plumbing_excluded(self):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        self.assertEqual(detect_packages(nb_with(setup)), ["CairoMakie"])

    def test_semicolon_separated_statements(self):
        nb = nb_with(code_cell("using A; using B", "import C;  import D.E; x = 1"))
        self.assertEqual(detect_packages(nb), ["A", "B", "C", "D"])

    def test_no_garbage_names(self):
        nb = nb_with(code_cell("using A;", "using B;;", 'using "x"', "using $(y)"))
        self.assertEqual(detect_packages(nb), ["A", "B"])

    def test_multiline_trailing_comma(self):
        nb = nb_with(code_cell("using A,", "   B,  # note", "", "   C", "x = 1"))
        self.assertEqual(detect_packages(nb), ["A", "B", "C"])

    def test_as_forms(self):
        nb = nb_with(code_cell("using A as B", "import C.D as E", "using F, G as H", "using I: j as k"))
        self.assertEqual(detect_packages(nb), ["A", "C", "F", "G", "I"])

    def test_string_literal_mentioning_using_ignored(self):
        nb = nb_with(code_cell('println("we are using Foo")', 'x = "import Bar"', 's = "a"; println("using Baz")'))
        self.assertEqual(detect_packages(nb), [])

    def test_markdown_cell_ignored(self):
        md = {"cell_type": "markdown", "metadata": {}, "source": ["using Foo\n"]}
        self.assertEqual(detect_packages(nb_with(md, code_cell("using Bar"))), ["Bar"])

    def test_new_stdlibs_not_third_party(self):
        nb = nb_with(code_cell("using SharedArrays, Libdl, Tar, ArgTools, StyledStrings"))
        self.assertEqual(detect_packages(nb), [])

    def test_sorted_cairomakie_first(self):
        nb = nb_with(code_cell("using Zeta, Alpha", "using FFTW"))
        self.assertEqual(detect_packages(nb), ["Alpha", "FFTW", "Zeta"])
        self.assertEqual(self.add_line(code_cell("using Zeta, Alpha")), 'Pkg.add(["CairoMakie", "Alpha", "Zeta"])')

    def test_import_and_colon_plumbing_rewritten(self):
        a = code_cell("import Plumbing", "using Plumbing: set_physics_theme!", "using Foo, Plumbing: x")
        nb = make_self_contained(nb_with(code_cell("#| label: setup", "using Plumbing"), a), PLUMBING)
        self.assertEqual(nb["cells"][1]["source"],
                         ["import .Plumbing\n", "using .Plumbing: set_physics_theme!\n", "using Foo, .Plumbing: x"])

    def test_plumbing_only_dotted_in_nonsetup_cells(self):
        bare = re.compile(r"(?<![.\w])Plumbing\b")
        cells = [code_cell("using Plumbing"), code_cell("import Plumbing", "x = 1"),
                 code_cell("using CairoMakie, Plumbing"), code_cell("using Plumbing: a, b"),
                 code_cell("using .Plumbing", "# Plumbing note")]
        for c in cells:
            nb = make_self_contained(nb_with(code_cell("#| label: setup", "using Plumbing"), copy.deepcopy(c)), PLUMBING)
            for l in nb["cells"][1]["source"]:
                if l.lstrip().startswith(("using", "import")):
                    self.assertIsNone(bare.search(l), l)


if __name__ == "__main__":
    unittest.main()


class TestPinning(unittest.TestCase):
    MANIFEST = (
        '[[deps.CairoMakie]]\nuuid = "x"\nversion = "0.15.17"\n\n'
        '[[deps.FFTW]]\nversion = "1.10.0"\n\n'
        '[[deps.Printf]]\nuuid = "y"\n'          # stdlib: no version
    )

    def setup_line(self, *cells, versions=None):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        nb = make_self_contained(nb_with(setup, *cells), PLUMBING, versions)
        src = "".join(nb["cells"][0]["source"])
        return next(l for l in src.split("\n") if l.startswith("Pkg.add("))

    def test_manifest_versions(self):
        v = manifest_versions(self.MANIFEST)
        self.assertEqual(v, {"CairoMakie": "0.15.17", "FFTW": "1.10.0"})

    def test_pinned_add_line(self):
        v = manifest_versions(self.MANIFEST)
        line = self.setup_line(code_cell("using FFTW"), versions=v)
        self.assertEqual(
            line,
            'Pkg.add([Pkg.PackageSpec(name = "CairoMakie", version = "0.15.17"), '
            'Pkg.PackageSpec(name = "FFTW", version = "1.10.0")])')

    def test_missing_version_is_an_error(self):
        with self.assertRaises(ValueError):
            self.setup_line(code_cell("using Zeta"), versions={"CairoMakie": "0.15.17"})

    def test_real_manifest_pins_the_book_packages(self):
        root = os.path.join(os.path.dirname(__file__), "..")
        v = manifest_versions(open(os.path.join(root, "Manifest.toml")).read())
        for name in ("CairoMakie", "FFTW"):
            self.assertRegex(v[name], r"^\d+\.\d+\.\d+")


class TestCollapsedCallouts(unittest.TestCase):
    def md(self, *lines):
        return {"cell_type": "markdown", "metadata": {},
                "source": [l + "\n" for l in lines[:-1]] + [lines[-1]]}

    def run_nb(self, cell):
        setup = code_cell("#| label: setup", "using CairoMakie, Plumbing")
        nb = make_self_contained(nb_with(setup, cell), PLUMBING)
        return "".join(nb["cells"][1]["source"])

    def test_collapsed_answer_becomes_details(self):
        src = self.run_nb(self.md(
            '::: {.callout-note title="Exercise 1.1"}', "Question?", ":::", "",
            '::: {.callout-tip collapse="true" title="Answer 1.1"}', "It is 4.", "```julia", "x = 4", "```", ":::"))
        self.assertIn("<details>\n<summary>Answer 1.1</summary>", src)
        self.assertIn("It is 4.", src)
        self.assertIn("</details>", src)
        self.assertNotIn("collapse=", src)
        # the open note callout is left as it was
        self.assertIn('::: {.callout-note title="Exercise 1.1"}', src)

    def test_two_answers_in_one_cell(self):
        src = self.run_nb(self.md(
            '::: {.callout-tip collapse="true" title="A"}', "one", ":::", "",
            '::: {.callout-tip collapse="true" title="B"}', "two", ":::"))
        self.assertEqual(src.count("<details>"), 2)
        self.assertEqual(src.count("</details>"), 2)

    def test_uncollapsed_callout_untouched(self):
        src = self.run_nb(self.md('::: {.callout-tip title="Hint"}', "text", ":::"))
        self.assertNotIn("<details>", src)
        self.assertIn(".callout-tip", src)
