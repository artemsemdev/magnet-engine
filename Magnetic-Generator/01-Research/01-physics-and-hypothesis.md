# Can permanent magnets keep a rotor turning?

**Verdict: no.** A rotor driven only by permanent magnets gains exactly as much energy as it gives back in every full turn. In three simulated designs the net work per turn was zero to within numerical error. With friction the rotor stops. With a generator load it stops in about half a second.

Magnets are still the right core for this generator. They supply the field without using power. The energy has to come through the shaft from water, wind, or a person.

Evidence labels: `[CALC]` is theory or arithmetic, `[SIM]` is output of a script that was run. **No physical test has been done.** Numbers come from `04-Calculations/hypothesis/results.json`, written by `magnet_motor_hypothesis.py` in the same folder. The run takes about 30 seconds.

## 1. The proof

### 1.1 Rigid magnets `[CALC]`

1. Outside currents, a static magnetic field has zero curl, so H is the gradient of a scalar potential [1]. A magnet can be described by magnetic charge on its faces with density M·n.
2. The force on a small moment **m** in the stator field **B** is ∇(**m·B**), and its own torque is **m × B**. If the whole rotor turns by a small angle, the work on that moment is the change of **m·B**.
3. Adding all the rotor moments gives one energy function:

   U(θ) = −∫ **M**·**B**_stator dV, and T(θ) = −dU/dθ

4. U depends only on where the parts are. After 360° every part is back where it started, so U(θ + 360°) = U(θ).
5. The work over one turn is therefore

   W = ∮ T dθ = U(0°) − U(360°) = **0**

The proof uses no detail of the layout. It holds for any number, shape, strength, tilt, or spacing of magnets. A ramp, a gate, or an uneven count changes the shape of U(θ), but not the fact that it closes on itself.

### 1.2 Soft iron and hysteresis `[CALC]`

Iron without hysteresis is still described by an energy that depends only on position, so W = 0 again. Real iron lags behind the field. Once the motion repeats, the work the field does on the rotor in one turn is

W = μ₀ ∫dV ∮ **M**·d**H** = −(area of the hysteresis loops) ≤ **0**

The area of the B-H loop is the heat lost per unit volume per cycle [2][3]. Iron shields and yokes can therefore redirect force or slow the rotor. They cannot push it.

### 1.3 Eddy currents `[CALC]`

A changing field drives currents in any conductor, including the magnets themselves. Their heat, ∫ J²/σ dV, is never negative and is taken from the motion. By Lenz's law the force opposes the motion. A generator coil works the same way: electrical output appears as braking torque.

### 1.4 Moving magnets and timed shields `[CALC]`

A common objection is that a shield or magnet could be moved aside at the sticking point.

- Each moving part adds a coordinate: U(θ, s₁, s₂, …). U is still a function of position only, so any cycle that returns every part to its start does zero net work.
- The energy saved at the sticking point is paid by whatever moves the shield. Section 2.4 shows this in numbers.
- An electromagnet switched at the right moment does drive the rotor. That is an ordinary electric motor, and its power supply provides the energy.

### 1.5 Earnshaw's theorem `[CALC]`

Earnshaw's theorem is a separate limit. It says that fixed magnets alone cannot hold an object in stable levitation [4]. In free space ∇²U = 0, so U has no minimum. For an axisymmetric magnet pair this gives 2·k_radial + k_axial = 0: a bearing that is stiff radially is unstable axially, and twice as strongly.

It does not decide the motor question, which section 1.1 settles. It does rule out a rotor that floats at rest on fixed magnets alone, without active control, superconductors, or mechanical support.

## 2. Simulation

### 2.1 What was tested

![Tested geometries](../04-Calculations/hypothesis/fig1_geometries.png)

| | Design | Why it was chosen |
|---|---|---|
| (a) | V-gate with spiral ramp: 18 stator pairs close in on one rotor magnet over 330° | The best-known "magnet motor". It pushes forward for most of the turn |
| (b) | 16-block Halbach rotor in a ring of 8 magnets, tilted 40° and unevenly spaced | Tests whether a one-sided field and asymmetry give a preferred direction |
| (c) | 5 rotor magnets against 7 stator magnets, all repelling | Tests the "unequal counts never lock" idea |

All magnets are modeled with a remanence of 1.30 T, typical for N42. Blocks are 20 × 20 × 10 mm, except the Halbach blocks at 12 × 15 × 20 mm.

Torque was computed in three independent ways: surface charge (own code), `magpylib.getFT` 6.3.0, and Maxwell stress on a cylinder in the air gap (geometry a only). Potential energy was computed separately and was not used to get torque.

### 2.2 Results `[SIM]`

![Torque and energy](../04-Calculations/hypothesis/fig2_torque_energy.png)

| Quantity | (a) V-gate | (b) Halbach | (c) 5 vs 7 |
|---|---|---|---|
| Peak torque | 1.123 N·m, backward | 0.822 N·m, both ways | 0.00568 N·m, both ways |
| Largest forward torque | 0.199 N·m | 0.822 N·m | 0.00568 N·m |
| Share of the turn with forward torque | **89.0 %** | 50.0 % | 49.7 % (50 % in theory; sampled every 0.5°) |
| Work while pushing forward | +0.4171 J | +1.5397 J | +0.01136 J |
| Work while pushing back | −0.4171 J | −1.5397 J | −0.01136 J |
| **Net work per turn** | **−3 × 10⁻¹⁶ J** | **−1 × 10⁻¹⁵ J** | **−2 × 10⁻¹⁶ J** |
| Net work relative to ∫\|T\|dθ | 4 × 10⁻¹⁶ | 4 × 10⁻¹⁶ | 9 × 10⁻¹⁵ |
| Swing of U | 0.4171 J | 0.3849 J | 0.000324 J |
| Largest gap between ∫T dθ and the change in U | 1.8 × 10⁻⁶ J | 1.6 × 10⁻⁶ J | 4.7 × 10⁻⁸ J |
| Stable rest angles | 1, at 321.2° | 4, at 59.7° + n·90° | 35, every 10.29° |
| Unstable angles | 1, at 0.6° | 4, at 14.7° + n·90° | 35 |
| Largest side force on the rotor | 23.1 N | 28.5 N | 0.78 N |

What this shows:

- **(a)** explains why these machines look convincing. The rotor is pulled forward for 89 % of the turn, then the gate pulls back over five times harder and cancels all of it.
- **(b)** always splits 50/50. Turning this rotor by one pole reverses its field, so the torque curve repeats with the opposite sign. Tilt and uneven spacing only move the rest positions.
- **(c)** is true in one sense: it barely locks. It barely pushes either. This is useful for reducing cogging in generators, not for making power.

For scale, 40 W at 600 rpm needs **4.0 J of net work per turn** `[CALC]`.

![Cumulative work](../04-Calculations/hypothesis/fig3_cumulative_work.png)

### 2.3 Is the zero real, or an artifact? `[SIM]`

![Convergence](../04-Calculations/hypothesis/fig4_convergence.png)

**Angular step, geometry (a), surface-charge method**

| Step | 36° | 20° | 10° | 5° | 2.5° | 0.5° |
|---|---|---|---|---|---|---|
| Residual / ∫\|T\|dθ | 0.28 | 0.017 | 5.0 × 10⁻⁴ | 4.9 × 10⁻⁷ | 7.7 × 10⁻¹⁴ | 3.9 × 10⁻¹⁶ |

Geometry (b) shows spikes at 10° and 20°. Those steps do not fit its 90° symmetry, so the coarse sampling aliases. The residual reaches rounding level at 7.5° and below. Geometry (c) is at or near rounding level at every step.

**Mesh, geometry (a), Maxwell stress method**

| Points on the cylinder wall (angle × height) | 24 × 10 | 48 × 20 | 72 × 30 | 96 × 40 | 144 × 60 | 216 × 90 |
|---|---|---|---|---|---|---|
| Net work per turn (J) | −0.82 | +0.15 | −0.060 | −0.0065 | −5.3 × 10⁻⁴ | −5.3 × 10⁻⁶ |
| Residual / ∫\|T\|dθ | 0.85 | 0.15 | 0.076 | 0.0078 | 6.4 × 10⁻⁴ | 6.4 × 10⁻⁶ |

The Maxwell stress test is the most important one. The surface-charge and dipole-cell methods close the loop for any mesh, because each charge or dipole is conservative on its own. A finer mesh there improves the torque but cannot reveal a hidden gain. The Maxwell method has no such built-in guarantee. On a coarse mesh it reports a false loss or a false gain, and the error falls toward zero as the mesh is refined.

Other checks:

- `magpylib` on its finest mesh matches the surface-charge torque within 0.002 % (a), 0.08 % (b), and 1.1 % (c), as rms error. Geometry (c) is hardest because its torque is a small remainder of large forces that cancel.
- For geometry (a), `magpylib` leaves a residual of 1.4 × 10⁻⁸ J that does not depend on the mesh. It comes from the finite-difference step: a step 10 times larger gives a residual 100 times larger.
- Torque on the rotor and on the stator at 340° are equal and opposite: −1.12286 and +1.12285 N·m.

### 2.4 Two attempts to escape `[SIM]`

![Loopholes](../04-Calculations/hypothesis/fig6_loopholes.png)

**Moving the stator aside.** In geometry (a) the stator is pulled 150 mm away at the sticking point and pushed back after the rotor has passed.

| Step | Work done by the magnets |
|---|---|
| Rotor pulled along the ramp | +0.4171 J |
| Stator pulled away | −0.3558 J |
| Rotor passes the gate | +0.0001 J |
| Stator pushed back | −0.0614 J |
| **Sum** | **+0.0000002 J** (numerical error) |

**Soft iron with hysteresis.** A 4 cm³ iron slug replaces the rotor magnet.

| Pinning field of the iron | 0 A/m | 100 A/m | 1000 A/m | 5000 A/m |
|---|---|---|---|---|
| Net work per turn | 0.00 mJ | −0.31 mJ | −3.08 mJ | −14.27 mJ |

Net work is zero without hysteresis and negative with it. In each case it equals the heat computed separately from the hysteresis loop. This is a simplified model: the slug is treated as one point, and its saturation value is an `ESTIMATE`.

### 2.5 What the rotor actually does `[SIM]`

![Dynamics](../04-Calculations/hypothesis/fig5_dynamics.png)

Geometry (a) with a rotor inertia of 2.96 × 10⁻⁴ kg·m² and two 608 ball bearings. The load brakes in proportion to speed and would draw 40 W at 600 rpm.

| | Released from rest at 60° | Kick to 878 rpm, no load | Same kick, with load |
|---|---|---|---|
| Energy in: kick | 0 | 1.2512 J | 1.2512 J |
| Energy in: magnets, once only | 0.3648 J | 0.3648 J | 0.3648 J |
| Friction heat | 0.3648 J | 1.6160 J | 0.0031 J |
| Electrical energy | 0 | 0 | **1.6129 J** |
| Turns completed | 0.7 (net) | 278 | **0.7** |
| Time to stop | 46 s | 79 s | **0.53 s** |
| Rest angle | 321.2° | 321.2° | 321.2° |
| Balance error | 1 × 10⁻⁶ J | 3 × 10⁻⁵ J | 2 × 10⁻⁶ J |

- The unloaded rotor spins for over a minute. A video of that can look like free running, but it is only using up the kick.
- Under load it delivers 1.61 J, which is 0.04 seconds of output at 40 W.
- The magnets contribute 0.36 J once, by letting the rotor fall into its rest position. Getting that energy again means pulling the rotor back out by hand.

The friction coefficient of 0.0015 is the top of the range that JTEKT gives for deep groove ball bearings [5]. The extra 0.5 mN·m of grease drag and the air drag are `ESTIMATE` values. They change how long the rotor takes to stop, not whether it stops.

## 3. "The magnets slowly discharge" `[CALC]`

The energy a magnet can hold in its outside field is at most (BH)max/2 per unit volume [6]. For 32 magnets of 20 × 20 × 10 mm, 128 cm³ in total:

| | Energy | Time at 40 W |
|---|---|---|
| N42, (BH)max = 326 kJ/m³ | 20.9 J | 0.52 s |
| N52, (BH)max = 401 kJ/m³ | 25.7 J | 0.64 s |
| Generous upper bound, Br²/2μ₀ with Br = 1.30 T | 86.1 J | 2.15 s |
| **Needed: 40 W for 24 h** | **3,456,000 J** | 86,400 s |

![Magnet energy](../04-Calculations/hypothesis/fig7_magnet_energy.png)

One day of output is about 166,000 times what the N42 magnets hold and 40,000 times the generous bound. A device that ran on this energy would also leave its magnets demagnetized within seconds.

## 4. Limits of this work

- Magnets are treated as perfectly rigid, with a recoil permeability of 1.00 instead of about 1.05. This shifts torque values slightly. It cannot create net work, as section 1.2 shows.
- Three designs were simulated, not every possible one. The proof in section 1 covers the rest.
- Nothing was built or measured.

## 5. What this means for the project

- The self-running magnet motor is closed as a concept. No further design effort should go into it.
- The magnets go into the generator rotor, where they provide the field.
- Shaft power has to exceed electrical output. At an assumed overall efficiency of 75 % (`ESTIMATE`), 40 W out needs 53 W at the shaft, or 0.85 N·m at 600 rpm `[CALC]`.

## Sources

Accessed 2026-12-23. "Search result" means only the search extract was read, not the full page.

1. Cochran and Heinrich, *Applications of Maxwell's Equations*, section 4.4, LibreTexts (search result). https://phys.libretexts.org/Bookshelves/Electricity_and_Magnetism/Book%3A_Applications_of_Maxwells_Equations_(Cochran_and_Heinrich)/04%3A_The_Magnetostatic_Field_I/4.04%3A_A_Second_Approach_to_Magnetostatics
2. MIT OpenCourseWare 6.622, lecture 12-2, core loss as the area of the B-H loop. https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/mit6_622_s23_lec122.pdf
3. R. Fitzpatrick, University of Texas, magnetic energy and hysteresis (search result). https://farside.ph.utexas.edu/teaching/jk1/Electromagnetism/node64.html
4. R. F. Post et al., Lawrence Livermore National Laboratory, 1997, passive magnetic bearings and Earnshaw's theorem. https://www.osti.gov/servlets/purl/632846
5. JTEKT (Koyo), bearing friction coefficients, table 8-1. https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/8-4000.html
6. J. M. D. Coey, *Engineering* 6 (2020): the energy product is twice the energy of the magnet's stray field (search result). https://www.engineering.org.cn/engi/EN/10.1016/j.eng.2018.11.034

The Wikipedia article "Magnet motor" reaches the same conclusion and cites Gottlieb (1997), Gould (1969), and Wesselak (2017): https://en.wikipedia.org/wiki/Magnet_motor. Those three works were not read directly.
