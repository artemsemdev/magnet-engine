# Test procedure: does the module do what we calculated?

One module, no generator. A tap plays the generator: it holds the pressure at 0.96 bar. **None of this has been done yet.**

## What you need

- The finished module at a place with 1.5 to 4 m of drop
- Pressure sensor in the hole G 1/4 of the lid, with a logger that takes at least 1,000 values a second. The gauge on the vessel does not see the hits
- Ball valve 1 1/4 inch at the end of the hose
- Three buckets of 10 to 12 L, scale up to 25 kg, a strong strip of wood of 0.8 m
- Tub of 90 L with a mark at 60 L, and a sheet of plastic that leads the waste water into it
- Hose level or long spirit level, stopwatch, modeling clay

**No stream yet?** The pumps of the [test rig](../test-rig/README.md) lift 3.4 to 4.3 L/s, less than the 4.9 to 5.7 L/s that the module takes. So with them the ram makes pauses or runs slower. The drive pipe then starts in a tub of 90 L that stands 2 m higher. A full tub weighs 100 kg: build a stand for it.

## Safety

- **Hands off the lid while it runs.** The rods jump 73 times a minute with the force of a hammer. Turn a knob only when the flap is shut and the ram stands still.
- **Never shut the outlet on purpose.** The safety valve opens at 1.3 bar, and the hits in the chamber then reach 2.6 to 3.1 bar `[SIM]`. The concrete can take that for a short time, not for weeks. With a valve of 2.5 bar it would be 4.4 bar, and the concrete would crack.
- **Before you loosen a nut:** flap shut, vent cock open, gauge at zero.
- Goggles. In the first ten minutes nobody within 3 m, later stand beside the block, not behind it.
- Children and animals away from the pond, the pipe mouth sucks.

## One reading

Fix this before you start: the drop from the pond to the upper face of the lid. Measure it twice.

1. Flap shut. Set the gaps with the printed forks, lock the nuts. **Always 1 mm apart, never below 7 mm.** Then the discs do not shut at the same instant.
2. Start the ram. Hold 0.96 bar with the tap. Wait three minutes.
3. Count the beats in 60 s.
4. Catch the pressed water in the bucket for 10 s, from 3 m of drop on for 5 s. Weigh it.
5. Lead the waste water into the tub. Stop the time up to the mark of 60 L.
6. Note the highest pressure of the sensor in one minute.
7. Write everything into [readings.csv](readings.csv).

**Efficiency** = pressed water x gauge in bar x 10.2 / ((pressed water + waste water) x drop)

Example with the calculated values: 0.644 x 0.96 x 10.2 / (5.27 x 2.0) = 60 %.

## What you should see

First without the bar and its magnets, at 2.00 m of drop and 0.96 bar `[SIM]`, middle and 9 of 10 cases:

| Gaps of valves 2, 3, 4 | Beats a minute | Pressed water | Bucket after 10 s | Waste water | Tub full to 60 L after |
|---|---:|---|---:|---:|---:|
| **9, 8, 7 mm** | 79 | **0.64 (0.58 to 0.75) L/s** | **6.4 kg** | **4.6 L/s** | **13 s** |
| 10, 9, 8 mm | 79 | 0.64 (0.56 to 0.70) L/s | 6.4 kg | 4.5 L/s | 13 s |
| 11, 10, 9 mm | 79 | 0.63 (0.56 to 0.70) L/s | 6.3 kg | 4.4 L/s | 14 s |
| 12, 11, 10 mm | 79 | 0.63 (0.56 to 0.69) L/s | 6.3 kg | 4.3 L/s | 14 s |

The knobs change little, and the ranges overlap. So one reading proves nothing: take two, and compare the first line with the last.

Then with the starter magnet. It holds valve 1 open a little longer, so the ram takes more water for the same result. Gaps 9, 8, 7 mm, 0.96 bar:

| Drop | Drive pipe | Without the bar: pressed / takes in all | Efficiency | With the starter magnet: pressed / takes in all | Efficiency |
|---:|---:|---|---:|---|---:|
| 1.5 m | 3.7 m | 0.36 / 4.7 L/s | 49 % | 0.35 / 5.4 L/s | 43 % |
| 2 m | 5.0 m | 0.64 / 5.3 L/s | 59 % | 0.62 / 5.7 L/s | 54 % |
| 2.5 m | 6.4 m | 0.91 / 5.4 L/s | 66 % | 0.90 / 5.9 L/s | 61 % |
| 3 m | 7.7 m | 1.22 / 5.8 L/s | 69 % | 1.14 / 6.2 L/s | 62 % |
| 4 m | 10.4 m | 1.69 / 5.9 L/s | 71 % | 1.74 / 6.1 L/s | 68 % |

Another pressure, 2 m of drop, gaps 9, 8, 7 mm, without the bar:

| Gauge | Pressed water | Highest pressure in the chamber, usual to worst |
|---:|---:|---|
| 0.39 bar | 1.97 L/s | 0.7 bar |
| 0.69 bar | 1.02 L/s | 1.1 to 1.3 bar |
| 0.96 bar | 0.64 L/s | 1.7 to 2.1 bar |
| 1.13 bar | 0.49 L/s | 1.8 to 2.3 bar |

Higher is not possible: at 1.3 bar the safety valve opens.

## Order of the tests

| No. | Test | What it answers |
|---|---|---|
| **T1** | Gaps 9, 8, 7 mm. First 0.5 bar, then 0.96 bar. Look at the sensor only | **How hard are the hits?** All strength depends on it |
| T2 | The same setting, three full readings | Does the plain ram work? |
| T3 | The other three settings of the first table, two readings each | Do the magnet knobs work? |
| T4 | Gaps 9, 8, 7 mm at 0.39, 0.69 and 1.13 bar | Is the pressure curve right? |
| T5 | Starter magnet, see below | Does it start again alone? |
| T6 | With the starter magnet, three full readings | What does the finished machine give? |
| T7 | One week without a break, then open it | Rubber of valve 1 first, nuts, guides, stakes. One week is 0.7 million beats |
| T8 | The readings of T6 once more | Has anything changed? |

**For T1 to T4 leave the bar with the upper magnets off.** Start by hand: push the rod of valve 1 down with a long piece of wood.

**T5, the starter magnet.** [Sheet 7](drawings/7_starter.pdf) shows the parts, [the study](studies/autopilot.md) the reasons.

| | Do | Pass |
|---|---|---|
| a | Bar still off, vent cock open, open the flap. After a beat or two all four valves stay shut. Lay a strip of wood over rod 1, hang a bucket on each end, pour in water evenly until the valve opens. Weigh strip and buckets | 8 to 12 kg at 2 m, 16 to 24 kg at 4 m |
| b | Mount the bar. Set the gap from sheet 7. The magnets must push 1.1 to 1.3 times as hard. The table on the sheet tells how hard they push at which gap | note the gap |
| c | Flap shut, vent cock open until the gauge shows zero, vent cock shut, open the flap. 20 times | goes on alone after the first beats, 19 of 20 |
| d | The same with the pond 0.2 m lower. 20 times | 19 of 20 |
| e | The hard case, vessel at 0.96 bar: lift the cup and the three knobs with a wooden frame on a handle of 1.5 m, hold them until the water stands still, let go. 5 times | 5 of 5 |
| f | One night alone, modeling clay on the lower magnet | 1.5 mm of air or more is left |

If c, d or e still fails after two corrections of the gap, leave the magnet off and take the steel spring of the study.

## The rules for the decision

Fixed before the test, so that nobody can bend them later.

**Pressure.** Highest value of the sensor at 0.96 bar behind the ram, gaps 9, 8, 7 mm. Other settings and higher pressure give up to 2.3 bar in the simulation, that is no fault:

| Highest pressure in the chamber | Decision |
|---|---|
| **2.1 bar or less** | As calculated. Go on |
| 2.1 to 3 bar | Only tests, no nights. Set the gaps 2 mm apart and measure again. If it stays, change the drive pipe to PE 100 |
| **more than 3 bar** | Stop, with every setting. The concrete is not made for it |

**Efficiency.** Best value of T2 and T3 against the column "without the bar" for your drop:

| Efficiency | At 2 m that is | Decision |
|---|---|---|
| **90 % of the table or more** | 53 % | The model is right. Build more modules, if [the comparison](README.md#when-does-it-make-sense) speaks for a ram at your place |
| 75 to 90 % | 44 to 53 % | Buy nothing yet. Look for the fault with the table below, measure again |
| **below 75 %** | below 44 % | Stop. A wheel is then better everywhere |

**Wear.** If a rubber disc is torn, a nut is loose or a guide has more than 0.5 mm of play after the week of T7, the valve needs a new design before a second module.

## If something is strange

| What you see | Likely reason |
|---|---|
| It stops after a few beats | One disc sticks, or the lid stands in water. Or the pressure behind it is too low |
| All valves hang open, water just runs through | Too little water: is the screen dirty? Lift the valves, wait until the pond is full |
| Only valve 1 works, much water runs, almost nothing is pressed up | Starter magnet too close or too far away. Stop, correct the gap |
| It does not start alone, although the gap is right | One disc of the starter lies the wrong way round. Then the magnets push only 64 N in place of 111 |
| Beats much slower than in the table | Gaps too small, or water runs in too slowly |
| Beats much faster, little water | Stroke too short, or air in the pipe |
| Gauge needle jumps by more than 0.2 bar | No air in the vessel. Stop, drain the vessel, open the air sip a little more |
| Water with air bubbles all the time | The air sip is open too far |
| Hard metallic bang | A valve hits steel: is a rubber ring missing? |
| Efficiency above 80 % | Error in the readings. Check the drop and the tub |

Send the table, three photos and the measured strokes as an [issue](https://github.com/artemsemdev/magnet-engine/issues). A bad result is worth as much as a good one.
