# A ram without water hammer: two car tires take turns

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE. Nothing was built. Script: [diaphragm_pump.py](diaphragm_pump.py), numbers and all dimensions: [diaphragm_pump.json](diaphragm_pump.json).

## Question

A ram stops a long column of water with a bang. Can the same 2 m of drop press the water up slowly and quietly? A large soft wall is pushed by a lot of water. It pushes a small wall that presses a little water to 9.8 m.

## Hypotheses

1. Slow pushing wastes less than hammering.
2. Magnets can snap the valve over, so it never hangs in the middle.
3. The parts can be bought: a car tire as the large wall, a truck air spring as the small one.
4. The same tires could turn a crank. Then no nozzle and no nozzle wheel are needed.

## What is known

| Machine | Result | How far we trust it |
|---|---|---|
| Bunyip, a tire as large wall, 1.2 to 2.2 m of drop | 30 to 50 % `[MEASURED]` in the field, read from videos | Fair |
| Glockemann, rubber wall, also uses the push of its long pipe | 31 % at 0.6 m, 68 % at 1.6 m of drop `[CALC]` from maker data | Fair |
| High Lifter, two pistons, 4 to 43 m of drop | 78 % in the maker's own example `[CALC]` | Fair, not independent |
| Old water engines, encyclopedia of 1911 | large 66 to 85 %, small ones probably not above 50 % | A warning |

**Why does the Bunyip stay at 50 %?** Its tire needs only about half of the water that runs through `[CALC]`. The rest escapes while the tire falls back. So we use two that take turns.

## The machine

Two tires lie between fixed end plates and a moving frame. One fills and pushes the frame. The frame squeezes an air spring full of water, and empties the other tire. At the end of the stroke a spring pulls the valve off its magnet, and it jumps to the other side.

The valve has two discs on one rod. The water pushes them in opposite directions with the same 470 N, so the rod itself is free. No sliding seal, no long pipe, no anchor block.

## How we tested it

`[SIM]` The model follows water, frame, valve rod, springs, magnets, rubber and leaks through every stroke.

| Check | Result |
|---|---|
| Energy | adds up within 0.5 % |
| Almost no losses | 91.0 %, the areas allow 93.1 % |
| High Lifter: three constants fitted on two curves, six others predicted, 38 points | water 7 % too high on average, from -42 % near standstill to +28 % |

This checks the way we calculate. Friction and softness of our own rubber parts stay ESTIMATES.

## Result

![The tire pump](diaphragm_pump.png)

**The model reaches 80 %. We plan with 66 %** (59 to 74 % in 9 of 10 random draws, with up to 20 % taken off for a home-made machine, ESTIMATE).

| 100 W at 2 m | Water, planned | Range |
|---|---:|---:|
| Wheel of step 7 | 18.9 L/s | up to 24 |
| New ram | 16 L/s | 14 to 20 |
| **Tire pump** | **16.5 L/s** | 15 to 19 |
| **Tires and crank** | **11.4 L/s** | 10 to 13 |
| Turgo wheel | 11.3 L/s | 10 to 11 |

- **Size:** tire area 0.22 m², spring area 0.044 m², stroke 90 mm, 35 strokes a minute. Holes in the valve: 180 mm.
- **The snap matters.** It takes 0.06 s. With weak magnets the water runs straight through the half-open valve, and 80 % become 66 %.
- **Little water is no problem.** At a quarter of the flow the pump makes 9 strokes a minute and keeps its 80 %. Nothing has to be tuned. A machine of one third of the size, with wheelbarrow tires, reaches 77 %.
- **It starts again by itself** from all 28 positions we tried. The energy for the snap is in the spring, not in the water.
- **Softer than a ram:** the pressure swings by 0.36 bar, in the ram by 1.4 bar.

**Forces** `[CALC]`: each tire pushes with 4,100 N, for a moment 5,700 N. 30 mm plywood and four M16 rods hold that easily.

**Life is the weak point.** 9 million cycles a year. A car tire turns 20 million times in 40,000 km, so the tire may last. One published test asks truck air springs for only 2 million cycles at ±50 mm (*search result only*), at much higher pressure. Nobody can say how long ours would last.

**Truck air springs cannot replace the tires.** They do not fold properly below 0.7 bar, says the maker. The large side has 0.18 bar, the small side 0.96.

**The crank** turns at 14 rpm, the generator needs 865. That is a gear of 1:64. Without load it would run 3.8 times as fast, and the magnets allow 2.1 times. A fixed throttle makes it safe, but it costs 2 L/s.

## Money

The water part costs 1,562 EUR, mostly ESTIMATE. By chance that is as much as for the new ram.

| 100 W at 2 m | Cost | EUR per yearly kWh | Payback |
|---|---:|---:|---:|
| Wheel of step 7 | 2,205 EUR | 4.4 | 17 years |
| New ram | 3,323 EUR | 6.6 | 31 years |
| **Tire pump** | **3,321 EUR** | **6.6** | **43 years** |
| **Tires and crank** | **3,171 EUR** | **6.3** | **30 years** |

All give the house 506 kWh a year. The pump pays back later than the ram because we count 90 EUR a year for new rubber. At 10 L/s the pump gives 61 W, the ram 63, the wheel 53, the crank 88, a Turgo wheel 89.

## Ideas we rejected

| Idea | Why |
|---|---|
| Crank | Works on paper, but a plain overshot water wheel would need about 9 L/s with the same gear and no valves |
| Beam with two buckets | Uses only 1.43 of 1.88 m, needs 16 L/s and 23 strokes a minute |
| Large bag in the pond, 1.2 x 1.2 m | Pushes with 26,600 N, the weight of 2.7 tons |
| Pistons with sliding seals | Friction eats about 0.3 m of the drop, sand wears them |
| Flat rubber sheet as large wall | Bulges by 15 mm and wastes 1.5 L per stroke |

## Decision and why

**KEEP AS PLAN C, next to the ram. Do not build it at full size.** It needs as much water and money as the ram, and it has more rubber that wears. It is the better choice only where noise, a changing stream or a missing place for a 10 m pipe decides.

**Two things are worth taking over:** the valve with two balanced discs and magnets, and the vessel with a membrane.

**A small test can decide it:** one third of the size, wheelbarrow tires 4.00-8, 4 L/s at 2.0 m, a tap that holds 9.8 m. We expect 0.63 L/s behind the tap `[SIM]`. **Stop below 0.47 L/s, 58 %.** Then let it run for 2 million cycles, about 12 weeks.

## How sure are we?

| Statement | How sure |
|---|---|
| It needs a stream, it cannot run in a circle | Certain |
| The valve snaps and restarts | Likely, if no branch gets in |
| 59 % and more | Open. The measured relatives reach 30 to 50 % |
| Rubber lasts longer than a year | Open, the largest risk |
| The wheel is cheaper per watt | Likely, about 5 to 1 |

## Sources

Opened and read, unless marked.

- [Bunyip study, Inventions 8-147, 2023](https://www.mdpi.com/2411-5134/8/6/147/htm): field data in table 4
- [Glockemann pump, British Columbia, factsheet of 2006](https://bac-lac.wayback.archive-it.org/web/20061229033256/http://www.agf.gov.bc.ca/resmgmt/publist/500series/590305-10.pdf)
- [High Lifter H44 and H49](https://www.high-lifter.com/about_hl/charts/hl44_49.htm): curves read from the picture
- [Encyclopædia Britannica 1911, Hydraulics, sections 175 and 178](https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Hydraulics)
- [Firestone air springs, engineering manual, 2022](https://www.firestoneairide.com/content/dam/fsip/pdfs/airstroke/EMDG_Metric_2022.pdf): water allowed, area, 0.7 bar
- [Fatigue of air springs](https://www.dlib.si/stream/URN:NBN:SI:DOC-NLTWVE51/be0ac622-fe10-419e-afc0-4db291d3e194/PDF): 2 million cycles, *search result only*
- Overshot wheels, 85 %: [Müller and Kauppert, 2004](https://eprints.soton.ac.uk/53600), *search result only*
- Prices, *search results only*, December 2026: air spring 63.05 EUR, vessel 59.95 EUR, magnet 14.19 EUR
