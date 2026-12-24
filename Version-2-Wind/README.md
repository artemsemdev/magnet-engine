# Version 2: wind

[![Film of the wind version, 68 seconds](film/film-cover.jpg)](https://artemsemdev.github.io/magnet-engine/#wind-film)

*Click the picture for the film, 68 seconds with sound, and the 3D model. Or open [the video alone](https://artemsemdev.github.io/magnet-engine/Version-2-Wind/film/wind-film.mp4).*

The same idea as [version 1](../Magnetic-Generator/README.md), with wind in place of water: a rotor with 3D printed blades turns 32 magnets past copper coils. The electricity charges the Anker battery that supplies the house.

> [!IMPORTANT]
> **Nothing has been built or tested yet.** Every number comes from a calculation or a simulation. The [proof page](EVIDENCE.md) shows them, how each one was checked, and what only a test can show.

## How it works

![The whole system: wind generator, box, solar modules, batteries and house](images/06_system.png)

1. **Rotor.** Three printed blades, 2.4 m across, each on a core of carbon tubes.
2. **Generator.** Two steel discs with 16 magnets each turn past 12 coils. No gearbox, no iron in the coils.
3. **Buffer battery.** A small 24 V battery takes every gust. An isolated converter passes the energy on evenly to a solar input of the Anker.
4. **Storm.** The tail turns the rotor out of the wind. Surplus energy goes into a heater. If everything else fails, a brake stops the rotor, also without power.

## The numbers

| | |
|---|---|
| Rotor | 2.4 m, 3 blades, each printed in 5 pieces |
| Generator | 32 block magnets 46 x 30 x 10 mm, 12 coils, two steel discs of 300 mm |
| Mast | rotor axis 8.5 m high, highest blade tip 9.7 m, 4 ropes, tilts down for service |
| Power into the buffer battery | 98 W at 5 m/s, 158 W at 6 m/s, 217 W at 7 m/s, at most about 290 W |
| Made for | gusts up to 45 m/s (162 km/h). Not for the North Sea islands and not for places above 800 m |
| Parts | about 4,600 EUR, more than half of it estimated |

## Where it is worth it

[![Where to install it in Germany](where/map_recommendation.png)](where/report.md)

We used 58 million measured hours from 271 weather stations, 1996 to 2025. [Read the short report](where/report.md)

| Mean wind at 8.5 m | The house gains in a year | Parts pay back after |
|---:|---:|---:|
| 3.1 m/s, typical open land in Germany | about 190 kWh | over 60 years |
| 4.0 m/s | 369 kWh | 51 years |
| 4.5 m/s, Dithmarschen, Rügen | 474 kWh | 37 years |
| 5.0 m/s | 572 kWh | 29 years |
| 5.3 m/s, Fehmarn | 620 kWh | 27 years |

**Honest advice:** as an investment this machine is weak, even at the best places. If you have room for more solar modules, buy them first. Four modules cost about 760 EUR and bring about 600 kWh a year. Wind is for open land, and for the winter: 64 % of its energy comes from October to March, when the modules sleep. Between houses and trees do not build it.

## Why this shape

We compared 16 rotors with the same diameter, from slow and wide to fast and slender, among them the form of the spiral rotors from the internet. The slow, wide ones bring 2 to 19 % less energy and catch about four to six times the force in a storm. Four or five blades would bring 3 to 6 % more than ours, with 30 to 70 % more storm load. So we took three slender blades. [All 16 rotors](EVIDENCE.md#3-why-this-shape)

![Rotor, tail and generator](images/02_rotor_and_generator.png)

## Find what you need

| I want to | Open |
|---|---|
| see why the numbers can be trusted | [Proof](EVIDENCE.md) |
| know if my place is good | [Short report](where/report.md), [all regions](where/tables.md) |
| know if I need a permit | [Rules by state](rules.md) |
| know every part and price | [Parts list](parts/parts.md) |
| build it | [Assembly guide](guide/README.md), [3D print files](print/README.md), [drawings](drawings) |
| wire it | [Connection box](electronics/README.md) |
| check the strength | [Structure and storm](calculations/structure.md) |
| test it | [Tests W1 to W15](tests.md) |
| change something | [CAD model and STEP files](cad), [calculations](calculations), [3D scene](scene) |

**Start with test W1: measure the wind at your place.** It costs little and decides everything.

## Before you build

- **The magnets crush fingers.** Do not handle them with a pacemaker or another implant.
- **A blade can come off.** Never stand in the plane of the turning rotor. The load test of every blade is not optional.
- **A mast can fall.** Nobody within 10 m while it goes up or down.
- Building office, network operator and insurance: ask before you buy. An electrician connects the earth.

## License

[Magnet Engine License](../LICENSE), © 2026 Artem Semenov. Free for your home, the author must always be named, up to 10 machines may be sold. Weather data: Deutscher Wetterdienst, CC BY 4.0. Borders: BKG, dl-de/by-2-0.
