# An autopilot for the ram: restart, stop and low water without a person

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE. **Nothing was built or tested.** Script: [autopilot.py](autopilot.py), all numbers: [autopilot.json](autopilot.json). Prices of December 26, 2026. Input: the module as it was on that day (discs 80 x 12, pipe 110 x 6.6, knobs at 7, 8, 9 and 10 mm).

> [!NOTE]
> **How we built it in.** Step 1 is in the [model](../cad/ram_parts.py) and on [sheet 7](../drawings/7_starter.pdf), with one bar across the corner on two posts. A [second calculation](../proof/e8_restart.py) with other mathematics found the same force, and 20 of 20 restarts. From 3 m of drop on it needs two layers of magnets. The three knobs now stand at 7, 8 and 9 mm, and valve 1 has no knob. The safety valve is set to 1.3 bar. Step 2, the motor, exists only on this page, and its cross must be fitted to the new knobs first.

## Question

If all four valves are shut, the ram stays silent for ever. Today a person has to push one open. What is the simplest part that restarts it, stops it on command, and survives low water, a dirty screen, a blocked nozzle, frost and a power cut?

**Goals:** less than 100 EUR, less than 0.3 W on average, no person for a month.

**Short answer:** two magnet sets that push each other away restart the ram without electricity, in about 3 seconds. They cost 42 EUR with their holder. A small motor lifts all four valves shut. That is the stop button, and the only cure after the pond ran dry. **Together 150 EUR, so the money goal is missed.** The other two goals are met on paper, with one exception: a stream that is too small for weeks.

## Hypotheses

1. One push opens a stopped ram, even with an empty air vessel.
2. A magnet can give this push for ever, without power.
3. "All shut" is the only way a ram can stop.
4. Without power the safe state is "stopped".

Results: 1 and 2 are right. **3 is wrong, there are three ways. 4 is wrong, "running" is safer.**

## What is known

| Source | Idea | Use for us |
|---|---|---|
| US 157,325, 1874 | Overflow of the pond fills a cup, the cup kicks the valve | Works without power, but has buckets that freeze |
| AT 22985, filed 1904 | Float at the pipe mouth shuts the ram at low water, opens it at high water | Right idea for low water, but the float sits in dirt and ice |
| US 1,641,878, 1927 | Adjustable spring opens the waste valve against the water | The idea we use, with a magnet in place of the spring |
| US 4,054,399 | Spring or magnet holds the valve open, starts by itself | The same |

A patent shows an idea, not a test. None of them gives measured restart numbers.

## Three ways to stop

| State | How it comes | What cures it |
|---|---|---|
| **All shut** | Stop on command, a missed beat | Push one valve open |
| **All hang open** | Pond was empty or screen blocked. Too little water to shut the valves | Lift the valves shut and wait for the pond. Or a stream above 8 to 10 L/s |
| **Valve 1 works alone** | Starter magnet too strong or too soft a start. It takes about 5 L/s and gives almost nothing | Right magnet gap. Or stop and start again |

By hand `[CALC]`: hanging valves shut when the water stands 0.32 m above the lid: (2.35 + 2.4) N / (0.30 x 9,810 x 0.00503 m²). In the simulation 4, 6 and 8 L/s do not reach that, 10 L/s do.

## The machine

![Autopilot](autopilot.png)

**1. Starter magnet, no electricity.** Knob 1 is the one with the 10 mm gap. Its holding magnet goes away. On top of it sits a ring magnet 40/23 x 6 with a disc magnet 20 x 5 in the hole, **the disc with its poles the other way round**. The same set hangs above it on a threaded rod M8, held by a bar over the lid. Equal poles face each other.

| Opening of valve 1 | 0 | 2 mm | 5 mm | 10 mm | 15 mm |
|---|---:|---:|---:|---:|---:|
| Push on disc 1 `[CALC]` | **111 N** | 68 N | 34 N | 12 N | 5 N |

- The water holds the shut disc with 1,000 x 9.81 x 1.88 m x 0.00503 m² = **92.7 N**. So the push is 1.20 times larger.
- Stroke 15 mm, energy 0.45 J, air gap 4.5 mm when the valve is shut.
- The disc in the ring makes the force short. Two plain discs still push with 15 N when the valve is open, and that disturbs the ram.
- Two ways of calculating the force agree: 111.0 and 111.0 N.

**2. Lifting cross with a small motor.** A cross of aluminum, 3 mm, lies on the guide hubs below the four knobs. It touches nothing while the ram runs. A worm gear motor of 12 V above it turns a crank of 16 mm. Half a turn lifts the cross by 32 mm in 4 s: 6.4 mm until it touches, 15 mm to shut the valves, 10.6 mm to stretch four springs of 5 N/mm.

- Pull at the top 212 N, 53 N for each valve. Torque at most 1.42 Nm. The motor is sold with 1.67 Nm rated and 3.4 Nm at standstill.
- These values are for the knob at 7 mm. The knobs at 8 and 9 mm are touched 1 and 2 mm later. Set the rim of knob 1 to 6.4 mm above its hub.
- **The crank is loose on the shaft, a pin pushes it.** It parks 10 to 30 degrees before the top. We calculated with 170 degrees, and single runs with 150 and 160 degrees also worked. There the pull still asks for 0.6 Nm at 170 and 1.1 Nm at 160 degrees. The worm gear must hold this without current (to be checked).
- **To start, the motor pushes it over the top and the springs throw it down.** So the four valves are let go suddenly, not slowly. We count 0.05 s (ESTIMATE). Free fall over 21.4 mm alone would take 0.07 s, the springs help. The springs hold 1.1 J, so the crank needs a rubber stop at the bottom.
- In the simulation the pull reaches up to 249 N, and 287 N when a branch keeps a valve open. That is more than the 212 N of the hand calculation. The motor may need more than 1.42 Nm then.

**3. One reed contact and a small controller.** The contact stands beside knob 3, 26 mm from the rod and parallel to it. The knob magnet gives it 13 mT when the valve is shut and 0.7 mT when it is open `[CALC]`. It counts beats. When the cross is up it must feel "shut", so every pause also tests contact, motor and cord.

**Safe state without power: running.** The cross stays where it is, normally down. Water that moves does not freeze, the pond does not run empty, and the relief valve and the voltage protection of the generator need no power. The autopilot has its own battery, so a power cut in the house changes nothing.

## How we tested it

`[SIM]` The ram model got an air vessel with changing pressure, nozzles, relief valve, pond, magnet, cross and the program of the controller. Unknown values are drawn at random.

| Check | Result |
|---|---|
| New model against [ram_model.py](ram_model.py), 6 cases | pressed water within 0.6 %, same beats |
| Water of the pond | never more taken than came in plus the pond |
| Magnet force, two methods | within 0.1 % |
| Negative control: magnet too weak, 76 N | 0 of 8 start, as it should be |
| Soft rubber seat as in [e5_module.py](../proof/e5_module.py) | restart, low water and stop calculated again, see below |

The other results count the rubber seat as hard, because that is much faster to calculate.

## Result

**Restart from standstill, air vessel empty**

| | Result `[SIM]` |
|---|---|
| Without help | 0 of 12 start |
| One push by hand or motor, no magnet, 1 to 4 m of drop | 1 push is enough, 8 of 8. It needs 99 N if you let go suddenly, up to 151 N if slowly |
| **Starter magnet, 2 m** | **12 of 12. First beat after 0.6 s, 90 % of the pressure after 2.6 s, slowest 4.4 s** |
| What the magnet costs | 5.45 in place of 5.17 L/s from the stream. Pressed water stays 0.70 L/s |

**How exact must the gap be?** Started from standstill, and again after the cross was lowered, at 85, 92 and 100 % of the water level. "Soft" means: the water shuts the discs with 15 % less force than we think.

| Gap, 2 m of drop | Push | From standstill | After the cross | After the cross, soft |
|---|---:|---:|---:|---:|
| 3.5 mm | 144 N | 8 of 8 | 12 of 18 | **6 of 18** |
| 4.0 mm | 127 N | 8 of 8 | 18 of 18 | 18 of 18 |
| **4.5 mm** | **111 N** | 8 of 8 | **18 of 18** | **18 of 18** |
| 5.0 mm | 98 N | 8 of 8 | 18 of 18 | 18 of 18 |
| 6.0 mm | 76 N | **0 of 8** | 6 of 18 | 6 of 18 |

**So more push is not better.** The right push is 1.1 to 1.3 times the force of the water.

**How fast must the cross go down?** With the soft rubber seat, gap 4.5 mm, 6 random modules each:

| Cross goes down in | Water level | Runs | Runs, water shuts the discs with 15 % less force |
|---|---|---:|---:|
| 4 s to 0.05 s, all five times | 100 % | 6 of 6 | 6 of 6 |
| 4 s | 85 % | **3 of 6** | **0 of 6** |
| 0.5 s | 85 % | **2 of 6** | **0 of 6** |
| 0.2 s | 85 % | 5 of 6 | 4 of 6 |
| **0.1 s and 0.05 s** | 85 % | **6 of 6** | **6 of 6** |

**This result changed the design.** Lowered slowly, valve 1 opens first and then works alone. That is why the crank falls over the top. **The limit is 0.1 s.**

| Drop | Magnets | Gap | Push / water | Works `[SIM]` |
|---|---|---:|---:|---|
| 1.5 m | one layer | 5.7 mm | 82 / 70 N | 8 of 8 |
| 2 m | one layer | 4.5 mm | 111 / 93 N | 8 of 8 |
| 3 m | two layers | 4.8 mm | 167 / 139 N | 8 of 8 |
| 4 m | two layers | 3.6 mm | 224 / 185 N | 8 of 8 |

**Faults, magnet only**

| Fault | What happens `[SIM]` |
|---|---|
| Pond at 1.0 in place of 1.88 m | runs, 0.54 L/s |
| One nozzle blocked | runs, 12.4 m of pressure |
| Both nozzles blocked | runs, relief valve lets 0.37 L/s out, 13.0 m |
| Hose burst | runs, 4.3 m |
| Screen 90 / 95 / 97 % covered | runs / runs / stops, valves hang open |
| Stone, 1 / 3 cm² stay open | 8 of 8 / 6 of 8 run |
| Air vessel lost its air, 3 / 1 L left | 8 of 8 / 6 of 8 run |

**Whole site with controller**, pond of 2 m², 0.30 m of water above the pipe mouth

| Case | With autopilot | Without |
|---|---|---|
| Stream 8 L/s | runs 100 % | the same |
| Stream 5 L/s | runs 77 %, 0.54 L/s | |
| Stream 3 L/s | runs 42 %, **0.31 L/s** (0.30 with the soft seat) | stops for good after 3.5 minutes |
| Stream 1.5 L/s | runs 20 %, 0.15 L/s | |
| Stream dry for 30 minutes, then 8 L/s | runs again, 6 of 6 random modules | hangs open for good |
| Leaves cover 98 % of the screen, drift off in the pause | one pause, runs | |
| Leaves stay for 1 h until a person comes | tries less and less often, starts alone when the screen is clean | |
| Stop for 10 minutes | stops, pond stays full, starts alone | |
| Branch holds valve 3 open for 15 minutes | runs again when it is gone, at the latest after the next hourly pause | |

**Power** `[CALC]`: half a turn costs (5.2 + 1.6) W x 4 s = 27 J. Sleeping controller 0.016 W, only if its lamp and its regulator are removed.

| Day | Average | Battery of 7.2 Ah lasts |
|---|---:|---:|
| Normal, no pause | 0.016 W | 127 days |
| 65 pauses a day | 0.06 W | 41 days |
| Stream always at 3 L/s, 324 pauses a day | 0.22 W | **11 days** |

## Low water, stop, frost

**Low water.** No beat for 30 s: cross up, wait, let the cross fall. The first pause is 300 s. It gets shorter after a good run and doubles after a bad start, between 2 minutes and 1 hour. No float is needed. If the stream is small for weeks, open the gaps of the knobs or charge the battery. Otherwise the month is not reached.

**Stop.** Open the permit loop: a switch in the house, heat switches of the generator. The cross goes up. **Do not stop the ram by holding one valve open**, as [more_watts.md](more_watts.md), point 5, and [cheaper.md](cheaper.md), box A, propose. With 6 L/s this empties the pond, and afterwards all valves hang open for good `[SIM]`. While stopped, 0.31 L/s still run through the nozzles, because the pond is 1.8 m higher.

**Frost** `[CALC]`. A shut valve at -10 °C gets 0.4 mm of ice in 15 minutes, 5 mm in 3 hours, 10 mm in 6 hours. Ice can hold more than 111 N. So below 0 °C a pause lasts 15 minutes at most, then the ram tries again. A cover box keeps splash water off magnets and cross. **Hard frost and no stream together still need a person:** plug in, water out of the chamber.

**Screen.** Use a sheet with holes of 3 mm, 0.3 m², in place of 0.1 m² of mesh with 10 mm. A nozzle of 5.9 mm lets no 10 mm pebble through. The water then moves at 0.02 m/s and hardly holds leaves. That leaves drift off in a pause is an ESTIMATE.

## Program of the controller

| State | Cross | Goes on when |
|---|---|---|
| RUN | down | no beat for 30 s: WAIT. Permit loop open: STOP |
| WAIT | up | pause over: RUN. After 15 s it must feel knob 3 "shut", otherwise BLIND |
| STOP | up | permit loop closed: RUN |
| BLIND, contact or cord broken | down | lamp off. Every hour one pause, just in case. More than 100 beats heard: normal again |

- **Lamp:** on = all is well. It goes dark after 5 bad starts in a row, in BLIND, and with an empty battery. In the house, not at the ram.
- **Below 12.4 V:** a pause lasts 20 minutes at least. **Below 11.5 V:** last act, cross down.
- Motor longer than 8 s without its end contact: off, lamp dark.

**Wiring in words.** Battery plus, fuse 5 A, relay contact, motor, battery minus. A transistor of the board switches the relay, a diode sits across the coil. The motor always turns the same way. A small magnet on the driver with the pin closes one reed contact at "up", another at "down". The third contact is at knob 3. All three go from an input of the board to minus. The permit loop is one pair of wires through all dry contacts back to an input. The second relay is for later: it bridges the fired trip board for 1 s while the cross is up.

## Parts and money

| Part | EUR | Price from |
|---|---:|---|
| 2 ring magnets 40/23 x 6 | 17.74 | [shop](https://www.supermagnete.de/eng/ring-magnets-neodymium/ring-magnet-40mm-23mm-6mm_R-40-23-06-N) |
| 2 disc magnets 20 x 5 | 5.24 | [shop](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-20mm-5mm_S-20-05-N) |
| 2 flat bars 80 x 8 x 330, aluminum, 4 longer lid rods M16 (about 530 mm), rod M8 | 16.00 | ESTIMATE |
| Printed cups, printed driver with pin for the crank, epoxy, 2 more rubber rings 3 mm for valve 1 | 3.00 | ESTIMATE |
| **Step 1, magnet only** | **41.98** | |
| Aluminum sheet 200 x 200 x 3 | 8.00 | ESTIMATE |
| Worm gear motor 12 V, 10 rpm | 20.00 | [8.29 USD in the shop](https://www.robotshop.com/products/e-s-motor-12v-10rpm-reversible-high-torque-worm-gear-dc-motor), freight ESTIMATE |
| Crank, cord, 4 springs 5 N/mm, soft spring on a longer screw M6 that presses the cross down | 12.00 | ESTIMATE |
| 10 reed contacts, 3 needed | 3.32 | shop, item 420673 |
| Controller board Nano V4 | 7.90 | shop, item 811680 |
| 2 car relays 12 V | 5.78 | shop, item 340883 |
| Lead battery 12 V, 7.2 Ah | 16.99 | [shop](https://www.pollin.de/search?query=bleiakku%2012%20v) |
| Box IP65, fuse holder | 14.48 | shop, items 460988 and 260842 |
| Transistors, diodes, regulator, cable, glands, fuse | 10.00 | ESTIMATE |
| Cover box | 10.00 | ESTIMATE |
| **Together** | **150.45** | |

**50 EUR above the goal.** The closest solution below 100 EUR is step 1 plus lifting the cross by hand: about 62 EUR (ESTIMATE). It restarts without power, but after a dry pond a person must come, and must let the cross go suddenly. The holding magnet and the 120 N spring of the old box are no longer needed.

## What happens if the helper itself fails

| What fails | What the ram does | How you notice |
|---|---|---|
| Battery empty, controller dead | cross stays down, ram runs, the magnet still restarts it. Only a dry pond stops it for good | lamp dark |
| Battery dies while the cross is up | stopped, pond full, no damage. In frost it can freeze | lamp dark |
| Worm gear does not hold, crank slips over the top | valves open too early, no stop on command | "up" contact opens, lamp dark |
| Motor or cord breaks | cross falls on the hubs, ram runs. No stop on command | lamp dark after the next pause |
| Reed contact dead | one pause every hour, ram runs | lamp dark |
| Permit wire cut | stops | house gets no power |
| Starter magnet loose or too far away | a stopped ram stays stopped | 5 bad starts, lamp dark |
| Magnets touch: rubber worn, gap too small | knocks, magnets chip | noise, look every month |

## What it does to valve 1

- It shuts last, so it takes the hardest hit: 3.5 J `[SIM]`. The valve was calculated for 4.4 J. Its rubber wears first.
- **The rubber gives way by 1.8 mm in this hit** `[SIM]`. The gap of 4.5 mm leaves 2.7 mm. Our first set needed a gap of 2 mm, so it was dropped.
- It opens harder: 0.8 in place of 0.3 J. With 8 mm of rubber the stop gets 1,109 N, that is 5.1 MPa in the printed cage. 4 are allowed (ESTIMATE of [long_life.md](long_life.md)). With two more rings of 3 mm: 729 N, 3.4 MPa. The tube above disc 1 is then 6 mm longer.
- Off center the magnets push sideways, 14 N per mm. Center them within 0.5 mm.

## Ideas we rejected

| Idea | Why |
|---|---|
| Gear motor or linear actuator that pushes one disc, one-way coupling | Works, 1 push. But every restart needs power and a sensor, and it cannot cure hanging valves |
| Solenoid | 99 to 151 N over 15 mm is too much for a small one |
| Holding one valve open to stop | Empties the pond, then hangs open |
| Steel spring in place of the magnet | Works at 2 and 4 m `[SIM]`. But it touches and bends 39 million times a year. **Plan B** |
| Two plain disc magnets 25 x 10 | Push too long. In an early run with slow lowering 0 of 6 at 85 % of the water level. Not repeated with the quick fall |
| Smaller ring and disc, 27/16 and 15 | Works, but only with 2 to 2.5 mm of gap, too little for the rubber |
| Float at the pond, tipping bucket | Dirt, ice, and no stop on command |
| Screen that cleans itself by falling water | Needs 0.5 to 1.3 m of drop, we have 2 |
| Motor valves in the pressed water | Dangerous behind a ram, already excluded |

## Decision and why

**BUILD STEP 1 WITH THE FIRST MODULE. Add the motor when the module runs longer than a week.** Step 1 has no electronics, costs 42 EUR, and removes the most common reason for a visit. Step 2 is needed as soon as the stream can fall below 5.5 L/s.

**Test, one day, stop rule fixed now**

| No. | Test | Pass |
|---|---|---|
| A1 | Spring balance on rod 1: pond full, all shut, no magnet. Pull needed to open it | 60 to 100 N |
| A2 | Set the gap. The push must be 1.1 to 1.3 times A1 | feeler gauge, note the gap |
| A3 | Press all four valves shut with a board, let go suddenly, vessel empty. 20 times | runs alone within 10 s, 19 of 20 |
| A4 | The same with the crank and motor, pond 0.3 m lower. Film the crank in slow motion | 19 of 20, fall in 0.1 s or less |
| A5 | Pull the pond empty once, cross up by hand, wait until it is full, cross down | runs |
| A6 | One night alone. Modeling clay on the lower magnet shows the smallest gap | 1.5 mm of air or more left, hub 1 without cracks |

**Stop:** fewer than 19 of 20 in A3 after two corrections of the gap, or less than 1.5 mm of air in A6. Then take the steel spring. Do not leave the ram alone before A1 to A6 are passed.

## How sure are we?

| Statement | How sure |
|---|---|
| All shut stays shut without help | Certain |
| Force of the magnets | Likely, 10 %. Two methods agree, but the steel around them is not counted |
| One push restarts the ram | Likely |
| Right gap 4 to 5 mm | Open. It depends on how rubber sticks and how the water shuts the discs |
| Low water works as shown | Open. Air in the pipe and whirls at the mouth are only roughly in the model |
| Motor has the torque that the seller claims, and its worm holds without current | Open, *search result only* |
| Cross falls in 0.1 s or less | Likely. Free fall alone takes 0.07 s. Friction of crank and cord is not counted |
| Cage at valve 1 lasts a year | Open |
| Leaves drift off in a pause | Weak |

## Sources

Opened and read on December 26, 2026, unless marked.

- Patents: [US 157,325](https://patents.google.com/patent/US157325), [AT 22985](https://patents.google.com/patent/AT22985B/en), [US 1,641,878](https://patents.google.com/patent/US1641878A/en), [US 4,054,399](https://patents.google.com/patent/US4054399A/en)
- Magnets, motor and battery: links in the table. The items with numbers are from the same shop as the battery
- Torque of the motor, 17 and 35 kg cm: *search result only*
- Screen that needs 0.5 to 1.3 m of drop: Water Power Magazine on Coanda screens
- Numbers of the module: [e2_valve.json](../proof/e2_valve.json), [e3_magnet.json](../proof/e3_magnet.json), [e5_module.py](../proof/e5_module.py), [long_life.md](long_life.md)
