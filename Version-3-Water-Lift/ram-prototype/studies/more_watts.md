# More watts for the same money: the generator behind the ram

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE. **Nothing was built.** Script: [more_watts.py](more_watts.py), numbers: [more_watts.json](more_watts.json).

> [!NOTE]
> This study is about the first, large [magnet ram](../../innovations/magnet_ram.md) with one pipe of 200 mm. The numbers of the module in this folder are in [e6_money.json](../proof/e6_money.json).

## Question

The generator with its box costs 1,759 EUR, more than half of the ram machine. Its coils stop at 104 W. A ram gives us cold water and a free choice of pressure. How do we get more electricity per euro?

## Hypotheses

1. A water tube at the rim of the coils doubles the power of one generator.
2. More pressure saves stream water.
3. A bought nozzle wheel pays for itself.
4. A ram that can be stopped makes half of the connection box unnecessary.

## What is known

| Source | Result |
|---|---|
| Stellenbosch, 2001, generator without iron in the coils | 383 W of heat, coils only 23 °C warmer, with fresh air `[MEASURED]` |
| Durham, 2010, rubber with 16 % aluminum powder | conducts heat 0.33 W/mK `[MEASURED]` |
| Surat, 2025, **printed** buckets, 100 mm, 10 m | Pelton 63 to 69 %, Turgo 67 to 72 %. Jet angle wrong by 5°: 3 to 5 points less `[MEASURED]` |
| Oregon, 2013, bought wheels, 13 to 28 m | Pelton 69 %, plastic Turgo 77 to 80 % `[MEASURED]`, converted from jet to pressure `[CALC]` |
| Small-hydro guide of ESHA | Pelton and Turgo wheels without load run 1.8 to 1.9 times as fast |
| Elgammi and Hamad, 2022, abstract | A device like a ram drove a 10 W Pelton wheel |

## How we tested it

We took the generator model of version 1 and the ram model of the [first ram study](../../innovations/magnet_ram.md). New: each coil is cut into 40 rings, so a cold rim can be added.

| Check | Result |
|---|---|
| Version 1 at 100 W, 35 °C air | coil 57 °C, same as before |
| Heat in = heat out | yes |
| Coil cooled only at the rim, exact formula | 21.95 °C, both |
| Formula for filled resin against Durham | 0.339, measured 0.329 |
| Air cooling against Stellenbosch | ours is 3.6 times weaker: cautious |

## Result

![Cooling, blocked nozzle and cost](more_watts.png)

**1. Cooling works.** `[SIM]` Highest power with no turn above 65 °C, 35 °C air, 22 °C water (ESTIMATE):

| Cooling | Limit | If the air cools 40 % worse |
|---|---:|---:|
| As built | 105 W | 74 W |
| Fresh air through the housing | 142 W | 109 W |
| Flat copper tube, plain resin | 208 W | 195 W |
| **Flat copper tube, resin with aluminum powder** | **252 W** | **242 W** |

At 227 W the tube carries 24 W away. The magnets stay at 39 °C and make less than 0.1 W of heat in the tube. Efficiency falls from 87 to 84 %, the voltage stays at 20 V. A badly made tube still allows 151 W.

A correction: 104 W holds only if the battery input pulls the voltage down to 16 V. At the best voltage it is 122 W. We keep the strict rule.

**2. Pressure matters little.** `[SIM]` One ram, 2 m of drop, 16 L/s:

| Behind the ram | Battery gets | Free speed | Highest voltage, 24 turns |
|---:|---:|---:|---:|
| 6 m | 73 W | 1,098 rpm | 34 V |
| 9.8 m | 107 W | 1,618 rpm | 49 V |
| **11.5 m** | **112 W** | 1,780 rpm | 54 V |
| 15 m | 112 W | 2,067 rpm | 63 V, forbidden |

The ram model scatters by ±4 points, so from 10 to 20 m all are equal. We take 11.5 m: fast enough for less copper loss, slow enough for the battery.

**3. A danger we found.** A ram pushes a fixed amount of water, not a fixed pressure. If one of two nozzles is blocked, pressure climbs from 10 to 14 m. If the battery then takes nothing, version 1 reaches **62 V. The battery allows 60.** With both nozzles shut we get about 45 m `[SIM]`. So the two motor valves of version 1 are wrong behind a ram. A relief valve is necessary. With it and 22 turns the voltage stays at 54 V.

**4. The ram can be stopped.** Hold **one of ten discs** open: delivery falls to zero, pressure to 1.8 m `[SIM]`. The water pushes on this disc with 81 N `[CALC]`.

**5. Nozzle wheel.** 65 % is confirmed for printed wheels. For 100 W we need 14.1 L/s from the stream at 65 %, 12.1 at 75 %, 11.3 at 80 %. A bought wheel with 80 % costs about 500 EUR with freight (ESTIMATE) and brings 117 kWh more a year.

## Money

**The box** shrinks from 996 to **607 EUR**. Out: motor valves, isolator, large controller, mains supply, spare fuse. In: relief valve, three heat switches, holding magnet. Several prices are ESTIMATES. Ranges in brackets: ram -15 to +8 %, nozzle wheel 60 to 70 %, bad or good tube, cost +15 to -10 %.

| Set | Stream | Cost | Power | EUR per yearly kWh |
|---|---|---:|---:|---:|
| Ram, today | 2 m, 16 L/s | 3,323 | 104 W | 6.3 |
| **Ram, new** | 2 m, 16 L/s | 2,967 | 112 W | **5.3** (4.2 to 7.6) |
| **Ram, new** | 3 m, 16 L/s | 2,992 | 170 W | **3.6** (2.9 to 5.1) |
| **Ram, new** | 4 m, 16 L/s | 2,992 | 221 W | **2.9** (2.4 to 4.5) |
| Two rams, two old generators | 2 m, 32 L/s | 6,226 | 208 W | 6.4 |
| **Two rams, one new generator** | 2 m, 32 L/s | 4,136 | 209 W | **4.2** (3.5 to 6.2) |
| Wheel of step 7, today | 2 m, 18.9 L/s | 2,205 | 99 W | 4.4 |
| Wheel, lean box | 2 m, 18.9 L/s | 1,924 | 102 W | 3.7 |
| Wheel, lean box, cooled | 3 m, 16 L/s | 1,958 | 133 W | 3.0 |
| Wheel, twice as wide, cooled | 2 m, 38 L/s | 2,383 | 193 W | 2.6 |

**To be fair:** cooling, better diodes and the lean box help the wheel just as much. It stays cheaper. The ram wins only on water: 170 against 133 W from the same 16 L/s at 3 m.

## Ideas we rejected

| Idea | Why |
|---|---|
| Plate that swings into the jet at over-speed | Works (13 to 19 N per jet), but stopping the ram is cheaper |
| Bought nozzle wheel at 2 m | 4.3 EUR per extra yearly kWh, a second ram brings it for 2.8. First test a printed Turgo |

## Decision and why

**BUILD the cooled generator.** The tube costs 33 EUR. Above 130 W add 25 EUR for larger nozzles, hoses and fuse (ESTIMATE). At 2 m with one ram cooling only adds safety. From 3 m, or with two rams, it replaces a second generator.

1. **Tube:** 1 m of soft copper, 6 x 1 mm, pressed to 8.5 mm height, laid in the wire channel around the coils, with polyimide tape. Channel 10.4 instead of 7 mm deep. Fill with epoxy and 140 parts of aluminum powder to 100 parts of resin. Insulation test at 500 V before use. 10 mL/s of water through a strainer. Drain it in frost.
2. **Winding:** 22 turns of 10 strands. Magnet cages in polycarbonate.
3. **Pressure:** 11.5 m behind the ram. Two nozzles of 9.3 mm at 2 m, 11.7 mm at 3 m, 13.7 mm at 4 m.
4. **Relief valve:** opens at 13 m (1.3 bar), bore 25 mm, no shut-off valve in front of it.
5. **Stop:** a 120 N spring opens one disc. A holding magnet keeps the spring back. No current means the ram stops. **Corrected later:** this empties the pond, and afterwards all valves hang open. The [autopilot study](autopilot.md) lifts all valves shut instead, and without current the ram keeps running.
6. **Hot coils:** three heat switches of 60 °C in series with this magnet. Without cooling water the coils would reach 103 °C at 227 W, but not 60 °C before about 4 minutes `[CALC]`.
7. **Keep** the 57.5 V trip board, the fuse and the surge arrester.

## How sure are we

- **Least sure:** the thin gap between coil and tube. We assumed 0.5 mm. **Test first:** cast one coil with its piece of tube, a sensor in the innermost turn, wrapped in foam. Send 2 W through it. We expect 27 °C above the water. Above 42 °C it is no better than plain resin (208 W), at 76 °C it is our bad tube (151 W).
- The ram itself. No ram of this kind was ever measured.
- The stop is only simulated, the relief valve was counted as a perfect one. Test both before the battery is connected.

## Sources

- [Lakdawala et al., 2025, printed buckets](https://dergipark.org.tr/en/download/article-file/5349409)
- [Cobb and Sharp, 2013, Oregon](https://www.slideshare.net/slideshow/impulse-turgo-and-pelton-turbine-performance-characteristics-and-their-impact-on-pico-hydro-installations/45165540)
- [Wang, Dobson, Kamper, 2001, Stellenbosch](https://scielo.org.za/pdf/rd/v17/09.pdf)
- [Lim, 2010, Durham thesis](https://etheses.durham.ac.uk/id/eprint/387/1/Combined-PhD_Thesis-Final_version.pdf)
- [ESHA guide, part 2](https://canyonhydro.com/images/Part_2_ESHA_Guide_on_how_to_develop_a_small_hydropower_plant.pdf), table 6.6
- [Elgammi and Hamad, 2022](https://ideas.repec.org/a/eee/renene/v195y2022icp1-16.html), abstract only
- Prices opened: [Harris wheel, 383 USD](https://nooutage.com/HydroElGen.htm), [plastic Turgo wheel, 425 USD](https://www.microhydropower.com/?p=560), [aluminum powder](https://www.r-g.de/en/art/210160), [cable](https://www.elektrikshop.de/solarkabel-10mm2.html). *Search result only:* copper tube, heat switches, steel cabinet
