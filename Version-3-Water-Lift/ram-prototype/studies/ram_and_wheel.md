# Can a ram also push a wheel?

Labels: `[CALC]` formula, `[SIM]` simulation, `[MEASURED]` by others, ESTIMATE. **Nothing was built.** Script: [ram_and_wheel.py](ram_and_wheel.py), numbers: [ram_and_wheel.json](ram_and_wheel.json).

## Question

A ram presses 1/7 of its water up. The other 6/7 run away. Can this waste water, or the hammer itself, turn a wheel?

**Short answer:** yes, the hammer can turn a shaft. But a plain slow water wheel needs less water on paper and has no valves. It must still prove itself in a test.

## Hypotheses

1. The waste water still holds energy for a wheel.
2. Ram and wheel can share the drop.
3. The pulses can hit a wheel directly, without air vessel.
4. The wheel itself can be the valve.
5. The ram can push a piston that turns a shaft.
6. **Yardstick:** a slow wheel, filled from above, beats them all.

## What is known

| Test by others | Efficiency `[MEASURED]` |
|---|---|
| Steel wheel filled from above, 3 m, 1913, printed by its maker | 89 to 92 % |
| Small simple wheels, 0.45 to 0.9 m | **25, 42, 45 and 57 %** |
| Pressure wheels at 1.2 m of drop | 50 to 82 % |
| Water hammer pushes a piston and crank, tiny model, 2018 | **0.3 to 1.7 % on average** |

The last one is our idea 5. It turned, but gave almost nothing.

## How we tested it

One model follows the pressure waves in the pipe. Another follows one bucket down the wheel `[SIM]`.

| Check | Result |
|---|---|
| Water hits a wall that gives way at half its speed, exact 100 % | 99.5 % |
| Same ram in our older ram model | 74.5 and 74.8 % |
| Energy adds up | 100.0 to 100.1 % |
| Thin, slow, nearly empty wheel, exact 100 % | 99.4 % |
| Steel wheel of 1913 | best speed right, **efficiency 13 points too low, free-running speed wrong** |

## Result

![Ram and wheel](ram_and_wheel.png)

**1. The waste water is almost empty.** It is 86 % of the water but holds 6 % of the energy. A wheel behind it would give 8 W.

**2. Sharing the drop does not help.** From 10 L/s the slow wheel alone gives 100 W, half and half about 83 W, the ram alone 69 W. Small jumps in the chart come from the search.

**3. Pulsed jets work on paper.** They need 11 to 15 L/s, with a waste valve moved by the shaft. But the jet is about 33 mm thick and needs a new wheel. Only the vessel is saved, about 120 EUR.

**4. The wheel as valve fails.** In a closed pocket the pressure pushes both walls equally, so nothing turns. A disc with openings needs 13 L/s even without any leak.

**5. The ram with a crank works on paper.** The simulation needs 8.6 L/s. We plan with 12 (9 to 19, ESTIMATE), because no machine of this size was ever measured. Its problems:

- 3,100 N on the piston, 46 million strokes and 17,500 km of seal travel a year.
- A gap of 0.5 mm around the piston costs 22 % of the water.
- With a quarter less drop, shaft power falls from 129 to 20 W.

**6. The slow wheel needs 10 L/s** (9 to 13). We plan with 70 % efficiency, cautious 55 %, hopeful 80 %. Below 44 % it is no better than the magnet ram.

**Why?** A ram is a gear made of water: it turns slow power into fast power. A chain and a belt do the same and lose only 9 % (ESTIMATE).

## Money

Prices are mostly ESTIMATES.

| 100 W at 2 m | Water | Cost | EUR per yearly kWh | Payback |
|---|---:|---:|---:|---:|
| Wheel of step 7 | 18.9 L/s | 2,205 EUR | **4.4** | 17 years |
| **Slow wheel** | **10 L/s** | 2,909 EUR | 5.8 | 25 years |
| Ram with crank | 12 L/s | 3,137 EUR | 6.2 | over 80 years, new seals every year |
| Magnet ram | 16 L/s | 3,323 EUR | 6.6 | 31 years |
| Magnet ram and slow wheel | 10 L/s | 4,553 EUR | 9.0 | 68 years |

With less water the order changes (watts, EUR per yearly kWh):

| Water | Slow wheel | Slow wheel, cautious | Step 7 | Magnet ram |
|---:|---|---|---|---|
| 6 L/s | 60 W, 9.6 | 47 W, 12.4 | 31 W, 14.9 | 37 W, 18.4 |
| 10 L/s | 100 W, 5.8 | 79 W, 7.3 | 53 W, 8.3 | 63 W, 10.4 |
| 15 L/s | 104 W, 5.5 | 104 W, 5.5 | 80 W, 5.4 | 94 W, 7.0 |

## Ideas we rejected

| Idea | Why |
|---|---|
| Wheel in the waste water | 8 W |
| Ram above, wheel below | fewer watts, 1,600 EUR more |
| Wheel or disc as valve | no torque, or leaks |
| Piston with freewheel | hits with 7,600 N, 99 times a minute |

## Decision and why

**Below about 15 L/s: test the slow wheel, without a ram.** With more water the wheel of step 7 stays cheaper.

If you also want water uphill, put a small ram beside it. 1,000 L a day, 20 m up, take 0.2 L/s `[CALC]`.

| Slow wheel | 2 m of drop, 10 L/s |
|---|---|
| Wheel | 1,500 mm across, 250 mm wide inside, 22 rpm, 56 Nm |
| 24 buckets | 100 mm deep. Floor: 40 mm straight outward, then a lip to the rim, ending 15° behind. Opening 58 mm |
| Water | level 280 mm above the wheel; wheel 100 mm above the lower water |
| Chain 08B-1 | 320 links around the wheel, pitch circle 1,293.6 mm; 16-tooth sprocket on a spring arm, 440 rpm |
| Toothed belt | 1 : 1.97, 865 rpm, generator unchanged |
| Stop | the end of the channel tips away |

**Test:** full diameter but only 100 mm wide, 4 L/s, brake on the shaft. We expect about 50 W. **Stop below 33 W (45 %)**, or if it runs free above 46 rpm: the magnets would turn too fast.

## How sure are we?

| Statement | How sure |
|---|---|
| The waste water is nearly empty | Very likely |
| The slow wheel reaches 55 % | **Open.** Professional wheels do; of four small simple ones, one did |
| Its free-running speed | **Open.** We calculate 45 rpm, the limit is 46 |
| Ram with crank | Open, only a simulation |
| Prices | Mostly guesses |

The wheel needs a cover against ice and stops in hard frost. Noise, floods and the water permit were not studied.

## Sources

- [Fitz catalog, 1928](https://archive.org/details/1928FitzSteelOvershotWaterWheelCatalog): University of Wisconsin tests, curves read from the scan
- [Roberts et al., 2018](https://eprints.bournemouth.ac.uk/30975/1/renewable-1-BT.pdf): power from water hammer
- [Jurnal Polimesin, 2025](https://e-jurnal.pnl.ac.id/polimesin/article/download/6543/4715): small wheels
- [HYLOW, EU project](https://cordis.europa.eu/project/id/212423/reporting): pressure wheels
- [Quaranta and Revelli, 2017](https://dwes.copernicus.org/articles/10/27/2017/dwes-10-27-2017.pdf) and [Riffaux, 2025](https://thesis.dial.uclouvain.be/bitstreams/c8743b9b-5d85-43f8-9675-71a1f2ea0fea/download): wheel design
- [Chain](https://at.rs-online.com/web/p/rollenketten/2679656), 59 EUR, and [bearing](https://de.rs-online.com/web/p/lagergehause/0146122), 45 EUR: *search result only*
