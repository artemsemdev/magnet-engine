# Magnet Engine

**A home-built magnet generator and solar modules charge a battery. The battery supplies a house, day and night. Water or wind turns the magnets.**

[![The magnet motor that does NOT run forever. Watch the film, 72 seconds](Magnetic-Generator/11-Animations/film-cover.jpg)](https://artemsemdev.github.io/magnet-engine/#film)

*Click the picture for the film, 72 seconds with sound. Or open [the video alone](https://artemsemdev.github.io/magnet-engine/Magnetic-Generator/11-Animations/magnet-engine-film.mp4).*

This is a complete design, free for everyone who wants to pay less for electricity: how it works, what it costs, what it gives, files for a 3D printer, wiring, building instructions and tests.

> [!IMPORTANT]
> **Nothing has been built or tested yet.** Every number here comes from a calculation or a simulation. No outside engineer has checked the design.

## Two versions

| | [**Version 1: water**](Magnetic-Generator/README.md) | [**Version 2: wind**](Version-2-Wind/README.md) |
|---|---|---|
| State | **Design complete** | **In development**, do not build it yet |
| What turns the magnets | a stream, 11 m of drop | a rotor of 2.4 m with 3D printed blades on a mast of 8.5 m |
| Good for | a place with a stream | open land with wind |
| Generator | 32 round magnets, 100 W day and night | 32 block magnets, up to about 290 W in strong wind |
| Brings in a year | 506 kWh to the house | first calculation: 340 to 660 kWh on open land, before losses |
| Charges | the same Anker battery | the same Anker battery |

The film, the 3D page and all numbers below belong to version 1.

## Turn it yourself

Click a picture. It opens in the browser, nothing to install.

| [**The whole system**](https://artemsemdev.github.io/magnet-engine/#system) | [**The magnet generator**](https://artemsemdev.github.io/magnet-engine/#generator) |
|---|---|
| [![The whole system in 3D](Magnetic-Generator/11-Animations/3d-system.gif)](https://artemsemdev.github.io/magnet-engine/#system) | [![The magnet generator in 3D](Magnetic-Generator/11-Animations/3d-generator.gif)](https://artemsemdev.github.io/magnet-engine/#generator) |
| Turn it, switch the sun off, cut the power, see where the energy goes | Cut it open, pull it apart, look at the magnets and the coils |

## How version 1 works

1. **Sun.** Four solar modules make electricity during the day.
2. **Water.** A stream turns a small wheel. The wheel turns 32 magnets past 12 copper coils. That makes 100 watts, day and night, except in hard frost and low water.
3. **Battery.** Both charge one battery, the Anker SOLIX Solarbank 4 E5000 Pro. You buy it ready-made.
4. **House.** The battery feeds the house, the public power grid adds what is missing. If the grid fails, a backup socket keeps the most important devices running.

**Can the magnets run it alone?** No. In every full turn they take back exactly the energy they gave. Something has to turn the shaft, and here it is water. [Read why](Magnetic-Generator/01-Research/01-physics-and-hypothesis.md)

## What version 1 gives and what it costs

For a house that uses 3,500 kWh a year. Prices are from Germany, December 2026; the [parts list](Magnetic-Generator/13-Bill-of-Materials/bom-anker.md) marks estimates.

| | Stage 1: battery and sun | Stage 2: add the magnet generator |
|---|---|---|
| You need | a normal grid connection | a stream: 11 m of drop, 2.2 liters per second, usually a permit |
| Parts | 2,795 EUR | 2,004 EUR more |
| Electricity in a year | 1,297 kWh | 506 kWh more |
| Share of what the house uses | 37 % | 52 % together |
| Pays for itself in | 7 to 8 years | 14 to 17 years |
| Your work in a year | about 1 hour | 4 to 8 hours more |

**No stream?** Build stage 1 only. **No grid connection?** Then this system is not enough.

## Find what you need

| I want to | Open |
|---|---|
| read the summary | [Final report](Magnetic-Generator/17-Final-Report/final-report.md) |
| understand the system | [System design](Magnetic-Generator/03-Engineering/anker-system.md), [wiring diagram](Magnetic-Generator/06-Electronics/anker/anker-schematic.png) |
| know every part and price | [System](Magnetic-Generator/13-Bill-of-Materials/bom-anker.md), [generator](Magnetic-Generator/13-Bill-of-Materials/bom-generator.md) |
| build it | [Battery and modules](Magnetic-Generator/14-Assembly-Guide/anker-installation.md), [generator](Magnetic-Generator/14-Assembly-Guide/generator-assembly.md), [3D printing](Magnetic-Generator/09-3D-Printing/README.md) |
| test it | [With the battery](Magnetic-Generator/15-Testing/anker-tests.md), [generator alone](Magnetic-Generator/15-Testing/test-protocol.md) |
| see other ideas we tested | [About 30 energy ideas](Magnetic-Generator/02-Concepts/energy-hypotheses.md), [7 generator designs](Magnetic-Generator/02-Concepts/concepts.md) |
| look at pictures and videos | [Pictures](Magnetic-Generator/10-Renders), [videos](Magnetic-Generator/11-Animations) |
| check or change the calculations | [Project files and scripts](Magnetic-Generator/README.md) |

## Before you build

- **Still open:** the battery maker describes the inputs for solar modules only. A bench test decides before anyone buys parts for the generator. [All open points](Magnetic-Generator/PROJECT_STATUS.md)
- **The magnets crush fingers.** Do not handle them with a pacemaker or another implant.
- **More than 60 V destroys the battery input.** Follow the wiring diagram and the order of the tests.
- **Work on the house wiring is for an electrician.**

Did you measure something on a real machine? Please open an issue.

## License

**Free for your home. The author must always be named.** [Magnet Engine License](LICENSE), © 2026 Artem Semenov. It covers the whole system: the engineering, the drawings, the software and the media.

- Every machine, document, video or web page that uses this design, or a part of it, must carry this credit:

  > Magnet Engine, designed by Artem Semenov<br>
  > https://github.com/artemsemdev/magnet-engine

- **Want to earn money with it?** Up to 10 machines in total are free. For more than 10, [contact the author](https://github.com/artemsemdev/magnet-engine/issues) first and agree on the conditions in writing. Machines of connected companies and persons count together.
- Nobody may present it as their own design or sell it under their own brand.
- If you give a machine to somebody else, also write on it who built it.

Data, sounds, three.js and the font [keep their own licenses](Magnetic-Generator/README.md#license). Anker and SOLIX are names of their owner; this project has no connection with them.
