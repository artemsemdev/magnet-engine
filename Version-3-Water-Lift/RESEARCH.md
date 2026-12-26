# Research report: how we looked for the best way to lift water

December 2026. This report tells the whole path: the problem, every hypothesis, how we tested it, what came out, and why we stopped or went on. The dead ends are in it, and our own mistakes too.

Labels: `[CALC]` formula, `[SIM]` script that was run, `[MEASURED]` measurement published by others, ESTIMATE assumption, UNVERIFIED not confirmed. Nothing in this study was built.

![The path of this research](images/research_path.png)

| Step | |
|---|---|
| [The problem](#the-problem) | What has to be solved, and how we judge an idea |
| [Step 1](#step-1-can-the-generator-lift-its-own-water) | Can the generator lift its own water? |
| [Step 2](#step-2-which-sources-could-lift-the-water) | Which sources could lift the water? 27 ideas |
| [Step 3](#step-3-can-heat-from-the-ground-lift-it) | Can heat from the ground lift it? |
| [Step 4](#step-4-can-the-sun-lift-it-into-a-small-tank) | Can the sun lift it into a small tank? |
| [Step 5](#step-5-can-a-stream-lift-a-part-of-itself) | Can a stream lift a part of itself? |
| [Step 6](#step-6-why-lift-at-all) | Why lift at all? |
| [Step 7](#step-7-a-larger-wheel-with-a-belt) | A larger wheel with a belt |
| [Step 8](#step-8-what-do-the-latest-innovations-add) | What do the latest innovations add? |
| [Conclusion](#conclusion) | What we recommend, how sure we are, what comes next |

## The problem

The generator of [version 1](../Magnetic-Generator/README.md) gives 100 W when 2.2 liters per second fall 11 m. Few people have such a stream. The idea: put a small tank at 11 to 12 m, let the water fall through the generator, and lift it again.

**First we wrote down what "lift it again" means** `[CALC]`:

| | |
|---|---:|
| Water needed for 100 W, day and night | 190 m³ a day |
| Energy in 1 m³ of water at 11 m | 30.0 Wh |
| Electricity the generator makes from it | 12.6 Wh |
| Time until a tank of 1 m³ is empty | 7.6 minutes |
| Water for 1 kWh of electricity | 79 m³ |

**What we learned from this table:** a small tank stores almost nothing. It only passes the water on. So the tank is not the hard part. The hard part is a source that lifts 190 m³ every day.

**How we judge an idea.** Three questions, in this order. An idea that fails one is stopped.

1. How much power does it give at the size of a house?
2. Does the house get more than from the same source without water?
3. Is it cheaper for each kWh than using the source directly?

## Step 1: Can the generator lift its own water?

**Hypothesis.** The generator drives the pump, and a little electricity is left for the house.

**Test** `[CALC]`. We followed 100 units of energy once around the loop. A good pump of this size turns 50 % of the electricity into lifted water (data sheet of a Lorentz solar pump, 49 % at 13 m). The generator turns 42 % of the water power into electricity. The pump also has to push against 0.5 m of pipe friction.

**Result.** After one round 20 units are left. After two rounds 4. The wheel stops within minutes.

**Would a better machine help?** With a perfect pump and a perfect generator exactly 100 units would come back. The loop would turn, but there would still be nothing for the house.

**Decision: stopped.** Something outside has to pay for the lifting. So the next question was: what?

## Step 2: Which sources could lift the water?

**Hypothesis.** There is a source that is free and strong enough, maybe one that nobody thinks of.

**Test** `[CALC]`. We collected 27 ideas, known and unusual ones, and gave each one line of physics. Where a number was unknown we took a generous one. If an idea fails even then, it fails. Script: [other_ways.py](calculations/other_ways.py)

**Result.** Three ideas give exactly zero:

| Idea | Why |
|---|---|
| Generator drives its own pump | Step 1 |
| Thin tubes or wicks lift the water, it drips from the top | The force that lifts the water also holds it at the top. No drop falls |
| Siphon, Heron's fountain, float wheel, gravity wheel, magnet wheel | A closed path in a gravity or magnet field gives zero |

Eleven are real, but far too weak:

| Idea | Electricity | For 100 W you need |
|---|---:|---|
| Rain from a roof of 100 m² | 0.06 W | 1,800 roofs |
| Pressure of the drinking water pipe, 4 people | 1.0 W | 105 houses, and you pay for the water |
| Waste water from the upper floor | 0.1 W | 870 houses |
| A person climbs 11 m twenty times a day and rides down | 0.8 W | 127 people |
| Engine between day and night, 1 m³ of water as heat store | 0.2 W | 440 m³ |
| Changes of the air pressure, 10 m³ bellows | 0.0001 W | 820,000 bellows |
| Solar chimney, 12 m high, 100 m² of glass | 1.1 W | 9,500 m² of glass |
| Warm water rises, cold water sinks, 10 m² of collector | 0.003 W | 370,000 m² |
| Water caught from the air at 11 m, 100 m² | 0.2 W | 63,000 m² |
| Artificial tree or evaporation wicks, 100 m² | 0.2 W | 54,000 m² |
| Split water below, gas rises, fuel cell at 11 m | loses 65 % of the electricity | never |

**Decision: 14 ideas stopped, 13 go on.** They fall into three groups, and each group got its own test:

| Group | Ideas | Step |
|---|---|---|
| Heat | Steam pipe on a shallow borehole, the same with CO2, the same with the turbine at the bottom, a deep borehole, solar heat, heat engines that drive a pump | 3 |
| Electricity and wind | Solar modules, cheap electricity from the mains, a wind rotor | 4 |
| Moving water | Hydraulic ram, pumps in the river current, a small drop used directly, surface water falling into deep ground water | 5, 6 |

## Step 3: Can heat from the ground lift it?

**Hypothesis.** Drill a hole, let the warm ground evaporate the water, let the steam rise by itself, condense it at the top and let it fall through the generator. No pump, no electricity.

We took this idea seriously, because the first half is real: closed pipes in which a liquid evaporates below, condenses above and runs back exist, and they heat buildings.

**Test** `[CALC]`. We followed one kilogram of water around the loop with the real properties of steam. Script: [heat_lift.py](calculations/heat_lift.py)

**Result.** Evaporating 1 kg takes about 2,500,000 J of heat. When it falls 11 m it gives back 108 J. That is 0.004 %.

**We did not trust such a small number at first,** so we calculated it again in a completely different way, with the second law of thermodynamics in place of weight and height. Both ways agree within 1 %. To use the heat between warm ground and winter air as well as physics allows, the pipe would have to be 9 km high. Nature does this. It is called rain.

**Then we tried to save the idea:**

| Change | Electricity | In a year |
|---|---:|---:|
| Borehole of 100 m, 5 kW of heat in winter, water | 0.09 W | 0.2 kWh |
| CO2 in place of water, it needs far less heat to evaporate | 1.0 W | 2.5 kWh |
| CO2 and the turbine at the bottom of the hole, 100 m of fall | 9 W | 22 kWh |
| Borehole of 2,786 m, 120 kW of heat, water | 2.1 W | 19 kWh |
| The same with the best fluid we found | 41 W | 362 kWh |

The last line looks usable until one asks for the price: the hole alone costs about 6 million EUR. The best borehole for the money costs about 550 EUR for each yearly kWh; solar modules cost 1.20 EUR.

**Did others come further?** Researchers put the turbine into the steam and not into the falling water. That is the better place, and still it gave only 5.5 W from 4,400 W of heat `[MEASURED]`, seen in a search result only. Heat engines that were built to drive pumps reach 0.3 to 4.6 % at best `[MEASURED]`. Solar cells reach about 20 %.

**Decision: stopped.** Even the best case is more than 100 times too expensive. The energy of the ground is heat. For a house it is good for heating, not for electricity.

## Step 4: Can the sun lift it into a small tank?

**Hypothesis.** Solar modules make cheap electricity. Let them run a good pump by day; the tank then feeds the generator, also when a cloud passes.

**Test** `[SIM]`. A house with 4 solar modules and the Anker battery, hour by hour, 20 years, 14 weather records. We added 4 more modules and used them in two ways: straight into the battery, or through pump, tank and generator. Script: [loop_sim.py](calculations/loop_sim.py)

![Direct or through the tank](images/proof_loop.png)

**Result.** The house gains 624 kWh a year the direct way and 134 kWh through a 1 m³ tank.

**We then looked for a way to save the idea,** and changed one thing at a time:

| Change | House gains | What it tells us |
|---|---:|---|
| Tank of 10 m³ | 152 kWh | The size hardly matters |
| Tank of 200 m³ | 229 kWh | A swimming pool on a tower still reaches only 37 % of the direct way |
| Four generators, 1 m³ | 134 kWh | More generators do not help |
| Any tank, however large, with these machines | at most 307 kWh | The losses alone decide it |
| No losses at all, four generators, 1 m³ | 625 kWh | A perfect machine only draws level with the direct way |
| No losses at all, four generators, 200 m³ | 766 kWh | Only a huge and perfect store would win, because it carries energy into the night. A battery does that better |

**Three more checks:**

- **The tank as a battery.** A full 1 m³ tank stores 30 Wh. House batteries cost about 410 EUR per kWh, so the tank is worth 12 EUR as a battery. An empty used one costs 200 EUR, and the tower comes on top.
- **Somebody has built it.** A plant in Froyennes, Belgium, with about 650 m³ and 10 m of height gave back 42 % `[MEASURED]`. It stores 17 kWh and cost 108,000 EUR without the basins. A second study calls such storage in buildings "ill-suited".
- **Other electricity.** Pumping in the four cheapest hours of the day and generating in the four most expensive ones pays on 0.4 % of all days, at the price a house pays, 2024 to 2026. A wind rotor that drives a pump gives about a third of what the wind generator of version 2 delivers directly (ESTIMATE: pump 60 %, generator 42 %, against 75 % without water).

**Decision: stopped.** Without a stream the best use of the modules is to leave the water out. But the step taught us something: every time energy is changed from one form into another, a part of it is lost, here more than half each time. So the next candidate should need no electricity at all.

## Step 5: Can a stream lift a part of itself?

**Hypothesis.** Many streams fall 2 m, few fall 11 m. A hydraulic ram uses the force of a lot of water with a small drop to press a little of it up high. It needs no electricity and has two moving parts. It could bring a small stream to the generator of version 1.

**Test 1: does it lift enough?** `[SIM]` We wrote a simulation of the pressure waves in the drive pipe. A simulation proves nothing by itself, so we compared it with rams that the University of Illinois measured in 1941: six series, 44 of the measured points. Scripts: [ram_sim.py](calculations/ram_sim.py), [check_ram.py](calculations/check_ram.py)

- **The first version was wrong.** Over 27 points its efficiency was 27 % too low on average. We had let the valve close at an even speed. A real valve starts at rest and is accelerated by the water, so it lets little water escape until the last moment. We changed that because the physics asks for it, not to fit the curve. The gap over the same points fell to 15 %.
- **The second version is good for the size we need.** For the 4-inch ram, up to 5 times the supply head, the pumped water is within −4 to +23 % of the measurement and the efficiency within −15 to +7 %.
- **It is not good everywhere.** At very high delivery heads it promises up to 2.5 times the measured water. For the small 2-inch ram its efficiency is up to 45 % too low.

![Simulation and measurement](images/proof_ram.png)

**So we decided to use the measured efficiency for our design, not the simulated one.** At 2 m of drop 74 to 80 % of the water energy arrives as pressure. The sizing table of a maker is more careful and says 54 %. All measurements were made with a drop of 2.74 m; for 2 m we scaled them.

**A discovery on the way: no tank and no tower are needed.** The generator does not need height, it needs pressure. The air chamber of the ram holds 0.9 bar, the same as 9 m of water. The ram can feed the nozzles directly, and everything stands on the ground.

**Test 2: what does it cost?** For 100 W at 2 m of drop you need 13 to 18 L/s and five to seven 4-inch rams `[CALC]`. We looked for prices:

| | |
|---|---:|
| One 8-inch ram that does it alone, Green & Carter | 48,884 GBP plus tax |
| Five 4-inch rams from a cheap maker, price seen in a search result only | about 4,800 EUR with tax and duty |
| Five home-made 4-inch rams, ESTIMATE | 1,250 EUR |
| Five steel drive pipes of 12 m, ESTIMATE | 1,500 EUR |
| The generator of version 1 with its box, for comparison | 1,760 EUR |

**More limits:** at 1.5 m of drop the measured ram ran unsteadily. Rams knock about once a second, day and night. Pumps that hang in the river current need no drop, but the strongest one we found gives at most 1 L/s; we need 2.2.

**Decision: stopped for electricity.** The ram is the best way to lift water that we found. It is a good pump for a garden or a mountain hut. But even if the rams were free, their steel pipes would make this way dearer than the one we found next.

**Looked at again later, twice.** We asked whether a new kind of ram could save this way: one large plastic pipe and small valves held by magnets. It would cut the price from 4,769 to 3,323 EUR and need about 16 L/s at 2 m `[SIM]`. That is still 1,100 EUR more than the wheel of step 7, so it is plan B: [the magnet ram](innovations/magnet_ram.md).

Then we designed a small module in full, with eight experiments of our own: [the ram module](ram-prototype/README.md), 1,059 EUR for parts. It is never cheaper than the wheel. But with about 6 L/s and 3 to 4 m of drop it gives 57 to 85 W, 12 to 23 % more than the wheel from the same water `[SIM]`. A magnet starts it again by itself. We also tested the most tempting idea, a ram that feeds itself: even with almost no losses not more than 99.3 % came back. [The research path](ram-prototype/research.md)

One result of this work helps the wheel as well: a [simpler electric box](ram-prototype/studies/cheaper.md). With it the wheel of step 7 costs about 1,560 in place of 2,200 EUR and pays back after 11 years in place of 17 `[SIM]`.

## Step 6: Why lift at all?

**The turning point.** The ram changes a lot of water with little pressure into a little water with much pressure. The energy was there before. So why not let the 2 m of drop turn the generator directly?

**Hypothesis.** A small, wide wheel on the shaft of our generator turns fast enough.

**What we knew about such wheels** `[MEASURED]`. Two teams built 3D printed cross-flow wheels:

- 100 mm, printed in PLA, 2.3 m of drop: 32.8 W on the shaft, **39.6 %**, 495 rpm. Torque and speed were measured point by point. We use this test.
- About 3 m of drop, 64 W, the authors state 68.6 %. **We do not use it.** The power in their diagram grows exactly in step with the water, which a real wheel does not do, and they do not say how it was measured.

**Test** `[CALC]`. A wheel of 80 mm and the generator model of version 1, with new windings for the slow speed. Script: [low_drop.py](calculations/low_drop.py)

**First result.** 72 W at 2 m and 91 W at 3 m. The nozzle wheel of version 1 gives only 23 W at 4 m. The idea looked finished.

**Then the whole study was checked a second time, separately from the first work, and the check found mistakes:**

| What we had | What was wrong | What it means |
|---|---|---|
| The wheel runs free 1.59 times as fast as at its best point, we took 1.75 to be safe | That point was still braked. The torque line of the test ends at 2.0 | Up to **64 V without load. The Anker input allows 60 V** |
| A water sheet of 9.6 mm on an 80 mm wheel | The tested wheel had 7 % of its diameter, that is 5.6 mm here | The wheel would have to be 400 mm wide, and a gap of 5.6 mm clogs |
| 62 % for the second wheel | The value is probably calculated | Only one real measurement is left |
| A bought turbine as an easy alternative | It works at 113 V, 227 V without load | It needs a converter with protection |

With a safe winding the voltage stays below 55 V and the power hardly changes: 71 W at 2 m. But the narrow gap and the very wide wheel remained.

**Decision: changed.** The direction was right, the machine was not. We needed a larger wheel, and a larger wheel turns slower.

## Step 7: A larger wheel with a belt

**Hypothesis.** A wheel of 200 mm with a toothed belt solves everything at once: a gap of 14 mm that lets small leaves through, and the full speed at the generator. Then the generator can stay exactly as it is in version 1.

**Test** `[CALC]`. The same script, with the water sheet of the measured wheel (7 % of the diameter), its efficiency (39.6 %) and its free-running speed (2.0). Belt 95 %, ESTIMATE.

**Result.** 100 W at every drop from 1.5 to 4 m, if there is enough water. The generator turns at 865 rpm, as in version 1. Only the belt pulley changes from place to place.

| Drop | Water, wheel as good as the measured one | Water, if a better nozzle brings 50 % |
|---:|---:|---:|
| 1.5 m | 26 L/s | 21 L/s |
| 2 m | 19 L/s | 15 L/s |
| 2.5 m | 15 L/s | 12 L/s |
| 3 m | 12 L/s | 10 L/s |
| 4 m | 9 L/s | 7 L/s |

Without load the voltage reaches 52.8 V in the worst case, below 60 V, and the magnets stay below their speed limit (1,730 of 1,814 rpm).

**Is it really better than the ram?** Per liter of water, no: the ram route turns 28 to 39 % of the water power into electricity, the wheel 27 to 34 %. This surprised us; we had expected the ram to be far behind. The price makes the difference. We drew all uncertain numbers at random 200,000 times `[SIM]`: the ram gives more power in 59 % of the draws, but it is cheaper per watt in only 0.4 %. Script: [economics.py](calculations/economics.py)

**Is it better than a bought turbine?** About equal. The calculator of the maker PowerSpout gives 196 W at 2 m and 20 L/s for its LH mini; that is not a measurement. With converter it costs nearly twice as much as our machine and brings about 70 % more energy.

**One more idea in this group:** water could fall from the surface into deep ground water. That is real, a town in Oregon does it with 28 to 68 kW. In Germany putting stream water into ground water needs a permit that a private person will hardly get. Stopped.

**Decision: chosen.** [The low-drop machine](concept.md)

**What we did not like about it:** it needs a lot of water, its wheel rests on one single measurement, and its belt wears. So we asked once more.

## Step 8: What do the latest innovations add?

**Hypothesis.** Somebody has solved one of these problems in recent years.

**Test.** We collected 31 innovations, mostly from 2021 to 2026. Six could change our machine at our size. Each of them got its own study: open the sources, build a model, check it against published measurements, apply it to our machine, count the money. [All six studies](innovations/README.md)

**Result.**

| Innovation | What came out | Decision |
|---|---|---|
| [New nozzle](innovations/crossflow_nozzle.md) for our wheel | 12 to 15 L/s for 100 W at 2 m, not 19 | Test |
| [Turgo wheel](innovations/turgo.md) with thick jets | 10 to 11 L/s, the belt stays | Test |
| [Propeller](innovations/propeller.md) with draft tube | Opens places with 1 m of drop, no gain in money at 2 m | Test for 1 m |
| [Schottky diodes](innovations/mosfet_rectifier.md) in the rectifier | 2.5 W more for almost nothing. Transistors bring more, but cost too much | Adopt |
| [Voltage limiter](innovations/voltage_limiter.md) and a 40 V winding | 5 W more, but then the battery depends on electronics | Stopped |
| [Circuit boards as coils](innovations/circuit_board_stator.md) | Ten times the price of wire, and less power | Stopped |

**The headlines did not help.** Water that makes electricity in thin tubes, films for rain drops, power from evaporation: all real, all far too weak. For 100 W one would need 227,000 of the tubes. And nobody has found a cheaper way to lift water.

**Calculated together** `[CALC]`:

![Water needed for 100 W](innovations/combined.png)

**What we learned:**

- **With enough water a better wheel brings nothing.** The coils reach their temperature limit at 104 W. With little water it brings a lot: at 10 L/s and 2 m a Turgo wheel gives 91 to 104 W, our wheel 54 W.
- **We had copied a weakness.** The printed wheel of step 7 has a narrow nozzle. A metal wheel measured by others rose from 44 to 67 % when its nozzle was opened wide.
- **Our base value may be too good.** The test behind the 39.6 % perhaps left out a part of the water power. Then the true value is 31 %, and our machine needs 24 L/s, not 19 (UNVERIFIED).

**Decision: test before choosing.** Our models miss published tests by 12 to 14 points. The promised gain is hardly larger. No calculation can settle this, but a test rig can: three small wheels, one water circuit, one brake, one day. The [rig is designed](test-rig/README.md), with print files, drawings, expected readings and the rules for the decision. Our first guess of 300 EUR was too low: with a real parts list it is about 860 EUR new, or about 480 EUR with borrowed pumps, tubs and scales (ESTIMATE).

**Could a flow simulation replace the rig?** `[SIM]` We tried. First we fixed a rule: the simulation counts only if it meets the published torque of wheel A within 15 %. It came out 17 to 18 % too high. A finer calculation made it 23 %. We suspected water that slips past the sides of the wheel and built that into a model in three dimensions: no change. The roughness of the printed walls could explain much of the gap, but nobody has published it. So the rule is not met, and we take no number for the new wheel from it. [All steps](simulation/README.md)

## What every way costs

![Cost per yearly kWh](images/proof_cost.png)

| | Parts | House gains in a year | Parts pay back after |
|---|---:|---:|---:|
| 4 more solar modules, no water | 760 EUR | 624 kWh | 4 years |
| Version 1, stream with 11 m of drop | 2,004 EUR | 506 kWh | 14 years |
| **Our generator, printed wheel and belt, 1.5 to 4 m** | about 2,200 EUR | 506 kWh | 17 years |
| Bought turbine, 2 m, 20 L/s, with converter | about 4,000 EUR | 869 kWh | 16 years |
| Five home-made rams, 2 m | about 4,800 EUR | 506 kWh | 45 years |
| Five bought rams, 2 m | about 8,300 EUR | 506 kWh | 78 years |
| Sun, pump and tank at 11 m | about 6,100 EUR | 134 kWh | never in practice |

Payback uses 0.33 EUR per kWh and takes off spare parts, as in versions 1 and 2. Permits, earth works and your own hours are not included. Eight modules are more than the 2,000 W of the simple registration in Germany; the normal registration, perhaps with an electrician, is not in the 760 EUR.

## Conclusion

1. **A closed loop with a small tank at 11 m only wastes energy.** It needs a source from outside and loses about four fifths of it.
2. **The best way to lift water is the hydraulic ram,** but for electricity it costs at least twice as much as the direct way.
3. **The best answer to the original problem is to use small drops directly:** the same magnet generator, a printed wheel and a toothed belt. Which wheel is best, a test has to show.
4. **Without a stream, solar modules are the best use of the money, by far.**

**How sure are we?**

| Statement | How sure |
|---|---|
| A small tank cannot win | Certain. It cannot pass on more than was put in, and the simulation without losses shows it |
| Steam and boreholes cannot win | Certain, more than 100 times too expensive in the best case |
| The ram is dearer than the wheel | Very likely, 99.6 % of the random draws. Ram prices are partly search results and estimates |
| 100 W from the generator at 865 rpm | As sure as version 1: calculated twice, never measured |
| Water the wheel needs | Uncertain. 19 L/s at 2 m rest on one measured wheel of half the size. It could be 24, and with a better wheel 9 to 15 |
| About 2,200 EUR | Uncertain. 690 EUR, the whole water part, is an ESTIMATE |

**What would change our mind?** A tower with a very large tank that already exists and costs nothing, together with free surplus electricity. Or a wheel test in which all three wheels stay far below 40 %.

**The next experiment.** Everything now depends on two tests: measure the stream (L1), which costs almost nothing, and turn three small printed wheels with a pump (L2). Both are described in the [concept](concept.md#what-must-be-tested-in-this-order). For L2 everything is ready: [test rig](test-rig/README.md).

**Not checked:** No outside engineer has looked at this study. Open are also sound, wear by sand, ice, the pull of the belt on the shaft of the generator, how the generator runs lying on its side.

## Sources

Opened and read, unless marked *search result only*.

- Rams, measured: [Lansford and Dugan, University of Illinois Bulletin 326, 1941](https://luk.staff.ugm.ac.id/bta/pdf/1941LansfordDugan-AnalyticalAndExperimentalStudyOfTheHydraulicRam.pdf); [Delft tests, reprinted by Warwick](https://ftpmirror.your.org/pub/misc/cd3wd/1001/_wa_uwwkdtu_wp33_en_153000_.pdf), 54 to 74 % at 11 to 45 m
- Rams, size and price: [Green & Carter calculator](https://greenandcarter.com/products-and-services/calculator/), [Green & Carter prices](https://greenandcarter.com/products-and-services/new-and-reconditioned-rams/), [installation guide for Blake rams](https://lowimpact.org/posts/infoarticle/how-to-install-a-manufactured-hydraulic-ram-pump); 4-inch ram of AIDFI, 840 USD, *search result only*
- River current pump: [Barsha pump](https://energypedia.info/wiki/Hydro-powered_Water_Pump:_The_Barsha_Pump)
- Printed wheels: [Jurnal Polimesin 22-6, 2024](https://e-jurnal.pnl.ac.id/polimesin/article/download/5833/4291), used; [Politeknik Negeri Bali, 2025](https://www.atlantis-press.com/article/126016926.pdf), not used
- Bought low-drop turbine: [PowerSpout calculator](https://powerspout.pythonanywhere.com/lh), [dealer prices](https://aurorapower.net/hydropower)
- Pumps: [Lorentz PS2-600](https://solaris-store.com/telechargement/fiche/fiche_pompe-lorentz-PS2-600.pdf), read from the curve; [test of solar pumps, 2019](https://assets.publishing.service.gov.uk/media/5ddd5868e5274a79476d2942/2019-Global-LEAP-SWP-Buyers-Guide_final.pdf). Pump for 359 USD, *search result only*
- Small pumped storage: [Morabito and Hendrick, 2019](https://morabito-a.github.io/info/files/2019-Pat.pdf); [de Oliveira e Silva and Hendrick, 2016, abstract](https://ideas.repec.org/a/eee/appene/v179y2016icp1242-1250.html)
- Heat engines for pumps: [liquid piston engines, Oak Ridge](https://info.ornl.gov/sites/publications/Files/Pub57231.pdf); engine in a heat pipe, design [100 W from 10 kW](https://www.osti.gov/etdeweb/biblio/382392), measured 5.5 W from 4.4 kW *search result only*
- Ground heat: [Prenzlau, slide of the operator](https://www-docs.b-tu.de/wirtschaft/public/Energietag_2024/2024-05-23_Brandenburger%20Energietag_%20Pr%C3%A4sentation%20Harald%20Jahnke_Stadtwerke%20Prenzlau.pdf); cost of deep wells, [trend line of 34 projects, 2012](https://publications.tno.nl/publication/34632176/5j1C7E/o12043.pdf); cost of shallow boreholes, [42watt](https://42watt.de/magazin/erdwarmesonde)
- Tank: [used 1 m³ container](https://www.jerrycanshop.nl/de/go/product/123168676). A price for a 12 m tower in Germany was not found; 3,000 EUR is an ESTIMATE
- House batteries, 410 EUR per kWh: [Verbraucherzentrale, November 2026](https://www.verbraucherzentrale.de/wissen/energie/erneuerbare-energien/was-kostet-eine-photovoltaikanlage-49155)
- Water law: [WHG, sections 8, 9, 33 to 35, 48](https://www.gesetze-im-internet.de/whg_2009/); [Baden-Württemberg, small hydropower, 2018](https://www.energieatlas-bw.de/documents/d/guest/wasserkrafterlass-15-05-2018); simple registration of solar modules: [EEG, section 8](https://www.gesetze-im-internet.de/eeg_2014/__8.html)
- Turbine in a recharge well: [Pendleton, Oregon](https://www.pnnl.gov/sites/default/files/media/file/EED_2613_BROCH_AltOpsPocketGuide_final_web.pdf)
- Exchange rates: [European Central Bank, 2026-12-16](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261216.pdf)
- Weather: Deutscher Wetterdienst, CC BY 4.0. Electricity prices: Bundesnetzagentur, SMARD.de, CC BY 4.0
