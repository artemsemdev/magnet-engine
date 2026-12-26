<div align="center">

# Magnet Engine

**Two generators you can print and build at home.<br>One runs on a stream. One runs on the wind. Both charge the battery that powers your house.**

[![Magnet Engine: the water generator and the wind generator side by side](.github/assets/banner.jpg)](https://artemsemdev.github.io/magnet-engine/)

[**Watch the films**](#two-generators-one-battery) · [**Turn them in 3D**](https://artemsemdev.github.io/magnet-engine/) · [**Which one fits you?**](#which-one-fits-you) · [**The proof**](#why-you-can-trust-the-numbers) · [**Build it**](#everything-you-need-is-here)

</div>

Complete plans, free for your home: files for the 3D printer, parts lists with prices, wiring, assembly guides, tests, and every calculation behind them.

> [!IMPORTANT]
> **Designed and simulated, not built yet.** Every number here comes from a calculation. No outside engineer has checked it. The first people who build one will write the next chapter.

## Two generators, one battery

| Version 1: water | Version 2: wind |
|:---:|:---:|
| [![Film: The magnet motor that does NOT run forever](Magnetic-Generator/11-Animations/film-cover.jpg)](https://artemsemdev.github.io/magnet-engine/#film) | [![Film: The wind turbine for people who check the math](Version-2-Wind/film/film-cover.jpg)](https://artemsemdev.github.io/magnet-engine/#wind-film) |
| [**Watch the film, 72 s**](https://artemsemdev.github.io/magnet-engine/#film) | [**Watch the film, 68 s**](https://artemsemdev.github.io/magnet-engine/#wind-film) |
| **100 watts, day and night.** A small wheel in a stream turns the magnets while you sleep. | **Up to 290 watts in a fresh wind.** Three printed blades work best in winter, when solar modules do not. |
| [![The water generator turning in 3D](.github/assets/water-3d.gif)](https://artemsemdev.github.io/magnet-engine/#generator) | [![The wind generator turning in 3D](.github/assets/wind-3d.gif)](https://artemsemdev.github.io/magnet-engine/#wind) |
| [**Turn it in 3D**](https://artemsemdev.github.io/magnet-engine/#generator) | [**Turn it in 3D**](https://artemsemdev.github.io/magnet-engine/#wind) |
| 32 magnets, 12 coils, fits on a table | 32 magnets, 12 coils, rotor of 2.4 m on a mast of 8.5 m |
| [**All details of version 1**](Magnetic-Generator/README.md) | [**All details of version 2**](Version-2-Wind/README.md) |

## How it works

1. **Water or wind turns the magnets.** 32 magnets move past 12 copper coils. That makes electricity, without a gearbox.
2. **The battery collects it.** An Anker home battery, bought ready-made, takes it in together with your solar modules.
3. **The house uses it.** By day, at night, and for the most important devices also in a power cut.

**Do the magnets run forever?** No. In every turn they take back exactly the energy they gave. We calculated it, and we show you [why no magnet motor can power a house](Magnetic-Generator/01-Research/01-physics-and-hypothesis.md). Something has to push. Here it is water or wind.

## Which one fits you?

| Your place | Build | What a house gains in a year | Parts | Pays back in |
|---|---|---:|---:|---:|
| A stream with 11 m of drop and 2.2 liters a second | [**Water**](Magnetic-Generator/README.md) | 506 kWh | 2,004 EUR | 14 to 17 years |
| Open land with a lot of wind, for example at the coast | [**Wind**](Version-2-Wind/README.md) | 460 to 620 kWh | about 4,600 EUR | 27 to 38 years |
| Neither | [**Solar and battery first**](Magnetic-Generator/14-Assembly-Guide/anker-installation.md) | 1,297 kWh | 2,795 EUR | 7 to 8 years |

Both generators need the battery of the last row. Calculated for a house in Germany that uses 3,500 kWh a year, prices of December 2026, partly estimated.

**Start here, it costs nothing:** [find the hidden power use of your house](Cheap-Energy/1-Hidden-Power-Use/README.md), also [in German](Cheap-Energy/1-Hidden-Power-Use/README.de.md). 58 W less, day and night, bring the house as much in a year as the water generator.

**Honest advice:** more solar modules are the better investment. Wind is for people with open land who like to build, and who want energy in winter and at night.

**Not sure about your wind?** We checked 58 million measured hours from 271 weather stations: [the map of Germany, with the best regions](Version-2-Wind/where/report.md). A garden between houses is not a good place, and we say so.

**Experimental:** [version 3](Version-3-Water-Lift/README.md) collects our raw studies on lifting the water ourselves. No finished machine came out of it so far.

## Why you can trust the numbers

- **Checked against a NASA wind tunnel.** It measured 0.370 for a well-known test rotor. Our program gives 0.356 for the same rotor.
- **Checked against real machines.** Our power curve lies 2 to 9 % below the average of five measured home-built wind generators, from 5 to 7 m/s.
- **20 years of real weather,** hour by hour, not one sunny afternoon.
- **Nothing hidden.** Every script is in this repository. Run it, change it, prove us wrong.

[**See all proofs, step by step**](Version-2-Wind/EVIDENCE.md)

## Everything you need is here

| | Water | Wind |
|---|---|---|
| Parts and prices | [System](Magnetic-Generator/13-Bill-of-Materials/bom-anker.md), [generator](Magnetic-Generator/13-Bill-of-Materials/bom-generator.md) | [Parts list](Version-2-Wind/parts/parts.md) |
| Files for the 3D printer | [3D printing](Magnetic-Generator/09-3D-Printing/README.md) | [3D printing](Version-2-Wind/print/README.md) |
| Assembly | [Guide](Magnetic-Generator/14-Assembly-Guide/generator-assembly.md) | [Guide](Version-2-Wind/guide/README.md) |
| Wiring | [Diagram](Magnetic-Generator/06-Electronics/anker/anker-schematic.png) | [Connection box](Version-2-Wind/electronics/README.md) |
| Tests before you buy | [With the battery](Magnetic-Generator/15-Testing/anker-tests.md) | [Tests W1 to W15](Version-2-Wind/tests.md) |
| Permits | [Open points](Magnetic-Generator/PROJECT_STATUS.md) | [Rules by state](Version-2-Wind/rules.md) |
| Calculations and CAD | [Project files](Magnetic-Generator/README.md#folders) | [Project files](Version-2-Wind/README.md#find-what-you-need) |

**Start small:** measure your stream or your wind first. It costs little and decides everything.

## Before you build

- **The magnets crush fingers.** Do not handle them with a pacemaker or another implant.
- **A mast can fall and a blade can come off.** Do the load tests. Never stand under the mast or in the plane of the rotor.
- **The battery maker describes the inputs for solar modules only.** A bench test decides before you buy parts for a generator.
- **Work on the house wiring is for an electrician.**

## Be the first to build one

Did you measure something, find a mistake or build a part? [Open an issue](https://github.com/artemsemdev/magnet-engine/issues). Bad results help as much as good ones. If you like the idea, a star helps other people find it.

## License

**Free for your home. The author must always be named.** [Magnet Engine License](LICENSE), © 2026 Artem Semenov. It covers all versions: the engineering, the drawings, the software and the media.

- Every machine, document, video or web page that uses this design, or a part of it, must carry this credit:

  > Magnet Engine, designed by Artem Semenov<br>
  > https://github.com/artemsemdev/magnet-engine

- **Want to earn money with it?** Up to 10 machines in total are free. For more than 10, [contact the author](https://github.com/artemsemdev/magnet-engine/issues) first and agree on the conditions in writing. Machines of connected companies and persons count together.
- Nobody may present it as their own design or sell it under their own brand.
- If you give a machine to somebody else, also write on it who built it.

Data, sounds, three.js and the font [keep their own licenses](Magnetic-Generator/README.md#license). Anker and SOLIX are names of their owner; this project has no connection with them.
