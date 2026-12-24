# Proof: what this design is based on

Every size of the wind generator comes from a calculation. This page shows the calculations, where their inputs come from, and how each result was checked a second time in a different way. Every script is in [calculations](calculations) and runs in about one minute or less.

**What this page does not prove:** nothing has been built or tested yet. A calculation can be right and a machine can still fail because of a bad glue joint. The last section lists what only a test can show.

| | Question | Result | Second, independent check |
|---:|---|---|---|
| 1 | How much energy is in the wind? | 599 W at 6 m/s through our rotor | Physics: at most 59.3 % can be used |
| 2 | How much does our rotor take out? | 36 to 37 % | The same program gives 0.356 for a rotor for which **NASA measured 0.370** |
| 3 | Why three slender blades and no spiral? | Good energy with the smallest storm load | 16 rotors compared; flow simulation of the spiral form |
| 4 | Does the generator make the right voltage? | 0.955 V·s/rad | Calculated again turn by turn: 0.958, **0.3 % apart** |
| 5 | How much power reaches the battery? | 98 W at 5 m/s, 217 W at 7 m/s | **Five measured machines** of the same size: 72 to 126 W and 167 to 295 W |
| 6 | How much energy in a year? | 160 kWh at 3 m/s mean wind, 369 at 4 m/s, 572 at 5 m/s | The house model repeats version 1 exactly; published yield of a real machine |
| 7 | Does it hold in a storm? | All 52 safety factors reach the wanted value | 17 main results calculated in a second way |
| 8 | Is it safe when something breaks? | 22 of 22 cases pass | A separate check inside the project found ten weak points; all are changed |

## 1. The energy in the wind

Air has mass. The energy that passes through the rotor every second is

> power = 0.5 x air density x area x wind speed x wind speed x wind speed

Twice the wind means **eight times** the power. That is why the place decides, not the machine. No rotor of any shape can take out more than 59.3 % of it, because the air has to flow on (A. Betz, 1920). Whoever promises more is wrong.

**Follow one number from the wind to the battery.** At 6 m/s, check it with a pocket calculator:

| Step | Calculation | Result |
|---|---|---:|
| Area swept by the rotor | 3.1416 x 1.2 m x 1.2 m | 4.52 m² |
| Power in the wind | 0.5 x 1.225 x 4.52 x 6 x 6 x 6 | 599 W |
| The tail has already turned the rotor a little; it sees 5.87 m/s | 0.5 x 1.225 x 4.52 x 5.87 x 5.87 x 5.87 | 560 W |
| Tip speed ratio | 20.3 rad/s x 1.2 m / 5.87 m/s | 4.14 |
| Share the rotor takes out | blade model x 0.85 for a real rotor | 0.357 |
| Power on the shaft | 0.357 x 560 W | 200 W |
| Torque | 200 W / 20.3 rad/s | 9.9 N·m |
| Voltage of the generator after the rectifier | 1.654 x 0.9547 x 20.3 | 32.0 V |
| Current into the battery | (32.0 − 26.5 − 1.9) V / (0.397 + 0.208) ohm | 6.0 A |
| **Power into the battery** | 26.5 V x 6.0 A | **158 W** |
| Heat in the coils | 0.397 ohm x 6.0 A x 6.0 A | 14 W |

Script: [worked_example.py](calculations/worked_example.py)

## 2. The blades, checked with a wind tunnel

The blade is cut into 24 rings. For every ring the program balances two things: the force of the air on the blade, and the wind that this force slows down. This is the blade element momentum method, the standard method for wind rotors. The sections are the airfoils SG6040 and SG6043, made for small wind turbines.

![Our program against the wind tunnel](images/proof_wind_tunnel.png)

To test the program we gave it a rotor that has nothing to do with ours: the 10 m rotor NREL Phase VI, measured in the NASA Ames wind tunnel. In normal running the program is 4 % below the measurement. When the blades are stalled it is 20 to 40 % too high. That is a known weakness of the method. So we use only 85 % of what it says for our rotor.

Script: [check_rotor.py](calculations/check_rotor.py)

## 3. Why this shape

We compared 16 rotors of the same diameter, from slow and wide to fast and slender. Each got its own best winding and ran through 20 years of measured wind.

![Yearly energy of 16 rotors](images/proof_rotor_family.png)

| 2.4 m rotor | Slow and wide, tip speed ratio 1.5 to 2 | 4 or 5 blades, 3.5 to 4 | **Ours: 3 blades, 4.5** | Fast, 6 to 7 |
|---|---:|---:|---:|---:|
| Energy a year at the buffer | 346 to 418 kWh | 440 to 451 kWh | **426 kWh** | 327 to 401 kWh |
| Force on the mast in a 45 m/s gust, standing across the wind | 3,050 to 4,880 N | 1,100 to 1,480 N | **855 N** | 430 to 570 N |
| Blade area to print | 1.9 to 3.0 m² | 0.7 to 0.9 m² | **0.5 m²** | 0.3 m² |
| Torque at the start, 3 m/s | 2.2 to 3.6 N·m | 0.5 to 0.8 N·m | **0.4 N·m** | 0.1 to 0.2 N·m |
| Noise at 30 m, ESTIMATE | 23 to 26 dB(A) | 30 to 32 dB(A) | **34 dB(A)** | 39 to 41 dB(A) |

**The choice:** four or five blades would bring 3 to 6 % more energy and run more quietly. But they put 30 to 70 % more force on the mast in a storm and need one or two more blades. Three blades are the better compromise for a machine that people build at home.

**And the spiral rotors from the internet?** They look wonderful, and some sellers promise 80 or 90 % efficiency. No free rotor can take more than 59.3 %. We found no measurement for the promises.

- Published flow simulations of a close relative, the Archimedes spiral turbine, give **25 to 29 %**: [Energies 2014](https://www.mdpi.com/1996-1073/7/12/7893), [Energies 2019](https://www.mdpi.com/1996-1073/12/24/4624). Our slender blades: 43 % in the blade model, 37 % in the energy numbers of this project.
- At 2.4 m the spiral sheets need 5 to 13 times the area of our blades. That is 6 to 17 kg of plastic for the sheets alone, and all of it stands in the storm.
- The story that it starts at 0.3 m/s helps nobody: at that speed all the wind through a circle of 2.4 m carries 0.07 W.
- We also wrote our own 3D flow simulation of spiral rotors. **Two of its checks failed, so we do not use its numbers.** For a Savonius rotor it gives 0.14, the wind tunnel measured 0.24. For a flat disc it gives 1.39 in place of 1.17. We show it anyway: [the failed study](calculations/rotor_shapes/README.md)

What is good about the spiral: it turns slowly, runs quietly and starts easily. The table above shows the price for that: less energy, more force in a storm, more to print.

Scripts: [rotor_family.py](calculations/rotor_family.py), [rotor_shapes](calculations/rotor_shapes)

## 4. The generator

A coil gives voltage when the magnetic flux through it changes: voltage = turns x change of flux per second (M. Faraday, 1831). The field of the 32 magnets is calculated with exact formulas. The steel discs act like mirrors for the field.

| | Program | Second way: turn by turn, no averaging | Difference |
|---|---:|---:|---:|
| Voltage constant | 0.9547 V·s/rad | 0.9576 V·s/rad | 0.3 % |
| Field in the middle of the gap | 0.627 T | 0.628 T | 0.2 % |
| Pull between the discs | 2,263 N | 2,275 N | 0.5 % |

Both ways use the same formulas for the field of a single magnet. A measurement of the finished generator (test W4) is the real proof.

**Why these magnets?** The first design had smaller ones. It gave the same power, but 204 W of heat in the coils at full load, and in a storm they could have burned. The larger magnets bring this down to about 50 W and cost less.

Scripts: [check_generator.py](calculations/check_generator.py), [wind_power.py](calculations/wind_power.py)

## 5. The power, checked with five real machines

![Our power curve against measurements](images/proof_power_curve.png)

Between 2012 and 2014 a research group measured seven home-built wind generators in Scotland, each for two to four months. The National Technical University of Athens tested one more. All have wooden blades and charge a battery directly, like ours. Our curve lies 2 to 9 % below their average from 5 to 7 m/s. **So our numbers are not too good to be true.** In stronger wind ours gives less on purpose: the tail turns the rotor away earlier.

Script: [check_power_curve.py](calculations/check_power_curve.py)

## 6. The energy of a year

We took the wind that the German weather service measured hour by hour for 20 years at five stations, carried it to 8.5 m height, and let the machine, both batteries and a house run through all 175,000 hours.

| Loss on the way | Share that remains | Source |
|---|---:|---|
| Buffer battery | 97 % | ESTIMATE |
| Isolated converter | 88 % | ESTIMATE, usual for such devices |
| Stops, ice, repairs | 95 % | ESTIMATE |
| Controller, brake relay, converter | minus 5 W all the time | ESTIMATE |
| Anker battery and inverter | as in version 1 | fitted to published tests |

| Mean wind at the hub | At the buffer | The house gains |
|---:|---:|---:|
| 3.0 m/s, typical for open land in the south | 284 kWh | **160 kWh** |
| 4.0 m/s, northern lowland | 596 kWh | **369 kWh** |
| 4.5 m/s, best land near the coast | 759 kWh | **474 kWh** |
| 5.0 m/s | 914 kWh | **572 kWh** |

Where these winds blow in Germany was worked out from 58 million measured hours at 271 weather stations, 1996 to 2025: [where to install it](where/report.md).

**Checks.** The program repeats the two main results of version 1 exactly: 1,297 and 1,803 kWh. A real 2.4 m machine in the Netherlands gave about 430 kWh in a year at a mean wind of about 3.6 m/s. Our model gives about 470 kWh at the battery for this wind.

Script: [wind_house.py](calculations/wind_house.py)

## 7. Strength and storm

The loads follow the simplified method of the standard for small wind turbines, IEC 61400-2, with a gust of 45 m/s (162 km/h), enough for the whole mainland of Germany below 800 m. In addition the head, the tail and the rotor were simulated in storms of 5 minutes each. **Each of the 17 main results was calculated in a second way.** Six of them:

| Result | Main way | Second way |
|---|---:|---:|
| Push of the wind at 8.5 m/s | 134 N, blade by blade | 137 N, ring model |
| Pull of one blade at 1,200 turns a minute | 11.4 kN, 104 slices | 11.4 kN, 13 parts with m x r x w x w |
| Stress in the carbon tubes, storm without load | 373 MPa, tubes and shell together | 399 MPa, tubes alone by hand |
| Bending of the mast at the ropes | 1,773 N·m, beam elements | 1,759 N·m, force x lever |
| Load that buckles the mast | 3.2 times the real one, eigenvalue | 3.2 times, formula of Euler |
| Coil temperature in the worst normal case | 54 °C, heat network | 56 °C, one surface |

| Part | Worst case | Safety | Wanted |
|---|---|---:|---:|
| Blade | storm of 32 m/s mean wind, charging | 2.6 | 2 |
| Blade | the same storm, no load | 1.6 | 1.5 |
| Blade root, glue | 1,200 turns a minute | 6.6 | 5 |
| Stub axle | storm, no load | 2.2 | 2 |
| Tail boom | hits the end stop | 2.3 | 2 |
| Mast | 45 m/s gust | 1.8 | 1.6 |
| Ropes, turnbuckles | 45 m/s gust | 6.9 and 3.4 | 3 and 2 |
| Concrete anchors | 45 m/s gust | 1.9 | 1.5 |
| Coils | tail jammed at 20 m/s | 1.7 | 1 |

The brake stops the rotor from the front up to 22 m/s of wind. All 52 safety factors reach what we wanted.

![Power, speed and thrust against wind speed](images/furling.png)

**Two limits.** The machine is not made for the North Sea islands, where 51 m/s were measured, and directly at the North Sea shore it needs a stronger mast tube. And nobody can calculate a tail exactly: set against a tested machine our tail model turns too late and gives too much power. For the loads this is on the safe side.

Details: [structure.md](calculations/structure.md)

## 8. When something breaks

The rotor, the generator, the batteries and the controller were simulated together in gusty wind, in steps of one hundredth of a second, in 22 cases with faults and storms. Examples: the battery switches itself off, the controller hangs, a cable breaks, the load for surplus energy fails.

| | First version | Now |
|---|---|---|
| Buffer battery switches itself off | 45 V, would have destroyed converter and controller | held at 31 V by the trip board. 32 V is its setting plus the tolerance, not a result of the simulation |
| Hottest coil in all cases | 43 °C | 21 °C |
| Cases passed | 14 of 17 | 22 of 22 |

Then the whole design was checked again inside the project, with separate calculations. This does not replace an outside engineer. The formulas and loads agreed within 5 %. But ten points in the wiring and in the assembly guide could have hurt somebody or started a fire. Examples: the brake contactor had a small lever that can block it, the resistor of the trip board had no fuse of its own, the gin pole for the mast had no side ropes. All ten are changed.

Script: [controller_sim.py](electronics/controller_sim.py)

## Where the inputs come from

| Input | Source |
|---|---|
| Wind and sun, 20 years, hour by hour | Deutscher Wetterdienst, CC BY 4.0 |
| Airfoils SG6040, SG6043 | M. Selig, P. Giguere, University of Illinois; lift and drag from the program NeuralFoil |
| Blade of the NREL Phase VI rotor | Table A1 in [preprint wes-2026-111](https://wes.copernicus.org/preprints/wes-2026-111/) |
| Measured power of this rotor | Table 4.1 in a thesis of Wright State University, [OhioLINK](https://etd.ohiolink.edu/) number wright1315970206 |
| Measured power curves of home-built machines | J. Leary, H. Piggott, R. Howell, [The Scoraig wind trials](https://eprints.whiterose.ac.uk/id/eprint/162396/) |
| Strength of the magnets 1.26 T, copper, steel | data sheets of the makers and standard tables |
| Losses of the Anker battery | published tests, listed in [version 1](../Magnetic-Generator/03-Engineering/anker-system.md) |

## What only a test can show

- the strength of the printed and glued blades
- the exact wind speed at which the tail turns
- the temperature of the coils in a storm
- the noise
- how the Anker input works together with the converter

The tests are in [tests.md](tests.md). Please publish your measurements, also the bad ones.
