# Tested ideas: how to supply a house with as little human work as possible

Every idea was calculated or simulated. Nothing was built. Labels: `[CALC]` formula, `[SIM]` script that was run, `ESTIMATE` assumption. Scripts of ideas that were dropped are not kept.

**Winner:** an Anker battery with 4 solar modules at any house with mains, plus the magnet generator where a stream exists (`03-Engineering/anker-system.md`).

## A. Magnets as an energy source

| Idea | Result | Verdict |
|---|---|---|
| Fixed magnets in any arrangement | net work per turn is zero: proof and three simulations (`04-Calculations/hypothesis/`) | impossible |
| Magnets with a moving magnetic shutter | the rotor gains 0.0009 J per turn, moving the shutter costs 0.0009 J `[SIM]` | impossible |
| Using up the magnetization of the magnets | about 160 J stored in 160 magnets, once `[CALC]` | impossible |
| Coil in the changing field of the Earth | 0.15 billionths of a watt `[CALC]` | far too small |
| Heat-driven magnet motor (Curie effect) | 0.2 W per kg of gadolinium; 40 W need more than 200 kg | real physics, 200 times too weak |

The magnets are still the heart of the machine: they turn motion into electricity without contact and without field current.

## B. Gravity and water

| Idea | Result | Verdict |
|---|---|---|
| Closed water loop, the turbine drives its own pump | one liter falling 10 m gives 49.6 J of electricity, lifting it back takes 206 J `[CALC]` | impossible without an outside source |
| Closed loop, the sun lifts the water | works, but needs 2,020 m³ above and below at 10 m | dropped: tank far too large and expensive |
| Turbine in the drinking water pipe | 0.8 W on average for 4 people | too small, and the water is paid for |
| Rain gutter turbine | 0.06 W on average | too small |
| **Natural stream with the magnet generator** | 100 W from 2.2 L/s and 11 m of drop, day and night except in frost and low water `[SIM]` | **chosen, stage 2** |

## C. Sun, wind, heat, muscle

| Idea | Result | Verdict |
|---|---|---|
| **4 solar modules of 440 W** | 1,297 kWh a year for the house `[SIM]` | **chosen, stage 1** |
| Magnet generator with wind rotor, 1.5 m, 10 m mast | 62 to 189 kWh a year `[SIM]`, 5 stations, 20 years | too little for a mast, noise and storm protection |
| The same with 2.5 m | 176 to 568 kWh a year `[SIM]` | only on open land in the north, needs a permit and a speed limiter |
| Bicycle or hand crank | 1.7 W on average with 1 hour a day | needs a person every day |
| Thermoelectric plates on a radiator or stove | 5 to 6 W on average, winter only | too weak |
| Stirling engine on a pellet boiler | about 500 W on average | works, but costs thousands and needs fuel |
| Methanol fuel cell, 42 W | about 370 L of methanol a year | works, needs fuel deliveries |

## D. Which system around the Anker battery `[SIM]`

House with 3,500 kWh a year. Scripts: `05-Simulations/anker_house.py`, `anker_tariff.py`.

| Idea | Result | Verdict |
|---|---|---|
| Solarbank 4 E5000 Pro or Solarbank 3 E2700 Pro | 1,297 or 1,216 kWh a year with 4 modules | Solarbank 4: more energy, twice the time in a power cut |
| Second battery on the Solarbank 4 | +0 kWh a year | not worth it |
| Steeper modules for winter | 50°: 1,261 kWh, 70°: 1,118 kWh, 90°: 884 kWh; December stays below 1 kWh a day | 20 to 35° is best |
| 2 modules east, 2 west | 1,094 kWh | only if the roof demands it |
| 11 modules and 2,500 W | 2,119 kWh, 61 %; with 6 batteries 2,393 kWh | works, needs a larger registration and an electrician; five more batteries save about 90 EUR a year |
| Battery without modules, charged in cheap hours | saves 43 EUR a year | not worth it |
| Dynamic price in addition to 4 modules | the system saves 511 instead of 517 EUR a year; the yearly bill is 583 instead of 637 EUR, because this tariff was cheaper in 2024 to 2026 | the system gains nothing from it; the tariff itself may be cheaper, but the price changes every hour |
| 1, 2 or 3 generators besides the modules | 1,803, 2,244, 2,564 kWh a year | the strongest step in winter, needs water |
| Larger reserve for power cuts, 30 % instead of 10 % | 37 kWh a year less; about 10 instead of 2 hours at 100 W in winter | **chosen** |
| **No mains**, 100 W day and night: 4 modules | power missing 2,002 hours a year | not enough |
| No mains: 11 modules, 6 batteries | missing 189 hours a year | almost |
| No mains: 4 modules + 2 generators | missing about 300 hours a year, in frost and low water | not 24/7 either; the Anker also needs mains for its first start |

## E. How the generator gets into the Anker

| Idea | Result | Verdict |
|---|---|---|
| **Straight to a solar input**, winding of 24 turns | 53 to 55 V in the worst case, limit 60 V; 4 to 100 % of the best power, depending on the unknown tracker `[SIM]` | **first choice, bench test J2 decides** |
| Small 12 V battery and isolated 24 V converter in between | similar to the laboratory supply that ran a Solarbank in a published test, about 7 % less energy, ESTIMATE | plan B, about 220 EUR more |
| Old windings with 38 turns or more | up to 80 V when the wheel runs free | would destroy the Anker |
| Self-made electronics with battery, USB-C and inverters | 10,000 to 12,300 EUR, audit found 3 critical errors | dropped, one finished product replaces it |
