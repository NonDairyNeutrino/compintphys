# Book Conventions and Chapter 1 (Pilot) Design

Status: draft for review, 2026-12-16.
Builds on `2026-12-16-book-architecture-and-outline-design.md` and
`2026-12-16-chapter-outlines.md`. Chapter 1 is the pilot for the template.
Where drafting chapter 1 shows a convention is wrong, this document is revised
before chapter 2.

# Part A: Book conventions

## A1. Decisions made with the author

| Topic | Decision |
|---|---|
| Physics exposition | Brief recap plus a pointer to the matching Knight chapter. About a page of "paper" per chapter, with the equations the code needs. |
| Code style | Explicit loop first, then grow into functions. Chapter 1 starts with named scalars and a visible `for` loop filling preallocated arrays, then wraps it in a function. A vector state `u = [x, v]` appears only when a chapter needs several variables (chapter 2). |
| Figures and animation | Static CairoMakie figures. Animations (orbits, waves, FDTD) are rendered at build time with Makie's `record` to mp4 or GIF and embedded. No live/interactive plots. |
| Notebooks | Downloadable notebooks are self-contained: the first cell sets up its own temporary environment and defines the figure theme inline. No `Plumbing` import, no repo clone needed. |
| Solutions | Selected solutions appear in the book in a per-chapter fold-out (all predict-then-run answers, plus a few worked code solutions). A fuller set for instructors is kept outside the public site; that decision can wait. |

## A2. Decisions made by the spec (author to confirm on review)

1. **Units.** SI throughout. No `Unitful.jl`. Physical constants and parameters
   are named at the top of each script with a unit comment
   (`g = 9.81  # m/s^2`).
2. **Naming.** The time step is always `dt`, in ASCII, because it is a numerical
   parameter, not a physical quantity. Physical quantities may use Greek
   (`ω`, `θ`, `μ`). The primer's `Δt` should be renamed `dt` for consistency.
3. **Checks are code.** Every "Checking the result" section prints the error
   and also asserts a stated tolerance (`@assert err < tol`), so a broken
   physics check fails the build rather than shipping a wrong figure. No helper
   function hides the check; the comparison is visible.
4. **Idea-box index.** Each computational-idea callout gets a Quarto
   cross-reference id of the form `nte-<slug>` (for example `nte-euler`) and an
   appendix `appendices/ideas-index.qmd`, hand-maintained, lists them with
   `@nte-<slug>`. A new idea box adds one line to the index.
5. **Plumbing and notebooks.** `Plumbing` stays the single source of the figure
   theme for the website build. `scripts/export_notebooks.sh` produces
   the self-contained notebook by replacing the hidden setup cell with one that
   (a) activates a temporary environment and adds the packages the chapter
   uses, and (b) embeds the contents of `src/Plumbing.jl` verbatim, so the
   theme has one source of truth.
6. **Julia introduced just in time.** Chapters introduce language features only
   when a problem needs them, per the schedule in A3. The primer remains a
   reference, not a prerequisite.
7. **Build budget.** CI should stay under about 20 minutes. `freeze: auto` caches
   executed output locally, but `_freeze/` is gitignored and CI starts clean, so
   CI does not benefit yet; revisit when build time matters.
8. **Race-style recurring example.** The drag race returns in later chapters
   (drag in chapter 2, energy in chapter 3, rolling races in chapter 5), so
   the reader meets the same characters.

## A3. Julia-feature schedule (chapters 1 to 4 firm, later sketched)

| Ch | Julia features first used |
|---|---|
| 1 | variables, ranges, `zeros`, `for` loops, indexing, `@.` broadcasting, a first function, keyword arguments, simple `if`, plotting with `lines!`, `scatter!`, `scatterlines!`, `hlines!`, `xlims!`, `ylims!`, `axislegend`, log-log axes (`xscale = log10`), functions returning several values (tuples) and unpacking, multiple assignment, `error()`, `x === nothing && error(...)`, `round(Int, ...)`, `min`, `exp`, `sqrt`, `log`, `abs`, `Inf`, `.&`, `findfirst`, `findall`, `enumerate`, ternary, `@assert`, string interpolation |
| 2 | vector state and array unpacking, `norm`, simple `if` |
| 3 | functions passed as arguments, `sum`/`maximum`, multiple methods |
| 4 | `sum` over arrays for quadrature, `diff`, `cumsum`, anonymous functions |
| 5-7 | structs for parameters, `map`, matrices |
| 6 | `Observable`, `record` and `video_html` for animation (first video; see A4) |
| 8 | direct sums for spectra (no FFT); 2D arrays |
| 15 | `FFTW` (the first FFT in the book), `cis`, `abs2`, complex arrays |
| 9+ | `rand`/`randn`, `Statistics`, `\` linear solve, `LinearAlgebra.eigen`, complex numbers |

## A4. Conventions as written (chapters 2 to 20)

Recorded after drafting; where this differs from A1 to A3, this section wins.

- **Plumbing exports** `physics_theme`, `set_physics_theme!` and `video_html`.
- **Animation.** Build the figure with Observables, write it with Makie's
  `record` to a temporary mp4, then show it with `video_html(path; alt = ...)`,
  which embeds the bytes as a base64 data-URI `<video>` (no autoplay, no
  separate file). `fig-alt` has no effect on a video, so the description goes
  in `alt=` and in a paragraph of prose. First used in Chapter 6; also Chapter
  14. The embedded video makes pages heavy, so animations are used sparingly.
- **Packages.** Third-party packages are allowed per chapter, are listed in
  `Project.toml`, and are detected from the chapter's `using`/`import` lines by
  `scripts/selfcontained.py`, which generates the exported notebook's setup
  cell. The only addition so far is FFTW, for Chapter 15. Chapters otherwise
  use the standard library and CairoMakie.
- **Ideas index.** `appendices/ideas-index.qmd` has one line per chapter, in
  order, in the form `N. **Idea name** (Chapter K): @nte-slug.`, optionally
  followed by a sentence. Each chapter has exactly one `{#nte-slug ...}` callout
  with title "Computational idea: ...".
- **"What each check can see."** From Chapter 13 on (and in Chapters 14 to 19),
  a late section or table lists mistakes deliberately injected into the code
  (the cells extracted, one line changed at a time) against the check that
  noticed each, including rows where nothing notices. Earlier chapters state
  mutation results in prose.
- **Problems with solutions.** Each chapter ends with Predict then run, Modify
  the code, Build from scratch, and Reflection, numbered continuously, then a
  single collapsed `::: {.callout-tip collapse="true" title="Solutions"}`
  callout holding the solutions. Solution code and numbers are run, not
  assumed.
- **Names.** SI base values with unit comments; `dt` ASCII; Greek allowed for
  physical quantities (`beta`, `gamma` in Chapter 17). Constants follow
  Chapter 10 and 13 (`k_e`, `e_charge`, `m_electron`, `m_proton`, `mu0`,
  `eps0`, `c_light`); quantum chapters use eV, nm and
  `hbar2_2m = 0.0381 eV nm^2`.

## A5. Section exercises (added after the chapters were drafted)

Besides the end-of-chapter problems, each chapter has short exercises at the end of its teaching sections (at most two blocks per `##` section, one to three exercises per block, about 6 to 9 per chapter). Format: a note callout "Exercise C.n" followed by a sibling collapsed tip callout "Answer C.n" with a plain julia fence. Rules: mostly small code changes or predictions; use only names and ideas defined earlier in the chapter (reviewers found forward references to be the commonest defect); do not redefine chapter globals in an answer (use `let` or fresh names); every quoted number comes from code that was run; causal explanations are tested or hedged; do not duplicate end-of-chapter problems or text already printed; no timing-dependent claims; fixed seeds with measured seed robustness for random chapters.

## A6. Chapter projects (added after the section exercises)

Each chapter's Problems section ends, before Reflection, with a `### Project`: one larger investigation (about 6 to 12 hours of student work) that could replace a single homework problem. Format: bold title (a concrete question), a short set-up, 3 to 4 numbered milestones (last optionally marked optional), "Checks along the way", "Deliverable" (a short write-up) and "Extension". No worked solution is given in the book. Rules: new physics beyond the chapter using only its tools and earlier chapters'; not a duplicate of a Problem, Exercise or Exploration; a reference solution was implemented and run before writing (modest run sizes, minutes at most); every quoted number comes from that run; the text states every step needed to reproduce the numbers (update order, time step, run length, brackets, definitions, index conventions) and warns about Julia pitfalls (soft scope in top-level loops, Float32 literals, closures for keyword arguments). Reviewers re-implemented each project from its text alone; the commonest defects were missing set-up steps and over-optimistic run times or seed-robustness claims.

---

# Part B: Chapter 1 design: Kinematics, Drag Races, and Euler Evolution

Corresponds to Knight 1 and 2. Vectors and 2D kinematics (Knight 3 and 4) are
deferred to chapter 2, where the projectile needs them.

## B1. The running example

A quarter-mile (402.3 m) drag race between three cars, all starting from rest.
Numbers below were computed with a small step to ground the story (reference
values, to be re-derived in the chapter's own code).

| Car | Acceleration model | Parameters | Finish time | Final speed |
|---|---|---|---|---|
| A | constant | `a = 6 m/s^2` | 11.58 s | 69.5 m/s |
| B | decays with speed, `a = a0 (1 - v/vmax)` | `a0 = 9 m/s^2`, `vmax = 90 m/s` | 11.21 s | 60.7 m/s |
| C | traction-limited, then power-limited, `a = min(μ g, P/(m v))` | `μ = 0.9`, `P = 250 kW`, `m = 1500 kg` | 11.25 s | 58.3 m/s |

Why this works pedagogically:

- **A** has the exact solution `x = a t^2 / 2`, the pen-and-paper anchor.
- **B** also has a closed form (`v = vmax (1 - e^(-a0 t / vmax))`), so the code
  can be checked even when the acceleration varies. Paper can do it, but only
  with an integral the reader may not yet have mastered.
- **C** is piecewise (constant acceleration, then constant power, via the
  `min`), so no single formula covers the whole run. This is the moment the
  computer does something pen and paper does not do easily.
- **B and C finish 0.04 s apart.** With a coarse step they are indistinguishable;
  the race is only resolved once the step is small. Measured with the
  first-crossing finish rule: at `dt = 0.1 s` B and C both finish at 11.3 s;
  at `dt = 0.05 s` B is 11.25 s and C is 11.30 s; at `dt = 0.01 s` B 11.22 s
  and C 11.26 s. The pedagogical point: *the time step has to be fine enough
  to resolve the physical difference you care about.*
- A faster final speed (A at 69.5 m/s) does not mean winning: the winner is
  decided by the time-integrated speed, not the end speed.

## B2. Section plan

1. **The physical question.** Three cars, one finish line. Who wins, and what
   does "wins" depend on?
2. **The pen-and-paper model** (short; points to Knight 1-2). Position,
   velocity, acceleration; `v = dx/dt`, `a = dv/dt`; constant acceleration.
   Car A solved exactly. Car B's closed form is given, not derived.
3. **The computational model.**
   - 3.1 Time as a list of instants: a range, `dt`, and why `dt` is a choice.
   - 3.2 One Euler step by hand for Car A (numbers in a table, three rows).
   - 3.3 The same step in a `for` loop over preallocated arrays `t`, `x`, `v`.
   - 3.4 Plot x(t), v(t) for all three cars; mark the finish line.
   - 3.5 Finding the finish: `findfirst(x .>= L)`; reading off time.
   - 3.6 Wrapping it in `race(accel; dt)` returning `t, x, v` and the finish
     time. Introduces functions as the answer to "I wrote this three times."
4. **Checking the result.**
   - Car A and Car B against their exact finish times, with printed
     error and an `@assert` on a stated tolerance.
   - The time-step convergence experiment: error in Car B's position at
     t = 5 s vs `dt` on a log-log plot; slope near 1.
   - The detection error: the finish is only known to within one step; state
     it plainly and leave the interpolation fix to chapter 2.
5. **Exploration.**
   - Race all three cars at several `dt`; show when the B/C result resolves.
   - Reaction time: give one car a delayed launch; how big a head start
     flips the result?
   - A photo-finish plot of the gap `x_B(t) - x_C(t)` near the line.
6. **Computational idea box (`nte-euler`).** The Euler method and the time
   step: what it assumes, why error shrinks with `dt`, what the cost is.
7. **Problems** (three tiers plus reflection).
   - *Predict then run.* (a) If `dt` doubles, what happens to the Car B finish
     time error? (b) Which car has the highest speed at 5 s? (c) Does Car C
     ever switch from traction-limited to power-limited, and when?
   - *Modify the code.* (a) Add a Car D with `a = a0 - c v^2` (quadratic drag).
     (b) Give two cars different `dt` (what goes wrong?). (c) Change the track
     length to an eighth of a mile.
   - *Build from scratch.* A four-car championship: a function that runs the
     race for any list of acceleration functions and returns the order of
     finish and margins.
   - *Reflection.* What did the numerical race tell you that the algebra of
     Car A didn't?

## B3. Figures

1. Motion diagrams / x(t) and v(t) for the three cars (one two-panel figure).
2. The Euler construction: a few steps drawn on a curve, showing tangent-line
   steps and the gap to the true curve (one figure, hand-built from the code).
3. Convergence: error in Car B's position at t = 5 s vs `dt`, log-log, with a
   slope-1 reference (this isolates the Euler drift from finish-line
   quantization, which finish-time error would mix in).
4. Photo finish: gap vs time near the line for several `dt`.

## B4. What chapter 1 deliberately does not do

- Vectors, 2D motion, or quadratic-drag analysis (chapter 2).
- Better integrators (chapter 3).
- Finish-line interpolation (chapter 2).
- A packaged stepper like `euler(f, u0, ...)`.
- Units libraries or typed structs.

## B5. Success criteria

- Every code cell runs from a clean environment, and the check assertions pass.
- A reader with only loops-and-variables experience can reproduce the race
  from the text without opening the primer more than once.
- The chapter's computed numbers match the table in B1 within the stated
  tolerance, or the table is updated from the chapter's own output.
- The exported notebook runs in a fresh Julia session with no repo clone.
- The chapter uses only the Julia features scheduled for it in A3.

## B6. Follow-up work this triggers

- Rename `Δt` to `dt` in the primer (A2.2).
- Update `scripts/export_notebooks.sh` to inject the self-contained setup
  cell (A2.5) and extend the template front matter accordingly.
- Add `appendices/ideas-index.qmd` and the `nte-` callout convention to the
  template (A2.4).
- Update `chapters/_template.qmd` so the setup cell is a visible,
  consistent block the export script can replace.
