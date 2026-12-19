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


_STDLIB = frozenset("""
LinearAlgebra Statistics Random Printf Dates Test Base64 Markdown SparseArrays
Distributed Serialization DelimitedFiles FileWatching InteractiveUtils Logging
REPL Sockets UUIDs Unicode Mmap SHA TOML LibGit2 Pkg Downloads Profile Future
Artifacts LazyArtifacts SuiteSparse NetworkOptions LibCURL MbedTLS_jll CRC32c SharedArrays Libdl Tar ArgTools StyledStrings
""".split())
_NOT_THIRD_PARTY = _STDLIB | {"Plumbing", "Base", "Core", "Main"}
_STATEMENT = re.compile(r"^\s*(?:using|import)\s+(.*)$")
_ROOT = re.compile(r"[A-Za-z_][\w!]*")
_STARTS_IMPORT = re.compile(r"^\s*(?:using|import)\s")


def _logical_lines(source):
    """Code lines with comments removed; an import line ending in `,` is joined
    with the next non-blank line."""
    out, pending = [], None
    for raw in source:
        line = raw.split("#", 1)[0].rstrip()
        if pending is not None:
            if not line.strip():
                continue
            line = pending + " " + line.strip()
            pending = None
        if _STARTS_IMPORT.match(line) and line.endswith(","):
            pending = line
        else:
            out.append(line)
    if pending is not None:
        out.append(pending)
    return out


def detect_packages(nb):
    """Third-party packages used by `using`/`import` statements in code cells (sorted)."""
    found = set()
    for cell in nb["cells"]:
        if cell.get("cell_type") != "code":
            continue
        for line in _logical_lines(cell["source"]):
            for stmt in line.split(";"):
                m = _STATEMENT.match(stmt)
                if not m:
                    continue
                modules = m.group(1).split(":", 1)[0]
                for item in modules.split(","):
                    tokens = item.split()
                    root = tokens[0].split(".")[0] if tokens else ""
                    if _ROOT.fullmatch(root) and root not in _NOT_THIRD_PARTY:
                        found.add(root)
    return sorted(found)


def manifest_versions(manifest_text):
    """Map package name -> resolved version from the text of a Manifest.toml."""
    import tomllib
    deps = tomllib.loads(manifest_text).get("deps", {})
    return {name: entries[0]["version"] for name, entries in deps.items()
            if entries and "version" in entries[0]}


def _setup_source(plumbing_src, packages=(), versions=None):
    names = ["CairoMakie"] + [p for p in packages if p != "CairoMakie"]
    if versions is None:
        pkg_list = ", ".join(f'"{n}"' for n in names)
    else:
        missing = [n for n in names if n not in versions]
        if missing:
            raise ValueError(f"no pinned version for {missing}; add them to Project.toml/Manifest.toml")
        pkg_list = ", ".join(f'Pkg.PackageSpec(name = "{n}", version = "{versions[n]}")'
                             for n in names)
    body = plumbing_src.rstrip("\n")
    text = (
        "#| label: setup\n"
        "import Pkg\n"
        "Pkg.activate(; temp = true)\n"
        f"Pkg.add([{pkg_list}])\n"
        "\n"
        f"{body}\n"
        "\n"
        "using .Plumbing\n"
        "using CairoMakie\n"
        "set_physics_theme!()"
    )
    lines = text.split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


_USING_LINE = re.compile(r"^(\s*(?:using|import)\s+(?:[^#:\n]*?,\s*)?)Plumbing\b")


def _localize_using(cell):
    """Rewrite `using/import Plumbing` lines to `.Plumbing` (module lives in Main)."""
    cell["source"] = [_USING_LINE.sub(r"\1.Plumbing", l) for l in cell["source"]]


_COLLAPSED = re.compile(r'^:::\s*\{[^}]*\.callout-[a-z]+[^}]*collapse="true"[^}]*\}\s*$')
_TITLE = re.compile(r'title="([^"]*)"')


def _collapse_callouts(cell):
    """Turn collapsed Quarto callouts (answers, solutions) into HTML <details>.

    Jupyter shows Quarto's `::: {.callout-tip collapse="true"}` fence as literal text,
    which reveals every answer. <details> keeps them hidden until clicked. Callouts in the
    book are not nested, so the first bare `:::` line closes the callout.
    """
    out, inside = [], False
    for line in cell["source"]:
        text = line.rstrip("\n")
        if not inside and _COLLAPSED.match(text):
            m = _TITLE.search(text)
            title = m.group(1) if m else "Show"
            out.append(f"<details>\n<summary>{title}</summary>\n\n")
            inside = True
        elif inside and text.strip() == ":::":
            out.append("\n</details>\n")
            inside = False
        else:
            out.append(line)
    cell["source"] = out


def make_self_contained(nb, plumbing_src, versions=None):
    setup = next((c for c in nb["cells"] if _is_setup(c)), None)
    if setup is None:
        raise ValueError("no setup cell (a code cell with '#| label: setup')")
    packages = detect_packages(nb)
    for cell in nb["cells"]:
        if cell is setup:
            cell["source"] = _setup_source(plumbing_src, packages, versions)
            cell["outputs"] = []
            cell["execution_count"] = None
        elif cell.get("cell_type") == "code":
            _localize_using(cell)
        elif cell.get("cell_type") == "markdown":
            _collapse_callouts(cell)
    return nb
