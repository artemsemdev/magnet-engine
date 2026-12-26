# Rectifier: MOSFETs or Schottky diodes in place of the silicon bridge?

Design study only, nothing was built or measured by us.

## Question

The generator makes three-phase current. A silicon bridge turns it into direct current. The current always passes two diodes, and the model takes 0.85 V for each, out of 20 V. What do Schottky diodes or MOSFETs save, and what new risk do they bring?

## Hypothesis

A MOSFET bridge saves nearly the whole diode loss: about 8 W more from the same water at 100 W.

## What is known

| Item | Value |
|---|---|
| Demo board with three LT4320-1 chips, 5 V AC per phase, 25 A | Efficiency 97 %, with a diode bridge 84 %; published by the maker `[MEASURED]` |
| Same board, 24 V AC, 5 A | 10 K warmer than the air; Schottky bridge 48 K `[MEASURED]` by the maker |
| LT4320-1 | 9 to 72 V, destroyed above 80 V, up to 600 Hz `[data sheet]`. Our generator makes 115 Hz, 230 Hz without load |
| LT4322 | One chip for each MOSFET, only up to 60 V (shop page) |
| LM74670 | Up to 42 V: not usable here `[data sheet]` |

The often quoted 84 to 97 % is for 5 V. At 20 V two diodes cost a much smaller share. We found no independent test at our size.

## How we tested it

`[SIM]` A time simulation of the three phases (24 turns, 77 uH and about 0.1 ohm per phase), six arms, and the battery input as a DC bus. Each arm is a diode curve from the data sheet, or a MOSFET with its body diode, gate delays and controller supply.

| Check | This script | Known |
|---|---:|---:|
| Direct current, five points of our own rectifier map | 0.03 to 0.53 % lower | 0 |
| Ideal bridge, mean voltage | 16.54 V | 16.54 V (formula) |
| Power that appears or vanishes | below 0.000001 W | 0 |
| Demo board, MOSFETs | 96.7 to 97.1 % | 97 % `[MEASURED]` |
| LT4320 at 24 V AC, 10 A, single phase | 1.6 to 2.1 W | 1.6 W `[data sheet]` |
| Silicon bridge at 5 A | 8.6 W | about 9 W at most `[data sheet]` |

Frequency and source of the demo test are not published; we assumed them. The temperature photo points to about 1.5 W for our case, twice our result. The careful case uses 1.5 W.

## Result

**1. Loss** `[SIM]`. Same water, 865 rpm:

| Bridge | DC at 40 / 70 / 100 W | Loss at 40 / 70 / 100 W | Loss a year, running 81 % of it |
|---|---:|---:|---:|
| **Silicon, model** | 40.0 / 69.9 / 100.0 W | 3.5 / 6.0 / 8.6 W | 25 / 43 / 61 kWh |
| Schottky MBR20L100CT | 41.1 / 71.8 / 102.5 W | 2.4 / 4.2 / 6.1 W | 17 / 30 / 44 kWh |
| Schottky V60100C | 42.0 / 73.3 / 104.7 W | 1.5 / 2.6 / 4.0 W | 10 / 19 / 29 kWh |
| MOSFETs, LT4320-1 | 43.2 / 75.4 / 107.8 W | 0.2 / 0.5 / 0.8 W | 2 / 3 / 5 kWh |

The 0.75 W of the MOSFET bridge at 100 W: conduction 0.34 W, body diodes before the gates open 0.34 W, controller 0.07 W. Reverse current is about 1 mA, which is nothing. With all bad values together the loss is 1.2 W.

![Voltage lost in the arms, and voltage after the battery stops taking power](mosfet_rectifier.png)

**2. Water for 100 W** `[CALC]`, wheel 39.6 % (careful):

| Drop | Silicon | MBR20L100CT | V60100C | MOSFETs |
|---|---:|---:|---:|---:|
| 1.5 m | 26.3 L/s | 25.6 | 25.1 | 24.3 |
| **2 m** | **18.9 L/s** | **18.5** | **18.1** | **17.5** |
| 2 m, wheel 50 % (hopeful) | 15.0 L/s | 14.6 | 14.3 | 13.9 |
| 3 m | 12.1 L/s | 11.8 | 11.6 | 11.2 |
| 4 m | 8.9 L/s | 8.7 | 8.5 | 8.3 |

At the same water the coils stay as warm as before. At the same 100 W they are 1 to 2 K cooler. The best speed stays near 900 rpm. A winding with 20 turns would lower the worst open voltage from 53 to 44 V and cost about 1 W. But it works at about 18 V, close to the 16 V the battery input needs. Leave the winding alone.

**3. Money** `[CALC]`, extra cost over the 11.50 EUR silicon bridge, at 100 W. In brackets: careful and hopeful case.

| Bridge | Extra cost | More power | More for the house | EUR per W | EUR per yearly kWh | Payback |
|---|---:|---:|---:|---:|---:|---:|
| **MBR20L100CT** | **0.30 EUR** | 2.5 W (1.5; 3.2) | 12.5 kWh | 0.1 | **0.03 (0.8; 0.02)** | at once |
| V60100C | 38 EUR | 4.7 W (3.6; 5.3) | 23 kWh | 8 | 1.6 (3.3; 1.2) | 5 years |
| MOSFETs, home-made board | 102 EUR | 7.8 W (6.6; 8.6) | 38 kWh | 13 | 2.7 (4.6; 2.1) | 8 years |
| Demo board, sold for tests only | 201 EUR | 7.8 W | 38 kWh | 26 | 5.3 | 16 years |
| *Step from MBR20L100CT to V60100C* | *37 EUR* | *2.1 W* | *10 kWh* | *18* | *3.6 (5.1; 3.1)* | *11 years* |
| *Step from MBR20L100CT to MOSFETs* | *102 EUR* | *5.2 W* | *26 kWh* | *20* | *4.0 (5.7; 3.3)* | *12 years* |
| *Step from V60100C to MOSFETs* | *65 EUR* | *3.1 W* | *15 kWh* | *21* | ***4.3 (6.0; 3.4)*** | *13 years* |

Yardsticks: the whole machine 4.4, four more solar modules 1.2. The steps count, because the cheap diodes cost nothing extra. Careful: silicon at 0.80 V, Schottky 0.05 V worse, MOSFET bridge 1.5 W, parts 40 % dearer. Board 20, small parts 10, coating 5, screws 3 EUR: ESTIMATES. At 40 W the MOSFET bridge costs 6.0.

**4. Voltage and faults** `[SIM]`

| Case | Result |
|---|---|
| Battery stops taking power, 4 x 1,000 uF as built | 24 V after 20 ms, 44 V after 3 s, 49 V with the strongest magnets. No spike |
| Trip board fires (57 to 58 V) | 14 V below the limit of the LT4320, but only 2 V below that of the LT4322: do not use the LT4322 |
| One MOSFET stays on, water goes on | 117 A peak, wheel braked to 163 rpm, coil would reach 172 °C |
| One silicon or Schottky diode shorted | 106 to 109 A, 163 to 166 °C: the same fault |
| Gate wired to the wrong phase | 82 A peaks, 38 W left, coil 127 °C. **A plain bridge cannot do this** |
| Controller dead | Harmless: the body diodes give 102 W |
| Low voltage | Below 6 to 7 V the gates stay off and the body diodes work. It always starts |

Protection with any bridge: the two coil sensors must close the water at 65 °C. If both MOSFETs of one phase stay on, fuse F1 and the isolator are the barrier to the battery side. Whether the battery input can feed back at all is UNVERIFIED.

**5. Building it.** Six TO-220 packages on the existing aluminum sheet, each with an insulating foil and a bushing. Both halves of each Schottky package are wired in parallel. No circuit board, no printing, no noise. Keep it in the dry box and coat the joints. Without the sheet a MOSFET would get 103 K warmer after a trip `[CALC]`. A MOSFET board needs careful soldering. The data sheet shows no three-phase wiring; our gate wiring is an inference. We found no cheap ready three-phase module. No extra permit is expected; we made no patent search.

**Wind generator of version 2:** about +8 kWh a year with Schottky diodes, +18 kWh with MOSFETs, of 369 kWh `[CALC]`. Its blocking diode and fuse must stay, because a battery is always connected.

## What decides it

The real voltage drop of the silicon bridge at 5 A. The model says 0.85 V, the data sheet curve gives 0.93 V. MBR20L100CT is at 0.61 V; it wins as long as silicon is above that.

For MOSFETs the price decides. A complete bridge costs 114 EUR. To match solar modules as a step from V60100C it may cost 67 EUR. At 10 A (about 200 W) the step would cost about 1.7 EUR per yearly kWh. One failed board in 20 years eats the gain of that step.

## Decision and why

**MOSFET bridge: REJECT** for this 100 W machine. The hypothesis is right in watts (7.8 W). But cheap diodes give a third of that for nothing. The rest costs 4.0 EUR per yearly kWh, 5.7 in the careful case. That is about the price of the whole machine (4.4) and over three times that of solar (1.2). It also adds a hand-made circuit with a new way to fail.

**Schottky diodes: ADOPT.** A home builder should take six MBR20L100CT. They cost the same as the old bridge and need no controller. Take V60100C only if a parcel from that shop comes anyway: without the 18 EUR for shipping the step costs 1.9 EUR per yearly kWh.

**Test before the swap (15 minutes):** send 5 A from a bench supply through one diode of the old bridge and one Schottky package, both warm, and measure the voltage. Stop if the difference is below 0.1 V (1 W). Both diodes are rated for 100 V, the old bridge for 1,600 V, so the trip board at 57.5 V must work first.

Look again at MOSFETs above 10 A, or when a ready three-phase module for at least 72 V costs less than about 67 EUR.

## Sources

Opened:
- LT4320 data sheet: https://www.rlocman.ru/i/File/2017/10/26/4320fb.pdf and design note DN519: https://www.rlocman.ru/i/File/2018/03/25/DN519.pdf
- Demo board DC2465A, part of the manual: https://www.manualslib.com/manual/1395014/Linear-Technology-Dc2465a.html ; article: https://www.electronicdesign.com/technologies/power/power-supply/pmics/article/21199231/low-loss-3-phase-ideal-diode-bridge-rectifier-reduces-heat-easing-thermal-design
- Data sheets: [silicon bridge 36MT160](https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/26MT160PBF%20-%20Rectifier%20bridge%20-%20VISHAY.pdf.pdf), [V60100C](https://www.vishay.com/docs/88942/v60100c.pdf), [MBR20L100CT](https://cdn-reichelt.de/documents/datenblatt/A400/MBR20L100CT.pdf), [IRFB4110](https://components101.com/sites/default/files/component_datasheet/infineon-irfb4110-datasheet-en.pdf), [LM74670](https://www.ti.com/lit/gpn/lm74670-q1)
- Prices with VAT, December 2026, Reichelt: [bridge 11.50 EUR](https://www.reichelt.de/de/de/shop/produkt/3-phasen-brueckengleichrichter_1600_v_35_a_5_anschluesse-217211), [MBR20L100CT 0.76 EUR](https://www.reichelt.com/de/en/shop/product/lowuf_dual_schottky_diode_cc_100v_2x10a_to-220ab-269341), [IRFB4110 2.13 EUR](https://www.reichelt.com/de/en/power-mosfet-n-channel-to-220ab-100-v-180-a-irfb-4110-p90303.html?r=1), [foil 0.64 EUR](https://www.reichelt.com/de/en/shop/product/silicone_insulating_foil_for_to_220-387494), [bushing 0.07 EUR](https://www.reichelt.com/de/en/shop/product/insulating_bushing_for_housing_to220_0_5_mm_black-387481)
- DigiKey: [V60100C 4.00 EUR](https://www.digikey.de/en/products/detail/vishay-general-semiconductor-diodes-division/V60100C-E3-4W/2048216), [LT4320IN8-1 14.65 EUR](https://www.digikey.de/en/products/detail/analog-devices-inc/LT4320IN8-1-PBF/4693753), [LT4322 5.60 EUR](https://www.digikey.de/en/products/detail/analog-devices-inc/LT4322RMS8-PBF/18876350), [DC2465A 212.63 EUR](https://www.digikey.de/en/products/detail/analog-devices-inc/DC2465A/6005074)

Search result only: DigiKey shipping of 18 EUR below 50 EUR; ready single-phase LT4320 modules for about 12 EUR, not usable for three phases.

All values: `mosfet_rectifier.json`, written by `mosfet_rectifier.py`.
