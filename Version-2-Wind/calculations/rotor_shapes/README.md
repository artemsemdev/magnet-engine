# Is a spiral rotor better than three slender blades?

**Status: interim, December 24, 2026. The method did not pass its most important check, and we could not explain why. Do not use these numbers for a design decision.** Nothing has been built or measured.

**The failed check:** for a Savonius rotor, which was measured in a wind tunnel, the simulation gives a power coefficient of 0.14 on the finest grid. The measured value is 0.24. For a flat disc across the wind it gives a drag coefficient of 1.39 in place of about 1.17.

The question: a rotor with a few wide sheet blades that form a cone of spirals ("Onipko rotor") is said to reach a power coefficient of 0.9 and to start at 0.1 to 0.3 m/s. We found no measurement for these claims. What can be said without any simulation `[CALC]`:

- No free rotor can take more than 0.593 of the wind power in its swept area. 0.9 is not possible.
- At 0.3 m/s all the wind that goes through a circle of 2.4 m carries 0.07 W. At 0.1 m/s it carries 0.003 W. A rotor that turns in such a wind brings no useful energy.

## Method `[SIM]`

- Three-dimensional flow simulation, lattice Boltzmann method, 27 directions, recursive regularized collision, Smagorinsky turbulence model.
- The turning rotor is a voxel map. The air in its cells is forced to follow the wall. The force on the rotor is the momentum that the air loses there.
- Wall model: no flow through the sheet, and skin friction with a fixed coefficient of 0.005 for each side `ESTIMATE`. The thin layer of slow air on the wall is not resolved. The usual no-slip wall gave far too much friction on these grids.
- Tunnel: 4 to 7 diameters wide, open sides. The body covers 2 to 7 % of the cross section.
- Reynolds number in the simulation: 30,000 with the diameter. The real machine has about 960,000 at 6 m/s.
- The sheet is 1.6 cells thick. With 48 cells for each diameter that is 80 mm on a 2.4 m rotor, in place of 2.4 mm.

## Checks of the method

| Check | Simulation | Should be | Result |
|---|---|---|---|
| **Savonius rotor**, power coefficient at tip speed ratio 0.8, with 32 / 48 / 64 / 88 cells for each diameter | 0.050 / 0.095 / 0.125 / 0.140 | 0.24 (measured) | **failed**, 42 % too low on the finest grid |
| **Flat disc** across the wind, drag coefficient, 32 / 48 cells | 1.40 / 1.39 | about 1.17 | **failed**, 19 % too high |
| Flat wing, span 4 chords, 8 degrees, lift coefficient, 12 / 20 cells for each chord | 0.65 / 0.59 | about 0.54 (wing theory) | 21 % / 9 % too high, better with a finer grid |
| Ideal force disc, power coefficient at thrust coefficient 0.889 | 0.63 | 0.593 (momentum theory) | 7 % too high |
| Disc moved through still air against the same disc standing in wind, first 2 diameters of travel | equal within 2 % | equal | passed |
| Empty tunnel | mean 1.000 | 1.000 | passed |

What we tried, one change at a time:

| Savonius rotor | Power coefficient | What it says |
|---|---:|---|
| 64 cells, normal | 0.125 | |
| 64 cells, sheet twice as thick | 0.108 | the thick sheet costs a little, it is not the main cause |
| 64 cells, run more than two times as long | 0.128 | the flow had settled well enough |
| 48 cells, small waves in the wind | 0.097, without waves 0.095 | not the cause |

A finer grid helps most. But a straight line through the four grids ends at only about 0.19 for infinitely small cells. So the grid explains a good part of the error, not all of it.

| Flat disc, 32 cells | Drag coefficient |
|---|---:|
| Normal | 1.40 |
| Small waves in the wind | 1.45 |
| Tunnel 7 in place of 4 diameters wide | 1.42 |
| More turbulent viscosity | 1.42 |
| No-slip wall | 1.32 |

None of these changes explains the drag. The most likely open point is the wake and the flow close to the wall `UNVERIFIED`.

## Spiral rotors, not verified

Three blades, depth 0.5 of the diameter. "Wrap" is the angle that a blade goes around the axis. "Lean" is the angle of the blade lines out of the rotor plane.

| Tip speed ratio | D: wrap 120, lean 30, power | D, thrust | B: wrap 180, lean 0, power | B, thrust |
|---|---:|---:|---:|---:|
| 1.0 | 0.169 | 0.717 | 0.228 | 0.723 |
| 1.5 | 0.231 | 0.655 | **0.258** | 0.554 |
| 2.0 | 0.280 | 0.605 | 0.253 | 0.420 |
| 2.5 | **0.302** | 0.536 | 0.184 | 0.268 |
| 2.5, finer grid with 72 cells | **0.273** | 0.492 | not calculated | |
| 3.0 | 0.292 | 0.453 | not calculated | |
| 3.5 | 0.215 | 0.319 | not calculated | |

All other values with 48 cells for each diameter.

- The best value goes down with the finer grid, from 0.302 to 0.273. It has not settled yet.
- Published values for a close relative, the Archimedes spiral turbine: 0.25 near tip speed ratio 2.5 and 0.293 at 2.19. Both come from flow simulations. For the second one the electric power was compared with a field test. Our values lie in the same range, but this does not replace the failed check.
- For comparison: our three slender blades have 0.43 in the blade model and 0.37 in the energy model, at tip speed ratio 4.5 `[CALC]`.

Standing still, 48 cells:

| | Torque coefficient | Force coefficient, swept area |
|---|---:|---:|
| Spiral D | 0.147 | 0.63 |
| Spiral B | 0.315 | 0.99 |
| Flat disc, same program | 0 | 1.39 |
| Three slender blades `[CALC]` | about 0.045 to 0.07 | about 0.17, with a drag coefficient of 1.5 on the blade area |

If these numbers are roughly right, a spiral starts with two to seven times the torque, but in a storm it pulls about four to six times as hard on the mast. The flat disc shows that the force can be too high by about a fifth.

## Size of the blades at 2.4 m `[CALC]`

| | One-sided area | Mass with a 2.4 mm wall, ASA |
|---|---:|---:|
| Spiral D | 2.4 m2 | 6.1 kg |
| Spiral B | 3.6 m2 | 9.3 kg |
| Three slender blades, chord area | 0.5 m2 | hollow body, not comparable this way |

## Not done

- An explanation for the Savonius rotor and the flat disc. Until then the numbers above prove nothing.
- Variations of our own: 5 blades, open center, other depth and lean. They are prepared in `run_study.py`, but were not run, because the checks failed.
- Number of print pieces, pictures, and a final conclusion.

## Files

- `flow_sim.py`: the simulation. Needs PyTorch and an Apple graphics unit.
- `run_study.py`: list of the cases, writes `flow_sim.json`. The empty tunnel and the moving disc were run by hand and are not in this file.

## Sources

- Savonius rotor: Blackwell, Sheldahl, Feltz, [SAND76-0131](https://www.osti.gov/biblio/7310710-wind-tunnel-performance-data-two-three-bucket-savonius-rotors), Sandia Laboratories, 1977. We could not open the report itself. The value 0.24 is read from the comparison plot in Rogowski and Maronski, Journal of Theoretical and Applied Mechanics 53 (2015), [DOI 10.15632/jtam-pl.53.1.37](https://doi.org/10.15632/jtam-pl.53.1.37).
- Archimedes spiral turbine: Kim and others, [Energies 7 (2014) 7893](https://www.mdpi.com/1996-1073/7/12/7893), and [Energies 12 (2019) 4624](https://www.mdpi.com/1996-1073/12/24/4624).
- Drag of a flat disc, about 1.17: Hoerner, Fluid-Dynamic Drag, quoted from [aerospaceweb.org](https://aerospaceweb.org/question/aerodynamics/q0231.shtml).
- Start at 0.1 m/s: [conference paper, Zhytomyr, 2021](https://conf.ztu.edu.ua/wp-content/uploads/2021/06/240.pdf). It repeats the website of the inventor, without a measurement.
