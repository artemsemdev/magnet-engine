# Concept: the low-drop machine

The machine this study recommends: the magnet generator of version 1, driven by a printed water wheel through a toothed belt. For streams that already fall 1.5 to 4 m, for example at an old mill weir, a pond outlet or a step in a ditch.

> [!IMPORTANT]
> **First sizes only.** This machine has no CAD model, no strength check and no print files yet. Do not build from this page. Next step: tests L1 and L2 below. The [test rig for L2](test-rig/README.md) is ready to print and build.

![The low-drop machine](images/low_drop_machine.png)

## How it works

1. Water runs through a screen into a pipe of 200 mm.
2. A flat nozzle as wide as the wheel leads it onto the blades. The gap is 14 mm. The water crosses the wheel twice, on the way in and on the way out.
3. The wheel has 18 blades, is 200 mm across and turns slowly, 180 to 308 times a minute. A toothed belt brings the generator to 865.
4. **The generator is the one of version 1, without any change:** the same 32 magnets, 12 coils, windings and connection box. It stands in the dry, above the water.
5. The electricity goes into a solar input of the Anker battery.
6. A flap falls shut when the power fails, a coil gets too hot, or the protection in the box fires. It must close within 15 minutes after that, because a short circuit does not stop the wheel.

## What may still change

We calculated [six recent innovations](innovations/README.md) for this machine. This is what they mean for it:

| Part | Change | State |
|---|---|---|
| Rectifier | Six Schottky diodes MBR20L100CT in place of the silicon bridge: 2.5 W more, almost the same price | **Adopted** |
| Nozzle | 45 mm wide and wrapped around a quarter of the wheel, 24 blades, in place of the 14 mm slot: perhaps 12 to 15 L/s at 2 m | Waits for test L2 |
| Wheel | Turgo wheel with two jets of 36 mm: perhaps 10 to 11 L/s at 2 m | Waits for test L2 |
| Winding for 40 V, circuit boards, Halbach magnets | | Rejected |

The sizes below are those of the base machine. They are the careful starting point, not the final wheel.

## Why these sizes

| Choice | Reason |
|---|---|
| Wheel of 200 mm, not 80 mm on the generator shaft | The water sheet must be about 7 % of the wheel, as in the wheel that others measured. At 80 mm that is a gap of 5.6 mm, which clogs, and a wheel 400 mm wide |
| Toothed belt | The large wheel turns too slowly for the generator. The belt loses about 5 % (ESTIMATE) |
| Generator unchanged | One generator for all places. Only a belt pulley changes with the drop |

## Sizes for 100 W into the battery `[CALC]`

| Drop | Water | Wheel width | Wheel speed | Belt | Torque at the wheel |
|---:|---:|---:|---:|---:|---:|
| 1.5 m | 21 to 26 L/s | 315 to 397 mm | 180 rpm | 1 : 4.8 | 6.6 Nm |
| 2 m | 15 to 19 L/s | 192 to 243 mm | 212 rpm | 1 : 4.1 | 5.6 Nm |
| 2.5 m | 12 to 15 L/s | 133 to 168 mm | 239 rpm | 1 : 3.6 | 4.9 Nm |
| 3 m | 10 to 12 L/s | 99 to 125 mm | 264 rpm | 1 : 3.3 | 4.5 Nm |
| 4 m | 7 to 9 L/s | 62 to 79 mm | 308 rpm | 1 : 2.8 | 3.8 Nm |

- **First number:** the wheel reaches 50 %, an ESTIMATE we hope for. **Second number:** it is only as good as the printed wheel that others have measured, 39.6 %. Plan with the second one.
- **Less water:** a narrower wheel gives 70 W from 13 L/s or 40 W from 8 L/s at 2 m. The house then gains 355 or 197 kWh a year in place of 506.
- **Coils:** 57 °C on a day with 35 °C, the limit is 65 °C.
- **When the battery takes no power** the wheel runs up to twice as fast. The voltage then reaches 52.8 V in the worst case, the input allows 60 V. The generator reaches 1,730 rpm, the magnets allow 1,814. The factor of two comes from the torque line of the measured wheel; test L2 has to confirm it for ours.
- **Below 1.5 m** the wheel gets too wide and needs too much water.

## Parts

The generator with its box is the sum of version 1. Everything else is an ESTIMATE.

| | EUR |
|---|---:|
| Generator, connection box and delivery from version 1, without its water drive and its two motor valves | 1,515 |
| Inlet box and screen | 150 |
| Plastic pipe 200 mm, 6 m | 110 |
| ASA filament for wheel, nozzle and housing, 5 kg | 125 |
| Stainless shaft, two bearings, seals | 90 |
| Toothed belt and two pulleys | 80 |
| Flap with holding magnet | 90 |
| Bolts, paint, sealing | 45 |
| **Together** | **about 2,200** |

The house gains 506 kWh a year. The parts pay back after 17 years, with 40 EUR a year for spare parts.

## What must be tested, in this order

| Test | Question | Stop if |
|---|---|---|
| L1 | How large is the drop, and how much water is there in a dry month? Measuring weir, once a month | less than 1.5 m, or less than 8 L/s may be taken at 2 m |
| L2 | Three small printed wheels on one rig at 2 m, with two pumps and a magnetic brake: efficiency, best speed, free-running speed. **A:** copy of the measured wheel, 100 mm. **B:** the same size with the new nozzle. **C:** Turgo wheel with one 30 mm jet. [Print files, drawings, parts list and procedure](test-rig/README.md). About 860 EUR if you buy everything, about 480 EUR with borrowed pumps, tubs and scales, ESTIMATE | B below 45 %, C below 54 %. No wheel may run free more than 2.1 times as fast as at its best speed |
| L2b | One silicon and one Schottky diode at 5 A from a bench supply, both warm: voltage | less than 0.1 V of difference |
| L3 | Turn the generator with a drill at 865 and 1,730 rpm: voltage, power, coil temperature. Same as the generator tests of version 1 | more than 57 V at 1,730 rpm |
| L4 | Does the generator run well lying on its side, with the belt pulling at its shaft with 100 N and more? Bearings and air gap after 100 hours | the air gap changes |
| L5 | Does the flap close by itself in 5 seconds with full water and leaves in it? | it jams |
| L6 | Does the Anker accept about 20 V from the generator? Same as test J2 of version 1 | it does not start |

## Before you build

- **Permit first.** Taking water, damming and hydropower need a permit in Germany (WHG, sections 8, 9, 33 to 35). Fish must be able to pass and enough water must stay in the stream. Ask the lower water authority before you buy anything.
- **Never build a new weir for this.** Authorities allow new hydropower on free-flowing streams only in exceptional cases.
- **Water, belt and magnets.** The safety rules of [version 1](../Magnetic-Generator/README.md) apply: crushing magnets, turning parts, no hands near the inlet. The belt needs a cover.
