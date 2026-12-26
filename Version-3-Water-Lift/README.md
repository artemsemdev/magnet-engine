# Version 3: can we lift the water ourselves?

The magnet generator of [version 1](../Magnetic-Generator/README.md) needs a stream that falls 11 m. Most people do not have one. So we asked: can a small tank at 11 m feed the generator, if something lifts the water back up? And what is the best way to lift it?

> [!WARNING]
> **Experimental, kept for the record.** These are raw concepts and calculations. They have not led to a finished machine. Nothing has been built or tested, everything is calculated or simulated. For complete designs see [version 1](../Magnetic-Generator/README.md) and [version 2](../Version-2-Wind/README.md).

The study points to a machine and gives its first sizes. Drawings and print files exist for two things: the [test rig](test-rig/README.md) that has to choose its wheel, and a [ram module](ram-prototype/README.md) for small streams. Not yet for the recommended machine itself.

## The answer in short

- **No stream?** Do not lift water. Four more solar modules give the house 624 kWh a year straight into the battery, and only 134 kWh through a pump and a 1 m³ tank.
- **A stream that falls 1.5 to 4 m?** Do not lift water either. Let it turn the same magnet generator directly, with a printed wheel and a toothed belt: 100 W for about 2,200 EUR.
- **A small stream, about 6 L/s, that falls 3 to 4 m?** The wheel is still the cheaper way. But a [ram module](ram-prototype/README.md) gets more out of the same water: 57 to 85 W in place of 51 to 69 W, for about 2,350 EUR. Its drawings are finished, but nobody has built it.

## How we got there

We started with one question and followed it for eight steps. Every step ended with a decision, and the decision led to the next question.

![The path of this research](images/research_path.png)

1. **The generator cannot lift its own water.** After one round 20 % of the energy is left. So something outside has to pay.
2. **We collected 27 ideas for this outside source.** 14 give zero or about one watt. 13 were worth a closer look.
3. **Heat from a borehole looked elegant and failed.** Steam does rise by itself, but only 0.004 % of its heat comes back as falling water.
4. **Sun, pump and tank work, but lose four fifths.** We simulated 20 years. No tank size saves it.
5. **The hydraulic ram was the first good answer.** It lifts water with the force of the stream, without electricity, and replaces the tower by pressure. But the rams with their pipes cost more than the generator. Later we designed [our own ram](ram-prototype/README.md), ready to build. With little water it gives up to 23 % more watts than the wheel, but every kWh costs more.
6. **That led to the turning point: why lift at all?** The stream already has the energy. Our first machine for this gave about 70 W at 2 m. A second, separate check found mistakes in it, among them too much voltage for the battery.
7. **The second machine solves them.** A larger wheel with a belt gives 100 W, and the generator of version 1 stays unchanged.
8. **Then we looked for the latest innovations.** 31 found, 6 calculated in depth. Better wheels could need 9 to 15 L/s in place of 19 at 2 m, and a propeller could open places with only 1 m of drop. [All innovation studies](innovations/README.md)

**We also tried to decide it by flow simulation.** It did not work: for the one wheel that others have measured, our simulation gives about 18 % too much torque, and our limit was 15 %. [What we tried](simulation/README.md)

**Next: the test that decides.** Three small wheels compete on one rig. It is ready to print and build: [print files, drawings, parts list and procedure](test-rig/README.md).

**Or build the ram module,** if your stream is small but falls 3 to 4 m: parts for 1,059 EUR, drawings, print files, assembly guide and a test with clear stop rules. A magnet starts it again by itself, without electricity. [Ram module](ram-prototype/README.md)

**Can it run in a closed loop, without a stream?** No. We switched off all losses in the simulation, and never more than 100 % came back. [The experiment](ram-prototype/research.md#step-7-can-it-run-in-a-closed-loop)

**And with several rams, a tank at 10 m, and wheels that drive pumps?** Also no: at most 43 L of 100 come back with real parts. But fed by a stream the same plant works. [The artificial stream](artificial-stream/README.md) shows both, with pipe sizes

The [research report](RESEARCH.md) shows every hypothesis, every test, the numbers, and the mistakes we made on the way.

![Three ways to get water onto the generator](images/three_ways.png)

## What it costs

![Cost of every way](images/proof_cost.png)

| | Parts | House gains in a year | Parts pay back after |
|---|---:|---:|---:|
| 4 more solar modules, no water | 760 EUR | 624 kWh | 4 years |
| **Our generator with printed wheel and belt, 100 W** | about 2,200 EUR | 506 kWh | 17 years |
| The same with the [simple box](ram-prototype/studies/cheaper.md) that we found later, 2 m, 19 L/s | about 1,560 EUR | 534 kWh | **11 years** |
| The same, 3 m, 12 L/s | about 1,500 EUR | 527 kWh | **11 years** |
| A bought low-drop turbine, 2 m, 20 L/s | about 4,000 EUR | 869 kWh | 16 years |
| Rams lift the water, 2 m, 14 L/s | 4,800 to 8,300 EUR | 506 kWh | 45 to 78 years |
| Our own ram, one module, 4 m, 6 L/s | about 2,280 EUR | 451 kWh | 24 years |
| Our own ram, two modules, 4 m, 12 L/s | about 3,410 EUR | 790 kWh | 17 years |
| Sun, pump and tank at 11 m | about 6,100 EUR | 134 kWh | never in practice |
| Steam from a borehole of 2,786 m | about 6 million EUR | 19 kWh | never |

Most prices are estimates. Permits and earth works are not included.

## What to build

| Your place | Best choice |
|---|---|
| No stream | More solar modules, see [stage 1 of version 1](../Magnetic-Generator/README.md). In Germany more than 2,000 W of modules need the normal registration, not the simple one. Open and windy land: [version 2](../Version-2-Wind/README.md) |
| Stream with an existing drop of 1.5 to 4 m | **The low-drop machine**, [concept](concept.md). For 100 W it needs about 19 L/s at 2 m or 12 L/s at 3 m |
| The same, but with less water | Wait for test L2: a new nozzle or a [Turgo wheel](innovations/turgo.md) could do it with 9 to 15 L/s at 2 m |
| Stream with 3 to 4 m of drop but only about 6 L/s | For the lowest price the low-drop machine with a narrower wheel, 51 to 69 W. If the generator has to stand dry, the [ram module](ram-prototype/README.md), 57 to 85 W |
| Stream with about 1 m of drop and 18 to 27 L/s | Perhaps a [printed propeller](innovations/propeller.md). It needs its own test first |
| Stream with an existing drop of 2 m and 20 L/s or more to spare, and no wish to build | A bought low-drop turbine. It needs a converter in front of the battery, because it runs at 113 V and up to 227 V |
| Stream with 11 m of drop | [Version 1](../Magnetic-Generator/README.md) |

Every stream machine needs a permit in Germany. A new weir for 100 W is unrealistic; use a drop that is already there.

## Find what you need

| I want to | Open |
|---|---|
| follow the whole research, step by step | [Research report](RESEARCH.md) |
| see all 27 ideas and why they failed | [Step 2 of the report](RESEARCH.md#step-2-which-sources-could-lift-the-water) |
| see the recommended machine | [Concept](concept.md) |
| see which new inventions help, and which do not | [Innovations](innovations/README.md) |
| print and build the wheel test | [Test rig](test-rig/README.md) |
| build a ram | [Ram module](ram-prototype/README.md) and its [research path](ram-prototype/research.md) |
| see why a circle of rams, tank and wheels stops, and how the plant works with a stream | [The artificial stream](artificial-stream/README.md) |
| see the flow simulation and why we do not trust it yet | [Simulation](simulation/README.md) |
| check the numbers | [calculations](calculations), run all of them with `calculations/run_all.sh`, about 10 seconds. The innovation studies: `innovations/run_all.sh`, about 100 seconds |

## License

[Magnet Engine License](../LICENSE), © 2026 Artem Semenov. Free for your home, the author must always be named, up to 10 machines may be sold. Weather data: Deutscher Wetterdienst, CC BY 4.0. Electricity prices: Bundesnetzagentur, SMARD.de, CC BY 4.0.
