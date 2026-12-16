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
5. Rotation, Torque, and Rigid Bodies
6. Oscillations, Resonance, and Chaos
7. Orbits and Central Forces
8. Waves and Superposition
9. Random Walks and Thermal Physics
10. Electric Fields and Potentials
11. Laplace's Equation and Relaxation
12. Circuits as Differential Equations
13. Magnetic Forces and Charged-Particle Motion
14. Induction and Electromagnetic Waves
15. Geometric Optics and Ray Tracing
16. Interference and Diffraction
17. Special Relativity
18. Quantum States and the Schrödinger Equation
19. Wave Packets and Tunneling
20. Atoms and Nuclei

Appendix: Julia Primer. Chapters 5 onward are provisional; see
`docs/superpowers/specs/` for the design.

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
quarto render --to html       # website into _book/
quarto preview                # live-reloading local site
julia --project=. -e 'using Pkg; Pkg.test()'   # test the Plumbing module
```

`scripts/export_notebooks.sh` exports `chapters/NN-*.qmd` files and the
appendices, so until the first chapter is added it exports only the appendix.

## Using downloaded notebooks

The notebooks import `Plumbing`, which lives only in this repository's Julia
project. Install a project-bound kernel once:

```bash
julia -e 'using IJulia; installkernel("Julia (compintphys)", "--project=@.")'
```

Then launch Jupyter from the repository root (`@.` resolves to the project of
the working directory) and select the "Julia (compintphys)" kernel. Or open
the notebook in VS Code with the Julia extension, from the repository root.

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

## License

CC0 1.0 Universal.
