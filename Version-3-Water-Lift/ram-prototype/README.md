# The ram module: ready to build

A hydraulic ram lets a lot of water fall a little and presses a little of it up hard. No electricity, seven moving discs. The pressed water turns the unchanged magnet generator of [version 1](../../Magnetic-Generator/README.md), which charges the battery of the house.

This folder holds a complete design of one module, made for home building: concrete, plastic pipe, three steel plates, printed valve guides. **A magnet starts it again by itself when it has stopped.**

> [!IMPORTANT]
> **Ready to build, but nobody has built it yet.** Everything here was calculated `[CALC]` or simulated `[SIM]`. Build **one** module, measure it, and only then buy parts for more.

![The module](images/module.png)

## The answer in short

| One module `[SIM]` | Takes from the stream | Presses up, at 0.96 bar | Into the battery | Everything together |
|---|---:|---:|---:|---:|
| 2 m of drop | 5.7 L/s | 0.62 L/s | 31 W (28 to 34) | 2,158 EUR |
| 3 m | 6.2 L/s | 1.14 L/s | 59 W (54 to 65) | 2,335 EUR |
| 4 m | 6.1 L/s | 1.74 L/s | **87 W (77 to 95)** | 2,401 EUR |

- **Parts for one module: 1,059 EUR** at 2 m of drop. Of these, 287 EUR are prices from shop pages, the rest is an ESTIMATE. The last column adds generator, box, intake and pipes. From 3 m on the drive pipe is longer and the starter needs more magnets, 88 to 154 EUR more.
- **A wheel makes cheaper electricity.** With the same water a small wheel costs less for every kWh, at every place we tried. But with 6 L/s and 3 to 4 m of drop the ram gets 12 to 23 % more watts than the wheel of step 7.
- **It needs a stream** of 6 to 6.5 L/s, day and night. It cannot run in a circle and feed itself. [We simulated that too](research.md#step-7-can-it-run-in-a-closed-loop)

## When does it make sense?

![Ram and wheel with the same water](proof/e6_money.png)

| Your stream | Best choice |
|---|---|
| About 6 L/s, 3 to 4 m of drop, and the generator has to stand dry or away from the stream | **This ram, one module** |
| The same, but every euro counts | [Wheel of step 7](../concept.md), built narrower |
| The same, but every watt counts | A slow wheel filled from above: 93 to 104 W on paper. But it would be about as tall as the drop, and nobody has designed it |
| 12 L/s and more, 2 to 4 m | The wheel of step 7 |
| 6 to 12 L/s, 2 m | A slow wheel filled from above, [still untested](studies/ram_and_wheel.md) |
| No stream | Solar modules. Neither ram nor wheel |

**Payback of the ram** `[SIM]`: 18 years with two modules at 4 m, 24 with one, 50 with three modules at 2 m. One module at 2 m alone never pays back. There it is only the test.

Other reasons for the ram: a hose is enough between stream and generator, you can start with one module and add more, and no wheel turns in dirty water. If one module breaks, shut its flap soon: with a disc stuck open it takes 7.5 L/s and leaves too little for the others.

## How it works

![Section and view from above](drawings/2_module.png)

1. Four waste valves hang open. Water runs down the pipe and out through the lid, faster and faster.
2. At about 1.9 m/s it slams the valves shut, one after the other.
3. The water in the pipe cannot stop at once. Its push opens three delivery valves and presses half a liter into the air vessel.
4. The pressure drops, the valves fall open, and it starts again: 73 times a minute, day and night.

**Magnets do two jobs.** The knobs of valves 2, 3 and 4 set how long a valve stays open: turn them, and the module takes 4.8 to 5.7 L/s. The starter magnet pushes valve 1 open when the ram stands still. It also makes this valve shut last. So the four discs never hit at the same instant, and the highest pressure is 2.0 in place of 3.2 bar.

![Waste valves with the starter magnet](images/waste_valves.png)

## How we got there

![The path to our ram](images/research_path.png)

The [research path](research.md) shows every hypothesis, every experiment, the formulas, and sixteen mistakes that we made on the way. Two parts are the most useful: [each weak point, its solution, and how we checked it](research.md#step-9-solving-the-open-problems-one-by-one), and [the 20 objections of an independent check](research.md#step-10-what-does-a-hostile-check-find).

## Build it

| Step | Open |
|---|---|
| 1. Look for the place | [Sheet 1](drawings/1_site.pdf): drop, water, ditch |
| 2. Buy | [Parts list](parts-list.csv), 38 lines |
| 3. Print | [Print files and settings](print/README.md): 22 pieces, 1.8 kg, 48 h (ESTIMATE) |
| 4. Order the plates | [lid.dxf](drawings/lid.dxf), [delivery_plate.dxf](drawings/delivery_plate.dxf), [top_plate.dxf](drawings/top_plate.dxf), [sheet 4](drawings/4_plates.pdf) |
| 5. Cast and assemble | [Assembly guide](build.md) with sheets [2](drawings/2_module.pdf), [3](drawings/3_form.pdf), [5](drawings/5_valves.pdf), [6](drawings/6_templates.pdf) and [7](drawings/7_starter.pdf) |
| 6. Test | [Test procedure](procedure.md), with the values you should see and the rules when to stop |

## From one module to the house

1. **One module, no generator.** Measure it with a tap, a pressure sensor and a bucket. This costs about 1,230 EUR with pond, screen and pipes, and decides everything.
2. **Generator.** Take version 1 with the [simple box](studies/cheaper.md). Behind a ram the motor valves are not needed, and they would even harm it. Nozzles `[CALC]`: one of 7.8 mm at 2 m, two of 7.5 mm at 3 m, two of 9.2 mm at 4 m.
3. **One safety valve on every module, set to 1.3 bar.** It does two jobs. When a nozzle is blocked, it protects the concrete from cracking, and the battery from more than 60 V. No tap in front of it.
4. **More modules.** Each has its own pipe and block. They share the screen above and the hose to the generator.
5. **A motor for low water,** about 110 EUR. If the pond runs dry, all valves hang open and only a hand gets the ram going again. A small motor can do this and also stop the ram. It is worked out in the [autopilot study](studies/autopilot.md), but not drawn yet.

## Before you build

- **Permit.** Taking water and building a dam need one, in Germany and in most other countries.
- **Patent.** The US patent [12,152,559](https://patents.google.com/patent/US12152559B2/en) describes several rams that feed a turbine. Have it checked before you sell machines or build several modules in the USA. This is not legal advice.
- **Noise.** It knocks 73 times a minute. Do not put it under a bedroom window.
- **Magnets.** The two sets of the starter are strong. Not for people with a pacemaker.
- **Heat and frost.** The cover over the lid keeps the magnets out of the sun and ice off the rods. [Upkeep](build.md)
- **Not for drinking water.** Paint, rubber and printed parts have no approval for it.

## How sure are we?

| Statement | How sure |
|---|---|
| A ram at 2 m of drop works | Certain. Rams have done this for 200 years |
| 0.62 L/s from 5.7 L/s at 2 m | Likely. Our model hits two measured rams within 5 points of efficiency, but nobody has measured this one |
| All parts fit, nothing touches | Checked in the model in three valve positions: [verification.json](cad/verification.json) |
| Lid, bolts and pipe hold | Likely, 2.1 times what is needed or more: [e4b_strength.json](proof/e4b_strength.json) |
| The valve rods hold | Three of them 1.9 times. **The rod of valve 1 is at its limit,** so it is changed every 6 months together with the rubber: [e4d_valve_hit.json](proof/e4d_valve_hit.json) |
| The concrete holds | Likely, but only 1.1 times. If it cracks, the steel inside carries, 1.8 times |
| The peaks stay below 2.1 bar | **Open. Everything above depends on it.** It is the first test |
| It starts again by itself | Likely, 20 of 20 random cases at every drop, 0 of 20 in the three tests that had to fail. The force of the magnets was calculated in two ways, the motion only with our own ram model. The right gap has to be found by trying |
| The rubber lasts half a year | Open. Other rams: months to three years. A set costs about 2 EUR |
| Printed guides last a year | Open. Keep a spare one |
| Prices | About 1/4 from shop pages, the rest ESTIMATE |

## Files

| Folder or file | What is in it |
|---|---|
| [research.md](research.md) | Hypotheses, experiments, results, mistakes, decisions |
| [proof](proof) | Our own experiments as scripts, with their results |
| [studies](studies) | Side studies: [autopilot](studies/autopilot.md), [long life](studies/long_life.md), [cheaper](studies/cheaper.md), [more watts](studies/more_watts.md), [ram and wheel](studies/ram_and_wheel.md), [closed loop](studies/closed_loop.md), [ram without hammer](studies/diaphragm_pump.md) |
| [cad](cad) | The model: [sizes](cad/ram_parts.py), [STEP files](cad/step), [whole module](cad/ram_module.step), [3D file](cad/ram_module.glb) |
| [drawings](drawings) | Seven sheets, A3, and three cutting files |
| [print](print/README.md) | STL and 3MF files |

After a change of sizes run [run_all.sh](run_all.sh), about 6 minutes. It builds the model again and repeats every experiment except the flow simulation.

© 2026 Artem Semenov, [Magnet Engine License](../../LICENSE)
