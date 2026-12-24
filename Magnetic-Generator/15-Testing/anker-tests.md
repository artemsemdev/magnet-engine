# Tests J: Anker battery, solar modules, magnet generator

**None of these tests has been run.** Expected values are calculations or simulations. Tests of the generator itself: `15-Testing/test-protocol.md`.

| Gate | Tests |
|---|---|
| Before you buy parts for the generator | J1 to J4 and J12 passed |
| Before the generator runs without a person | J5 to J8 passed |
| Stage 1 without a generator | only J9, J10, J11 and J13 |

Stop at once when a plug at the Anker shows more than 57 V, when something smells or when the Anker reports a fault.

## Bench test setup for J2 to J4

This copies the generator: the resistor is the water wheel, the capacitor is the heavy rotor.

- Supply S: laboratory type, 0 to 60 V, 8 A or more, set to 43 V
- R1: 4.1 ohm, for example two 8.2 ohm 100 W resistors in parallel on a large metal plate with a fan. They take up to 160 W.
- C: 0.26 F, 63 V or more, for example 12 capacitors of 22,000 µF in parallel. **They stay charged:** discharge them with a 47 ohm 50 W resistor.
- R2: 0.5 ohm 50 W

Order: S plus → R1 → joint with C to minus → R2 → input 4 plus. Minus to minus. Connect everything first, then raise the voltage from zero.

## Tests

Order for stage 2: J1 to J4 and J12, then the generator is built, then J6 without water, J5, J7, J8.

| No. | Test | How | Pass | Measured |
|---|---|---|---|---|
| J1 | Answers | Questions from `03-Engineering/anker-system.md` to Anker, network operator, water authority | Written answers kept | |
| J2 | Does the input accept a generator? | Module 4 covered and unplugged from input 4. Setup above, mains connected, battery at 30 to 80 %. Run 60 minutes | Input runs without a single restart and takes 90 W or more on average. Best possible: 100 W at 21.5 V | |
| J3 | Behavior at the lower limit | Same setup. Lower S slowly from 43 to 25 V | Note the voltage at the plug where the input stops, and how long it takes to come back | |
| J4 | Speed of the tracker | Scope or logging meter at the plug during J2 | Note voltage step and time between steps, then run `05-Simulations/anker_mppt.py` with these values | |
| J5 | Voltage of the finished generator, **not connected to the Anker** | Motor or a little water, 900 rpm or more, coils and magnets at room temperature. Measure DC after the bridge, add 1 V, multiply by free-running speed / measured speed. Free-running speed = 547 rpm x square root of the static drop in meters | 47 to 53 V. **Never above 55 V.** Above 55 V: 0.1 mm thicker spacers between the rotors lower it by 0.3 V, measure again | |
| J6 | Connection box, **not connected to the Anker** | Q1 open. Trip board fires at 57.0 to 58.0 V, three times; switch the supply off after each time. Then the bridge: supply plus to ~1, minus to ~2, R1 (4.1 ohm, from J2) between plus and minus of the box, 6 A at about 26 V for 2 h | Bridge below 80 °C, no warm terminals | |
| J7 | Generator on the Anker | 40, 70, 100 W for 1 h each | Steady power in the app, no hunting that can be heard, coil below 65 °C, bridge and capacitors below 80 °C | |
| J8 | The Anker takes no power | At 100 W set the output of the Anker to zero with a full battery. Do not touch Q1 while the wheel turns | Voltage stays below 55 V, the valve closes after 5 minutes and opens again after 1 hour. Without 24 V and buffer battery the valve closes at once | |
| J9 | Power cut and reserve | Reserve set to 30 %. Wait until the battery has reached this limit, best in winter. Then switch off the breaker of the energy socket, 100 W on the backup socket | The loads stay on for 8 hours or more. The mains plug of the Anker is dead. **If the socket switches off at the limit, the reserve is useless: set 10 % again and count only on the charge above the limit** | |
| J10 | Battery empty | Discharge to the lower limit, then solar or water power only | Anker starts by itself. With the generator: note whether the buffer battery keeps the valves open | |
| J11 | Own consumption | Battery full, no input, no output, 24 h | Below 25 W on average. The simulation uses 16 W | |
| J12 | Current of an open water valve, before you buy the generator | Ask the dealer first whether the valve may run at 27.6 V, the voltage of the supply with buffer battery. Then measure the current after the valve has opened | 0.06 A or less, valve not hot after 24 h. The simulation uses 5 W for both valves and the controller; 0.1 A per valve would cost about 20 kWh a year. If 27.6 V is not allowed: four silicon diodes of 3 A in series with the valve wire take off about 3 V | |
| J13 | 30 days | Normal use | Compare the energy in the app with `05-Simulations/anker_house.json` for the month | |

## Decision after J2 to J4

| Result | What to do |
|---|---|
| Runs without restart, 90 W or more | Connect the generator directly. +506 kWh a year, pays back in 14 to 17 years |
| Runs without restart, 70 to 90 W | It works, but you decide: at 70 W the generator adds only about 390 kWh a year and pays back in 19 to 23 years |
| Runs without restart, less than 70 W | Use the measured step in the simulation, or plan B |
| Stops and restarts | Plan B: small 12 V battery and isolated 24 V converter, see `03-Engineering/anker-system.md` |
