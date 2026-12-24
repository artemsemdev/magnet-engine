# Solar modules and a magnet generator charge an Anker battery, the battery supplies the house

Nothing here has been built or tested. `[CALC]` = calculated, `[SIM]` = result of a script that was run, `ESTIMATE` = assumption.

![Schematic](../06-Electronics/anker/anker-schematic.png)

## The solution

| Stage | What | For whom | Energy for a house with 3,500 kWh a year `[SIM]` |
|---|---|---|---:|
| **1** | Anker SOLIX Solarbank 4 E5000 Pro with 4 solar modules of 440 W | every house with a mains connection | 1,297 kWh, **37 %** |
| **2** | plus one magnet generator MG-40, 100 W | only with a stream: 11 m of drop and 2.2 L/s | 1,803 kWh, **52 %** |
| **2** | plus two magnet generators | the same drop and 4.4 L/s | 2,244 kWh, **64 %** |

1. **The house has power 24 hours a day** from the battery and the mains together. The system covers part of the energy, the mains the rest.
2. **In a power cut** the backup socket of the Anker changes over to the battery within 10 ms (maker's value). How long it lasts depends on the reserve, see the next section.
3. **The magnets need something that turns them.** The generator changes motion into electricity. Without a stream it stands still and the solar modules do all the work.
4. **Stage 1 works without stage 2.** Start there.

## Power cuts: set a reserve of 30 %

The battery is full only on sunny days. With 4 modules it stands at its lower limit for 71 % of the year, in winter almost always `[SIM]`. The reserve set in the app is therefore what you can count on.

| Load in the power cut | Full battery | Only 10 % left | **Only 30 % left** | Only 50 % left |
|---:|---:|---:|---:|---:|
| 40 W | 73 h | 4 h | **20 h** | 37 h |
| 100 W | 35 h | 2 h | **10 h** | 17 h |
| 200 W | 18 h | 1 h | **5 h** | 9 h |
| 400 W | 10 h | 0.5 h | **3 h** | 5 h |

- ESTIMATE: the backup socket works down to 5 % of charge.
- A reserve of 30 % instead of 10 % costs 37 kWh a year, about 12 EUR. All other energy numbers in this project use 10 %. With 30 % the house gets 1,260 kWh a year from the sun alone and 1,771 kWh with one generator.
- If you want more in winter: 50 % from November to February costs only 1 to 2 kWh a year (audit pass 5) and gives about 17 hours at 100 W. It means changing one setting twice a year.
- Anker says that a lower limit can be set, "for example 15 %". **It is not confirmed that the backup socket may use the energy below this limit.** Ask Anker, then check it with test J9.

## Why the Solarbank 4 E5000 Pro

| Item | Value | What follows |
|---|---|---|
| Solar inputs | 4, each 16 to 50 V for tracking, **60 V absolute maximum**, 36 A | One module per input or two equal ones in parallel, never in series |
| Battery | 5,024 Wh LiFePO4, 10,000 cycles, warranty 10 years | A second battery adds nothing with 4 modules |
| Output to the house | 800 W on a normal plug, 2,500 W on an energy socket | 800 W is the German limit without a larger registration |
| Backup socket | 2,500 W, changes over within 10 ms | Loads that must stay on go here |
| Place | -20 to 55 °C, IP66, 460 x 305 x 355 mm, 50 kg, level floor | Garage or cellar, 2 people to lift it |
| Measured by testers | 81 to 85 % from charging to the socket, own use 3.5 to 16 W | The simulation uses these measurements |

Sources: [Anker](https://www.ankersolix.com/de/products/ae103), data sheets at [priwatt](https://priwatt.de) and [greensolar](https://greensolar.at), tests by energienerds, SmartZone and PC-WELT, read on 2026-12-24.

**You already own another Anker battery?** Its label must allow at least 60 V at the solar input and work from 20 V down to about 16 V. The Solarbank 3 E2700 Pro (16 to 60 V, 32 A, 2,688 Wh) meets this. It gives 1,216 kWh a year with 4 modules, 81 less than the Solarbank 4.

## Energy `[SIM]`

Hour by hour over 14 weather records of 20 years, measured by the German weather service (`05-Simulations/anker_house.py`). An independent second program gave the same result for 4 modules.

| Sources | To the house | Share | December | July | Saves at 0.33 EUR/kWh |
|---|---:|---:|---:|---:|---:|
| **4 modules, south, 35°** | **1,297 kWh/a** (1,171-1,477 by place) | 37 % | 0.8 kWh/day | 5.8 kWh/day | 428 EUR/a |
| 2 modules | 618 | 18 % | 0.4 | 3.0 | 204 |
| 2 modules east, 2 west | 1,094 | 31 % | 0.5 | 5.6 | 361 |
| 4 modules on a wall, 90° | 884 | 25 % | 0.9 | 3.4 | 292 |
| 1 generator, 100 W, no modules | 441 | 13 % | 1.0 | 1.4 | 146 |
| 4 modules + 1 generator, 40 W | 1,494 | 43 % | 1.1 | 6.3 | 493 |
| **4 modules + 1 generator, 100 W** | **1,803** | 52 % | 1.9 | 7.0 | 595 |
| 4 modules + 2 generators | 2,244 | 64 % | 3.2 | 7.7 | 740 |
| 4 modules + 3 generators | 2,564 | 73 % | 4.5 | 7.8 | 846 |

- The generator stands still 10 % of the time (low water, cleaning, ESTIMATE) and on every day with a mean below 0 °C. That leaves 81 % of the year. Several generators stop together.
- ESTIMATE: the Anker takes 92 % of the generator power; valves and controller use 5 W.
- 0.33 EUR/kWh is the price without the base fee, ESTIMATE from the average of 37.0 ct in the [BDEW price analysis](https://www.bdew.de/service/daten-und-grafiken/bdew-strompreisanalyse/). At 0.28 EUR/kWh the savings are 15 % lower.
- All other tested ideas: `02-Concepts/energy-hypotheses.md`.

## The generator for this input

Winding: **24 turns of 10 strands**, wire 0.5 mm. The number of turns keeps the voltage below 60 V even when the water wheel runs free.

| Water at 11 m of static drop | 0.85 L/s | 1.46 L/s | 2.1 L/s |
|---|---:|---:|---:|
| Power to the Anker | 40 W | 70 W | 100 W |
| Voltage, current | 19.7 V, 2.0 A | 19.9 V, 3.5 A | 19.8 V, 5.1 A |
| Speed | 822 rpm | 851 rpm | 865 rpm |
| Hottest coil at 35 °C air, limit 65 °C | 44 °C | 50 °C | 57 °C |
| The same if the input pulls the voltage down to 16 V | 44 °C | 51 °C | 63 °C |

**What 100 W needs:** a pipe of **63 mm**, two nozzles of **10.5 mm** and the **wide buckets**. The nozzles take 2.2 L/s when fully open; the stream should give that all year.

| Smaller water drive | Power |
|---|---:|
| 63 mm pipe, standard buckets, two nozzles of 9.2 mm, 1.8 L/s | 90 W, +457 instead of +506 kWh a year |
| 50 mm pipe, two nozzles of 10.5 mm, wide buckets, 2.06 L/s | 83 W |

100 W is the limit for one generator. If its cooling is 40 % worse than assumed, the coil would reach 74 °C on a day with 35 °C. Two sensors in the winding then make the controller close the water.

The pipe takes a fifth of the drop (ESTIMATE for 25 m), so 8.8 m are left at the nozzles. The efficiency of the water wheel, 65 %, is an ESTIMATE. 11 m of drop within 25 m of pipe is a steep place. Every further 25 m of pipe cost about 200 EUR and 0.6 m of drop.

**Which drop is allowed.** The free-running speed follows the **static drop**: the height from the water surface at the intake to the nozzle, with the valve closed.

| Static drop | Turns x strands | Most power at 35 °C | Water |
|---:|---|---:|---:|
| 4 m | 40 x 6 | 23 W | 1.33 L/s |
| 5 m | 36 x 6 | 32 W | 1.49 L/s |
| 6 m | 33 x 7 | 42 W | 1.63 L/s |
| 8 m | 28 x 8 | 65 W | 1.88 L/s |
| 10 m | 24 x 10 | 90 W | 2.1 L/s |
| 11 m | 24 x 10 | 104 W | 2.21 L/s |

Above 11 m the magnet cage would be loaded too much. On a longer slope take the water from a point 11 m above the generator.

**Two generators** take two inputs of their own, each with its own box, controller, 24 V supply and cable. It is not known whether the minus wires of two inputs may be joined, so they never are. The modules then share the other two inputs, two in parallel on each.

## Four barriers against more than 60 V

1. **Winding.** When the wheel runs free, 24 turns give 47 V at 10 m of static drop and 50 V at 11 m (20 °C). The worst case (strongest magnets, -10 °C, smallest gap) is 53 V and 55 V `[CALC]`. Test J5 measures the real value before the generator touches the Anker.
2. **Trip board, 57.5 V.** A thyristor puts a 1 ohm resistor across the output. The wheel slows down to about 500 rpm, the voltage falls below 10 V and stays there until the water stops. The gate current is sized for -10 °C.
3. **Automatic water stop.** See the next section.
4. **Switching rule.** Use the isolator and the plugs only when the wheel stands still and the box shows less than 5 V. Closing the isolator on a running generator can send a pulse of up to 93 V into the Anker (simulated by the auditor, pass 5). A damper (470 µF and 0.33 ohm) at the Anker keeps this pulse at 51 to 53 V if somebody forgets the rule. With old, cold parts it can come close to 60 V, so the rule stays.

The surge arrester only helps against lightning nearby. It is not a barrier for the 60 V limit.

**If two things fail at once** (the trip board has fired and the controller hangs), the Anker is safe, but the coil reaches 81 °C and the resistor in the box gives off about 60 W `[CALC]`. That is why the parts sit on an aluminum sheet on a side wall of a steel cabinet. The sheet then gets about 80 K warmer than the air outside, the air in the cabinet about 20 K. In normal running it is 12 K and 3 K, ESTIMATE.

## Running without a person

Each nozzle has a motorized ball valve that closes without power (1 inch, 24 V, 5 s). A small controller in the box opens both.

| What the controller sees | Meaning | What it does |
|---|---|---|
| 12 to 32 V | normal work | valves open |
| above 32 V for 5 minutes | the Anker takes no power: battery full, or a fault | closes, tries again after 1 hour |
| below 12 V for 1 minute with the valves open | trip board has fired, no water, or a short circuit | closes, tries again after 1 hour; after 3 failures once a day; after 10 failures, about 7 days, it stays closed |
| a coil hotter than about 62 °C | too little cooling | closes, tries again after 1 hour |
| no 24 V from the house | no mains and Anker empty, buffer battery empty | valves close by themselves |

- A lamp in the house is on when all is well. It goes dark after 3 failures, after 3 stops because of heat, when a sensor wire breaks, when a valve does not close, when there was no normal work for 2 days (for example because of a blown fuse), and when the 24 V are missing.
- A push button at the box clears all faults and gives 30 minutes for a slow first run. The rules are tested as a program in 20 cases (`06-Electronics/anker/controller_check.py`) `[SIM]`.
- The 24 V come from the backup socket of the Anker. A small buffer battery in the house keeps valves and controller running for about a day when the Anker is empty.
- The valves are made for water above +2 °C. In hard frost shut the intake and empty the pipe. A pipe laid 80 cm deep and a heated or covered generator place would save this work; not designed, ESTIMATE.
- **5 W for valves and controller is an ESTIMATE.** Measure the current of one open valve before you buy the generator. It should be 0.06 A or less. Also ask the dealer whether the valve may run at 27.6 V, the voltage of the supply with buffer battery. At 26 W in total the generator would add only 390 kWh a year instead of 506.

## Will the Anker accept a generator?

**Not confirmed.** The maker names solar modules only.

| For | Against |
|---|---|
| A tester ran a Solarbank 3 from a laboratory supply: it starts at 20.5 V (SmartZone) | A solar module works best at 80 % of its open voltage, the generator at 49 % |
| PowerSpout sells the same kind of water turbine for solar chargers of other makers ([PowerSpout](https://www.powerspout.com/products/victron-charge-controllers)) | The heavy rotor answers slowly and can mislead the tracker |
| The generator has a flat power curve: 90 % of the best power from 14 to 28 V | It is not known what the input does below 16 V |

Simulation of 28 tracker settings at 95 W (`05-Simulations/anker_mppt.py`) `[SIM]`, share of the best possible power:

| What the input does at 16 V | Lowest | Middle | Highest |
|---|---:|---:|---:|
| it holds 16 V | 58 % | 95 % | 100 % |
| it stops and tries again after 5 s | 32 % | 67 % | 100 % |
| it stops and tries again after 60 s | 4 % | 34 % | 100 % |

**The bench test J2 decides**, before any part of the generator is bought. It copies the generator with a supply, a resistor and capacitors.

**Plan B if the test fails:** the generator charges a small 12 V battery through a Victron 100/20 solar charger, a device made for changing sources. An isolated converter (Victron Orion-Tr 12/24-5) feeds the Anker with a steady 24 V and at most 5 A. The load output of the charger switches the converter off before the small battery is empty. About 220 EUR more and about 7 % less energy, ESTIMATE. Such a source is similar to the laboratory supply in the published test, but the tracker of the Anker was not tested on this converter. Repeat test J2 with it.

## Questions to Anker support

> 1. "When I set the lower limit of the Solarbank 4 E5000 Pro to 30 %, may the backup socket use this energy in a power cut? Down to which level? Does the battery start again by itself after it was empty?"
> 2. "May I connect a small water-driven permanent magnet generator with a rectifier to one solar input? Open voltage at most 55 V DC, working point 20 V and 5 A, 100 W. Does the input keep running at 16 to 20 V? Is a steady DC supply of 24 V and 5 A allowed? Does either of them affect the warranty?"

## Cost

| Block | EUR | Saves per year | Pays back after |
|---|---:|---:|---:|
| Stage 1: Anker battery and 4 modules | 2,795 | 428 EUR | 7 to 8 years |
| Bench test for the generator | 342 | | can be borrowed or sold again |
| Stage 2: one generator, 100 W | 2,004 | 167 EUR | 14 to 17 years |
| Stage 2: two generators | about 3,870 | 313 EUR | 15 to 18 years |

Stage 1 is the better investment. The generator is for people who want more of their own electricity in winter: in December it more than doubles the energy, from 0.8 to 1.9 kWh a day.

Parts, sources and estimates: `13-Bill-of-Materials/bom-anker.md`.

## Order of work, so that no money is lost

1. Written answers: Anker, network operator, water authority. Costs nothing.
2. Buy stage 1. It pays for itself without the generator.
3. Tests J1 to J4 on the Anker, test J12 on one water valve.
4. Only then buy the parts of the generator.
5. Tests J5 to J8 before it runs without a person.

## Rules in Germany

Not legal advice. Sources read on 2026-12-24.

- **Not a standard plug-in solar set.** The product standard DIN VDE V 0126-95 covers sets without a battery only ([VDE](https://www.vde.com/de/presse/pressemitteilungen/weltweit-erste-produktnorm-fuer-steckersolargeraete)). Its limits, 960 W of modules on a household plug and 2,000 W on an energy plug, are still a good guide. Four modules have about 1,800 W, so an electrician fits an energy socket.
- **Registration:** since 2026-03-01 there is a simple form for very small plants up to 800 VA with battery ([VDE FNN](https://www.vde.com/de/fnn/themen/tar/tar-niederspannung/erzeugungsanlagen-am-niederspannungsnetz-vde-ar-n-4105-2018)). Some network operators accept it only from 2027-03-01. The system also goes into the Marktstammdatenregister ([ADAC](https://www.adac.de/rund-ums-haus/energie/versorgung/balkonkraftwerk-anmelden/)).
- **Electrician:** the VDE FNN says that batteries and other generators always need an electrician.
- **Generator:** the simple form names solar, battery, heat and power units, fuel cells and wind, but **not water**. Plan the normal registration with an electrician and ask the network operator in writing.
- **Water:** taking water from a stream needs a permit of the water authority. It can be refused.

## Human time per year, ESTIMATE

| Part | Work |
|---|---|
| Anker and modules | 1 hour: look at the app, clean modules if needed |
| Generator | 4 to 8 hours: clear the water intake, yearly check of valves and trip board, shut the intake in frost (on average 35 days a year in 4 to 8 cold periods), listen to the bearings |

## Open questions

1. Which Anker battery do you have or want?
2. Does the house have a normal mains connection?
3. Is there a stream? Height in meters, liters per second, and may you use it?
4. What must run during a power cut, and for how long?
