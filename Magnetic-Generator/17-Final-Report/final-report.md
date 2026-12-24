# Final report: a magnet generator and solar modules charge an Anker battery, the battery supplies the house

2026-12-24. For everyone who decides whether and what to build.

**Status:** design, simulation and audits inside the project are complete. **Nothing has been built or tested.** Labels: `[CALC]` formula, `[SIM]` script that was run, `ESTIMATE` assumption.

## 1. Answer

1. **Buy stage 1: an Anker SOLIX Solarbank 4 E5000 Pro with four solar modules.** It costs about 2,795 EUR and gives a normal house 1,297 kWh a year, 37 % of its electricity. It pays back in 7 to 8 years and needs about one hour of work a year.
2. **Add the magnet generator only if you have a stream.** With 2.2 L/s and 11 m of drop it gives 100 W, day and night, except in frost and low water. Together they cover 52 %. It costs about 2,004 EUR more and pays back in 14 to 17 years.
3. **The house has power around the clock,** because battery and mains work together. In a power cut the battery takes over within 10 ms. Full, it carries 100 W for about 35 hours. In winter it is rarely full, so set a reserve of 30 %: about 10 hours at 100 W, ESTIMATE.
4. **A generator that runs on magnets alone is not possible.** Magnets give back in every turn exactly what they took. This follows from the physics and was confirmed in three simulated designs.
5. **Two questions to Anker are open:** may a generator use a solar input, and may the backup socket use the reserve? The first one matters only for stage 2, and a bench test decides before any part of the generator is bought. Ask the second one before you buy stage 1.

## 2. Energy

![Energy per month](../05-Simulations/plots/house_energy.png)

| Sources `[SIM]` | To the house per year | Share of 3,500 kWh | December, per day | Saves per year |
|---|---:|---:|---:|---:|
| 4 modules | 1,297 kWh | 37 % | 0.8 kWh | 428 EUR |
| 4 modules + 1 generator | 1,803 kWh | 52 % | 1.9 kWh | 595 EUR |
| 4 modules + 2 generators | 2,244 kWh | 64 % | 3.2 kWh | 740 EUR |

Basis: 14 weather records of 20 years from the German weather service, hour by hour. Losses are fitted to published tests of the Anker batteries. Savings at 0.33 EUR/kWh, ESTIMATE. Reserve in the battery 10 %; with the recommended 30 % it is 1,260 kWh for the first line and 1,771 kWh for the second.

![Balance of the generator](../05-Simulations/plots/generator_balance.png)

## 3. Cost

| Block | EUR | Pays back after |
|---|---:|---:|
| Stage 1: battery, modules, frames, smart meter, electrician | 2,795 | 7 to 8 years |
| Bench test before stage 2 | 342 | can be borrowed or sold again |
| Stage 2: generator, water drive, pipe, box, automatic valves | 2,004 | 14 to 17 years |

Details and price sources: [bom-anker.md](../13-Bill-of-Materials/bom-anker.md). Permits and your own work are not included.

## 4. The system

![Schematic](../06-Electronics/anker/anker-schematic.png)

- **Battery:** four solar inputs for 16 to 50 V, never above 60 V, 5,024 Wh, inverter inside. It supplies the house through an energy socket with up to 800 W. A smart meter tells it how much the house needs.
- **Protection of the 60 V limit:** the winding itself, a trip board at 57.5 V, automatic water valves and a rule for switching.
- **Without a person:** the water valves close by themselves when the battery is full, when a fault occurs or when power is missing. They open again after an hour. A lamp in the house is on when all is well and goes dark at a lasting fault.

Design: [anker-system.md](../03-Engineering/anker-system.md). Installation: [anker-installation.md](../14-Assembly-Guide/anker-installation.md).

## 5. The magnet generator MG-40

![Generator](../10-Renders/04_section.png)

Two steel discs with 16 magnets each turn on both sides of a flat stator with 12 coils and no iron. Seven concepts were compared; this one won because it has no cogging and keeps its efficiency at low speed.

| 11 m of static drop, 2.1 L/s (nozzles fully open: 2.2 L/s) `[SIM]` | Value |
|---|---|
| Output | 100 W, 19.8 V, 5.1 A |
| Speed | 865 rpm |
| Shaft | 117 W, runner efficiency 65 % ESTIMATE |
| Hottest coil at 35 °C air, limit 65 °C | 57 °C |
| Winding | 24 turns of 10 strands |
| Highest voltage when the wheel runs free, worst case | 55 V, Anker limit 60 V `[CALC]` |

The magnetic field between the discs, about 0.5 T in front of the magnets, and the voltages, currents and torque at 100 W `[SIM]`:

![Magnetic field](../05-Simulations/plots/em_field_maps.png)

![Voltage, current, torque](../05-Simulations/plots/em_waveforms_torque.png)

## 6. Why magnets alone do not work

The torque of permanent magnets is the slope of an energy that depends only on the position. After a full turn the position is the same, so the sum is zero. Iron and eddy currents can only take energy away.

| Simulated design `[SIM]` | Share of the turn with forward torque | Net work per turn |
|---|---|---|
| V-gate with spiral ramp | 89 % | −3 × 10⁻¹⁶ J |
| Tilted Halbach rotor | 50 % | −1 × 10⁻¹⁵ J |
| 5 against 7 magnets | 50 % | −2 × 10⁻¹⁶ J |

40 W at 600 rpm would need 4.0 J per turn. Falling water in a closed loop follows the same rule: one liter falling 10 m gives 49.6 J, lifting it back takes 206 J. Details: [01-physics-and-hypothesis.md](../01-Research/01-physics-and-hypothesis.md). All other tested ideas: [energy-hypotheses.md](../02-Concepts/energy-hypotheses.md).

## 7. What can still change the design

| Open point | Consequence | How it is closed |
|---|---|---|
| Which Anker model | Other models have other voltage limits | You |
| Mains connection | The battery needs mains for its first start | You |
| Stream: drop, liters per second, permit | Without it no stage 2 | You, water authority |
| Loads in a power cut | Size of the reserve | You |
| Reserve of the Anker in a power cut | If it cannot be used, the backup is short in winter | Anker, test J9 |
| Power of the water valves | Too much power eats up part of the gain | Test J12 |
| Anker input with a generator | Plan B with a small battery and converter, about 220 EUR | Anker, tests J1 to J4 |
| Registration of a water generator | The simple form does not name water | Network operator, electrician |
| Burst guard, stator clamp, weather protection of the generator | Safety at the stream | Test protocol, before it runs alone |

## 8. Audits

Six audits inside the project, each made separately from the design. The final version has no critical finding left. **No outside engineer and no test laboratory has checked the design.**

| Pass | Subject | Critical / major / minor | Result |
|---|---|---:|---|
| 1 | Generator, physics, tests | 1 / 13 / 21 | corrected |
| 2 | Earlier version without mains | 1 / 7 / 9 | **version dropped** |
| 3 | Self-made battery electronics | 3 / 7 / 9 | **version dropped** |
| 3 | CAD and guides | 0 / 12 / 24 | corrected |
| 4 | First Anker version | 2 / 7 / 16 | corrected |
| 5 | Final Anker version | 0 / 6 / 12 | corrected; two points wait for tests J9 and J12 |
| 6 | Check after the clean-up | 0 / 9 / 19 | corrected |

Last report, answers and a short history: `16-Engineering-Audit/`.

## 9. Completion criteria

| # | Criterion | State | Where |
|---|---|---|---|
| 1 | Conclusion on physical feasibility | done | `01-Research/01-physics-and-hypothesis.md` |
| 2 | At least five designs compared | done, 7 generators and about 30 energy ideas | `02-Concepts/` |
| 3 | Detailed engineering | done | `03-Engineering/`, `07-CAD/` |
| 4 | Executable model | done | `04-Calculations/`, `05-Simulations/` |
| 5 | Simulation results | done | `05-Simulations/` |
| 6 | Energy balance | done | section 2 |
| 7 | Schematic | done | `06-Electronics/anker/` |
| 8 | Audit, separate from the design | done | `16-Engineering-Audit/` |
| 9 | Editable Blender model | done | `08-Blender/` |
| 10 | Files for 3D printing | done; test print not done | `09-3D-Printing/` |
| 11 | Offline interactive page | done | `12-Interactive-HTML/Magnetic-Generator.html` |
| 12 | Photorealistic renders | done | `10-Renders/` |
| 13 | Animation | done: 10 clips and a film of 72 seconds; none is a test | `11-Animations/` |
| 14 | Shopping list | done; estimated prices are marked | `13-Bill-of-Materials/` |
| 15 | Assembly guide | done, never tried in practice | `14-Assembly-Guide/` |
| 16 | Test protocol | done, **no test run** | `15-Testing/` |
| 17 | Final report | this file | |
