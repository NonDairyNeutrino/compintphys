#!/usr/bin/env bash
# Convert every chapter and appendix .qmd into a self-contained .ipynb in notebooks/
# (the setup cell is replaced so it needs no repo clone; see scripts/selfcontained.py).
# Run before `quarto render` so the files are served as project resources.
#
# Needs a Python with jupyter_client (python3 -m venv .venv && .venv/bin/pip install jupyter) and the
# Julia kernel (julia -e 'using Pkg; Pkg.add("IJulia")'). Without them,
# `quarto convert` silently emits a single markdown cell, so this script
# checks the result. Set QUARTO_PYTHON to use a specific Python.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p notebooks
rm -f notebooks/*.ipynb   # drop stale output from renamed/removed chapters
for f in chapters/[0-9]*.qmd appendices/*.qmd; do
    [ -e "$f" ] || continue
    if ! grep -qE '^[[:space:]]*`{3,}[[:space:]]*\{julia' "$f"; then
        case "$f" in
            chapters/*) echo "error: $f has no \`\`\`{julia} code cell; chapters must be notebooks" >&2; exit 1 ;;
            *) continue ;;   # prose-only appendix pages (e.g. the ideas index) have no notebook
        esac
    fi
    out="notebooks/$(basename "${f%.qmd}").ipynb"
    quarto convert "$f" --output "$out"
    # Verify a Julia kernel and code cells; drop the machine-specific kernel path;
    # make the notebook self-contained (setup cell embeds src/Plumbing.jl and
    # pins each package to the version in Manifest.toml, so downloads do not drift).
    "${QUARTO_PYTHON:-python3}" - "$out" <<'PY'
import json, os, sys
sys.path.insert(0, "scripts")
from selfcontained import make_self_contained, manifest_versions
p = sys.argv[1]
nb = json.load(open(p))
ks = nb["metadata"].get("kernelspec", {})
if ks.get("language") != "julia" or not any(c["cell_type"] == "code" for c in nb["cells"]):
    sys.exit(f"{p}: no Julia kernel/code cells; install jupyter_client and IJulia (see README)")
ks.pop("path", None)
nb = make_self_contained(nb, open("src/Plumbing.jl").read(),
                         manifest_versions(open("Manifest.toml").read()))
json.dump(nb, open(p, "w"), indent=1, ensure_ascii=False)
PY
done
echo "Exported $(ls notebooks | wc -l) notebooks"
