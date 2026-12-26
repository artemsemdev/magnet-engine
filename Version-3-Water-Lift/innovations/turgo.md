# Printed Turgo wheel with one or two round jets

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE, UNVERIFIED. Nothing was built. Script: [turgo.py](turgo.py), numbers: [turgo.json](turgo.json).

## Question

Can a printed Turgo wheel replace the printed cross-flow wheel at 2 m of drop? Does it save water? Is it fast enough to drop the belt? A Turgo wheel is hit from the side by a round jet. The water leaves on the other side.

## Hypothesis

A Turgo wheel turns 65 to 80 % of the jet power into shaft power, the printed cross-flow wheel 40 %. So it needs 40 to 50 % less water.

## What is known

| Test | Wheel and head | Result, head at the nozzle to shaft | How far we trust it |
|---|---|---|---|
| Bristol thesis, 2023, "Mark 1", cast steel | 100 mm, one 30.7 mm jet, 3 to 5 m | **77 % at 3 m**, 70 % at 4 m, 68 % at 5 m `[MEASURED]` | 3 m: no, see below |
| Same wheel | 15 to 25 m | 58 to 62 % `[MEASURED]` | Good |
| Bristol, 2013, abstract read | wheel 7.5 jets wide, 3.5 m and 1 m | 91 % and 87 %, but **jet** to shaft `[MEASURED]` | Good, laboratory |
| Oregon, 2013, plastic wheels | 131 and 169 mm, 13 to 28 m | over 81 and 85 %, jet to shaft `[MEASURED]` | Good, small jets |
| Surat, India, 2025, **printed** PLA blades | 100 mm, two 14 mm jets, 10 m | **66.5 %** `[MEASURED]` | The best printed value we could read |
| Printed wheel, 2025, *search result only* | 230 mm, 3 m, 0.7 L/s | 20 % | Not read. A warning |
| Bristol field test, 2023 | 20.6 m | 34 to 48 %, water to wire `[MEASURED]` | Good |

**Is 77 % at 3 m believable?** Do not plan with it.

- Head means pressure in the pipe in front of the nozzle. Screen, pipe and the fall below the wheel are not included.
- At 3 m the shaft gave 1.5 Nm. The sensor was made for 50 Nm. The thesis states ±1.4 %, but only for 19.5 m. We get about ±4 points at 3 m `[CALC]`.
- We fitted all 79 points. A constant sensor error of 0.38 Nm explains them (1.5 points of scatter). Then the wheel has 58 % at every head. A real gain at low head explains them as well (1.2 points). The data cannot decide. We found no physical reason for a gain, and Oregon saw none from 13 to 28 m.

![Two explanations, and water against speed](turgo.png)

## How we tested it

`[SIM]` The model cuts the jet into threads. Each thread meets a blade, turns on it and leaves. Losses: blade edges, impact, friction, leaving speed. Narrow gaps between blades force a steeper exit.

| Check | Result |
|---|---|
| Huge wheel without losses | 89.0 and 99.7 %, exact theory the same |
| Energy | adds up to 100 % |
| Roomy wheels, Bristol 2013 and Oregon | -2 to +3 points |
| **Compact Mark 1 wheel** | **14 points too high** |
| **Printed wheel from India** | **12 points too high** |
| Best speed / jet speed | 0.45 to 0.55, measured 0.45 to 0.56 |
| Jet angle wrong by 4 to 6° | model 0 to 4 points, Oregon lost almost 10. **Do not use the model for tolerances** |

So we correct the model. Compact wheels get a factor of 0.80 from Mark 1. It fades to 1.0 at 7.5 jets (straight line: ESTIMATE). **Cautious** adds a factor of 0.85, as in the printed test from India. **Hopeful** adds none.

## Result

**With belt, 100 W into the battery**, wheel 6 jets wide, 11 blades, two jets, unchanged generator `[SIM]`:

| Drop | Reference | Turgo, cautious | Turgo, hopeful | Jets, pitch circle, speed (cautious) |
|---:|---:|---:|---:|---|
| 1.5 m | 26.3 L/s | 16.6 L/s | 13.7 L/s | 48 mm, 288 mm, 158 rpm |
| **2 m** | **18.9 L/s** | **11.3 L/s** | **9.6 L/s** | 36 mm, 216 mm, 256 rpm |
| 3 m | 12.1 L/s | 7.2 L/s | 6.1 L/s | 26 mm, 153 mm, 454 rpm |
| 4 m | 8.9 L/s | 5.3 L/s | 4.6 L/s | 20 mm, 122 mm, 663 rpm |

At 2 m only 1.67 m reach the nozzle. We plan with 68 % from there to the shaft. Water to battery: 45 %, reference 27 %. Running free, the generator reaches 1,713 rpm and 52.3 V. Limits: 1,814 rpm and 57 V.

**Without belt**, wheel on the generator shaft, new winding, coil at most 65 °C `[SIM]`:

| Drop | Turgo, cautious | Turgo, hopeful | 80 mm cross-flow wheel without belt |
|---:|---:|---:|---:|
| 1.5 m | 48 W, 10.6 L/s | 51 W, 9.6 L/s | 59 W, 15.0 L/s |
| **2 m** | **65 W, 10.1 L/s** | 70 W, 9.0 L/s | 71 W, 12.9 L/s |
| 3 m | 100 W, 9.4 L/s | 100 W, 7.9 L/s | 90 W, 10.5 L/s |
| 4 m | 100 W, 5.4 L/s | 100 W, 4.5 L/s | 105 W, 9.0 L/s |

The generator needs about 750 rpm for 100 W. At 2 m the compact wheel reaches 500. Three to five smaller jets do not help. From 3 m on the belt can go, but at 3 m the coil is at its limit.

**Is it still simple?** `[CALC]`

| | |
|---|---|
| Pipes | Two jets need a tee, bends and two aimed nozzles. One 51 mm jet needs none, but a wheel 400 mm across |
| Dry months | Close one jet: half the water, about half the power |
| Leaves | The nozzle opens from 14 to 36 mm. But the gaps where water leaves the wheel are only 12 mm, and long leaves can hang on the blades. A screen stays necessary |
| Bending | 29 N per jet, 270 million hits a year. A free ASA blade sees 2.3 MPa, 2.2 are allowed. An outer ring brings it down to 0.6 |
| Gravity | bends the jet by 2° on 12 cm. Aim the nozzle flatter |
| Sand, frost, noise | No data on sand wear of printed blades. Drain it in hard frost. Noise was not studied |
| Rights | The thesis is CC BY-NC-ND: do not copy its blade. According to the thesis the basic Turgo patent ended in 1983; we made no patent search. Water permit as for the reference |

**Money.** Our parts list comes to the same 690 EUR for the water part (ESTIMATE): smaller pipe, less plastic, but tee, bends and hub.

| At 2 m | Cost | Power | House gains | EUR per yearly kWh | Payback |
|---|---:|---:|---:|---:|---:|
| Reference, 19 L/s | 2,205 EUR | 100 W | 506 kWh | **4.4** | 17 years |
| Turgo with belt, 11.3 L/s | 2,205 EUR | 100 W | 506 kWh | **4.4** | 17 years |
| Turgo without belt, 10.1 L/s | 2,060 EUR | 65 W | 331 kWh | 6.2 | 30 years |
| Turgo, two generators, 18.9 L/s | 3,605 EUR | 168 W | 816 kWh | 4.4 | 16 years |

**With enough water the saving is worth nothing**, because one generator stops at 104 W. A second one costs 4.5 EUR per extra yearly kWh. Solar modules cost 1.2. With little water it counts:

| Water at 2 m | Reference | Turgo, cautious | Turgo, hopeful |
|---:|---|---|---|
| 8 L/s | 42 W, 10.7 EUR | 71 W, 6.1 EUR | 83 W, 5.2 EUR |
| 10 L/s | 53 W, 8.3 EUR | 89 W, 4.9 EUR | 104 W, 4.2 EUR |
| 12 L/s | 64 W, 6.9 EUR | 104 W, 4.2 EUR | 104 W, 4.2 EUR |

## What decides it

**The efficiency of a home-printed roomy wheel with a jet above 30 mm at 2 m.** Nobody has published it, as far as we found. Below 40 % it needs more water than the reference. If the cross-flow wheel reaches its hoped 50 %, the limit is 51 %. The printed test we could not read (20 %) would lose clearly, but it made only about 4 W `[CALC]`.

**Weakest points of this study:** the model misses compact and printed wheels by 12 to 14 points. The factor for printing rests on one test at 10 m with 14 mm jets. Sizes of other people's blades are partly ESTIMATES.

## Decision and why

**TEST, for places at 2 m with 8 to 15 L/s. Keep the belt. REJECT the compact wheel without belt below 3 m.**

**The test** runs on the same [test rig](../test-rig/README.md) as the cross-flow wheels (L2): one wheel with a 180 mm pitch circle, 11 blades and an outer ring, and one 30 mm nozzle. This is the largest wheel that fits a printer bed of 256 mm. With 2 m of water in front of the nozzle: 4.3 L/s, about 336 rpm, 84 W in the water. We expect 55 W on the brake (cautious). The shaft of the rig lies flat, that costs 2 points against a standing shaft. **Stop if** the wheel stays below 54 % (a quarter less water than the reference, counted for a standing shaft), or runs free more than 2.1 times as fast as at its best speed. Turn all wheels on the same day. The best one goes into the design.

## Sources

Opened and read, unless marked.

- [Butchers, 2023, Bristol thesis](https://research-information.bris.ac.uk/ws/files/283662352/Final_Copy_21_03_23_Butchers_J_PhD_Redacted.pdf), pages 189 to 203, points read from the vector charts
- [Williamson, Stark, Booker, 2013](https://ideas.repec.org/a/eee/appene/v102y2013icp1114-1126.html), abstract only
- [Cobb and Sharp, 2013, Oregon](https://ideas.repec.org/a/eee/renene/v50y2013icp959-964.html), full text read in a [public copy](https://www.slideshare.net/slideshow/impulse-turgo-and-pelton-turbine-performance-characteristics-and-their-impact-on-pico-hydro-installations/45165540)
- [Lakdawala et al., 2025, printed blades](https://dergipark.org.tr/en/download/article-file/5349409)
- [Williamson, Stark, Booker, 2011, choice of turbine](https://ep.liu.se/ecp/057/vol6/001/ecp57vol6_001.pdf): one-jet Turgo best above 1.5 m
- [Printed Turgo at 3 m, 2025](https://www.sciencedirect.com/science/article/pii/S2772671125002335): *search result only*, the site refuses automated access
