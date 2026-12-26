# Everything in a closed loop

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE. Nothing was built. Script: [closed_loop.py](closed_loop.py), numbers: [closed_loop.json](closed_loop.json).

![Energy left, and electricity from stove heat](closed_loop.png)

## Question

Water falls through a ram and a generator, and the ram lifts it back up. Can this loop run by itself? If not, what could drive it in a house without a stream?

## Hypotheses

1. With very good parts, something is left for the battery.
2. A side effect (pressure hit, bubbles, magnets) adds the missing energy.
3. The heat of a stove can drive the loop. The rest of the heat still warms the house.

## What is known

| Machine | Result |
|---|---|
| Ram from 26 USD of parts, 2019 | lifts 27 % of its water twice as high as the drop: 55 % of the energy `[MEASURED]` |
| Steam pump "Pulsometer", 1876 | 0.46 % of the steam heat `[MEASURED]` |
| Large liquid-piston pump: hot air pushes the water | 4,400 W of heat lift 4.4 L/s by 3.7 m: **3.7 %** `[MEASURED]` |
| 40 cheap Peltier elements in a stove, cooled by water | **119 W** after its pumps, with 4,250 W into warm water `[MEASURED]` |
| 4 elements on the flue of a 12 kW stove | 15.9 W before its pump `[MEASURED]` |
| Stirling engine Gen70, laboratory | 1,201 W from 4,256 W `[MEASURED]` by the maker |

## How we tested it

`[SIM]` A tank with 1 m³ stands 2 m above the lower water. The ram presses a part to 9.8 m, the generator uses it, and this water runs back into the tank. The script keeps a book of every joule.

| Check | Result |
|---|---|
| Energy book | closes to 0.0 % |
| Perfect ram, exact formula | 20.3 and 20.4 % of the water comes back |
| [Older wave model](../../innovations/magnet_ram.md), all losses set to zero | 94 to 99.7 %, never above 100 |
| Real ram | two numbers fitted to the wave model: 69 and 70 % |

## Result

**1. Alone, the loop stops.** The full tank holds 5.5 Wh: 100 W for 196 seconds, or 0.2 cents.

| 1 m³ in the tank | Runs for | Into the battery |
|---|---:|---:|
| Real parts | 74 s | 1.6 Wh |
| Real ram, no generator | 2 minutes | 0 |
| **Perfect parts** | 89 s | **5.4 Wh: only what was in the tank** |
| Perfect parts, all water pumped back | forever | **0** |

Like money in a wallet: you can pass it around, but it does not grow.

**2. The loopholes** `[CALC]`

| Idea | The number |
|---|---|
| The pressure hit is extra | 4.8 bar, but only 1.3 L are squeezed in: 311 J. The moving water had 311 J |
| Several rams in a row | 70 %, 49 %, 35 % are left |
| Air bubbles | Pressing 1 m³ of air 10 m down takes 19.1 Wh. Rising, it gives 19.1 Wh. Real machines: 19 % |
| Siphon, vacuum, air pressure | The air presses on both ends: gain zero |
| Magnets push | 1 kg holds 22 J, once: 0.2 s of 100 W |
| Flywheel, resonance | They only store. A 10 kg disc: 13 s of 100 W |
| Salt or warm layers | Mixing gives 0.55 kWh per m³, separating by evaporation takes 683 kWh of heat |
| Evaporation, thin tubes | 2,460,000 J to evaporate 1 kg, 108 J when it falls 11 m |

**"118 %" in a patent.** US 9,739,268 and 9,915,179 say that rams can pass 100 %. In their example 0.028 parts of water go up 30 ft and 0.072 parts fall 10 ft. They divide 0.028 x 30 by 0.072 x 10. But the lifted water had fallen 10 ft before, so it gained 20 ft, not 30. Done right, it is 79 %. And claim 1 of the first patent contains a heat source: energy from outside.

**3. With stove heat, a loop can run.** The liquid-piston pump lifts water only a few meters. A ram behind it makes the pressure for our nozzles, and all water returns. From 4.4 kW of heat we expect 67 W `[CALC]`. Peltier elements without any water wheel give almost twice as much.

**Other sources.** Tap water may be used for any purpose unless a rule limits it, but only a registered installer may change the pipes, and 1 kWh takes 37 EUR of water. Warm waste water of 4 people: 1.5 W. 1 m³ from a neighbor 11 m higher: 0.4 cents. A liquid-piston pump in the sun: 0.5 %, a solar module 20 %. Rain, wind and air pressure: nothing new since [step 2](../../RESEARCH.md).

## Try it yourself

About 28 EUR (check valve 12.85 EUR, rest ESTIMATE): a 3/4 inch check valve, a ball valve that you snap shut by hand, a tee with hose fittings. From home: 5 m of hose, two buckets, a scale, a plastic bottle as air cushion. Bucket A stands 60 cm above the valve, bucket B 120 cm. Pour the lifted water back into A and weigh.

| Round | Expected |
|---|---:|
| Start | 10 kg |
| 1, with 40 to 70 beats a minute | 2 to 3 kg `[SIM]`, the 2019 ram 2.7 kg |
| 2 | about 0.7 kg |
| 3 | about 0.2 kg |

Kilograms times height, after and before: we expect 40 to 60 %. The best of 37 points in 2019 was 79 %.

## Money

With mains, 1 kWh from a stove is worth 0.23 EUR: 0.33 EUR less 0.10 EUR for pellets. The stove burns 1,400 hours a year `[SIM]`.

| | Parts | House gains | November to February | EUR per yearly kWh |
|---|---:|---:|---:|---:|
| 4 more solar modules | 760 EUR | 624 kWh | 146 kWh | **1.2** |
| 35 thermoelectric modules in a stove, 100 W | 1,850 EUR, partly ESTIMATE | 131 kWh | 77 kWh | 14 |
| Water loop on the stove, 67 W | 4,560 EUR, partly ESTIMATE | 88 kWh | 48 kWh | 52 |

Solar modules are the cheapest even for winter electricity alone.

**Without mains it is different** `[SIM]`. 100 W day and night, 99 % covered, takes 25 modules and 10 kWh of battery: 8,850 EUR. With 100 W from the stove it takes 5,850 EUR. So this stove generator may cost 3,000 EUR, and it costs 1,850. The water loop may cost 2,165, but it costs 4,560.

## Ideas we rejected

| Idea | Why |
|---|---|
| Steam pump, steam pulse | 11 W from 5 kW. 10 L of water under 5 bar of steam hold 177 kJ, like a small car at 68 km/h. **Do not build this at home** |
| Pop-pop boat | No measured efficiency found |
| Sound engine | 1.9 % `[MEASURED]`, nothing to buy |
| Stirling engine | The best machine, but the Gen70 has no price. The Stirling part of a pellet boiler cost 9,980 EUR in 2016 |

## Decision and why

**No closed water loop is worth building for power.** Alone it gives nothing. On a stove it gives 67 W for the price of two wheels.

- **To understand it:** build the small ram.
- **With mains, without a stream:** buy solar modules.
- **Without mains, with a stove:** thermoelectric modules, no water wheel. Test one first, about 70 EUR (ESTIMATE). We expect 3.2 W with 150 °C between hot and cold side `[CALC]`. Stop below 2.5 W.

Safety: when the cooling pump stops, the water boils. It needs an open vessel or a safety valve. Ask the chimney sweep before you change a stove.

## How sure are we?

| Statement | How sure |
|---|---|
| A loop without a source gives nothing | Certain |
| With mains, solar beats the stove generator | Very likely, by a factor of ten |
| 67 W from the stove loop | Uncertain. One pump of about 1981, never combined with a ram |
| 100 W from 35 modules | Uncertain. They must sit inside the firebox |
| Life of cheap Peltier elements | Open. They reached 229 °C, one seller allows 138 °C (*search result only*) |

## Sources

Opened and read, unless marked.

- [Small ram, Manohar et al., 2019](https://dwes.copernicus.org/articles/12/59/2019/): its "efficiency" is the share of water, we added the heights
- [Pumping engines, table by Houghton](https://openjournals.library.sydney.edu.au/EANSW/article/view/3038/3575): 477.5 lb of steam per hour and horsepower
- [Liquid-piston engines, Oak Ridge ORNL/TM-10475, 1987](https://info.ornl.gov/sites/publications/Files/Pub57231.pdf), Table 1 of the appendix; a [review of 2024](https://semarakilmu.com.my/journals/index.php/fluid_mechanics_thermal_sciences/article/download/6279/5493/63449) says 4.7 % for the same pump
- [119 W stove generator, 2022](https://www.mdpi.com/1996-1944/15/7/2382); [flue pipe generator, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9862598); [sound engine, 2017](https://eprints.whiterose.ac.uk/116171/1/1-s2.0-S0360544217307855-main.pdf)
- [Gen70, November 2026](https://www.pv-magazine.com/2026/11/18/austrian-company-develops-1-2-kw-stirling-based-heat-and-power-system-to-complement-solar-pv-in-winter/); [prices of small power heaters, 2016](https://www.oekotest.de/bauen-wohnen/ratgeber-nano-bhkw_108570_1.html)
- Module GM250-127-14-16: [data sheet](https://static.chipdip.ru/lib/419/DOC021419536.pdf), 7.0 W at 220 °C of difference; [price](https://www.digikey.at/en/products/detail/european-thermodynamics-ltd/GM250-127-14-16/13566745), 30.62 EUR plus tax from 10 pieces
- Patents [US 9,739,268](https://patents.google.com/patent/US9739268B2/en) and [US 9,915,179](https://patents.google.com/patent/US9915179B2/en), both lapsed because fees were not paid
- [Pellet price, December 2026](https://www.topagrar.com/energie/news/pelletspreise-konnten-zum-jahreswechsel-steigen-20032353.html); [water price 2025](https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Umwelt/Wasserwirtschaft/Tabellen/tw-09-entgelt-trinkwasserversorgung-tarifgeb-nach-tariftypen-2023-2025-land-bund.html); [check valve](https://www.hornbach.de/p/rueckschlagventil-3-4-messing/3071827/)
- [Water supply rules, AVBWasserV, sections 12, 15, 22](https://www.gesetze-im-internet.de/avbwasserv/BJNR007500980.html); [EU directive 2014/68, article 4: rules for heated vessels above 2 L and 110 °C](https://gesetze.legal/eu/rl_2014_68_eu/4)
- Air lift pump, 32 % at best: *search result only*. Compressor 60 %: ESTIMATE
