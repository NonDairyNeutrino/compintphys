"""Point exported notebooks at the Julia environment preinstalled in the Docker image.

The downloadable notebooks start with a setup cell that creates a temporary
environment and adds the pinned packages. That is right for a reader's own machine,
but inside the image it would re-resolve and precompile the dependencies on every
fresh run. This rewrites those two lines to activate the image's environment
(already installed and precompiled from Manifest.toml), so notebooks start at once and
work offline. Usage: localize_notebooks.py SRC_DIR DEST_DIR
"""
import json
import os
import re
import sys

ENV_DIR = "/home/physics/compintphys"
_SETUP = re.compile(r"Pkg\.activate\(; temp = true\)\n[ \t]*Pkg\.add\(.*\)\n")


def localize(nb, env_dir=ENV_DIR):
    """Return (notebook, replaced): `replaced` is True if the setup lines were found."""
    replaced = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = cell["source"]
        text = src if isinstance(src, str) else "".join(src)
        new, n = _SETUP.subn(f'Pkg.activate("{env_dir}")\n', text)
        if n:
            cell["source"] = new.splitlines(keepends=True)
            replaced = True
        break  # only the first code cell is the setup cell
    return nb, replaced


def main(src_dir, dest_dir):
    os.makedirs(dest_dir, exist_ok=True)
    for name in sorted(os.listdir(src_dir)):
        if not name.endswith(".ipynb"):
            continue
        with open(os.path.join(src_dir, name)) as f:
            nb = json.load(f)
        nb, replaced = localize(nb)
        if not replaced:
            sys.exit(f"{name}: no `Pkg.activate(; temp = true)` / `Pkg.add(...)` setup lines found")
        with open(os.path.join(dest_dir, name), "w") as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
        print("localized", name)


if __name__ == "__main__":
    main(*sys.argv[1:3])
