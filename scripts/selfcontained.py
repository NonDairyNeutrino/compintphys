"""Make an exported notebook self-contained.

The website build uses the repo's `Plumbing` package. A downloaded notebook has
no repo, so the setup cell (the first code cell labeled `setup`) is replaced by
one that creates a temporary Julia environment and embeds src/Plumbing.jl
verbatim, so the figure theme has a single source of truth.
"""
import re

_SETUP_LABEL = re.compile(r"^#\|\s*label:\s*setup\s*$")


def _is_setup(cell):
    if cell.get("cell_type") != "code":
        return False
    return any(_SETUP_LABEL.match(line.rstrip("\n")) for line in cell["source"])


def _setup_source(plumbing_src):
    body = plumbing_src.rstrip("\n")
    text = (
        "#| label: setup\n"
        "import Pkg\n"
        "Pkg.activate(; temp = true)\n"
        'Pkg.add("CairoMakie")\n'
        "\n"
        f"{body}\n"
        "\n"
        "using .Plumbing\n"
        "using CairoMakie\n"
        "set_physics_theme!()"
    )
    lines = text.split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


_USING_LINE = re.compile(r"^(\s*using\s+(?:[^#\n]*?,\s*)?)Plumbing\b")


def _localize_using(cell):
    """Rewrite `using Plumbing` lines to `using .Plumbing` (module lives in Main)."""
    cell["source"] = [_USING_LINE.sub(r"\1.Plumbing", l) for l in cell["source"]]


def make_self_contained(nb, plumbing_src):
    setup = next((c for c in nb["cells"] if _is_setup(c)), None)
    if setup is None:
        raise ValueError("no setup cell (a code cell with '#| label: setup')")
    for cell in nb["cells"]:
        if cell is setup:
            cell["source"] = _setup_source(plumbing_src)
            cell["outputs"] = []
            cell["execution_count"] = None
        elif cell.get("cell_type") == "code":
            _localize_using(cell)
    return nb
