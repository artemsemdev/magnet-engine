# A new ram: one plastic pipe, ten small magnet valves

> [!NOTE]
> **This was our first sketch. The design to build is the [ram module](../ram-prototype/README.md).** Three things changed: real shop prices put this large version at about 1,790 EUR for the water part, not 1,564. The water shuts a valve with only about a third of the force assumed here. And several small modules beat one large ram, because you can start with one.

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE, UNVERIFIED. Nothing was built. Scripts: [magnet_ram.py](magnet_ram.py), [ram_valves.py](ram_valves.py), numbers: [magnet_ram.json](magnet_ram.json).

![The magnet ram](magnet_ram_sketch.png)

## Question

A hydraulic ram lifts a small part of a stream with the force of the rest, without electricity. In [step 5](../RESEARCH.md) we stopped it because five rams with steel pipes cost twice as much as a wheel. Can a new kind of ram give our 100 W with less water or for less money?

## Hypotheses

1. **One plastic pipe can replace five steel pipes.** Steel is needed for 50 m of lift. Our generator needs only 0.9 bar.
2. **Magnets make better valves than weights.** A weight must be heavy, so the valve shuts slowly and water is lost. A magnet holds firmly, and its force is almost gone after a few millimeters.
3. **Many small valves beat one large valve.** They move a shorter way and hit softer.
4. **The pulse could turn magnets directly,** without nozzle and wheel.

One thing no ram can do: run in a closed circle. It must let about 6 L fall to push 1 L up. It needs a stream.

## What is known

| Test | Pipe and drop | Result |
|---|---|---|
| University of Illinois, 1941, steel, 4 inch | 17 m, 2.7 m of drop | 58 to 75 % up to 7 times the drop `[MEASURED]` |
| Warwick University, 1993, **plastic**, 110 mm | 1.5 m of drop | **31 to 52 %** `[MEASURED]` |

So a plastic pipe alone is not the solution. The plastic ram gets worse the less it has to lift. This is a hint: something in it takes a fixed amount of pressure.

Warwick also reports that some plastic parts last only two years, and that the outlet may lie under water if the air in the vessel is enclosed, for example in foam. Then no drop is lost.

## How we tested it

`[SIM]` The model follows the pressure waves in the pipe. New: every valve disc moves by itself, pushed by the water and held by a weight or a magnet.

| Check | Result |
|---|---|
| Steel ram, nothing fitted, 8 points | 1 to 6 points too high |
| Time in which its valve shuts | 0.08 to 0.10 s, measured 0.10 and 0.12 s |
| Plastic ram: two unknown values of its delivery valve fitted on one series, the other two series predicted, 14 points | 0 to 8 points too low, 4 on average |
| Finer steps | no change |
| Suction limited to 1 m in place of 9.5 m | no change |

The fit also explains the hint: the delivery valve of the plastic ram was narrow. At 1 m/s it takes 9 m of pressure, the steel ram takes 1.5 m. This is our explanation, nobody measured it.

## Result

![What makes a plastic ram good](magnet_ram.png)

**The magnet is not the big winner.** Most of the gain comes from a large delivery valve and from the outlet under water. Magnet and small valves add about 4 points, as much as the numbers jump from one setting to the next. But they do two other things that a machine for day and night needs:

- **Softer hits:** 5 J per disc in place of 47 J on one large valve. It beats 26 million times a year.
- **It can start itself again.** A ram that has stopped stays shut, because the water presses on the valve. One large valve needs 615 N to open, one small disc 81 N. A small motor arm can do that. In the simulation one open disc is enough to start all of them.

**What it needs for 100 W** `[SIM]`

| Drop | New ram | Wheel of step 7 |
|---:|---:|---:|
| 1.5 m | 23 L/s | 26 L/s |
| **2 m** | **16 L/s** | **19 L/s** |
| 3 m | 9 L/s | 12 L/s |
| 4 m | 7 L/s | 9 L/s |

With all unknown values drawn at random 240 times, it needs 14 to 20 L/s at 2 m, 17 in the middle.

**Does the pipe hold?** `[CALC]` The pressure swings by 1.4 bar. With the rule for endless cycles this counts like 3.8 bar; the pipe is made for 8. A small air valve must limit the suction. The ram pushes with 3,200 N against its anchor, about the weight of 320 kg, so it needs a block of concrete.

## Money

The new water part costs 1,564 EUR, mostly ESTIMATE: 484 for the pipe, 300 for the steel box, 260 for inlet and screen, 520 for the rest.

| 100 W at 2 m | Cost | EUR per yearly kWh | Payback |
|---|---:|---:|---:|
| Five rams with steel pipes, step 5 | 4,769 EUR | 9.4 | 45 years |
| **New ram** | **3,323 EUR** | **6.6** | **31 years** |
| Wheel of step 7 | 2,205 EUR | 4.4 | 17 years |

When the stream is small, the ram gives more power, but not cheaper power:

| Water at 2 m | New ram | Wheel, 39.6 % | Wheel, if it has only 31 % |
|---:|---|---|---|
| 10 L/s | 60 W, 11.0 EUR | 53 W, 8.3 EUR | 41 W, 10.9 EUR |
| 15 L/s | 90 W, 7.3 EUR | 80 W, 5.4 EUR | 62 W, 7.0 EUR |
| 19 L/s | 104 W, 6.3 EUR | 101 W, 4.3 EUR | 79 W, 5.5 EUR |

With all uncertain values drawn at random, the ram gives more power in 64 % of the cases at 15 L/s, but it is cheaper per watt in only 17 %. For the same price as the wheel its water part would have to cost 446 EUR.

## Ideas we rejected

| Idea | Why |
|---|---|
| The pulse pushes magnets through a coil, no nozzle, no wheel | The power comes in short hits: 4,100 W for a moment, 200 W on average. The generator would have to be 20 times as strong as ours `[CALC]` |
| Two pipes with linked valves, one opens the other | An old idea, patented in 1871 (*search result only*). The still water presses with 615 N, the flow only with about 80 N. A small change of the water level would upset the beat |
| Thin steel air duct as a cheap pipe | Rust, open seams, and it would fold under suction |

## Decision and why

**KEEP AS PLAN B. The wheel stays plan A.** The new ram makes the ram way 1,400 EUR cheaper, but not cheap enough. It becomes interesting if the test rig shows that the printed wheels are weak, or if the stream has less than 15 L/s and power counts more than money.

**A small test can decide it.** It uses the tank and the pumps of the [test rig](../test-rig/README.md): 5 m of 110 mm plastic pipe, three of the same discs, a small box, a gauge and a tap that holds 0.96 bar. 250 to 400 EUR, ESTIMATE.

- At 2.00 m and 3.5 L/s we expect 0.51 L/s behind the tap, 72 % `[SIM]`.
- **Stop below 0.41 L/s, 58 %.** Then the ram needs as much water as the wheel.
- Swap magnets and weights on the same day. We expect little difference in water, but a clear one in noise.

## How sure are we?

| Statement | How sure |
|---|---|
| It needs a stream | Certain |
| A plastic ram can reach 60 % and more at 2 m | Likely, 54 to 78 % in 9 of 10 draws. Nobody has measured it at this size |
| The wheel is cheaper | Likely, about 5 to 1 |
| The valves last for years | Open. The rubber discs are wear parts |
| Iron sand does not collect at the magnets | Open, it may change the beat |

We found no ram with permanent magnets at the waste valve, but this was a web search, not a patent search.

## Sources

Opened and read, unless marked.

- [Warwick University, TR12, plastic ram P90 and its forerunner M3.2, 1993](https://warwick.ac.uk/fac/sci/eng/research/grouplist/structural/dtu/pubs/tr/lift/rptr12/tr12.pdf): curves read from the scan
- [Warwick University, Working Paper 33, 1992 with notes of 1996](https://ftpmirror.your.org/pub/misc/cd3wd/1001/_wa_uwwkdtu_wp33_en_153000_.pdf): outlet under water, foam
- [Lansford and Dugan, 1941](https://luk.staff.ugm.ac.id/bta/pdf/1941LansfordDugan-AnalyticalAndExperimentalStudyOfTheHydraulicRam.pdf): valve disc, stroke, closing time
- [Fatigue of plastic pipes, Waimakariri council, table from the PIPA guideline POP101](https://www.waimakariri.govt.nz/__data/assets/pdf_file/0019/134281/QP-C841-Std_Specs-Designing_for_Surge_-and-_Fatigue_Is1.pdf): factor 0.38 from 2.5 million cycles on; the table ends at 10 million
- [Pipe 200 x 6.2 mm, 8 bar](https://www.bevo.com/en-lv/pressure-pipe-pvc-u-200-mm-x-6-2-mm-glue-socket-x-plain-8bar-grey-5m-kiwa-7027292): 40.70 EUR per meter on December 26, 2026; we added 19 % tax
- [Linked rams, US patent 119,764](https://patents.google.com/patent/US119764), *search result only*
