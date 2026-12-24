# Installation: Anker battery, solar modules, magnet generator

Nothing here has been built yet. Schematic: `06-Electronics/anker/anker-schematic.png`. Parts: `13-Bill-of-Materials/bom-anker.md`. If the user guide of the Anker says something else, follow the user guide.

## Dangers

- **Above 60 V an input of the Anker is destroyed.** Never connect two modules in series. Use only a winding from the table in `03-Engineering/anker-system.md`, for the drop you measured.
- **Never close the isolator Q1 and never plug in the generator while the wheel turns.** Shut the water, wait until the wheel stands still, check that the box shows less than 5 V.
- **Solar modules are live as soon as light falls on them.** Cover them while you connect plugs. Never pull a plug under load.
- **Up to 55 V DC near water.** Keep the circuit insulated everywhere, no bare contacts, plugs off the ground.
- **The energy socket and the work in the meter cabinet are for an electrician only.**
- The battery weighs 50 kg. Lift it with two people.

# Stage 1: battery and solar modules

## 1. Before buying

1. You have measured a place for four modules, 1.76 x 1.13 m each, south, little shade.
2. An electrician has looked at the meter cabinet and at the place for the energy socket with its own circuit.
3. Wi-Fi reaches the battery. The app and the smart meter need it.
4. You know which loads must stay on in a power cut, and Anker has answered the question about the reserve (`03-Engineering/anker-system.md`).

## 2. Battery

1. Choose a dry, level floor without direct sun. A garage or cellar is best. Wall mounting is not allowed.
2. Place the battery on the floor. Keep the free space to the wall that the user guide asks for.
3. Connect the earth wire, at least 1 mm², to the earth screw.
4. Leave the covers on unused inputs.

## 3. Solar modules

1. Mount the frames facing south, 20 to 35 degrees.
2. Load every module with 100 to 150 kg of ballast, or as the table of the frame maker says. 50 kg is not enough: it lifts off near 90 km/h of wind `[CALC]`.
3. Connect modules 1 and 2 to inputs 1 and 2. Without a generator, modules 3 and 4 go to inputs 3 and 4.
4. With a generator, modules 3 and 4 share input 3 **in parallel**: plus to plus, minus to minus, 6 mm² after the joint. The Y cable must be made for 40 A.
   With two generators, modules 1 and 2 share input 1, modules 3 and 4 input 2.
5. Measure every cable before plugging it in: plus at plus, 30 to 45 V.

## 4. First start

1. The first start needs one solar module **and** the mains.
2. Open the app, select the country, connect Wi-Fi, load the newest firmware.
3. Add the smart meter and choose self-consumption.
4. Set a base load of about 100 W as the timetable. The battery uses it when the smart meter fails.
5. Set the reserve for power cuts to **30 %**. That is enough for about 10 hours at 100 W, ESTIMATE. A full battery lasts about 35 hours, but in winter it is rarely full.
6. Plug the loads that must stay on into the backup socket: refrigerator, router, heating pump, light.
7. Test it: switch off the breaker of the energy socket. The loads on the backup socket must stay on. Repeat it once in winter with the battery at its reserve (test J9).
8. Register the system in the Marktstammdatenregister within one month.

**Stage 1 is ready and works without a person.**

# Stage 2: magnet generator, only with a stream

Start only when tests J1 to J4 and J12 are passed and the water authority has agreed. Build the generator with `14-Assembly-Guide/generator-assembly.md`.

## 5. Place and pipe

1. Measure the static drop: the height from the water surface at the intake to the nozzle. **11 m is the maximum.** On a longer slope take the water 11 m above the generator.
2. Choose the winding for this drop from the table in `03-Engineering/anker-system.md`. It cannot be changed later.
3. Install in this order: intake with screen, 63 mm pipe, tee. Then for each nozzle: 1 inch hand valve, motorized valve, hose, nozzle. 100 W need nozzles of 10.5 mm and the wide buckets.
4. Put the generator under a small roof. Its housing is not weatherproof.
5. The motorized valves need water above +2 °C. Before hard frost shut the intake and empty the pipe.

## 6. Connection box

1. Screw the 3 mm aluminum sheet to the inside of a side wall of the steel cabinet, with thermal paste and sealing washers. Screw the trip resistor R2 to one end, the thyristor Q2 to the other end and the bridge D1 between them. Use an insulating pad if a part has a live back. Keep the outside of this wall free, at least 10 cm from anything that burns: after a trip R2 can give off 60 W. All other parts sit on the mounting plate. Picture 14 shows everything next to each other only for a clear view.
2. Wire the box as drawn. The netlist `06-Electronics/anker/anker-netlist.csv` names every connection.
3. Set the trip board before the generator is connected. **Q1 is open and the Anker unplugged.** Feed the box from a laboratory supply with a current limit of 0.5 A, raise the voltage slowly and turn RV1 until the thyristor fires at 57.5 V. Switch the supply off after every firing, otherwise the thyristor stays on. Repeat three times, 57.0 to 58.0 V is good.
4. Check the voltage divider with the same supply: with 12 V, 32 V and 50 V at the box a multimeter at terminal I7 must show 1.52 V, 4.05 V and 6.33 V, each ±0.1 V.
5. Fit the damper (C6, R9) and the surge arrester SA1 in a small box right at the Anker. Solar plugs do not fit 10 mm² cable, so the box gets short 6 mm² ends.
6. The electrician connects the steel cabinet, its door and its mounting plate to the earth rod at the generator. Plus and minus stay insulated from earth and from the cabinet.
7. Cable to the house: 4 mm² up to 10 m, 10 mm² up to 50 m, plus 4 x 1.5 mm² for the 24 V supply and the lamp.
8. The minus output of the 24 V supply is connected to the minus of the box. Without this wire the controller measures nothing.
9. **Buffer battery:** its two wires go only to the terminals BAT+ and BAT- of the supply, with a fuse. Never connect the minus of the battery to the minus of the box: that would bypass the charge control and the protection against deep discharge.
10. Check that the supply gives 27.6 V and leave its trimmer alone. The controller allows 28.8 V at most.

## 7. Controller of the water valves

The 24 V supply with its buffer battery and the lamp are in the house. The supply is plugged into the backup socket of the Anker. The push button S1 is at the box.

**Settings of the Siemens LOGO!:** number of analog inputs = 4 (the default is 2). Mark counter and timers as retentive, so that they survive a loss of the 24 V.

| Terminal | Signal | Gain | Shown value |
|---|---|---:|---|
| I7 (AI1) | voltage of the box | 0.79 | 320 = 32.0 V |
| I8 (AI2), I1 (AI3) | coil sensors | 1.00 | 420 = 4.20 V = about 62 °C |
| I3 | push button S1 | | |
| Q1 | both water valves | | |
| Q2 | lamp, on = all is well | | |

**Rules.** The lamp is on when all is well. **A dark lamp means: look for the fault.** So it also shows a loss of the 24 V.

| No. | Condition | Action |
|---|---|---|
| 1 | no pause, no lock | valves open, lamp on |
| 2 | more than 32 V for 5 minutes: the Anker takes no power | pause of 60 minutes |
| 3 | less than 12 V for 1 minute while the valves are open: no water, trip board fired, short circuit | one failure more, pause of 60 minutes; from the 3rd failure on 24 hours |
| 4 | a coil sensor above 4.2 V: coil too hot | pause of 60 minutes |
| 5 | 12 to 32 V for 10 minutes while the valves are open: normal work | failures = 0 |
| 6 | 10 failures, that is after about 7 days | lock, valves stay closed |
| 7 | a coil sensor below 0.2 V for 1 hour while the valves are open: wire broken | lamp dark; both sensors: valves closed until the button is pressed |
| 8 | button pressed (only the press counts, not a button that stays closed) | failures, heat stops and sensor faults = 0, lock and pause end, rule 3 is off for 30 minutes |
| 9 | 3 or more failures, or 3 stops by rule 4 with less than 24 hours between them, or no normal work for 48 hours | lamp dark |
| 10 | more than 12 V for 5 minutes while the valves are closed: a valve does not close | lamp dark until the button is pressed |

| Function blocks | Setting |
|---|---|
| 6 analog threshold triggers, Off value = On value | AI1: 320 and 120; AI2 and AI3: 420 and 20 each. "Below" is the inverted output |
| 1 AND with edge evaluation | behind I3, for rule 8 |
| 7 on-delays | 5 min (rule 2), 1 min (3), 10 min (5), 1 h for each sensor (7), 48 h (9), 5 min (10) |
| 4 off-delays | pause 60 min, pause 24 h, button 30 min, 24 h for the count of rule 4 |
| 3 up counters | failures with On = 3, failures with On = 10, heat stops with On = 3 |
| 3 latching relays | one for each sensor (rule 7), one for rule 10; set by the on-delay, reset by the button |

- Rule 3 starts both pauses; the pause of 24 hours counts only while there are 3 or more failures.
- `06-Electronics/anker/controller_check.py` holds these rules as a program and tests them in 20 cases, for example no water for 20 days, a blown fuse, a broken sensor and a button that sticks `[SIM]`. Your LOGO! program must behave in the same way. Nobody has written it yet.
- The 10 V regulator of the sensors has a tolerance. Measure it and set rule 4 to 0.42 times this voltage.
- Test rule 4 with resistors in place of a sensor: 20 kohm must close the valves, 27 kohm must not.
- The lamp also goes dark when the battery stays full for two days, for example on holiday. That is no fault.

## 8. First connection of the generator

1. If modules 3 and 4 are on inputs 3 and 4: cover them and move both to input 3 with the Y cable.
2. Q1 open, cable to the Anker unplugged. Do test J6 without water: trip board and box.
3. Press the button S1. For 30 minutes the controller now accepts a slow wheel. Let a little water run with a hand valve and do test J5: polarity and voltage. Press the button again when you need more time.
4. Shut the water. Wait until the wheel stands still and the box shows less than 5 V.
5. Plug the cable into input 4, close Q1.
6. Press the button, open the water slowly. The app must show power within a few minutes.
7. Do tests J7 and J8 before you leave it alone.
8. **Label.** Fix a permanent, waterproof label to the generator and to the connection box where it can be read from outside. The [license](../LICENSE) requires it: "Magnet Engine, designed by Artem Semenov, https://github.com/artemsemdev/magnet-engine". If somebody else gets the machine, add: "Built by [your name and address], not by Artem Semenov".

**After every stop by hand, after frost and when the lamp is dark:** remove the cause, open the hand valves, press the button S1.

**Stop it:** shut the water first. Then open Q1.

# Every year

- Look at the lamp now and then: on means all is well. Look at the energy in the app once a month. Generator input at 0 W while water runs: shut the water and look for the fault.
- Clean the water intake, more often in autumn.
- Measure the three voltages between the generator wires: equal within 3 %.
- **Unplug the 24 V supply and its buffer battery while the water runs: both valves must close within 10 seconds.**
- Shut the water. Open Q1 and fire the trip board once with the laboratory supply, as in section 6.
- Pull and push the plugs once, look for brown spots.
- Listen to the bearings of the generator.
