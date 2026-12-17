# Computational Introductory Physics: Architecture and Outline

> Note: `2026-12-16-chapter-outlines.md` is authoritative; its numbering, ordering (the FFT is Chapter 15, not 16) and titles supersede this document.

Status: draft for review, 2026-12-16

## 1. Vision

*Computational Introductory Physics, not Introductory Computational Physics.*
Computation is a tool for doing introductory physics from day one. It is not
a separate subject that physicists must first learn. The book is modelled on
Giordano & Nakanishi's *Computational Physics*: the physics leads and the
algorithm serves it.

## 2. Decisions

| Question | Decision |
|---|---|
| Language | Julia |
| Format | Quarto book. Primary target: a website with a downloadable Jupyter notebook per chapter. PDF/EPUB optional, later. |
| Reader | Has seen variables and loops in some language; new to Julia and to numerics |
| Role | Companion to any standard calculus-based intro text; follows the standard mechanics-then-E&M order |
| Code policy | Hybrid: all numerics written visibly in the text; shared code only for plotting/animation presentation |
| License | CC0 (unchanged) |
| Scope of this spec | Book architecture + full chapter outline. No chapter is drafted yet. |

## 3. Repository and build structure

```
compintphys/
├── _quarto.yml            # book config: website (primary)
├── Project.toml/Manifest  # pinned Julia environment
├── index.qmd              # preface: philosophy, how to use, setup
├── chapters/NN-name.qmd   # one file per chapter
├── src/Plumbing.jl        # plotting theme + animation helpers ONLY
├── appendices/            # Julia primer, numerical-methods reference
├── scripts/               # export_notebooks.sh (qmd -> downloadable ipynb)
├── references.bib
└── README.md              # kept in sync with the TOC
```

- Julia cells execute at build time, so printed output and figures always
  match the code.
- Quarto `freeze` caches executed chapters so small edits do not re-run the book.
- `Plumbing.jl` must never contain numerical algorithms (integrators, force
  laws, collision updates). If a reader would need to read it to understand
  the physics, it belongs in the chapter.
- Packages are limited to a short fixed list: a plotting package, and later
  `DifferentialEquations.jl` only as a *comparison* against hand-written code.
- The Julia primer appendix covers language specifics (arrays, broadcasting,
  functions, multiple dispatch basics, plotting). Chapter 1 links to it
  rather than teaching Julia inline.

## 4. Chapter template

Every chapter has the same recurring parts:

1. **Physical question.** A concrete motivating problem (e.g. "who wins a
   drag race with air resistance?"), stated before any method.
2. **Pen-and-paper model.** The analytic treatment from the standard text,
   kept short; it sets the baseline and gives a check on the code.
3. **Computational model.** The algorithm built up step by step in code,
   with the physics-to-code mapping stated explicitly.
4. **Checking.** Every chapter compares the numerics against something
   known: an analytic result, a conservation law, or a limiting case.
   Error is treated as a physical quantity, not an afterthought.
5. **Exploration.** Questions the analytic method cannot easily answer
   (drag, variable forces, chaos) that the code now makes accessible.
6. **Computational idea box.** One named idea per chapter (e.g. time step,
   truncation error, energy drift), cross-referenced in an index.
7. **Problems.** Three tiers: *predict-then-run*, *modify the code*, and
   *build from scratch*. Each chapter ends with a reflection prompt on
   what the computation revealed beyond the pen-and-paper result.

Code conventions: units stated at the top of each script; SI by default;
state kept in explicit named variables before any packing into vectors;
step size always a named parameter.

## 5. Outline (provisional)

> Superseded for chapter order, titles and content by
> `2026-12-16-chapter-outlines.md`. The table below is the earlier draft.

Chapters 1-4 are taken from the existing README. Chapters 5-20 are proposed.
Each chapter carries its governing computational idea.

| # | Title | Physics | Computational idea |
|---|---|---|---|
| 1 | Kinematics, Drag Races, and Euler Evolution | 1D motion, constant and varying acceleration | The Euler method; time step |
| 2 | Force, Projectile Motion, and Numerical Error | Newton's laws, 2D motion with drag | Truncation error; convergence tests |
| 3 | Conservation of Energy, Gravity, and More Error | Work-energy, potential energy, gravity | Energy drift as an error diagnostic; better schemes |
| 4 | Conservation of Momentum, Collisions, and Numerical Integration | Impulse, 1D/2D collisions | Quadrature (trapezoid, Simpson) |
| 5 | Rotation, Torque, and Rigid Bodies | Rotational kinematics and dynamics | Coupled state variables; vector state |
| 6 | Oscillations, Resonance, and Chaos | SHM, damping, driving, pendulum | Higher-order integrators (RK, Verlet); phase space |
| 7 | Orbits and Central Forces | Kepler's laws, gravitation | Symplectic integration; long-time stability |
| 8 | Waves and Superposition | Wave equation, interference | Discretizing space; Fourier analysis |
| 9 | Random Walks and Thermal Physics | Diffusion, ideal gas, entropy | Monte Carlo; statistics of samples |
| 10 | Electric Fields and Potentials | Coulomb's law, field superposition | Numerical field lines; grids |
| 11 | Laplace's Equation and Relaxation | Potentials, boundary conditions | Iterative solvers; relaxation |
| 12 | Circuits as Differential Equations | RC, RL, RLC | Stiffness; implicit vs explicit steps |
| 13 | Magnetic Forces and Charged-Particle Motion | Lorentz force, cyclotron motion | Conservation-preserving integrators |
| 14 | Induction and Electromagnetic Waves | Faraday's law, Maxwell's equations | Finite-difference time-domain (1D) |
| 15 | Geometric Optics and Ray Tracing | Reflection, refraction, lenses, Fermat's principle | Root finding; minimization; tracing rays through a system |
| 16 | Interference and Diffraction | Double slit, gratings, single-slit and aperture diffraction | Numerical superposition of many sources; the FFT as a diffraction calculator |
| 17 | Special Relativity | Lorentz transformations, relativistic momentum and energy | Dimensionless variables; relativistic integrators; limiting-case checks (v << c) |
| 18 | Quantum States and the Schrodinger Equation | Particle in a box, wells, bound states | Eigenvalue problems; shooting method; matrix diagonalization |
| 19 | Wave Packets and Tunneling | Time-dependent Schrodinger equation, barriers | Unitary / Crank-Nicolson time stepping; norm conservation as error check |
| 20 | Atoms and Nuclei | Hydrogen-like levels, radioactive decay, spectra | Monte Carlo decay; fitting data to models |

Chapters 15-20 cover optics and modern physics. Chapter 14 (EM waves) leads
into optics; chapter 17 (relativity) opens the modern-physics block.

## 6. Out of scope

- Drafting any chapter's prose or code.
- A shared numerics package.
- Autograded exercises or hosting infrastructure.
- Fluids beyond what chapter 9 touches.

## 7. Open questions for later cycles

- Which plotting package best handles both static PDF figures and
  interactive web animations under Quarto?
- Whether to adopt a particular standard text as the reference for
  problem numbering and notation.
- Whether relativity (17) should move earlier, e.g. after chapter 7, if the
  companion text introduces it with mechanics.
- Whether chapters 12 and 13 should swap, depending on how the main text
  orders circuits and magnetism.

## 8. Next step

Per chapter: its own spec, then plan, then draft. The first candidate is
chapter 1, which also serves as a pilot for the template in section 4.
