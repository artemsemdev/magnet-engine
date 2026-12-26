# How we got to this ram: the research path

December 2026. Labels: `[CALC]` formula, `[SIM]` simulation that was run, `[MEASURED]` measured by others, ESTIMATE assumption. **Nothing was built.** Every number comes from a script in [proof](proof) or [studies](studies).

## The question

The generator of version 1 needs water with a pressure of about 9 m. Most streams fall only 2 to 4 m. **Can one ram or several rams close this gap, in a form that you can build at home, and does it pay?**

## The path on one page

| Step | Hypothesis | Test | What came out | Decision |
|---|---|---|---|---|
| 1 | Somebody has already solved it | Search: makers, papers, patents | Good pumps exist, but 10 W is the most anybody reports as electric power | Build our own, copy the proven details |
| 2 | Our ram model can be trusted | Energy, exact theory, second model, two measured rams | Passes all four after one correction | Use it, with a reality factor of 0.88 to 1.04 |
| 3 | Four small valves in a wide chamber beat one large valve | Flow simulation, 24 cases and one in 3D | The water shuts a valve with only about a third of the force we had assumed | Wide chamber, 15 mm stroke |
| 4 | Magnets make the ram better | Magnet field and ram model | They do not save water, but every valve can be tuned by hand | Keep them as tuning knobs |
| 5 | Cheap parts are strong enough | Finite elements, fatigue rules | Four of our first parts would have broken | New pipe, plates, block and valve rods |
| 6 | The ram can also push a wheel | Two models | It works on paper, but a simple slow wheel is better | Not in this machine |
| 7 | It can run in a closed loop | We switched off all losses | 99.3 % at best, never more than 100 % | Impossible |
| 8 | It is cheaper than a wheel | Whole chain up to the kWh of the house | No. But at 6 L/s and 3 to 4 m it gets 12 to 23 % more watts than the small wheel of step 7 | Build one module, measure, decide |
| 9 | Every open problem has a solution | One small task for each problem, every answer checked by a second calculation | Six solved on paper, five need a real test | Starter magnet, new valve rods, simple box |
| 10 | The finished design has no more mistakes | An independent check with one rule: believe no number | 20 objections, all 20 were right | New knob, cup, safety valve and flap, then [build](build.md) and [test](procedure.md) |

## Step 1: who has done this before?

We looked for rams that make electricity, and for the best rams that only pump.

- **As a pump the ram is proven.** At 3 m of drop and 15 m of lift, Delft measured 71 % for one ram, 64 % and 39 % for two others `[MEASURED]`. The Blake maker's table promises 54 % at 2 m of drop and 10 m of lift.
- **As a power source it is not.** Two published attempts gave 0.6 W, and 0.3 to 1.7 % of the energy. A paper of 2022 reports a 10 W wheel behind a device like a ram; we could read only its abstract.
- **What good rams have in common,** and what we copied: a wide valve chamber, thick rubber, an air vessel of at least 20 times the water of one beat, a heavy concrete block, an air sip at every beat.
- **A short stroke is better.** Warwick University measured 58 % with 10 mm, 51 % with 15 mm and 43 % with 20 mm.
- **A warning:** the Swiss maker Sigrist does not allow plastic drive pipes. Plastic is cheaper, but its life under hammering is open. That is why our pipe is a test object.

**Decision:** one ram for all the water would cost over 20,000 GBP. We design a small module that can be repeated.

## Step 2: can we trust the model?

The [ram model](studies/ram_model.py) follows the pressure waves in the pipe and the motion of every single disc `[SIM]`. A simulation proves nothing by itself, so we tried to break it. [e1_model.py](proof/e1_model.py), [e2b_measured_rams.py](proof/e2b_measured_rams.py)

| Check | Model | Truth |
|---|---|---|
| Energy: all water energy must be found again | 68.5 % useful + 31.5 % losses and stored, **0.00 % missing** | 0 % missing |
| Sudden stop of 0.05 m/s, pressure peak = wave speed x speed / g | 1.1199 m | 1.1199 m |
| Time of one swing = 4 x length / wave speed | 0.10922 s | 0.10922 s |
| Second model, written in another way, three settings | 77.6, 68.1, 60.1 % | 74.9, 67.8, 60.9 % |
| Steel ram of 1941, 8 points, nothing fitted | 1.9 points too low to 5.2 too high | `[MEASURED]` |
| Plastic ram of 1993, 7 points, not used for the fit | 4.8 points too low to 4.0 too high | `[MEASURED]` |

**A wrong turn.** We added that a closing disc also pushes water ahead of it. It sounds right, but the closing time became 30 to 60 % too long and the efficiency too high. We do not use it for the water any more. For the strength we calculate both ways and take the worse one.

**Decision:** the model is good enough to design with. All results are multiplied by a random factor of 0.88 to 1.04, the gap to the measured rams.

## Step 3: what happens at the valve?

![Flow through the waste valve](images/flow_at_valve.png)

**Hypothesis:** the water pushes a disc with pressure times area, as every textbook says.

**Test** `[SIM]`: 24 shapes and openings in OpenFOAM, then the whole chamber with four discs in 3D, 439,423 cells. [e2_valve.py](proof/e2_valve.py), [e2c_chamber.py](proof/e2c_chamber.py)

**Result:**

- An open valve feels only 20 to 40 % of that force. Just before it shuts, at 2 mm, 87 % arrive. With this correction the model met the measured closing times.
- In a narrow box the disc blocks the way. A wide box loses 39 % less pressure at the same opening.
- 15 mm of stroke is as good as 25 mm: the jet is squeezed at the hole anyway.
- Our first chamber was not symmetric: the two rear discs felt 40 % more force than the front ones. In the final chamber the difference is 10 %.
- The chamber itself costs nothing extra: 1.69 speed heads together, the four single valves would add up to 2.08.

**Decision:** chamber of 250 mm, holes of 63 mm, discs of 80 mm, stroke of 15 mm.

## Step 4: what do the magnets really do?

**Hypothesis:** a magnet holds firmly and lets go suddenly, so less water is wasted.

**Test** `[SIM]`: force of a ring magnet on a steel washer, [e3_magnet.py](proof/e3_magnet.py), then random cases for each setting in the ram model, [e5_module.py](proof/e5_module.py).

| Smallest gap | Force | Takes | Presses up | Efficiency from the pond |
|---|---:|---:|---:|---:|
| 15 mm | 0.3 N | 4.8 L/s | 0.53 L/s | 54 % |
| 10 mm | 1.0 N | 5.1 L/s | 0.57 L/s | 54 % |
| **7 mm** | 2.4 N | **5.7 L/s** | **0.62 L/s** | 54 % |

The finished module at 2 m of drop, valve 1 with the starter magnet of step 9.

**Result:** the hypothesis was wrong. The magnet does not save water. It turns a fixed machine into one that you can set by hand, but only by 19 %, because the valves of the final design are heavy enough to hang open by themselves.

**What we did not expect.** Four equal valves shut in the same instant, and the pressure jumps to 3.2 bar. If they shut one after the other, it stays at 2.0 bar. That was the reason for gaps that differ by 1 mm. In the finished machine valve 1 always shuts last, because the starter magnet pushes against it. So even somebody who sets all knobs alike gets no more than 2.0 bar.

**Decision:** magnets in the knobs, gaps 1 mm apart, never below 7 mm.

## Step 5: does it hold?

**Loads** `[SIM]`: 9.8 m of steady pressure. Peaks of 1.9 bar in the usual case and 2.0 bar at worst, 38 million times a year.

**Our first parts were not good enough.** This is the most useful result of the whole study:

| First design | What the check found | Now |
|---|---|---|
| Sewer pipe as drive pipe | It is tested to 0.5 bar only | Pressure pipe PVC-U 110 x 6.6, PN 16 |
| Plates of 10 mm, rods M12 | Above the limit for endless life | 15 mm and M16 |
| Block of 68 L | 1.37 MPa of tension for each bar: it would crack | 90 L with a sloped bottom, foam around the pipe and closed steel rings: 0.60 |
| Valve rod M8 alone | 82 MPa at every hit: **it breaks within days** | Tube 14 x 2 around the rod, steel on steel: 10 to 21 MPa |

**The final design** `[CALC]`, worst peak unless told otherwise:

| Part | Load | Limit | Reserve |
|---|---:|---:|---:|
| Rod of valve 1, it takes the hard hit | 20 to 21 MPa | 20.2 MPa | **1.0** |
| Concrete, usual peak / worst peak | 1.11 / 1.19 MPa | 1.28 MPa, ESTIMATE | 1.2 / 1.1 |
| Concrete for a short time, outlet shut, safety valve open | 1.9 MPa | 2.2 MPa | 1.2 |
| Posts and bar of the starter magnet, 4 m of drop | 13 and 35 MPa | 20.2 and 55 MPa | 1.6 |
| Printed magnet cup, two layers, pressure at its nut | 4.8 MPa | 8 MPa, ESTIMATE | 1.7 |
| Reinforcing steel, if the concrete is cracked right through | 40 MPa | 72 MPa | 1.8 |
| Rods of valves 2 to 4 | 10 MPa | 20.2 MPa | 1.9 |
| Lid 15 mm, at the bolts | 47 MPa | 100 MPa, ESTIMATE | 2.1 |
| Lid 15 mm, fatigue | 22 MPa | 50 MPa | 2.2 |
| Rods M12 of the vessel, fatigue, if their nuts come loose | 8.7 MPa | 20.2 MPa | 2.3 |
| Rods M16, fatigue | 8.3 MPa | 20.2 MPa | 2.4 |
| Block against sliding, with stakes | 1,470 N | 3,740 N | 2.5 |
| Drive pipe, plastic, fatigue | 1.8 MPa | 4.8 MPa | 2.6 |
| Air vessel, outlet shut and safety valve stuck | 8.4 MPa | 157 MPa | 19 |

**Where it is thin:** the concrete, and the rod of valve 1. The rod costs 1 EUR and is changed every 6 months together with the rubber. If the outlet is shut and the safety valve sticks as well, the concrete sees 3.4 MPa and cracks. Then the steel rings hold the block together, 113 of 435 MPa. That is why the test begins with a pressure sensor.

The finite element models were checked with cases that have an exact answer: a round plate, 27.53 MPa, exact 27.84, and a thick pipe, 0.1598, exact 0.1597. [e4_lid.py](proof/e4_lid.py), [e4b_strength.py](proof/e4b_strength.py), [e4c_block.py](proof/e4c_block.py), [e4d_valve_hit.py](proof/e4d_valve_hit.py)

**What happens in a fault** `[SIM]`

![What a higher drop does, and what a fault does](proof/e5_module.png)

Only one of these faults still stops the ram: a disc that is stuck open. When all four discs are shut, the starter magnet of step 9 gets it going again.

## Step 6: can the ram push a wheel as well?

An extra question: the ram throws away 89 % of its water. Can that water, or the hammer itself, turn a wheel? [Full study](studies/ram_and_wheel.md)

- **The waste water is empty.** It holds 6 % of the energy: 8 W.
- **The hammer can push a piston and a crank** on paper, 100 W from about 12 L/s. But that means 3,100 N on the piston, 46 million strokes a year and new seals every year. The only published model gave 0.3 to 1.7 %.
- **A plain slow wheel, filled from above, needs only 10 L/s** for 100 W and has no valves at all.

**Decision:** no wheel on the ram. The slow wheel is a separate idea that deserves its own test.

We also designed a [ram without hammer](studies/diaphragm_pump.md), made of two car tires. It is quiet, but it needs as much water and money, and it has more rubber that wears.

## Step 7: can it run in a closed loop?

This is the most tempting idea: the ram lifts the water that drives the ram. So we gave it every chance.

**Test** `[SIM]`: we took the finished module and made its losses smaller and smaller, all together and one by one. If more than 100 % comes back anywhere, the loop works. [e7_closed_loop.py](proof/e7_closed_loop.py)

![Without losses the ram gives back what it got](proof/e7_closed_loop.png)

| Losses left | Comes back |
|---:|---:|
| 100 %, the real module | 65.7 % |
| 50 % | 80.7 % |
| 10 % | 95.5 % |
| 1 % | 99.3 % |

**One run showed 100.5 %.** For a moment that looked like the machine everybody dreams of. We looked for the reason before we believed it. The pipe was already full of moving water when the counting began, 1.6 % of the energy, and this had been counted as profit. Counted properly it was 98.9 %, and a run of three times the length gave the same.

**The same with a real tank** `[CALC]`:

| 1 m³ of water, 2 m high | |
|---|---:|
| Energy in it: 1,000 kg x 9.81 x 2 m / 3,600 | 5.45 Wh |
| The module takes 5.71 L/s and gives 0.62 L/s back: empty after | 197 s |
| Into the battery | 1.7 Wh |
| Power of the generator | 31 W |
| Power of a pump that lifts all the water back | 187 W |

A ram does not make energy. It trades much water with little pressure for little water with much pressure. The energy comes from the stream, and from nowhere else.

An [independent study](studies/closed_loop.md) with other scripts came to the same end. It also checked patents that claim 118 %: the real value is 79 %. And it looked for something that could drive a loop: the heat of a stove could, 67 W for 4,560 EUR. Solar modules do it far cheaper.

**Decision:** rejected. This is a law of nature, not a question of better parts.

## Step 8: what does the house get?

**From the stream to the battery,** one module at 2 m `[SIM]`:

| | L/s | m | W |
|---|---:|---:|---:|
| Stream at the pipe: 9.81 x L/s x m | 5.71 | 1.88 | 105 |
| Behind the ram | 0.62 | 9.8 | 60 |
| At the nozzles of the generator | 0.62 | 9.3 | 57 |
| Into the battery | | | 31 |

0.12 m of the 2 m are lost at screen and inlet, 0.5 m in the hose, both ESTIMATE. A second formula for the generator gives 32 W.

**Same water, same generator, same prices** `[SIM]`: watts, and EUR for each kWh the house gains per year. A small second number is good.

| Stream | Ram | Wheel of step 7 | Slow wheel |
|---|---|---|---|
| 2 m, 6 L/s | 31 W, 12.3 | 32 W, 7.8 | 62 W, 6.6 |
| 2 m, 12 L/s | 64 W, 9.5 | 65 W, 4.3 | 104 W, 4.2 |
| 2 m, 19 L/s | 93 W, 8.7 | 103 W, 2.9 | 104 W, 4.2 |
| **3 m, 6 L/s** | **57 W**, 7.4 | 51 W, 5.0 | 93 W, no price |
| 3 m, 12 L/s | 110 W, 6.2 | 101 W, 2.9 | 104 W, no price |
| **4 m, 6 L/s** | **85 W**, 5.3 | 69 W, 4.0 | 104 W, no price |
| 4 m, 12 L/s | 158 W, 4.6 | 137 W, 2.3 | 104 W, no price |

[e6_money.py](proof/e6_money.py). None of the three machines has been built. The slow wheel is filled from above. For 2 m of drop it has a sketch and a price. For 3 to 4 m it would have to be about as tall as the drop, and nobody has designed it. 104 W is where its generator gets too warm without cooling.

**Result:** the hypothesis was wrong. **The wheel makes the cheaper kWh at every place we tried.** In our first count the ram had won twice. Then the module got stronger parts, from 610 to 1,059 EUR, the wheel was built narrower for little water, and the ram lost its lead.

**What the ram does better:**

- It gets 12 to 23 % more watts than the wheel of step 7 out of 6 L/s at 3 to 4 m of drop. A tall slow wheel could get still more.
- The generator can stand dry and away from the stream. A hose is enough.
- It grows in modules. If one breaks, shut its flap, and the others go on.
- No wheel turns in dirty water.

**Decision:** build one module and measure it. Choose the ram for these four reasons, not for the price.

## Step 9: solving the open problems one by one

After step 8 the design worked on paper, but it had weak points. We cut them into small tasks. For each one somebody searched for a solution, and **we believed no answer before a second calculation of our own agreed**.

| Problem | Solution found | How we checked it | Result |
|---|---|---|---|
| **Valve rod breaks within days** | A tube around the rod takes the hit, two layers of rubber, a longer guide. [Study](studies/long_life.md) | Own model with three masses: [e4d](proof/e4d_valve_hit.py). For one mass it gives 3,747 N, exact 3,747 N | The tube of the study, 12 x 1.5, still had 24 MPa. We took 14 x 2: 10 MPa on three valves, 20 to 21 on valve 1, the limit is 20.2 |
| **Plastic pipe is at its limit** | Thicker pipe, PN 16, with a joint outside the block | Strength table: [e4b](proof/e4b_strength.py) | Reserve 2.6 in place of 1.3 |
| **Second disc model shows 3 bar** | None needed: the peak was a mistake of the calculation | Finer and finer steps: 30, 41, 53 m, it grows without end. With the soft rubber counted: 18.8, 18.7, 18.8 m | The peak does not exist |
| **All discs shut together, 3.2 bar** | Gaps 1 mm apart, and the starter magnet lets valve 1 shut last | Random cases in the ram model: [e5](proof/e5_module.py) | 2.0 bar at worst, even with all knobs alike |
| **All discs shut: the ram stays silent** | Starter magnet on valve 1, no electricity. [Study](studies/autopilot.md) | Force with other mathematics, restart in our own model, and three tests that must fail: [e8](proof/e8_restart.py) | 111 N by both ways. 20 of 20 restarts at every drop. Without magnet, too far away, or with a wrong disc: 0 of 20 |
| **Too expensive** | One nozzle, simple box, cheaper plastic. [Study](studies/cheaper.md) | The whole count again: [e6](proof/e6_money.py) | At 2 m from 23 to 12 EUR for each yearly kWh. But the wheel profits as well |

**The starter magnet** is the part we like best. A ring magnet with a smaller disc inside, poles the other way round, stands on valve 1. The same set hangs above it. Shut, they push with 111 N against the 99 N of the water. Open, only 5 N are left. The price for it: valve 1 opens a little longer, and at 2 m the ram takes 5.7 L/s in place of 5.3 for the same result. [Sheet 7](drawings/7_starter.pdf)

| Drop | Layers of magnets, air gap | Magnets push / water holds | Restarts `[SIM]` | Presses up |
|---:|---|---:|---:|---:|
| 1.5 m | 1, 5.7 mm | 82 / 74 N | 20 of 20 | 0.35 L/s |
| 2 m | 1, 4.5 mm | 111 / 99 N | 20 of 20 | 0.62 L/s |
| 2.5 m | 1, 3.6 mm | 140 / 123 N | 20 of 20 | 0.90 L/s |
| 3 m | 2, 4.8 mm | 167 / 148 N | 20 of 20 | 1.14 L/s |
| 4 m | 2, 3.6 mm | 223 / 197 N | 20 of 20 | 1.74 L/s |

It also starts with a gap that is 0.5 mm wrong, with a pond 15 % lower and with an air vessel that is almost empty, 20 of 20 each time.

**What the magnet cannot cure:** a pond that ran dry. Then all valves hang open and the water runs through. A small motor that lifts them is worked out in the [study](studies/autopilot.md), about 110 EUR more. It is not in the drawings yet.

**Ideas that we checked and dropped:**

| Idea | Why not |
|---|---|
| Steel rods that squeeze the concrete block | They only move the tension, up to 1.9 MPa at another place |
| Soft rubber mount below the disc | The rod starts to swing by itself, no gain |
| Valve rod M10 | Its nut does not fit through the ring magnet |
| Two drive pipes that open each other's valves | A small change of the water level upsets the beat |
| One lid or one block for two rams | The rods of the lid would be 1.21 times safe, 1.35 needed. The block would weigh 416 kg |
| Lid of 12 mm | 1.45 times safe at 2.0 bar, 1.35 needed: no room if the test shows higher peaks |
| Holding one valve open to stop the ram | Empties the pond, then all valves hang open |

## Step 10: what does a hostile check find?

We had looked at our own design for too long. So the whole folder went through an independent check, with the eyes of a builder and one rule: believe no number, recalculate it. **It raised 20 objections. We checked each one ourselves, and all 20 were right.** The most important ones:

| Objection | Our own check | What changed |
|---|---|---|
| **Nothing holds the knobs.** The magnet pulls them down off their nut | Section through the model: plastic only below the nut | New knob: the nut goes in from below, washer and lock nut on top. The plastic is squeezed between them |
| **The lower magnet cup jumps up at every hit** | 680 N on 92 g, the glue would have carried it alone | New cup with a slot for a flange nut: plastic above and below. No glue is needed |
| **The safety valve of 2.5 bar only protects the vessel.** With the outlet shut the chamber sees 4.4 bar | Same value in [e5](proof/e5_module.py). 2.6 MPa in the concrete, 2.2 is its strength | An adjustable valve set to 1.3 bar: 3.1 bar in the chamber, 1.9 MPa. It also protects the battery, so one valve does both jobs |
| **Our numbers are for a ram without its starter magnet** | Right. We had added the magnet later | Everything calculated again as it is built. It takes 9 % more water at 2 m, efficiency 54 in place of 60 % |
| **At 3 to 4 m of drop the magnets are too weak** | Two layers are needed, the cup had room for one | Second cup, and 23 EUR more in the price |
| **A disc glued in the wrong way round stays unnoticed** | 64 N in place of 111, 0 of 20 restarts | Let go of the disc before you glue it: right, it is pulled in with 15 to 60 N; wrong, it jumps out |
| **The bar bends its posts**, it stood 28 mm beside the valve | 28 of 20 MPa at 4 m | Bar across the corner, 15 mm beside the valve, 12 mm thick: 13 MPa |
| **You cannot drop a plug into that pipe** | The mouth looks sideways, and the water sucks with 144 N | A flap with a stick |
| **The stop rule would stop a healthy machine** | At 1.5 bar the simulation itself gives 3.1 bar | The rule counts at 0.96 bar only, and the test begins with the gentle setting |
| **The bolts crush the rubber of the vessel** | 4.5 MPa at 10 Nm, 2 to 3 are usual | 6 Nm |
| **The price was not the price of the parts list** | Thinner pipe, no second layer of magnets | At 4 m from 2,277 to 2,401 EUR |

**A good surprise.** While we calculated the machine as it is built, one old danger disappeared: valve 1 now always shuts last. All knobs set alike no longer mean 3.2 bar.

**What it costs.** Valve 1 takes the hard hit alone, 4.1 J in place of 1.4 on the others. Its rubber will wear first, and its rod is at its limit.

## Our mistakes

We write them down, because each one changed the design.

| Mistake | How we found it | What changed |
|---|---|---|
| Sewer pipe planned as drive pipe | It is tested to 0.5 bar only | PVC pressure pipe, now PN 16 |
| Full pressure on the disc assumed | Flow simulation | Closing force cut to a third |
| Lid calculated with the sizes of an older version | Check of the drawing against the script | Plates of 15 mm in place of 10 |
| Fatigue limit of the rods taken too high: 26 in place of 20 MPa | Second look at the standard | M16 in place of M12 |
| Valve rod checked only for a steady load | A hit has a peak: 82 MPa | Tube around the rod |
| Concrete never checked at first | Finite elements | New shape, 90 L in place of 68 L |
| Pipe ended inside the wall, half of its opening was covered | A section through the model | Pipe sticks out into the chamber |
| Peak of 3 bar in the second model | It grew with every finer step | Soft rubber in the model |
| 100.5 % in the closed loop | We asked why, before we were happy | Energy already in the pipe is subtracted |
| Rods would stick out while the block is turned over | Drawing of the form | Coupling nuts |
| Price of 610 EUR for the module | It had neither the stronger parts nor paint, sensor and starter magnet | 1,059 EUR |
| "The ram beats the wheel at 6 L/s" | Both counted again with the same rules | It gives more watts, not cheaper ones |
| Knobs and magnet cups held only by weight and glue | Independent check | Plastic squeezed between two nuts |
| Safety valve set for the vessel, not for the concrete | Independent check | 1.3 bar in place of 2.5 |
| Starter magnet added, but the ram not calculated again | Independent check | All numbers new, efficiency 54 in place of 60 % at 2 m |
| Magnets for 3 to 4 m neither in the drawing nor in the price | Independent check, and our own look at the price | Second cup, 23 EUR |

## What only a real test can answer

1. **How high are the pressure peaks?** All strength depends on 1.9 to 2.0 bar. First test, with a sensor.
2. Does it reach the calculated efficiency? The rule for stopping is fixed in the [test procedure](procedure.md).
3. How long do rubber, printed guides and plastic pipe live? No published test goes as far as 38 million beats a year. Two cheap long tests, about 40 EUR, are in the [study](studies/long_life.md#two-cheap-tests).
4. Is the gap of the starter magnet right? It depends on how rubber sticks.
5. How loud is it, and does iron sand collect at the magnets?

## Sources

- Delft ram tests, reprinted by Warwick University: [Working Paper 33](https://ftpmirror.your.org/pub/misc/cd3wd/1001/_wa_uwwkdtu_wp33_en_153000_.pdf)
- Warwick University, plastic ram and stroke tests: [TR12](https://warwick.ac.uk/fac/sci/eng/research/grouplist/structural/dtu/pubs/tr/lift/rptr12/tr12.pdf)
- Blake Hydram, table of the maker: [installation guide](https://susana.org/_resources/documents/default/3-4142-7-1617007299.pdf)
- Steel ram of 1941: [Lansford and Dugan, University of Illinois](https://luk.staff.ugm.ac.id/bta/pdf/1941LansfordDugan-AnalyticalAndExperimentalStudyOfTheHydraulicRam.pdf)
- Sigrist, Switzerland: [Schlumpf rams](https://www.sigrist-ag.ch/schlumpf-widder/standard-widder/s3-2021/)
- Prices of large rams: [Green & Carter](https://greenandcarter.com/products-and-services/new-and-reconditioned-rams/)
- Fatigue of plastic pipes: [table from the PIPA guideline POP101](https://www.waimakariri.govt.nz/__data/assets/pdf_file/0019/134281/QP-C841-Std_Specs-Designing_for_Surge_-and-_Fatigue_Is1.pdf)
- Fatigue of steel: Eurocode 3, EN 1993-1-9, classes 125 and 50
- Several rams on one turbine: [US patent 12,152,559](https://patents.google.com/patent/US12152559B2/en)
- Magnets, old self-starting rams, rubber and paint: listed in the studies on [autopilot](studies/autopilot.md) and [long life](studies/long_life.md)
