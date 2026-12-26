# Circuit boards in place of wound coils, and a generator without a belt

Labels: `[CALC]` formula, `[SIM]` script, `[MEASURED]` by others, ESTIMATE, UNVERIFIED. Nothing was built. Script: [circuit_board_stator.py](circuit_board_stator.py), numbers: [circuit_board_stator.json](circuit_board_stator.json).

## Question

Can coils etched on circuit boards replace our 12 hand-wound coils? And which generator would need no belt?

## Hypothesis

Boards are thinner than coils, so the magnets move closer and the field grows. That should save several watts, or save the belt with its loss of 5 %.

## What is known

| Source | Size | Result | What it means for us |
|---|---|---|---|
| University of Kentucky, 2024 | 310 mm, 36 poles, **4.18 kW at 2,100 rpm**, 3 boards with 10 layers | 95.8 % `[MEASURED]`; copper 129.5 W, eddy currents 22.6 W | 42 times our power, at 10 times our wheel speed |
| Same group, 2026 | same size | Halbach discs against plain magnets on steel, **simulated**: 5.0 against 2.5 kg of magnets, slightly less loss, "not financially viable" | speaks against Halbach |
| Same group, 2023 | large wind generator, simulated | asks for "alternative windings to improve winding fill factor" | boards hold too little copper |
| Polytechnic of Turin, thesis 2024/25 | 350 W, 350 rpm, simulated | board has about 4 times the resistance of the wound stator; better wound coils beat it, 560 against 433 W | closest to our size |
| Memorial University, thesis about 2009 | 300 mm, 72 rpm, 1 board | designed for 12 V, **5.6 V and about 1.8 W** `[MEASURED]`; planned gap 0.7 mm, real gap 3.3 mm, because the thin board was not flat | the only slow board generator we found that was built |

We found no measured board generator of 100 to 500 W at 200 to 600 rpm from 2025 or 2026.

**What carries over.** We scaled the measured losses of the Kentucky motor to 212 rpm and our torque. It would give about 101 W from our wheel without a belt `[CALC]`. So it is possible. But its three 10-layer boards alone cost about 1,900 EUR.

## How we tested it

The script calculates the field of the magnets, follows every turn on every layer, and adds resistance, eddy currents and heat. Rectifier and cooling are the model of version 1. Limits: 57 V without load, coil 65 °C at 35 °C air.

| Check | Deviation |
|---|---|
| Version 1: shaft power, coil temperature | 0.0 % |
| Version 1: pull between the discs | +0.7 % |
| Kentucky, voltage | +2.4 % |
| Kentucky, resistance and eddy loss, tracks as drawn | **-29 % and +86 %** |
| The same, with sloping track edges and thinner copper | -3.5 % and -3.5 %. **We chose this correction after seeing the result** |
| Memorial University, voltage | **-21 %**, coil shape partly guessed |
| Real steel against ideal steel, 3-D field | -0.9 to -1.4 % |

Cautious: corrected tracks, 1.6 mm of air on each side, 10 % extra resistance in joints. Hopeful: tracks as drawn, 1.0 mm of air, perfect joints.

## Result

### Case 1: same magnets, 865 rpm, same water `[SIM]`

| Stator | Watts, cautious | Watts, hopeful | Coil | Water for 100 W | Price |
|---|---:|---:|---:|---:|---:|
| **Wound, today** | **100.0** | | **57 °C** | **18.9 L/s** | about 64 EUR of wire and resin |
| 3 boards, 4 layers, 70 µm | 87.8 | 93.8 | 93 / 76 °C | 23.7 / 20.4 | 533 EUR |
| 3 boards, 4 layers, 105 µm | 93.4 | 97.2 | 77 / 67 °C | 20.5 / 19.5 | 510 EUR |
| 3 boards, 4 layers, 140 µm | 95.0 | 98.2 | 73 / 64 °C | 20.0 / 19.3 | 650 EUR |
| 5 boards, 4 layers, 140 µm | 96.1 | 99.2 | 70 / 62 °C | 19.8 / 19.1 | 650 EUR |
| 3 boards, 10 layers, 140 µm | 98.4 | 100.8 | 64 / 57 °C | 19.2 / 18.7 | 1,513 EUR |

Voltage stays at 18.5 to 21.6 V. The field does grow, from 0.55 to 0.83 T with three boards. But they hold 0.19 kg of copper, the coils 0.54 kg.

**The limit of the idea:** a stator with no loss at all would give 107 W. The extra 7 W are worth about 156 EUR at 4.4 EUR per yearly kWh. The boards cost at least 510.

### Case 2: no belt `[SIM]`

Our present discs with a new winding give only 23 W at 212 rpm, 44 W at 350, 67 W at 500 and 82 W at 600 before the coil reaches 65 °C. Larger discs are needed. Best design for each speed, same water as the belt machine:

| Speed | Stator, discs | DC | Coil | Efficiency | Magnets | Disc | Extra parts | EUR per yearly kWh |
|---:|---|---:|---:|---:|---|---:|---:|---:|
| 212 | **wound, steel** | 104 W | 60 °C | 84 % | 2.7 kg, 144 EUR | 289 mm | **236 EUR** | **4.53** |
| 212 | wound, Halbach | 101 W | 65 °C | 81 % | 2.9 kg, 169 EUR | 309 mm | 401 EUR | 5.01 |
| 212 | 5 boards, steel | 100 W | 65 °C | 81 % | 2.9 kg, 288 EUR | 301 mm | 1,248 EUR | 6.71 |
| 212 | 5 boards, Halbach | 99 W | 64 °C | 80 % | 3.2 kg, 190 EUR | 339 mm | 1,497 EUR | 7.28 |
| 350 | **wound, steel** | 107 W | 55 °C | 86 % | 2.2 kg, 115 EUR | 247 mm | **146 EUR** | **4.25** |
| 350 | 5 boards, steel | 103 W | 60 °C | 83 % | 2.2 kg, 115 EUR | 271 mm | 948 EUR | 5.95 |
| 500 | **wound, steel** | 106 W | 58 °C | 86 % | 1.8 kg, 106 EUR | 225 mm | **89 EUR** | **4.19** |
| 500 | 5 boards, steel | 106 W | 54 °C | 86 % | 2.2 kg, 115 EUR | 247 mm | 842 EUR | 5.59 |
| 600 | **wound, steel** | 106 W | 58 °C | 86 % | 1.4 kg, 84 EUR | 210 mm | **51 EUR** | **4.09** |
| 600 | 5 boards, steel | 104 W | 62 °C | 84 % | 1.8 kg, 106 EUR | 225 mm | 729 EUR | 5.47 |

"Extra parts" is against today's generator. The last column also counts 60 EUR saved: belt 80, coupling 20 (ESTIMATE). Reference with belt: 100 W, **4.36**, payback 17.4 years. Hopeful boards at 212 rpm: still 6.46.

![Extra cost of a generator without a belt](circuit_board_stator.png)

Wound, 200 mm wheel on the generator shaft:

| Drop | Speed | Water, same for both | DC without belt | EUR per yearly kWh | Payback |
|---:|---:|---:|---:|---:|---:|
| 1.5 m | 180 rpm | 26.3 L/s | 103 W | 4.67 | 17.4 years |
| **2 m** | 212 rpm | 18.9 L/s | 104 W | 4.53 | 16.8 years |
| 3 m | 264 rpm | 12.1 L/s | 104 W | 4.44 | 16.5 years |
| 4 m | 308 rpm | 8.9 L/s | 105 W | 4.32 | 16.0 years |

Payback counts 8 EUR a year less for belts (ESTIMATE). 350 rpm at 2 m needs a wheel of 122 mm, 384 mm wide, with a nozzle gap of 8.6 mm. At 500 rpm the gap is only 6.0 mm. Leaves then become the problem.

Two cases at 2 m, wound:

| | Without belt | With belt |
|---|---|---|
| Cautious: 15 % less copper, field 5 % weaker, parts 25 % dearer, real belt 97 % | 100.5 W, 4.80. Coil 67 °C, **over the limit** | 102.1 W, 4.27 |
| Hopeful: as calculated, real belt 93 % | 104.1 W, 4.53 | 97.9 W, 4.45 |

## What decides it

- **Boards: the copper.** Five boards would need 37 % less resistance to equal the coils. Without a belt at 212 rpm, a board set would have to cost about 70 EUR. We calculate about 980.
- **No belt: the real loss of the belt.** 95 % is an ESTIMATE. Both machines cost the same per kWh if the belt reaches 91 % at 212 rpm, 96 % at 308 and 97.5 % at 350. A worse belt speaks for leaving it out.

**Building at home**

| | Boards | Larger wound generator |
|---|---|---|
| Work | Drawing the files is the hard part: tracks must change layers, or currents circle between them. Then stack, align and solder. Saves perhaps 6 hours of winding (ESTIMATE), so almost 100 EUR per hour saved | 12 to 15 coils, same wire, same mold method |
| Stiffness | Magnets do not pull on copper, but a thin board bends. Glue the stack flat and support the rim | Discs pull with 1,700 to 2,100 N, today 450 N. 8 mm steel bends only 0.1 mm. **Fingers are in danger**: assemble with jack screws only |
| Water | Seal cut edges and holes with resin | cast in resin as today |
| Repair | swap one board; the smallest order is 5 anyway | recast the stator |
| Size | up to 340 mm can be ordered | stator 252 to 294 mm: too large for a 256 mm printer in one piece |
| Place | | sits at the height of the wheel, close to the water. A belt lets it stand higher and dry |

The papers name patents on such boards (US 12,224,635 and US 11,482,908). We did not check them. Noise: no belt is quieter. Frost and permit: no change.

## Decision and why

- **Board stator: REJECT.** 95 to 96 W in place of 100 W, hotter coils, 510 to 650 EUR against 64. Even a perfect stator would not earn back the boards.
- **Halbach discs: REJECT.** At 212 rpm they need more magnets, give less power and cost 165 EUR more than steel discs.
- **Generator without a belt, wound: TEST, only for wheels above about 300 rpm** (4 m of drop, or a wheel near 120 mm). At 2 m with the 200 mm wheel, keep the belt: 4.53 against 4.36.

**The cheap test** (about 30 EUR, ESTIMATE): drive the generator at 100 W DC with a motor that hangs on a lever and presses on a kitchen scale. Once directly at 865 rpm, once through the belt. The ratio of the shaft powers is the belt efficiency. **Stop and keep the belt** if it reaches 92 % at 212 rpm, or 97.5 % for a wheel of 350 rpm.

**Largest weakness:** the track correction was fitted afterwards to one motor. The verdict on boards does not depend on it, because it also holds for the hopeful case. The prices of discs, housing and coupling are ESTIMATES, and the differences between belt and no belt are smaller than their error.

## Sources

Opened in December 2026, except where noted.

- Chulaee et al., IEEE Trans. Industry Applications 60(6), 2024: [paper](https://sparklab.engr.uky.edu/sites/spark/files/2026-01/Chulaee%20IEEE%20IAS%20Design%20Optimization%20High%20Efficiency%20Coreless%20PCB%20Stator%20AFPM.pdf)
- Vatani et al., IEEE Access, 2026, Halbach against surface magnets: [paper](https://sparklab.engr.uky.edu/sites/spark/files/2026-08/2026%20Vatani%20UK%20SPARK%20IEEE%20Access%20CAFPM%20SPM%20Halbach%20Comparison.pdf)
- Vatani et al., 2026, measured voltage of two motors: [paper](https://sparklab.engr.uky.edu/sites/spark/files/2026-06/2026%20Vatani%20UK%20SPARK%20IAS%20Analytical%20Modeling%20Coreless%20AFPM%201.pdf)
- Vatani et al., 2023, Halbach generator concept: [paper](https://sparklab.engr.uky.edu/sites/spark/files/2026-06/2023%20IEEE%20ICRERA%20UK%20SPARK%20Vatani%20PCB%20Halbach%20Array%20Generator.pdf)
- Alberti, thesis, Polytechnic of Turin: [thesis](https://webthesis.biblio.polito.it/34577/1/tesi.pdf)
- Moury, thesis, Memorial University of Newfoundland: [thesis](https://memorial.scholaris.ca/bitstreams/776ced87-d0fe-48c7-bf08-95ce88886dd6/download)
- Board prices: open calculator of [PCBWay](https://www.pcbway.com/orderonline.aspx), 2026-12-24, 5 pieces, 230 to 340 mm. Freight 35 EUR (ESTIMATE) and 19 % tax added. Rough check: [AtlasPCB](https://atlaspcb.com/blog/multilayer-pcb-cost-breakdown-2026). [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) lists multilayer boards only up to 70 µm
- Magnet prices: [maqna.de](https://www.maqna.de/neodym-quadermagnete), 2026-12-24, and the parts list of version 1. Steel sheet 288 EUR per m² at 8 mm: search result only
