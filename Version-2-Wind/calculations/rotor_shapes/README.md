# Is a spiral rotor better than three slender blades?

**Status: interim, December 24, 2026. The simulation is not finished.** One of the checks fails, and only one spiral shape is fully calculated, on one grid. Do not use these numbers for a design decision yet. Nothing has been built or measured.

The question: a rotor with a few wide sheet blades that form a cone of spirals ("Onipko rotor") is said to reach a power coefficient of 0.9 and to start at 0.1 to 0.3 m/s. We found no measurement for these claims. No free rotor can take more than 0.593 of the wind power in its swept area.

## Method `[SIM]`

- Three-dimensional flow simulation, lattice Boltzmann method, 27 directions, recursive regularized collision, Smagorinsky turbulence model.
- The turning rotor is a voxel map. The air in its cells is forced to follow the wall. The force on the rotor is the momentum that the air loses there.
- Wall model: no flow through the sheet, and skin friction with a fixed coefficient of 0.005 for each side `ESTIMATE`. The thin layer of slow air on the wall is not resolved. The usual no-slip wall gave far too much friction on these grids.
- Tunnel: 4 to 5 diameters wide, open sides, inlet 2.5 diameters in front of the rotor. The body covers 3 to 7 % of the cross section.
- Reynolds number in the simulation: 30,000 with the diameter. The real machine has about 960,000 at 6 m/s.
- The sheet is 1.6 cells thick. With 48 cells for each diameter that is 80 mm on a 2.4 m rotor, in place of 2.4 mm.

## Checks of the method

| Check | Simulation | Should be | Result |
|---|---|---|---|
| Empty tunnel | uniform, mean 1.000 to 1.0002 | 1.000 | passed |
| Ideal force disc, power coefficient at thrust coefficient 0.889 | 0.628 to 0.637 | 0.593 (momentum theory) | 6 to 7 % too high, tunnel size changes little |
| Disc moved through still air against the same disc standing in wind, first 2 diameters of travel | equal within 2 % | equal | passed |
| Flat wing, span 4 chords, 8 degrees, lift coefficient, 12 cells for each chord | 0.65 | about 0.54 (wing theory) | about 20 % too high |
| Savonius rotor, power coefficient at tip speed ratio 0.8, with 32 / 48 / 64 cells for each diameter | 0.06 / 0.08 / 0.13 | 0.24 (measured) | **failed.** It rises with a finer grid, but it is still about half of the measured value |
| Flat disc across the wind, drag coefficient | only with an earlier version of the program: 1.19 | about 1.17 | **must be repeated** |
| Flat wing with 20 cells for each chord | only with an earlier version of the program: 0.58 | about 0.54 | **must be repeated** |

The Savonius runs with 32 and 64 cells used a tunnel 5 diameters wide, the run with 48 cells one of 4 diameters. So this is not yet a clean grid study.

Two errors were found by these checks and corrected: the first collision model made noise in an empty tunnel, and the first voxel map made all sheets too large at the edges. All results from before the corrections were thrown away.

## Spiral rotors so far

Three blades, depth 0.5 of the diameter, 48 cells for each diameter, one grid only. "Wrap" is the angle that a blade goes around the axis. "Lean" is the angle of the blade lines out of the rotor plane.

| Tip speed ratio | D: wrap 120, lean 30 | | B: wrap 180, lean 0 | |
|---|---:|---:|---:|---:|
| | power coefficient | thrust coefficient | power coefficient | thrust coefficient |
| 1.0 | 0.169 | 0.717 | 0.228 | 0.723 |
| 1.5 | 0.231 | 0.655 | 0.258 | 0.554 |
| 2.0 | 0.280 | 0.605 | 0.253 | 0.420 |
| 2.5 | **0.302** | 0.536 | missing | missing |

- D still rises at 2.5. Its best point is not found yet. D is stored in `flow_sim.json`, B is not finished and not stored.
- For comparison: our three slender blades have 0.43 in the blade model and 0.37 in the energy model, at tip speed ratio 4.5 `[CALC]`.
- Published values for a close relative, the Archimedes spiral turbine: 0.25 near tip speed ratio 2.5 and 0.293 at 2.19. Both come from flow simulations. For the second one the electric power was compared with a field test.
- Error: a range of about plus or minus 25 % is our judgment, not a calculated value `ESTIMATE`. The ideal disc and the wing are too high, the Savonius rotor is too low, and there is no second grid for a spiral.

## Size of the blades at 2.4 m `[CALC]`

| | One-sided area | Mass with a 2.4 mm wall, ASA |
|---|---:|---:|
| Spiral D | 2.4 m2 | 6.1 kg |
| Spiral B | 3.6 m2 | 9.3 kg |
| Spiral with depth 0.8, wrap 360, lean 30 | 6.7 m2 | 17.1 kg |
| Three slender blades, chord area | 0.5 m2 | hollow body, not comparable this way |

## Still missing

- Why the Savonius rotor is too low, with a clean grid study.
- Flat disc and fine wing again with the present program.
- Spiral B at 2.5, spiral D above 2.5, and the shapes A (wrap 360, lean 0), C (wrap 180, lean 15) and the Archimedes shape.
- A second, finer grid for the best spiral.
- Variations: 5 blades, open center, other depth and blade width.
- Torque at standstill, for the start.
- Force on the standing rotor in a storm, compared with a flat disc.
- Number of print pieces, pictures, conclusion.

## Files

- `flow_sim.py`: the simulation. Needs PyTorch and an Apple graphics unit.
- `run_study.py`: list of the cases, writes `flow_sim.json`. The checks in the table above were run by hand. They will be run again from this list.

## Sources

- Savonius rotor: Blackwell, Sheldahl, Feltz, [SAND76-0131](https://www.osti.gov/biblio/7310710-wind-tunnel-performance-data-two-three-bucket-savonius-rotors), Sandia Laboratories, 1977. We could not open the report itself. The value 0.24 is read from the comparison plot in Rogowski and Maronski, Journal of Theoretical and Applied Mechanics 53 (2015), [DOI 10.15632/jtam-pl.53.1.37](https://doi.org/10.15632/jtam-pl.53.1.37).
- Archimedes spiral turbine: Kim and others, [Energies 7 (2014) 7893](https://www.mdpi.com/1996-1073/7/12/7893), and [Energies 12 (2019) 4624](https://www.mdpi.com/1996-1073/12/24/4624).
- Drag of a flat disc, about 1.17: Hoerner, Fluid-Dynamic Drag, quoted from [aerospaceweb.org](https://aerospaceweb.org/question/aerodynamics/q0231.shtml).
- Claims for the Onipko rotor: [conference paper, Zhytomyr, 2021](https://conf.ztu.edu.ua/wp-content/uploads/2021/06/240.pdf). It repeats the start at 0.1 m/s from the website of the inventor, without a measurement.
