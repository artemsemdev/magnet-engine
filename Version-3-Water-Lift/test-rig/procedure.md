# Procedure: check the rig, then measure

Two people, about one day for the three wheels (ESTIMATE). One reads, one writes. **None of this has been done yet.** If a step does not work as written, please note it.

## Safety

- **Electricity and water.** Pumps only on a 30 mA residual current device. Sockets, plugs and the kitchen scale stay on the dry side. Pull the plugs before you reach into the tub.
- **Nobody reaches in while the wheel turns.** To move the magnets, switch the pumps off and wait until the shaft stands.
- **Guard on.** The disc is 200 mm wide and turns up to about 1,250 times a minute without load. The mesh guard covers disc and magnets.
- **The magnets pinch.** The two holders pull each other with about 130 N. Always put the spacer bar in first. Keep away with a pacemaker or another implant.
- **2 m of water push the pipe off the nozzle with 87 N.** Tighten the pipe clamps before the pumps start.
- **Eye protection** at the first run of every wheel. Stand beside the wheel, not in front of it.
- **The disc gets warm:** 21 K above the air after 2 minutes with wheel C, 54 K after 10 minutes. Use the fan, keep runs below 3 minutes.

## Checks before the first measurement

| No. | Check | Good when |
|---|---|---|
| R1 | **Shaft.** Turn it by hand without a wheel | Runs freely, nothing rubs, spirit level shows level |
| R2 | **Kitchen scale.** Put 1 kg on top of the wooden post | 997 to 1,003 g |
| R3 | **Lever.** Arm level, set the scale to zero, hang 500 g on the lever bolt | 497 to 503 g more |
| R4 | **Magnets and scale.** Shaft at rest: slide the magnets from one end of the slot to the other | The scale stays within 3 g. If not: move it farther from the magnets, or use a scale without a steel top |
| R5 | **Friction.** Wind a thread around the brake disc, magnets pulled out, hang small weights on it until it turns | 10 to 30 g. More: loosen the collars a little, check the bearings. Write the value down |
| R6 | **Tachometer.** Point it at a lamp on the mains, if it can read one | 6,000 per minute at 50 Hz |
| R7 | **Water, without a wheel.** Pumps on for 10 minutes | No leak, water runs over at the top the whole time, no bubbles in the clear tube |
| R8 | **Zero of the clear tube.** Shaft height carried over with a hose level | Within 2 mm |

## Set up a wheel

1. Slide the wheel onto the shaft, at the distance from the board that [sheet 3](drawings/3_shaft_and_brake.pdf) gives. Tighten the clamp.
2. **A and B:** mount the housing with feeler strips between wheel and housing, 1.0 mm for A, 0.5 mm for B. Tighten the nuts, pull the strips out. **C:** clamp the nozzle so that the aiming gauge lies flat on the front edges of the blades.
3. Turn the wheel ten times by hand. It must not touch anything.
4. Connect the measuring pipe. Tighten the clamps. Connect the clear tube.
5. Put the kitchen scale on the correct side. Seen from behind: right for A and B, left for C.
6. Hang a small weight of about 200 g on the lever, on the side of the scale, so that the bolt always touches the post. Level the arm with the bolt. Set the scale to zero.

## Measure

**One reading** takes about three minutes:

1. Pumps off, shaft at rest. Slide the magnets to the next position, tighten both nuts, guard on. Scale to zero.
2. Pumps on. Wait one minute until the water in the tube stands still. Water must run over at the top.
3. Write down in [readings.csv](readings.csv): water level in the tube in mm above the shaft, kitchen scale in g, speed.
4. At every second reading catch the water: turn the outlet to the weighing tub, start the clock, stop at about 60 kg. That is 14 to 20 seconds. Write down weight and time.
5. Pumps off. The scale must return to zero, ±3 g. If not, repeat the reading.

**Eight readings for every wheel**, from weak to strong braking:

| Reading | Magnets | Wheel turns about | Weigh the water |
|---|---|---|---|
| 1 | pulled out, `free` in the column *kind* | twice as fast as at its best speed | yes |
| 2 to 7 | step by step toward the shaft, `load` | from 1.4 to 0.6 times its best speed | at 2, 4 and 6 |
| 8 | the position of the best reading again | the same as before | yes |

Best speeds to expect: A 407 to 462, B 586, C 336 rpm. Readings 8 and the best one before must agree within 3 %. If not, something has moved.

If the brake cannot slow wheel C down to 200 rpm, leave that point out. The best point lies far above it.

**Order:** A, B, C, and then the best point of A once more. If A gives the same value at the end of the day, the rig has not changed.

## Evaluate

```
python3 evaluate.py readings.csv
```

You get a table for every wheel, the best point, the decision by the rules of the [README](README.md), and a picture if matplotlib is installed. `python3 evaluate.py --selftest` checks the script itself with invented readings.

How the numbers are made:

- **Head** = water level in the tube + speed head of the water in the pipe. For C add 0.09 m, because its nozzle lies lower than the shaft.
- **Torque** = scale reading in kg x 9.81 x 0.110 m.
- **Efficiency** = shaft power / (9.81 x head x water in L/s).
- Everything is converted to exactly 2.00 m, so that the wheels can be compared.

## If the result is strange

| What you see | Likely reason |
|---|---|
| Efficiency above 85 % | Error in the readings. Check the lever, the zero of the tube and the weighing |
| A gives neither 3.4 nor 3.0 L/s | Air in the pipe, dirt in the slot, or our copy of the nozzle is wrong. Measure the slot: 11.5 mm |
| Tube rises and falls | Not enough water runs over at the top. Clean the pumps, shorten the hoses |
| Scale trembles by more than 20 g | Wheel or disc out of balance, or the bolt slips on the post |
| B far below 45 % | A rough channel costs most: in the model a nozzle that turns only 71 % of the head into speed gives 53 %, not 72 %. Feel for steps, sand it, set the gap of 0.5 mm again and repeat before you drop it |
| C throws water to the front | Probably the nozzle is not aimed well. Use the gauge again |

## Share the result

Send the filled table, three photos and the measured size of the nozzle openings as an [issue](https://github.com/artemsemdev/magnet-engine/issues). A bad result is worth as much as a good one: it saves the next person from building the wrong wheel.
