# A better nozzle and wheel shape for the printed cross-flow wheel

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE, UNVERIFIED. Nothing was built. Script: [crossflow_nozzle.py](crossflow_nozzle.py), numbers: [crossflow_nozzle.json](crossflow_nozzle.json).

## Question

The only printed wheel with a good test reached 39.6 %. Metal wheels reach 60 to 80 %. Why, and can our 200 mm wheel get 50 to 60 % with a better nozzle?

## Hypothesis

A thick water sheet from a nozzle that wraps 90° around the wheel lifts the efficiency from about 40 % to 50 to 63 %, so 100 W needs 12 to 15 L/s at 2 m in place of 18.9.

## What is known

| Test `[MEASURED]` | Wheel, drop | Sheet / diameter | Efficiency |
|---|---|---|---|
| Jurnal Polimesin, 2024, **printed** | 100 mm, 2.3 m | 8 to 11 % | 39.6 % |
| Kaunda, 2014, nozzle 20 % open | 268 mm, 3 / 5 m | 5 % | 44 / 52 % |
| Kaunda, same wheel, 80 % open | 268 mm, 3 / 5 m | 20 % | **67 / 79 %** |
| Popescu, 2017 | 382 mm, 1.2 m | 28 % | 58 % |
| Dakers, from the review | 316 mm, 10 m | 21 % | 69 % |
| Mockmore, second-hand | 332 mm, 4.9 m | 7 % | 68 % |
| Sammartano, second-hand | 161 mm, about 10 m | 29 % | 81 % |
| Desai, from the review | 305 mm, 1.3 m | 29 % | 88 % |

![Efficiency against sheet thickness](crossflow_nozzle.png)

- Our concept copied the thin sheet (7 %) of the printed wheel, and with it its weakness.
- **Two warnings.** Mockmore got 68 % with a thin sheet, so a thin sheet alone does not explain 40 %. And in Kaunda's test the half-closed valve may cause part of the fall.
- Desai's 88 % does not fit the stated 1.34 m. It needs about 0.15 m of extra fall that was not counted `[CALC]`. We do not plan with it.

## How we tested it

`[SIM]` The model follows 30 water strips through nozzle, first blade pass, open center and second pass. The energy balance closes. Without losses it gives the exact textbook value (91.45 %). **It is partly tuned:** two constants were set after looking at tests by Desai and Kaunda.

| Check | Measured | Model |
|---|---|---|
| Kaunda 3 / 5 / 10 m | 67 / 79 / 74 % | 78 / 77 / 77 % |
| Mockmore | 68 % | 68 % |
| Dakers | 69 % | 75 % |
| Sammartano | 81 % | 70 % |
| Desai | 88 % | 75 % |
| Popescu | 58 % | **85 %** |
| Printed 100 mm | 40 % | **56 %** |
| Best speed, six tests | | within 8 % |
| Best speed, Desai / printed wheel | 199 / 495 rpm | 160 / 641 rpm, so -20 / **+29 %** |
| Free-running / best speed, Kaunda 5 m | 1.9 | 2.2 |

Typical deviation: **13 points**. That is as large as the predicted gain. The model shows where losses sit. It proves no efficiency.

## Result

**Where the printed wheel lost its power.** Nozzle quality and throat were fitted to its torque line, so this split is likely, not certain `[SIM]`:

| Share of the water power | |
|---|---|
| Shaft | 39 to 40 % |
| **Nozzle: head that never became speed** | **23 to 34 %** |
| **Gap leakage** | **8 to 15 %** |
| Water stuck between the blades | 6 to 7 % |
| Leaving speed | 4 % |
| Bearings and seals (ESTIMATE) | 2 to 5 % |
| Blunt edges | 3 to 4 % |
| Wrong entry angle | 2 % |
| Second pass and shaft | 1 % |
| Blade friction | 0.2 % |

**One more doubt:** the rig used a pressure gauge at the inlet. If its 2.3 m left out the speed of the water in the pipe, the true value is only **31 %** `[CALC]`, UNVERIFIED. The present concept would then need 24 L/s, not 18.9.

**What each change brings at 2 m** `[SIM]`, before the correction for reality:

| Step | Efficiency | Gain |
|---|---|---|
| Present shape with a good nozzle | 60.5 % | |
| Throat 45 mm, wrapped 90° | 74.3 % | **+13.8** |
| 24 blades, not 18 | 75.2 % | +0.9 |
| Blade angle 33°, not 30° | 74.1 % | -1.1 |
| Blades 2 mm, not 2.5 | 74.8 % | +0.8 |
| Gap 1 mm, not 1.5 | 75.7 % | +0.9 |

We keep 33° because good measured wheels used 30 to 39°.

**Printing errors do not decide:** 400 random wheels spread by 1.8 points. A 3 mm gap costs 3 points.

**Planning value.** Real wheels at 3 m and less reached 0.68 to 1.17 of the model. Without Desai that gives 51 to 64 % for us. Cautious: **50 %** (like Popescu). Hopeful: **63 %** (like Kaunda at 3 m).

| Drop | Water for 100 W: now / cautious / hopeful | Wheel width | Wheel speed | Belt |
|---|---|---|---|---|
| 1.5 m | 26.3 / 20.8 / 16.5 L/s | 397 / 98 / 78 mm | 180, new 228 rpm | 4.8, new 3.8 |
| **2 m** | **18.9 / 15.0 / 11.9 L/s** | 243 / 60 / 47 mm | 212, new 269 rpm | 4.1, new 3.2 |
| 3 m | 12.1 / 9.6 / 7.6 L/s | 125 / 31 / 24 mm | 264, new 335 rpm | 3.3, new 2.6 |
| 4 m | 8.9 / 7.1 / 5.6 L/s | 79 / 19 / 15 mm | 308, new 391 rpm | 2.8, new 2.2 |

From 3 m on the wheel gets too narrow; a 30 mm throat helps and costs 2 points. The generator stays at 865 rpm, 19.8 V, 57 °C. Water to DC at 2 m rises from 27 to 34 or 43 %.

**Free-running speed.** The limit is 2.10 times working speed (magnets) and 2.16 (57 V). Kaunda measured 1.7 to 1.9 with thick sheets, our model says 2.2. So this is open. Running 10 % above the best speed lowers the ratio and costs 1 point.

**Money at 2 m.** The narrow wheel saves about 35 EUR of filament (ESTIMATE): 2,170 in place of 2,205 EUR.

| Water | DC power: now / cautious / hopeful | kWh a year | EUR per yearly kWh | Payback, years |
|---|---|---|---|---|
| 8 L/s | 42 / 53 / 67 W | 206 / 267 / 341 | 10.7 / 8.1 / 6.4 | 78 / 45 / 30 |
| 10 L/s | 53 / 67 / 84 W | 264 / 338 / 427 | 8.4 / 6.4 / 5.1 | 47 / 30 / 22 |
| 12 L/s | 63 / 80 / 100 W | 321 / 407 / 506 | 6.9 / 5.3 / 4.3 | 33 / 23 / 17 |
| 15 L/s | 79 / 100 / 100 W | 403 / 506 / 506 | 5.5 / 4.3 / 4.3 | 24 / 17 / 17 |
| 19 L/s | 100 / 100 / 100 W | 506 / 506 / 506 | 4.4 / 4.3 / 4.3 | 17 / 17 / 17 |

With plenty of water the new shape saves almost nothing. It pays only where water is short. More solar modules (1.2 EUR) stay far cheaper.

## What decides it

**How much of the head the printed nozzle turns into speed.** The old one managed about 71 % (fitted). We assume 95 %. With 71 % the new shape falls from 76 to 58 % in the model.

- To reach 50 % we need a nozzle of 73 % if our wheel does as well as Kaunda's, but 92 % if it does as badly as Popescu's.
- **Flip point:** in that bad case a nozzle below 72 % gains nothing over 39.6 %.

Not in the model: water escaping sideways, about 5 % with a 1 mm gap, 9 % with 2 mm (ESTIMATE).

**Building it.** All parts are printable. Distance of the nozzle's rear wall from the wheel = gap + 45 mm x (1 - angle / 90°). Round the blade edges, sand the nozzle inside, let air into the housing. A 45 x 50 mm opening clogs less than a 14 mm slot. Sand still wears edges, frost still means draining. Noise was not studied, no patent search was made. Permit: no change.

## Decision and why

**TEST.** Do not change the water table yet; plan with 39.6 %. But test the new shape in L2, not the 14 mm slot.

| Test L2, half size | A: copy of the published wheel and nozzle | B: new wheel and nozzle |
|---|---|---|
| Wheel, 100 mm | 80 mm wide, 18 blades of 3 mm | 25 mm wide, 24 blades of 1.5 mm |
| Throat, wrap, gap | 11.5 mm by the published drawing, 34°, 1 mm. Our model needs 8.5 mm to match the measured water | 22.5 mm, 90°, 0.5 mm |
| Expected at 2 m `[SIM]` | 3.3 L/s, 510 rpm, 0.50 Nm, 41 %. The old test carried over: 3.4 L/s, 462 rpm, 0.55 Nm | 3.3 L/s, 590 rpm, 0.75 Nm, 71 % at most |

- **Measure:** water by weighing over time, head with a clear tube plus the speed head of the pipe, torque with a magnetic brake and a kitchen scale, speed with an optical counter, also without load. All errors together about 1.2 % of the value.
- **A checks the rig:** about 40 % confirms the old test, about 31 % means it left out the speed head.
- **B below 45 %:** drop the idea. **55 % or more:** adopt it. Between: adopt the shape, plan with the measured value. The half-size wheel should read about 4 points lower than the large one `[SIM]`.
- **Free-running above 2.1 times the working speed:** not without a brake or voltage limiter.
- **Rig:** [print files, drawings, parts list and procedure](../test-rig/README.md). In the rig the nozzle of B starts at the top of the wheel, so that the pipe comes in level. In the model this changes the result by 0.2 points.

## Sources

Opened:
- [Jurnal Polimesin 22-6, 2024](https://e-jurnal.pnl.ac.id/polimesin/article/download/5833/4291): printed wheel. Nozzle and blades were scaled by us from its drawing.
- [Kaunda, Kimambo, Nielsen, 2014](http://ijee.ieefoundation.org/vol5/issue2/IJEE_02_v5n2.pdf): nozzle openings, torque lines. Diameter and width worked out by us.
- [Adhikari and Wood, 2018](https://mdpi.com/1996-1073/11/2/267): review, design rules, data of Desai and Dakers.
- [Popescu and others, 2017](https://www.energiazero.org/cartelle/idroelettrico/Flow%20control%20in%20Banki%20turbines.pdf): 1.2 m of drop; also the source for Mockmore.
- [Harefa and others](https://www.atlantis-press.com/article/126013033.pdf): source for the wheel of Sammartano.
- [Desai, abstract](https://www.osti.gov/biblio/7157678) and [Khosrowpanah, abstract](https://www.osti.gov/biblio/7119875): efficiency rises with the wrap of the nozzle.

Not opened: the original papers of Mockmore, Dakers and Sammartano. Pump prices: search result only.
