# compintphys

An open-access textbook on introductory, calculus-based physics focusing on a
computational approach: *Computational Introductory Physics, not Introductory
Computational Physics*. It is a companion to any standard intro text, written
in Julia as a Quarto book.

## Contents

1. Kinematics, Drag Races, and Euler Evolution
2. Force, Projectile Motion, and Numerical Error
3. Conservation of Energy, Gravity, and More Error
4. Conservation of Momentum, Collisions, and Numerical Integration
5. Rotation, Torque, and Rolling Races
6. Orbits, Kepler's Laws, and Long-Time Stability
7. Oscillations, Resonance, and Chaos
8. Waves, Superposition, and Space Grids
9. Random Walks, Gases, and Heat Engines
10. Electric Fields, Charges, and Superposition
11. Electric Potential and Relaxation
12. Circuits, Linear Systems, and Stiffness
13. Magnetic Forces and Charged-Particle Motion
14. Induction, Electromagnetic Waves, and FDTD
15. Interference, Diffraction, and the FFT
16. Ray Optics, Refraction, and Lenses
17. Special Relativity and Fast Particles
18. Quantization, Wave Functions, and the Schrödinger Equation
19. Wave Packets and Tunneling
20. Atoms, Nuclei, and Fitting Data to Models

Appendices: Julia Primer and an index of the computational ideas. Chapter order
follows Knight's *Physics for Scientists and Engineers*. See
`docs/superpowers/specs/` for the design and the per-chapter outlines, which
record where a chapter departs from its outline.

## Run it with Docker

The quickest way to read the book *and* run the code, with Julia, the packages
and JupyterLab already set up:

```sh
docker run --rm -p 127.0.0.1:8000:8000 -p 127.0.0.1:8888:8888 \
    -v compintphys-work:/home/physics/work \
    ghcr.io/nondairyneutrino/compintphys
```

- **Read the book:** <http://localhost:8000>
- **Edit and run code:** <http://localhost:8888/lab>. Every chapter is there as a
  notebook (the book's download notebooks, set up to use the packages already
  in the image, so they start at once and work offline). Change the code and
  rerun it.

Your notebooks are saved in the `compintphys-work` volume, so they survive
restarts; a notebook you have edited is never overwritten by a newer image
(delete it to get a fresh copy). To keep them in a folder instead, use
`-v "$PWD/work:/home/physics/work"` (add `--user "$(id -u):$(id -g)"` if the
folder is not owned by user 1000). `docker run -it ghcr.io/nondairyneutrino/compintphys julia`
opens a Julia prompt in the same environment.

JupyterLab runs without a password, so publish the ports on `127.0.0.1` as above
rather than on every network interface, or pass `-e JUPYTER_TOKEN=<secret>`.

To build the image yourself, export the notebooks, render the book (see
"Building the book") and then build; the image copies `_book/` rather than
rendering it:

```sh
scripts/export_notebooks.sh && scripts/render_parallel.sh && docker build -t compintphys .
```

## Building the book

Requires [Julia](https://julialang.org/downloads/) and
[Quarto](https://quarto.org/docs/get-started/) (>= 1.5). Exporting the
downloadable notebooks additionally needs Python with Jupyter and the Julia
kernel, installed once:

```bash
python3 -m venv .venv && .venv/bin/pip install jupyter   # Quarto's notebook conversion
julia -e 'using Pkg; Pkg.add("IJulia")'                  # global env, not the book project
```

(A virtual environment avoids "externally managed environment" errors from
`pip` on Arch, Debian and Ubuntu.) Before exporting or rendering, point Quarto
at it:

```bash
export QUARTO_PYTHON=$PWD/.venv/bin/python
```

Then:

```bash
julia --project=. -e 'using Pkg; Pkg.instantiate()'
scripts/export_notebooks.sh   # chapter .qmd -> downloadable .ipynb
quarto render --to html       # website into _book/ (one chapter at a time)
quarto preview                # live-reloading local site
julia --project=. -e 'using Pkg; Pkg.test()'   # test the Plumbing module
```

Rendering executes every chapter, which takes a while from a cold start.
`scripts/render_parallel.sh` does the same job (use it instead of `quarto render`)
but executes the chapters in parallel, each in its own Julia session, one per CPU
(at most 8; each session uses 1-2 GB of memory, so `JOBS=4 scripts/render_parallel.sh`
to choose fewer). Chapters
whose results are already frozen are skipped either way, so after the first render
only edited chapters re-run.


## Using downloaded notebooks

Downloaded notebooks are self-contained: their first cell creates a
temporary Julia environment, so no repo clone is needed. You need Julia and a
Jupyter front end with the Julia kernel (IJulia, or VS Code with the Julia
extension). The first run takes several minutes, because the first cell
installs and precompiles Plots. Each package is pinned to the exact
version in `Manifest.toml` (by `scripts/export_notebooks.sh`), so a later
release cannot change a notebook's behaviour; when you update the book's
dependencies, re-export the notebooks. The notebooks use the `julia-1.13`
kernel name, so if you run another Julia version, pick your own kernel.

## Website

The site is built and deployed by GitHub Actions
(`.github/workflows/site.yml`): every push and pull request runs the
`Plumbing` tests and builds the site and notebooks; pushes to `trunk`
deploy to GitHub Pages at <https://nondairyneutrino.github.io/compintphys/>.
One-time setup: in the repository's **Settings → Pages**, set **Source** to
**GitHub Actions**.

## Starting a chapter

Copy `chapters/_template.qmd` to `chapters/NN-slug.qmd`, set the notebook
filename in its `code-links` front matter, and add it to the `chapters:` list
in `_quarto.yml`.

The notebook's setup cell is generated from the `using`/`import` lines in the
chapter, so a chapter needs no extra step to list its packages. A third-party
package must also be added to the book's `Project.toml` so the website build
has it, for example
`julia --project=. -e 'using Pkg; Pkg.add("FFTW")'`.

## License

CC0 1.0 Universal.
