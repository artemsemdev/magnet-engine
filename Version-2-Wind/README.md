# Version 2: wind

**Status: in development since December 24, 2026.** The calculation of the rotor and the generator stands. Storm protection, 3D models, print files, parts list and guides are being made now. **Do not build it yet.**

The same idea as [version 1](../Magnetic-Generator/README.md), with wind in place of water: a rotor with printed blades turns magnets past coils, and the electricity charges the Anker battery that supplies the house.

## What stands so far `[CALC]`

| | |
|---|---|
| Rotor | 2.4 m, 3 printed blades |
| Generator | 32 magnets 40 x 20 x 10 mm, 12 coils, two steel discs of 290 mm |
| Mast | 8.5 m, held by 4 steel ropes, can be tilted down |
| Starts to charge | at about 3 m/s wind |
| At 6 m/s wind | about 150 W into the buffer battery |
| Most power | about 290 W from 8.5 m/s; then the rotor turns itself out of the wind |

## What it can bring in a year

First calculation with 20 years of measured wind, before the losses of battery and converter `[SIM]`:

| Place, mast 8.5 m | Open field | Village |
|---|---:|---:|
| Hamburg | about 660 kWh | about 400 kWh |
| Schleswig | about 460 kWh | about 270 kWh |
| Potsdam | about 360 kWh | about 190 kWh |
| Weihenstephan near Munich | about 340 kWh | about 210 kWh |

**The place decides.** Between houses and trees the wind is weak and turbulent. Version 2 is for open land.

## How it differs from version 1

- **Bigger generator.** A wind rotor turns slowly, 150 to 250 turns a minute, and needs about ten times the torque of the water wheel.
- **Buffer battery.** The generator charges a small 24 V battery. An isolated converter passes the energy on to the Anker. So the 60 V limit of the Anker can never be reached, and gusts do no harm.
- **Three independent storm protections:** a tail that turns the rotor out of the wind, a load that takes the energy when the batteries are full, and an electric brake that closes by itself when power is missing.

License: [Magnet Engine License](../LICENSE), designed by Artem Semenov.
