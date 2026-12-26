# Step 8: what do the latest innovations change?

December 2026. This is the eighth step of the [research report](../RESEARCH.md). Labels: `[CALC]` formula, `[SIM]` script that was run, `[MEASURED]` measured by others, ESTIMATE assumption. Nothing was built.

## The question

Step 7 gave us a machine that works on paper: 100 W from a drop of 2 m. But it has weak points. It needs a lot of water, 19 L/s. Its wheel rests on one measurement. It has a belt that wears. And without load its voltage doubles.

**Has somebody solved one of these problems in recent years?**

## How we searched

1. **Collect.** We went through recent papers, theses and products, mostly from 2021 to 2026, and noted 31 innovations. For each we wrote down whether its number was measured, simulated or only claimed.
2. **Sort.** An idea went on if it attacks a weak point of our machine and works at our size. Six went on.
3. **Calculate.** Each of the six got its own study with the same rules: open the sources, build a model, check it against a published measurement, apply it to our machine, count the money, decide.
4. **Combine.** Gains cannot simply be added. So we calculated the winners together.

## Result: six studies

| Innovation | What we hoped for | What came out | Decision |
|---|---|---|---|
| [New nozzle for our wheel](crossflow_nozzle.md) | Less water | 12 to 15 L/s in place of 19 at 2 m. Our narrow slot was probably copied from a weak design | **Test** |
| [Turgo wheel](turgo.md) | Less water, no belt | 10 to 11 L/s at 2 m, but the belt stays | **Test** |
| [Propeller with draft tube](propeller.md) | No belt, smaller drops | 100 W from 1 m of drop with 18 to 27 L/s, without a belt. No gain in money at 2 m | **Test**, for 1 m |
| [Better rectifier](mosfet_rectifier.md) | Less loss in the diodes | Six Schottky diodes bring 2.5 W for almost nothing. Transistors bring 7.8 W, but cost 102 EUR | **Adopt** the diodes, reject the transistors |
| [Voltage limiter](voltage_limiter.md) | A winding for 40 V | 5 W more for 188 EUR, and then the battery depends on electronics | **Reject** |
| [Circuit boards as coils, Halbach magnets, no belt](circuit_board_stator.md) | Less loss, no belt | Boards cost about 650 EUR in place of 64 and give less power. A larger wound generator without a belt pays only above 300 rpm | **Reject** the boards |

## Result: new ideas that are too weak

These made headlines. We calculated what they give at the size of a house `[CALC]`. Script: [too_weak.py](too_weak.py)

| Idea | Published | What it means for 100 W |
|---|---|---|
| Water plugs that fall through thin tubes, 2025 | 440 microwatts per tube, 10.4 % of the fall energy `[MEASURED]` | 227,000 tubes. Our machine uses 27 % of the energy |
| Films that turn rain drops into electricity, 2026 | 216 microwatts at most per device, news release | Even without any loss a roof of 100 m² would give 0.9 kWh a year |
| Electricity from evaporating water | about 25 mV and 12 nA with gold electrodes `[MEASURED]` | Less than a billionth of a watt each. Much of the power reported elsewhere comes from electrodes that corrode |
| Magnetic gear in place of the belt, 2025 | 62 % at best `[MEASURED]` | Belt and generator together reach 81 % |
| Venturi that turns 2 m of drop into 6 m | 60 % is a target of the developer | 39 % at best on paper, model 8 m long, no measurement |
| Vortex in a round basin | 9.8 to 25.4 %, *search result only* | Worse than our wheel |

**And lifting water?** We found nothing new that beats the hydraulic ram. So we tried to improve the ram ourselves, see below.

## Added later: our own ram

In step 5 we had stopped the ram because of its price. Then we asked whether a new kind of ram could change that: one large plastic pipe in place of five steel pipes, and ten small valves held open by magnets.

**On paper it works:** 100 W at 2 m from about 16 L/s, for 3,323 EUR in place of 4,769. **But the wheel stays cheaper:** 2,205 EUR. The ram is our plan B if the printed wheels turn out weak. [The magnet ram](magnet_ram.md)

**Now there is a design to build:** a small [ram module](../ram-prototype/README.md) with drawings, print files and a test procedure. Where only about 6 L/s fall 3 to 4 m it gives more watts than the wheel, but not cheaper ones.

![The magnet ram](magnet_ram_sketch.png)

## What it means together

![Water needed for 100 W](combined.png)

Power into the battery at 2 m of drop, with Schottky diodes, from the cautious to the hopeful case `[CALC]`. Script: [combined.py](combined.py)

| Water in the stream | Machine of today | New nozzle | Propeller | Turgo wheel |
|---:|---:|---:|---:|---:|
| 6 L/s | 32 W | 41 to 52 W | 41 to 56 W | 54 to 64 W |
| 8 L/s | 43 W | 55 to 69 W | 55 to 75 W | 73 to 86 W |
| 10 L/s | 54 W | 69 to 86 W | 69 to 93 W | 91 to 104 W |
| 12 L/s | 65 W | 82 to 103 W | 82 to 104 W | 104 W |
| 19 L/s | 103 W | 104 W | 104 W | 104 W |

**With enough water a better wheel brings nothing,** because the coils of the generator reach their temperature limit at 104 W. **With little water it brings a lot:** at 10 L/s a Turgo wheel costs 4.2 to 4.8 EUR per yearly kWh, the machine of today 8.1. More solar modules stay at 1.2.

## What we decided, and why

1. **Schottky diodes go into the design now.** They cost the same as the old bridge. There is no reason to wait.
2. **We do not choose the wheel by calculation.** The models miss published tests by about 13 points for the cross-flow wheel and 12 to 14 for compact and printed Turgo wheels. That is about as much as the gain they promise. Only a test can decide.
3. **So three small wheels go on one test rig,** on the same day, with the same pumps and brake.

| Wheel | Question | Stop if |
|---|---|---|
| A: copy of the printed wheel of 2024, 100 mm | Is our test rig right? Is 39.6 % true? | no stop, it is the yardstick |
| B: the same size with the new nozzle and 24 blades | Is the narrow slot the weak point? | below 45 % |
| C: Turgo wheel, one jet of 30 mm | Does a printed wheel with a thick jet reach 68 %? | below 54 % |

The rig is ready to print and build: [print files, drawings, parts list, procedure](../test-rig/README.md). About 860 EUR if you buy everything, about 480 EUR with borrowed pumps, tubs and scales, ESTIMATE.

4. **The propeller gets its own test** for places with about 1 m of drop, about 200 EUR, ESTIMATE.

## What we learned about our own machine

- **Its wheel may be weaker than we thought.** The test of 2024 perhaps left out a part of the water power. Then the true value is 31 %, not 39.6 %, and the machine needs 24 L/s, not 19 (UNVERIFIED). Wheel A will show it.
- **A short circuit does not stop the wheel.** If the protection in the box fires and the water keeps running, the coils pass 65 °C after about 19 minutes. The flap must close within 15 minutes.
- **The record of 77 % for a Turgo wheel at 3 m is doubtful.** A small constant error of the torque sensor explains the measurement about as well as a real gain. We plan with 68 %.

## How sure are we?

| Statement | How sure |
|---|---|
| The headline ideas are too weak | Very sure, by factors of 2.6 to many millions |
| Boards and limiter do not pay | Sure. Boards fail even without any loss, the limiter also in its best case |
| Schottky diodes save about 2.5 W | Likely. It takes 15 minutes to measure |
| Turgo or new nozzle need less water | Likely, but no one has published a printed wheel of this size at 2 m |
| Which of the two is better | Open |

Most prices are estimates. We made no patent search. Sand, noise and frost were only touched.

## Files

Each study is a text, a script and its results with the same name. All of them together: [run_all.sh](run_all.sh), about 100 seconds.

Sources of the six studies are at the end of each text. For the table of weak ideas: [plug flow, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12164936/), [droplet films, December 2026](https://www.eurekalert.org/news-releases/1154949), [evaporation, control test, 2023](https://arxiv.org/pdf/2304.03592), [magnetic gear, 2025](https://www.rsisinternational.org/journals/ijrsi/digital-library/volume-12-issue-1/424-431.pdf), [venturi turbine](https://verderg.com/_files/ugd/344b9c_ea5d87fd7697417480b08f73ed11dd33.pdf), [vortex turbine, thesis 2024](https://dspace.nm-aist.ac.tz/bitstream/20.500.12479/2729/1/PhD_SESE_Faraji_Adam_2024.pdf), *search result only*.
