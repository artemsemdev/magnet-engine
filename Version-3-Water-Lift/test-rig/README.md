# Test rig: which wheel needs the least water?

Three small printed wheels, one shaft, one brake, one pump circuit. The rig answers the question that no calculation could settle in [step 8 of the research](../innovations/README.md): how good are home-printed wheels at a drop of 2 m?

> [!IMPORTANT]
> **Ready to print and build, but nobody has built it yet.** Shape and fit were checked in the model `[CALC]`, the expected readings were calculated `[SIM]`. Nothing has been printed or measured.

> [!TIP]
> **Look for the stream first (test L1).** The rig is only worth its money if you have a place with 1.5 to 4 m of drop, or if you want to help others who have one. Measuring a stream costs almost nothing.

![Wheel C with nozzle and magnetic brake](images/head_c.png)

## The question behind each wheel

| Wheel | What it is | What it tells us | Decision |
|---|---|---|---|
| **A** | Copy of the only printed cross-flow wheel with a good published test | Is our rig right? Is the published value of 39.6 % true, or 31 %? | The yardstick, no stop |
| **B** | Same size, thick water sheet wrapped around a quarter of the wheel | Is the narrow slot of A the weak point? | Below 45 %: drop it. 55 % or more: into the design. Between: take the shape, plan with the measured value |
| **C** | Turgo wheel with one round jet of 30 mm | Does a printed wheel with a thick jet work at 2 m? | Below 54 %: drop it |

No wheel may turn more than 2.1 times as fast without load as at its best speed. Otherwise the generator gives too much voltage when the battery is full.

These rules were fixed before the test. That way nobody can bend them to fit the result.

**Why it matters:** a machine for 100 W at 2 m needs 19 L/s with wheel A. With B it could be 12 to 15, with C 10 to 11. That decides which streams can be used at all.

## How it works

![The whole stand](drawings/1_stand.png)

1. Two dirty-water pumps lift the water into an open pipe that overflows 2.04 m above the shaft. So the drop stays the same, whatever the pumps do.
2. The water runs through nozzle and wheel into a box, and from there back into the tub.
3. Magnets brake an aluminum disc on the shaft without touching it. A lever of exactly 110 mm passes the torque on to a kitchen scale.
4. You read five things: water level in a clear tube, kitchen scale, speed, and the weight of the water caught in a counted time.
5. [evaluate.py](evaluate.py) turns the readings into efficiencies and applies the rules above.

## What the instruments should show

At 2.00 m of head `[SIM]`. Script: [expected.py](expected.py), all values: [expected.json](expected.json)

| | A, if 39.6 % is true | A, if it is 31 % | B, cautious to hoped | C, cautious to hoped |
|---|---:|---:|---:|---:|
| Water | 3.42 L/s | 3.02 L/s | 3.30 L/s | 4.30 L/s |
| Best speed | 462 rpm | 407 rpm | 586 rpm | 336 rpm |
| Kitchen scale | 509 g | 396 g | 450 to 577 g | 1,436 to 1,690 g |
| Shaft power | 27 W | 18 W | 30 to 38 W | 55 to 64 W |
| Efficiency | 39.6 % | 30.8 % | 46 to 59 % | 65 to 76 % |

A [flow simulation](../simulation/README.md) could not replace this test: for wheel A it gives about 18 % too much torque. It left two hints: sand the walls well, and check early whether wheel B really passes 3.30 L/s.

**Wheel A gives its first answer after ten minutes.** The water alone shows which reading of the old test is right: 3.4 or 3.0 L/s. The brake is not even needed for that.

All reading errors together are about 1.2 % of the value, for example 50 ±0.6 %. The differences between the wheels are much larger.

## What we changed against the first plan, and why

| First plan | Now | Reason |
|---|---|---|
| Brake with a cord on a drum | Magnets and an aluminum disc | Up to 64 W of friction would soften a printed drum. The magnets touch nothing and do not wear. They are the same 25 x 7 mm magnets as in the generator |
| 8 magnets | 12 magnets | With 8 the brake was too weak for wheel C at low speed, 0.8 times what is needed. With 12 it is 1.3 times |
| Turgo wheel for a 32 mm jet, 192 mm pitch circle | 30 mm, 180 mm | The outer ring must fit on a printer bed of 256 mm. The shape is the same |
| Slot of wheel A 8.5 mm | 11.5 mm | 8.5 mm was the value with which our model matched the measured water. The published drawing shows 11.5 mm, and A must be a true copy |
| About 300 EUR | About 860 EUR if you buy everything | The first number had no parts list behind it |

## What it costs

[Parts list](parts-list.csv) with 37 lines. All prices are an ESTIMATE, except the magnets.

| | EUR |
|---|---:|
| Pumps, hoses, pipes, tubs | 430 |
| Timber, board, brackets | 136 |
| Shaft, bearings, brake | 97 |
| 4 kg of PETG, glue, varnish | 100 |
| Scales, tachometer, safety switch | 100 |
| **Everything new** | **about 860** |
| **If pumps, tubs, scales and timber are already there** | **about 480** |

Borrow the pumps if you can. You need them for a day or two.

## Build it

| Step | What you need |
|---|---|
| 1. Print | [Print files and settings](print/README.md): 40 pieces, 3.3 kg, about 89 hours (ESTIMATE). Print the three trial pieces first |
| 2. Stand | [Sheet 1, the whole stand](drawings/1_stand.pdf) and [sheet 2, holes in the board](drawings/2_board.pdf) |
| 3. Shaft and brake | [Sheet 3](drawings/3_shaft_and_brake.pdf) |
| 4. Wheels and nozzles | [Sheet 4](drawings/4_wheels.pdf) |
| 5. Check and measure | [Procedure](procedure.md), with the safety rules |

**Short on money or time?** Print the common parts and wheels A and B first. They share housing holes and water circuit. Add C later.

![The magnetic brake from behind](images/brake.png)

## How sure are we?

| Statement | How sure |
|---|---|
| All parts fit together, nothing touches in 10 positions of the wheel | Checked in the model: [verification.json](cad/verification.json) |
| The brake is strong enough | Likely. 1.3 times what C needs at its slowest point with a disc of EN AW-6082. With EN AW-5754 only 0.9 times: then leave out the slowest point |
| Wheel A is a true copy | Mostly. We traced the published drawing, about 0.5 mm accurate. The width of the inlet cone is not published, we assumed a straight widening |
| The small wheels tell us about the large one | Partly. B should read about 4 points lower than at full size, C about 2 points lower because its shaft lies flat `[SIM]`. The evaluation takes both into account when it calculates the water for 100 W |
| Bearing friction | Not corrected. The two bearings in the block cost up to 2 points at wheel A. This makes the results a little too low |

## Files

| Folder or file | What is in it |
|---|---|
| [drawings](drawings) | Four sheets, A3, as PDF and picture |
| [print](print/README.md) | STL and 3MF files, settings |
| [cad](cad) | The model: [sizes and parts](cad/rig_parts.py), [STEP files](cad/step), checks, one [3D file](cad/test_rig.glb) with all three set-ups |
| [procedure.md](procedure.md) | Checks and measurements, step by step |
| [readings.csv](readings.csv) | Empty table for your readings |
| [evaluate.py](evaluate.py) | Turns readings into a decision. Needs only Python |
| [expected.py](expected.py) | Calculates what the instruments should show, and whether pumps, brake and shaft are strong enough |

After a change of sizes run `build_rig.py`, `verify_rig.py`, `pictures.py` and `drawings.py` in [cad](cad), about 50 seconds together.
