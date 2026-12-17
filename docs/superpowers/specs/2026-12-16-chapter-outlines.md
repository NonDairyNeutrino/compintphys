# Chapter Outlines (all 20)

Status: updated 2026-12-17 to describe the finished chapters; the "As written"
lines below record where a chapter differs from its original outline.
Refines the outline table in
`2026-12-16-book-architecture-and-outline-design.md`, which this document
supersedes for chapter order and titles.

## Conventions

- **Reference text:** Knight, *Physics for Scientists and Engineers* (5th ed.
  Global Edition contents checked against the publisher's table of contents).
  "Knight N" below means Knight chapter N. Section and problem numbers are
  deliberately not cited, because they differ between editions.
- **Order:** follows Knight's sequence. Fluids (Knight 14) are not covered.
  AC circuits (Knight 32) fold into the circuits chapter.
- **Chapter titles** keep the README style ("A, B, and C"): the physics first,
  the computational idea last.
- Every chapter follows the template in `chapters/_template.qmd`. Entries
  below give the content for each template part in brief:
  **Question** (physical question), **Paper** (pen-and-paper baseline),
  **Code** (computational model), **Check** (what the numerics are compared
  against), **Explore** (what the code opens up), **Idea** (the one named
  computational idea), **Problems** (one example per tier: predict-then-run /
  modify / build).

## Order changes from the earlier outline

| Change | Reason |
|---|---|
| Orbits (old 7) now precedes Oscillations (old 6) | Knight: gravity (13) before oscillations (15) |
| Old 15/16 swapped: wave optics (interference, diffraction) now precedes ray optics | Knight: Wave Optics (33), Ray Optics (34) |
| Old 12 now includes AC circuits | Knight 32; reuses resonance from the oscillations chapter |
| Circuits (12) stays before magnetism (13) | Knight: circuits (27-28) before magnetic field (29); closes the earlier open question |
| Relativity stays at 17, after optics | Knight 36 is the first chapter of the final part |

## Progression of computational ideas

| # | Idea introduced | Reused later in |
|---|---|---|
| 1 | Euler method, time step, arrays and loops | everything through 14 |
| 2 | Truncation error, convergence test (halve the step) | 3, 6, 7, 11, 19 |
| 3 | Energy drift as a diagnostic; Euler-Cromer, midpoint | 6, 7, 13 |
| 4 | Quadrature (trapezoid, Simpson) | 5, 9, 10, 13, 15 |
| 5 | Vector state and constraints | 6, 7, 13 |
| 6 | Symplectic (velocity Verlet) integration | 7, 13 |
| 7 | RK4, phase space, Poincare sections | 12, 13, 19 |
| 8 | Discretizing space; finite differences (spectra by direct sums; the FFT waits for 15) | 14, 15, 18, 19 |
| 9 | Monte Carlo; error scales as 1/sqrt(N) | 20 |
| 10 | Fields on grids; numerical field lines | 11, 14 |
| 11 | Iterative solvers (Jacobi, Gauss-Seidel) | none (ch. 18 only contrasts `A x = b` with `A x = lambda x`) |
| 12 | Linear solves; stiffness; implicit steps | 19 |
| 13 | Structure-preserving integrator (Boris) | none |
| 14 | Staggered grids (FDTD) | none |
| 15 | FFT as a diffraction calculator (first appearance of the FFT; FFTW dependency) | none |
| 16 | Root finding and minimization | 18, 20 |
| 17 | Dimensionless variables; limiting-case checks | 18 |
| 18 | Eigenvalue problems (shooting, diagonalization) | 20 |
| 19 | Unitary time stepping (Crank-Nicolson) | none |
| 20 | Fitting data to models | none |

---

## Part I: Newton's laws

### 1. Kinematics, Drag Races, and Euler Evolution  (Knight 1-2; vectors and 2D motion are deferred to chapter 2)
- **Question:** Two dragsters have different acceleration profiles over a quarter mile. Who wins, and by how much?
- **Paper:** Constant-acceleration kinematics; graphs of x, v, a; the integral relationship between them.
- **Code:** Arrays and loops in Julia; position/velocity update `x += v*dt`, `v += a*dt` (Euler) for accelerations that depend on speed, such as `a = a0 (1 - v/v_max)`.
- **Check:** Constant-acceleration case against the exact formulas; the same run at different `dt`.
- **Explore:** Reaction time and launch delays; traction-limited vs power-limited acceleration; photo-finish margins.
- **Idea:** The Euler method and the time step.
- **Problems:** Predict how the finish time changes when `dt` is doubled, then run it / change the car's profile / build a three-car race with lane results.

### 2. Force, Projectile Motion, and Numerical Error  (Knight 3-8)
- **Question:** How far does a ball fly with air resistance, and does the launch angle for maximum range change?
- **Paper:** Newton's laws; free projectile range formula; terminal velocity; forces on blocks and ramps; action-reaction pairs.
- **Code:** State `(x, y, vx, vy)`; force function returning acceleration; linear and quadratic drag.
- **Check:** No-drag case against the range formula; error in range vs `dt` on a log-log plot (slope = 1 for Euler).
- **Explore:** Optimal angle with drag; terminal velocity reached numerically vs the analytic value; sliding with kinetic and static friction on a ramp.
- **Idea:** Truncation error and convergence testing.
- **Problems:** Predict the slope of error vs `dt` / add wind / build a two-block pulley (Atwood) simulation.
- **As written:** ramp friction (static and kinetic) is a problem, not a section.

### 3. Conservation of Energy, Gravity, and More Error  (Knight 9-10, with the force law of 13)
- **Question:** Does a simulated system conserve energy, and what does it mean when it doesn't?
- **Paper:** Work-energy theorem; potential energy near Earth vs `-GMm/r`; escape speed.
- **Code:** Compute kinetic and potential energy at each step; compare Euler, Euler-Cromer and midpoint schemes.
- **Check:** Total energy over time; a scheme is judged by its drift, not just its endpoint.
- **Explore:** Escape speed found by bisection on the launch speed; roller-coaster tracks from an arbitrary `U(x)`.
- **Idea:** Energy drift as a diagnostic; first and second-order schemes.
- **Problems:** Predict which scheme drifts upward / swap the integrator in the projectile code / build a bead-on-a-wire simulator from a given potential.

### 4. Conservation of Momentum, Collisions, and Numerical Integration  (Knight 11)
- **Question:** What actually happens during a collision, and what is the impulse?
- **Paper:** Impulse-momentum theorem; elastic and inelastic collisions; center of mass.
- **Code:** Two bodies with a spring-like contact force, simulated through the collision; impulse computed as the integral of `F dt` by trapezoid and Simpson rules.
- **Check:** Total momentum before and after; impulse from quadrature vs the change in momentum; elastic collision energy.
- **Explore:** Contact stiffness and duration; 2D billiards; a rocket losing mass.
- **Idea:** Quadrature, and how its error depends on step size.
- **Problems:** Predict the impulse from a force-time graph / change the contact law / build a 2D three-ball break.
- **As written:** plain Euler throughout (Euler-Cromer is a Modify problem); the rocket losing mass and the three-ball break are dropped; the 2D billiards exploration stays. Key finding: the simulated impulse equals the momentum change by construction, so quadrature order is tested on a force with a known integral.

## Part II: Applications of Newtonian mechanics

### 5. Rotation, Torque, and Rolling Races  (Knight 12)
- **Question:** A hoop, a disk and a sphere roll down an incline. Which wins, and why?
- **Paper:** Torque, moment of inertia, rolling without slipping, angular momentum conservation.
- **Code:** Moments of inertia from numerical integration over a mass distribution; vector state `(x, v, theta, omega)` with a rolling constraint.
- **Check:** Race outcome vs the analytic acceleration `g sin(a) / (1 + I/mR^2)`; angular momentum conservation.
- **Explore:** Non-uniform objects; a spinning top's precession (qualitatively).
- **Idea:** Vector state and constraints.
- **Problems:** Predict the winner / add slipping with friction / build a falling-yo-yo simulation.
- **As written:** the spinning top is not covered; friction and spin-up are in the main text, the spoked wheel and the yo-yo are problems.

### 6. Orbits, Kepler's Laws, and Long-Time Stability  (Knight 13)
- **Question:** Does a simulated planet stay in orbit?
- **Paper:** Newton's gravity, Kepler's three laws, conserved energy and angular momentum.
- **Code:** 2D central force; Euler spirals outward; velocity Verlet does not.
- **Check:** Energy and angular momentum over 1000 orbits; period vs `a^(3/2)`.
- **Explore:** Eccentric orbits and why a fixed step fails near perihelion; gravity assist; a three-body system.
- **Idea:** Symplectic integration.
- **Problems:** Predict the orbit's fate under Euler / add a drag term to a satellite / build a solar-system model.
- **As written:** the exploration is equal areas, a comet with a fixed versus an adaptive step; the gravity assist is a problem; the three-body system is not treated. Animations arrive here (`video_html`, see the conventions spec).

### 7. Oscillations, Resonance, and Chaos  (Knight 15)
- **Question:** When does a pendulum stop being a simple harmonic oscillator, and can it become chaotic?
- **Paper:** SHM, damping, driven oscillation, resonance curve.
- **Code:** RK4 introduced and compared with Euler and Verlet; phase-space plots.
- **Check:** Small-angle limit against the analytic period; energy decay rate for damping.
- **Explore:** Period vs amplitude; the driven damped pendulum and its Poincare section.
- **Idea:** RK4, phase space, Poincare sections.
- **Problems:** Predict the resonance peak / replace sin(theta) with theta / build a double pendulum.
- **As written:** the chaos section uses the standard dimensionless driven pendulum (`w0 = 1`, `q = 0.5`, `F_D = 1.2`, `Omega_D = 2/3`); the linear sections use `w0 = 2`.

## Part III: Oscillations and waves

### 8. Waves, Superposition, and Space Grids  (Knight 16-17)
- **Question:** How does a plucked string evolve, and what notes does it make?
- **Paper:** Wave speed, traveling and standing waves, superposition, beats.
- **Code:** The 1D wave equation by finite differences on a grid; Fourier decomposition of the initial shape by direct projection sums (the FFT is deferred to Chapter 15).
- **Check:** Standing-wave frequencies vs `n v / 2L`; stability (the Courant condition) found experimentally.
- **Explore:** Plucked vs struck strings; grid dispersion (high notes come out flat); beats.
- **As written:** no audio; reflection at a change of medium is a Modify problem (two media, impedance ratios); the stability limit is found by breaking it.
- **Idea:** Discretizing space; finite differences; the CFL limit (`nte-space-grid`). No FFT here.
- **Problems:** Predict the lowest mode / change the boundary condition / build a two-medium string.

## Part IV: Thermodynamics

### 9. Random Walks, Gases, and Heat Engines  (Knight 18-21)
- **Question:** How does the behavior of a gas emerge from many random collisions?
- **Paper:** Ideal gas law, first law, PV work, Carnot efficiency, entropy.
- **Code:** Random walks and diffusion; a gas of non-interacting atoms in a box with a random pair-collision model for the Maxwell distribution; PV work by quadrature (reusing chapter 4).
- **Check:** Mean-square displacement `~ t`; Maxwell-Boltzmann speed distribution; pressure vs the ideal gas law.
- **Explore:** Free expansion and irreversibility (fluctuations of the number of atoms in one half, instead of an Einstein solid); Stirling efficiency against compression ratio.
- **As written:** the Carnot cycle is in the main text and its efficiency of 0.5 follows from the symmetry of the chosen temperatures, so it is stated not to be a test; the Stirling cycle is the engine that is compared with the bound. No Einstein-solid counting.
- **Idea:** Monte Carlo; error scales as `1/sqrt(N)`.
- **Problems:** Predict the diffusion exponent / change the gas density / build a Stirling cycle.

## Part V: Electricity and magnetism

### 10. Electric Fields, Charges, and Superposition  (Knight 22-24)
- **Question:** What does the field of a charge distribution look like?
- **Paper:** Coulomb's law, field of a dipole, rod and ring, Gauss's law.
- **Code:** Field on a grid from point charges; numerical field lines; a charged rod and ring by quadrature; Gauss's law via numerical flux.
- **Check:** Dipole far-field against its analytic form; flux through a closed surface equals `Q/eps0`.
- **Explore:** A charged particle moving in a dipole field.
- **Idea:** Fields on grids; numerical field lines.
- **Problems:** Predict the field at the origin of a four-charge square / change one sign / build a field-line plotter.
- **As written:** nC charges (microcoulombs give near-breakdown fields at centimetre distances); the particle-in-a-dipole-field exploration asks whether a charge follows a field line.

### 11. Electric Potential and Relaxation  (Knight 25-26)
- **Question:** What is the potential inside a region with fixed-voltage boundaries?
- **Paper:** Potential from charges, `E = -grad V`, equipotentials, capacitors.
- **Code:** Potential from point charges; `E` by finite differences; Laplace's equation by Jacobi and Gauss-Seidel relaxation.
- **Check:** Parallel-plate capacitor against `V/d`; convergence criterion vs sweep count.
- **Explore:** Number of sweeps; fringing and the edge field of a 2D capacitor in a grounded box (per metre of depth). No sharp-point or charged-conductor study.
- **As written:** over-relaxation (`omega_sor`) is used by the capacitor in the main text and is also explored; the stopping rule on the change is shown not to guarantee accuracy.
- **Idea:** Iterative solvers.
- **Problems:** Predict the equipotential shape / change the boundary / build a faster solver (over-relaxation).

### 12. Circuits, Linear Systems, and Stiffness  (Knight 27-28, 32)
- **Question:** How do currents and voltages settle in a network, and how does an AC circuit respond?
- **Paper:** Ohm's law, Kirchhoff's rules, RC, RL, RLC, AC resonance.
- **Code:** Resistor networks as a linear solve (`A \ b`); RC charging by Euler; the system `u' = M u + s`; series RLC relying on the chapter 7 oscillator equation (not its code); AC steady state against impedance.
- **Check:** RC against `1 - e^(-t/RC)`; network currents against hand solutions.
- **Explore:** A stiff circuit and why large steps blow up; resonance curves.
- **As written:** drive angular frequency is `omega` (chapter 7's chaos drive was `Omega_D`); SI base values, no kOhm-style unit constants; RL is a Modify problem.
- **Idea:** Linear solves; stiffness and implicit steps.
- **Problems:** Predict the time constant / add a second capacitor / build a ladder network solver.

### 13. Magnetic Forces and Charged-Particle Motion  (Knight 29)
- **Question:** What path does a charged particle follow in a magnetic field?
- **Paper:** Lorentz force, cyclotron motion, E-cross-B drift, Biot-Savart.
- **Code:** The Boris integrator; field of a wire loop by quadrature of Biot-Savart.
- **Check:** Cyclotron radius and period; kinetic energy conserved in a pure B field.
- **Explore:** A magnetic bottle (static figure, no video). The velocity selector and a mass spectrometer are problems.
- **As written:** the long-run comparison is 1000 gyrations of Boris against RK4; field of a wire loop by Biot-Savart quadrature.
- **Idea:** Structure-preserving integrators.
- **Problems:** Predict the orbit radius / add an E field / build a mass spectrometer.

### 14. Induction, Electromagnetic Waves, and FDTD  (Knight 30-31)
- **Question:** How is a changing magnetic field turned into current, and how does light travel?
- **Paper:** Faraday's and Lenz's laws, Maxwell's equations, EM waves.
- **Code:** Flux through a moving loop by quadrature, `emf = -dPhi/dt`; the 1D finite-difference time-domain scheme on a staggered grid.
- **Check:** Pulse speed equals `c` on the grid; reflection coefficient at an interface vs Fresnel.
- **Explore:** Pulses crossing a dielectric slab (echoes); a video of the pulse. The cavity is Problem 7 (and 8), not a section.
- **As written:** the check is the Courant limit, Fresnel reflection, and an exactly conserved staggered energy; a one-node shift of `eps_r` passes the `r`, `t` checks and only the energy check catches it.
- **Idea:** Staggered grids (FDTD).
- **Problems:** Predict the reflected fraction / change the slab index / build a two-slab cavity.

## Part VI: Optics

### 15. Interference, Diffraction, and the FFT  (Knight 33)
- **Question:** What pattern does light make behind slits and apertures?
- **Paper:** Double slit, gratings, single-slit minima, thin films.
- **Code:** Sum of many sources; Fraunhofer pattern by direct summation and by FFT. **The first appearance of the FFT in the book** (FFTW is a package dependency added for this chapter); sampling, zero padding and aliasing; two dimensions.
- **Check:** Fringe spacing `lambda L / d`; first minimum position for a single slit.
- **Explore:** Arbitrary apertures. The hair (Babinet), thin-film colours and a circular aperture are problems.
- **Idea:** The FFT as a diffraction calculator.
- **Problems:** Predict the fringe spacing / vary the slit width / build a circular aperture pattern.

### 16. Ray Optics, Refraction, and Lenses  (Knight 34-35)
- **Question:** Why can't a spherical lens focus perfectly?
- **Paper:** Snell's law, thin-lens equation, mirrors, lens combinations.
- **Code:** Ray tracing through spherical surfaces; Fermat's principle by minimization.
- **Check:** Paraxial focus vs the thin-lens equation; Snell's law from the minimized path.
- **Explore:** Spherical aberration (and which way round to face the lens), where to put the screen, a two-lens telescope.
- **As written:** chromatic dispersion appears only as a problem; a concave mirror is a Build problem; the root finder is named `find_root` (a sign-change test, unlike chapter 3's `bisect`).
- **Idea:** Root finding and minimization.
- **Problems:** Predict the focus shift for wide beams / change the index / build a telescope.

## Part VII: Relativity and quantum physics

### 17. Special Relativity and Fast Particles  (Knight 36)
- **Question:** What happens to a particle pushed by a constant force as its speed approaches c?
- **Paper:** Time dilation, length contraction, Lorentz transformation, relativistic momentum and energy.
- **Code:** Momentum as the state variable (naive velocity updates fail); dimensionless variables.
- **Check:** `v << c` recovers the Newtonian result; `E^2 = (pc)^2 + (mc^2)^2`.
- **Explore:** The floating-point catch near `beta = 1`; muon lifetime (one speed and height in the text, a spread of speeds is a problem); a relativistic oscillator.
- **As written:** the relativistic cyclotron is a Build problem (Boris with momentum as state); Greek `beta`, `gamma` in code.
- **Idea:** Dimensionless variables and limiting-case checks.
- **Problems:** Predict v after one year at 1 g / compare to Newtonian / build a relativistic cyclotron (reusing the Boris integrator).

### 18. Quantization, Wave Functions, and the Schrodinger Equation  (Knight 37-40)
- **Question:** Why does a confined particle have discrete energies?
- **Paper:** Photons and matter waves, the Schrodinger equation, the infinite well, uncertainty.
- **Code:** Bound states of arbitrary 1D potentials by shooting and by matrix diagonalization.
- **Check:** Infinite well `E_n ~ n^2`; harmonic oscillator `E_n = (n + 1/2) hbar omega`.
- **Explore:** Finite wells, double wells, a molecule-like potential.
- **Idea:** Eigenvalue problems. One sentence contrasts `A x = b` (Chapter 12) with `A x = lambda x`; the iterative solvers of Chapter 11 are not reused.
- **As written:** physical units (eV, nm, `hbar2_2m = 0.0381 eV nm^2`); the Morse potential is not covered; the double-well splitting is in the exploration.
- **Problems:** Predict the number of bound states / change the well depth / build a double-well tunneling-splitting calculation.

### 19. Wave Packets and Tunneling  (Knight 39-40)
- **Question:** What happens when a particle hits a barrier?
- **Paper:** Wave packets, transmission and reflection. Probability current is not treated (probability is added up on each side of the barrier).
- **Code:** Time-dependent Schrodinger equation by Crank-Nicolson.
- **Check:** Norm is conserved at every step; transmission vs the analytic rectangular-barrier result.
- **Explore:** Barrier width and height; a packet's spreading; resonant tunneling is a Build problem (double barrier). No video.
- **Idea:** Unitary time stepping.
- **Problems:** Predict the transmission trend / change the packet width / build a double-barrier resonance scan.

### 20. Atoms, Nuclei, and Fitting Data to Models  (Knight 41-42)
- **Question:** What are the energy levels of hydrogen, and how does a nucleus decay?
- **Paper:** The hydrogen spectrum, spin and the periodic table, binding energy, radioactive decay.
- **Code:** Hydrogen radial equation by matrix diagonalization on a grid (as in chapter 18, not shooting); decay by Monte Carlo; straight-line, Gauss-Newton and half-life fits.
- **Check:** `E_n = -13.6 eV / n^2`; simulated half-life vs the exponential.
- **Explore:** Coverage and bias studies of the fit error bars; the binding-energy curve. Screened atoms and decay chains are problems.
- **As written:** the Balmer and binding-energy data are tabulated values checked against sources; the photoelectric line fit uses labelled synthetic data; the chapter ends with a short "Where this leaves us".
- **Idea:** Fitting data to models.
- **Problems:** Predict the Lyman and Balmer lines / change the potential / build a decay-chain simulator.
