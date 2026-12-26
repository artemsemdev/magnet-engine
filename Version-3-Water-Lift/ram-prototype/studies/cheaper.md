# Can the ram make cheaper electricity than a small wheel?

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE. Nothing was built. Script: [cheaper.py](cheaper.py), all numbers: [cheaper.json](cheaper.json). Prices of 2026-12-26.

> [!NOTE]
> **All numbers were calculated again after the last changes of the module.** The starter magnet lets the ram take more water for the same result, and the [parts list](../parts-list.csv) says 1,059 EUR. The first version of this study was kinder to the ram: 8.0 EUR per yearly kWh at 2 m, close to the wheel. That was too good.

## Question

In our first count one ram module at 2 m of drop brings only 25 W into the battery and costs 19.3 EUR for every kWh the house gains per year. The wheel of step 7 costs 12.7 with the same water. Where do the watts and the money get lost, and what can be left out?

**Goals, EUR per yearly kWh:** below 8.7 at 2 m and 6 L/s, below 6.0 at 2 m and 12 L/s, below 4.0 at 4 m and 6 L/s.

**Short answer:** the cost of the ram falls by 20 to 50 %. But most savings are in the generator and the box, so the wheel gets them too. **The ram is not cheaper than the wheel in any of the three cases.** Only the first, weaker design came close, at 4 m with 6 L/s.

## Hypotheses

1. The generator is too large for 0.6 L/s and wastes half of the power.
2. Fewer magnets, less copper or a bought motor make it cheaper.
3. A ram that stops when one valve is held open needs almost no electronics.
4. Several rams can share a block, a lid and an air vessel.

## What is known

| Fact | Source | How far we trust it |
|---|---|---|
| One disc stuck open: the ram stops and presses no water | [e5_module.json](../proof/e5_module.json) `[SIM]` | Good |
| All discs shut: the ram stops too. It needs a hand to start again | the same `[SIM]` | Good |
| Printed nozzle wheels, one jet: Pelton 65 %, Turgo 68 % | Printed buckets, 10 m, 2025 `[MEASURED]` | Fair, another size |
| Hoverboard motor: 16 rpm per volt, 0.18 ohm | Guide of a motor driver maker | Good |
| Scooter motor of 350 W: takes 60 W more than it gives at 640 rpm, or worse, even with a small load | Journal paper, 2026, table 5 `[MEASURED]` | Fair, includes its driver |
| Scooter motor on a small wind rotor: never more than 2 W, hard to start | Student report, 2021 `[MEASURED]` | A warning, little wind |
| Resin of the coils gets soft above 85 °C | Data sheet used in version 1 | Good |

## How we tested it

The script uses the generator model of version 1, the heat model of [more_watts.md](more_watts.md) and the ram results of [e5](../proof/e5_module.json). The money is counted as in [e6_money.py](../proof/e6_money.py).

| Check | Result |
|---|---|
| Watts into the battery, four working points, against more_watts.py | 36.9 / 36.8, 38.8 / 38.6, 78.4 / 78.1, 31.9 / 31.8 W |
| Highest voltage without load at 11 m, against version 1 | 55.33 / 55.33 V |
| All nine wheel cases of the first e6 | the same within rounding |
| All nine ram cases of the first e6 | were within 6 %. With the starter magnet the ram takes more water, now up to 34 % dearer |

**Two prices for one module.** This study began with the first design: 610 EUR, and 520 for every further one. Meanwhile the module became stronger. The [parts list](../parts-list.csv) now says 1,059 EUR, a further one 969. Both are shown, because this decides the result.

## Result

![Cost before and after](cheaper.png)

| Same water for all | | Cost, EUR | Watts | EUR per yearly kWh |
|---|---|---:|---:|---:|
| **2 m, 6 L/s, goal 8.7** | Ram before | 2,155 | 25 | 19.3 |
| | **Ram new, first design** | 1,707 | 31 | **9.7** |
| | **Ram new, module of today** | 2,158 | 31 | **12.3** |
| | Wheel before / new | 1,925 / 1,388 | 32 / 32 | 12.7 / **7.8** |
| | Slow wheel, untested, before / new | 2,629 / 2,246 | 60 / 62 | 8.7 / **6.6** |
| **2 m, 12 L/s, goal 6.0** | Ram before | 2,700 | 59 | 9.0 |
| | **Ram new, first design** | 2,307 | 64 | **6.8** |
| | **Ram new, module of today** | 3,231 | 64 | **9.5** |
| | Wheel before / new | 1,925 / 1,505 | 64 / 65 | 6.0 / **4.3** |
| | Slow wheel, untested, before / new | 2,629 / 2,257 | 104 / 104 | 5.0 / **4.2** |
| **4 m, 6 L/s, goal 4.0** | Ram before | 2,155 | 81 | 5.2 |
| | **Ram new, first design** | 1,887 | 85 | **4.2** |
| | **Ram new, module of today** | 2,401 | 85 | **5.3** |
| | Wheel before / new | 1,925 / 1,459 | 64 / 69 | 6.0 / **3.96** |

"Ram before" is the first design with the old box and the newest run of e5. "Wheel new" is built narrower for this water and has the same generator and box as the ram.

- **First design:** all three goals missed, by 11 %, 14 % and 5 %.
- **Module of today:** missed by 41 %, 59 % and 34 %.
- **Against the wheel** the module of today is 58 % behind at 2 m and 6 L/s, 35 % at 4 m, and more than twice as dear at 12 L/s.
- **Payback at 2 m and 6 L/s stays hopeless:** 357 years for the ram, 73 for the wheel. At 4 m it is 25 and 18 years.

### 1. The generator is not the problem

One module, 0.62 L/s at 0.96 bar `[CALC]`:

| | Watts |
|---|---:|
| Water in front of the nozzles | 56.5 |
| Lost in the nozzle wheel | -19.8 |
| Lost in diodes, eddy currents, bearings, copper, air | -5.2 |
| **Into the battery** | **31.5** |

**The generator keeps 86 %.** Our first count read 25 W, because its line was made for other diodes and starts at an invented point. So 6.7 W are no change to the machine, only a better reading.

What brings more?

| Change | Watts | Verdict |
|---|---:|---|
| Base: 22 turns, Schottky diodes | 31.4 | |
| One nozzle with a hose of 32 mm | 31.3 | Yes: cheaper, and a hole of 7.8 mm clogs less easily than two of 5.5 mm |
| Half the copper | 31.3 | Saves nothing, the shop sells 1 kg at least |
| 1 mm of air in place of 2 | 31.2 | No gain |
| Nozzle wheel of 100 mm / 200 mm | 30.3 / 31.6 | Keep 150 mm |
| Transistors in place of diodes | 33.1 | 102 EUR for 2 W, no |
| Nozzle wheel with 70 % in place of 65 % | 33.9 | **The best place to look** |
| 7 m of pressure in place of 9.8 | 34.9 | Takes 10 % more water, so no gain per liter |

Hypothesis 1 is wrong.

### 2. A cheaper generator

| Generator | Turns | One module | Saves |
|---|---:|---:|---:|
| 32 magnets, as designed | 22 | 31.4 W | |
| 24 magnets, 9 coils | 40 | 31.4 W | 13 EUR |
| 16 magnets on one disc, plain steel opposite | 39 | 31.1 W | 26 EUR |

All stay below 56 V without load. Magnets are only 3 % of the money, so new drawings are not worth it. What helps is cheaper plastic, no ball valves and one nozzle: together 102 EUR.

**A bought hub motor could save more than everything else in the generator.** With motor (55 EUR, *search result only*), housing and larger nozzle wheel (ESTIMATE) the machine costs 354 EUR less. It gives 24 V at 377 rpm and at most 57 V without load. But iron in the coils brakes, and nobody publishes how much:

| Drag of the motor | Into the battery | EUR per yearly kWh, first design / module of today |
|---:|---:|---:|
| 0.1 Nm | 30 W | 7.9 / 10.7 |
| 0.2 Nm | 27 W | 8.9 / 12.1 |
| 0.3 Nm | 23 W | 10.3 / 13.9 |
| 0.5 Nm | 16 W | 15.2 / 20.6 |
| 0.9 Nm, from the 60 W above | 1 W | nothing left |

**Rule: below 0.2 Nm at 380 rpm the hub motor wins.** That is a one-hour test. The wheel could use the same motor.

### 3. The box needs no electronics

What happens if nobody comes and the water keeps running, on a day of 35 °C? Hottest turn of the coils `[SIM]`:

| Machine | Trip board has fired | Wires shorted | Plug pulled |
|---|---:|---:|---:|
| Limit | 65 °C | 85 °C | 65 °C |
| Ram, 1 module, 2 m | 43 | 49 | 50 |
| Wheel, 6 L/s, 2 m | 43 | 46 | 52 |
| Ram, 2 modules, 2 m | 57 | **97** | 50 |
| Wheel, 12 L/s, 2 m | 57 | **89** | 52 |
| Ram, 1 module, 4 m | **70** | **153** | 50 |

So there are two boxes:

- **Box A, 284 EUR, for one module at 2 m:** rectifier, capacitors, trip board, fuse, varistors, relief valve, plastic box, cable. No controller, no battery, no magnet, no sensors. To stop: shut the [flap](../build.md) of the drive pipe. Do not hold a valve open, that empties the pond. It needs 0.5 W in place of 5 W.
- **Box B, 324 EUR, for everything larger:** the same, plus a plate that turns the jet away. A small holding magnet runs on the generator itself, in series with three heat switches in the coils. Too hot, or a short: the magnet lets go. It needs about 2 W (ESTIMATE).

The lean box of today costs 607 EUR. **The relief valve must stay.** If three quarters of the nozzle are blocked, the voltage would reach 62.9 V. With the valve at 1.3 bar it stays below 54.1 V in every case. The battery allows 60 V.

### 4. Rams do not like to share

| Idea | Calculation | Verdict |
|---|---|---|
| One lid for two chambers | The shared rods M16 swing by 16.6 MPa, 1.21 times safe, 1.35 needed | Fails |
| The same with M20 | 10.7 MPa, 1.9 times safe | Holds, but saves almost nothing |
| Lid of 12 mm in place of 15 | 34.4 MPa, 1.45 times safe, 1.35 needed | Holds at 2.0 bar, but leaves no room if the test shows higher peaks |
| Top plate of the vessel 8 mm in place of 15 | 160 MPa when the outlet is shut and the valve sticks, 157 allowed | Fails |
| One block | 416 kg. Two people cannot turn it over | No |
| One air vessel | Saves about 25 EUR of pipe, needs about 20 EUR of connecting pipe | No |
| One intake | Already counted: 150 EUR once, 25 EUR per module | Yes |
| Pipe in pieces of 2 m, one gauge for all | 33 EUR less for each further module | Yes |

## What each change brings

EUR per yearly kWh, first design. The script makes the changes one after the other: reading, knob, box, parts, pipe.

| Change | 2 m, 6 L/s | 2 m, 12 L/s | 4 m, 6 L/s |
|---|---:|---:|---:|
| Before | 19.26 | 9.02 | 5.23 |
| Generator read from its own model, no change to the machine | -4.94 | -0.60 | -0.20 |
| Box without electronics | **-3.97** | **-1.26** | **-0.83** |
| Simpler generator parts, one nozzle | -0.52 | -0.18 | -0.16 |
| Fewer pipe joints. The longer pipe above 2 m is now counted | -0.13 | -0.16 | +0.16 |
| Magnet knobs: they already stand so that the ram takes all the water | 0 | 0 | 0 |
| **New** | **9.70** | **6.82** | **4.20** |

At 4 m the drive pipe is 10.4 m long, not 5 m. That is 92 EUR more for the first design. For the module of today it is 131 EUR, plus 23 EUR for the second layer of starter magnets.

**Check one case by hand,** 2 m and 6 L/s, first design:

1. 0.622 L/s x 9.81 x 9.2 m = 56 W at the nozzle. x 0.65 = 36.5 W on the shaft. x 0.86 = 31 W into the battery.
2. House model: 31.3 W, own use 0.5 W, gives 176 kWh a year.
3. Generator 661 + box 284 + ram 587 + intake and pipe 175 = 1,707 EUR.
4. 1,707 / 176 = 9.7 EUR.

## Random prices and water

20,000 draws `[SIM]`: prices 0.85 to 1.25 times, water of the ram as in e5, nozzle wheel 60 to 70 %, wheel 31 to 50 %.

| | Ram, first design: middle, 5 to 95 % | Goal met | Cheaper than the wheel | Module of today: goal met | Cheaper than the wheel |
|---|---:|---:|---:|---:|---:|
| 2 m, 6 L/s | 10.2 (8.6 to 12.1) | 6 % | 3 % | 0 % | 0 % |
| 2 m, 12 L/s | 7.2 (6.1 to 8.4) | 3 % | 0 % | 0 % | 0 % |
| 4 m, 6 L/s | 4.5 (3.8 to 5.2) | 15 % | 27 % | 0 % | 1 % |

## Ideas we rejected

| Idea | Why |
|---|---|
| Fewer or smaller magnets | Saves 13 to 26 EUR, needs new drawings |
| Lower or higher pressure behind the ram | Watts per liter stay the same between 7 and 11.5 m |
| Fuses against the short | Shorted wires brake the machine almost to a stop. Then only 3 to 8 A flow, about twice the normal current. A fuse may never melt |
| Common safety valve of 1.5 bar | It opens fully only above that. The voltage would come too close to 60 V |
| Bought nozzle wheel, 80 % | 8 W more for about 400 USD |

## Decision and why

1. **Take the new box and the simpler generator parts.** They help the ram and the wheel.
2. **Do not claim that the ram is cheaper than the wheel.** The module of today is dearer in 99 to 100 of 100 random draws.
3. **With 12 L/s or more build the wheel.**
4. **Closest solution for little water at 2 m:** the slow wheel, 6.6 EUR, if it passes its test. Even at a cautious 55 % it costs 8.4.

**What could still turn it for the ram at 6 L/s:**

| Step | 2 m | 4 m |
|---|---:|---:|
| Wheel, for comparison | 7.8 | 3.96 |
| Printed Turgo wheel in place of Pelton, first design | 9.4 | 4.1 |
| Highest price of a module for the goal | 434 EUR | 519 EUR |
| Highest price of a module to equal the wheel | 267 EUR | 501 EUR |
| Module of today, Turgo wheel, own tools | 11.4 | 5.0 |

So the module of today misses the goals even with a better nozzle wheel and tools you already own. It would have to cost less than half. Choose it for other reasons: [when does it make sense?](../README.md#when-does-it-make-sense)

**Next test, about 55 EUR:** buy one used hoverboard motor, turn it at 380 rpm and weigh its drag on a lever. Below 0.2 Nm it replaces our generator at small flow.

## How sure are we?

| Statement | How sure |
|---|---|
| The generator keeps about 86 % at small flow | Likely, one model, nothing measured |
| Box A is safe for one module at 2 m | Likely on paper. A test with shorted wires must prove it |
| The ram is not cheaper than the wheel with 12 L/s | Very likely, more than 99 of 100 draws |
| The module of today is not cheaper with 6 L/s | Very likely, 99 to 100 of 100 draws |
| The ram runs 90 % of the year | **Open.** The starter magnet helps after a stall, but not after a dry pond. If it loses another 10 %, 9.7 becomes 10.8 |
| Nozzle wheel 65 % | Open. The first design would need 73 % for the first goal |

Many prices are ESTIMATES: varistors, plastic box, jet plate, cover, narrower wheel, hoses. The cover replaces roof and earth rod, so ask an electrician first. Pull the plug in a thunderstorm: varistors are weaker than the arrester. The battery must still accept the generator at all, that is test J2 of version 1.

## Sources

Opened and read on 2026-12-26, unless marked.

- [ODrive guide for hoverboard motors](https://docs.odriverobotics.com/v/0.5.5/hoverboard.html): speed per volt, resistance
- [Hub motor of 350 W on a test stand, Electronics 15(7), 1478, 2026](https://www.mdpi.com/2079-9292/15/7/1478): table 5
- [Scooter motor as a wind generator, student report](https://cdn.hackaday.io/files/1851607921885440/scooterbine_testing.pdf)
- [Printed Pelton and Turgo buckets, Lakdawala et al., 2025](https://dergipark.org.tr/en/download/article-file/5349409): read for more_watts.md
- [Solar cable 6 mm², 1.78 EUR per meter, 25 m at least](https://www.photovoltaik4all.de/pv4all-netz/zubehoer/kabel/193/helukabel-dc-solarkabel-pv-6-qmm-schwarz). Another shop: [1.99 EUR](https://www.elektrikshop.de/solarkabel-rot-6mm2.html)
- [Enameled wire 0.5 mm, 51.17 EUR, 1 kg at least](https://elosal.de/Kupferlackdraht-05mm-G2)
- [ASA filament, 18.99 EUR per kg, price comparison](https://preisvergleich.heise.de/esun-easa-schwarz-easa175b1-a2704377.html?va=b)
- [Y cable for solar plugs, 30 A, 7.95 EUR](https://www.tigerexped.de/y-adapter-mc4-2-way-plug-socket-set): we plan 25 EUR for a stronger one
- *Search results only:* hoverboard wheel with motor 54.99 EUR, plastic box IP65 19.90 EUR
