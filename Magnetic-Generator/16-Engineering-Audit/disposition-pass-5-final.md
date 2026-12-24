# What was done about the findings of audit pass 5

Written by the chief engineer on 2026-12-24. Report: `audit-pass-5-final.md`. "Done" means text, drawing, script or calculation. Nothing has been built or tested.

| Finding | Action | State |
|---|---|---|
| F-01 power cut | The documents now say next to the hours of a full battery that it is rarely full in winter. Recommended reserve 30 %: about 10 h at 100 W, costs 37 kWh a year. Buffer battery for valves and controller, wired to the battery terminals of its charger. Anker names a lower limit that can be set, "for example 15 %" | done; **use of the reserve by the backup socket open**, question to Anker and test J9 |
| F-02 input of the controller | R10 6.8 kohm, R11 1.0 kohm 0.1 %; limits 32 V and 12 V; three check voltages in the guide; 15 V zener diode in case R11 opens | done |
| F-03 trip board in the cold | R7 1.0 kohm 3 W, R5 2.2 kohm 1 W: gate 56 mA, needs 47 mA at -10 °C. The script now checks 50 mA | done |
| F-04 parts for 100 W | 63 mm pipe, nozzles of 10.5 mm and wide buckets are named; 90 W with standard buckets, 78 W with a 50 mm pipe. 100 W stays the main value because these parts are the first choice in the generator guide | done |
| F-05 test J5 | Pass band 47 to 53 V, never above 55 V | done |
| F-06 "24/7 without mains" | Statement deleted. The model stops all generators together and on every day with a mean below 0 °C: 304 hours a year missing. All energy values with a generator are lower now: +506 instead of +560 kWh | done |
| F-07 power of the valves | Marked as ESTIMATE; new test J12 with one valve before the generator is bought | **open: J12** |
| F-08 test J2 | Best value 100 W at 21.5 V, pass from 90 W, decision table with payback | done |
| F-09 lock-out | After 3 failures one try a day, locked after 10 failures, about 7 days; lamp in the house, push button at the box; rules tested in `controller_check.py` | done |
| F-10 hidden faults | Yearly check of both valves without 24 V and of the trip board | done |
| F-11 missing parts | Y cable for 40 A, 6 mm² ends, roof and buffer battery are in the parts list | done |
| F-12 two generators | Second cable, box, controller and supply counted, inputs named | done |
| F-13 common minus | Drawn; contacts of both relays are in the netlist | done |
| F-14 order | J6 without water, J5, then the Anker; supply off after every firing | done |
| F-15 double fault | Named in `anker-system.md`; cooling side of the plate outside the box | done |
| F-16 surge arrester | Named as protection against lightning nearby only | done |
| F-17 free-running voltage | 47 V at 10 m, 50 V at 11 m, 20 °C, everywhere | done |
| F-18 "ready to buy" | Question 4 and the question about the reserve added | done |

# Check after the clean-up (pass 6)

A second check, made separately from the design work, covered these answers, all documents and all energy and electronics scripts on 2026-12-24: 9 findings that had to be fixed and 19 small ones. All scripts gave the stored results.

| Finding | Action | State |
|---|---|---|
| 1 The buffer battery bypassed its charge control and deep-discharge protection | Battery only at BAT+ and BAT- of the supply; warning in the guide | done |
| 2 The temperature limit moved with the supply voltage, and the sensor heated itself | 10 V regulator, 22 kohm, limit 4.2 V, sensor heat 1.4 mW | done |
| 3 The controller stopped every slow first run | Push button S1, 30 minutes without the 12 V rule | done |
| 4 A blown fuse or lasting heat never switched on the lamp | The lamp is now on when all is well and goes dark at every lasting fault, also without 24 V; counters survive a loss of the 24 V | done |
| 5 If R11 opened, the controller input saw up to 50 V | 15 V zener diode | done |
| 6 Plan B did not fit the voltage of the generator | 12 V battery and 24 V converter | done, price of the converter is an ESTIMATE |
| 7 Test J6 could not be carried out | Wiring and load named | done |
| 8 The controller could not be set up from the guide | Terminals, settings, rules and function blocks in the guide; the rules run as a program in 20 cases, `controller_check.py` | done |
| 9 The heading of the energy chart was wrong | New heading | done |
| 19 small findings | Numbers, order of tests, old leftovers, sources | done |

The same check then tried to break the corrected controller rules and found four more gaps: a sensor fault that cleared itself, a button that did not clear it, a button that sticks, and a dead supply without a signal. All four are corrected and are now cases in `controller_check.py`.

**Found while drawing picture 14, not in an audit:** the connection box of 300 x 200 mm did not hold all parts. It is now a steel cabinet of 400 x 300 x 150 mm, with bridge, thyristor and trip resistor on an aluminum sheet. Stage 2 costs 61 EUR more for it, 2,004 EUR in total. No audit has covered this change.
