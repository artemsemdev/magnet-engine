# Mechanical layout (design intent for CAD, Blender and HTML)

Vertical shaft, three stacked modules, one interface diameter (240 mm) and one set of six M5 tie rods at r = 113 mm.
All numbers come from `design_params.json`. z = 0 is the stator mid plane, +z up.

| Module | z range (mm) | Content |
|---|---|---|
| Electronics cap | +32 ... +94 | only a cover: here the coil leads are joined to the cable that goes to the connection box. No electronics inside, see `../14-Assembly-Guide/generator-assembly.md`, section 8 |
| Generator core | -32 ... +32 (bearing caps to +46.5 and -47.5) | end plate, window ring, stator, window ring, end plate; two rotors inside |
| Water drive (hydro) | -32 ... -107, feet to -167 | Pelton runner, two opposed nozzles, slinger; water falls out of the open bottom |

Core stack from the mid plane outward, each side: stator 0-5.5, air 5.5-7.5 (cage lip takes 0.6 of it, so 1.4 mm runs free), magnets 7.5-14.5, steel disc 14.5-18.5,
nuts and collar 18.5-26, end plate 26-32, bearing 31.5-41.5 inside the boss, cap end +46.5 at the top and -47.5 at the bottom.

Rules
- Magnetic attraction (446 N at the final gap, about 650 N if a rotor touches the stator, up to 3.2 kN between bare magnets at 2 mm) is carried by steel only: disc - 25 mm sleeve + shims - disc, six M5 bolts on a 78 mm circle. No printed part is in this load path.
- The hub is a chain sprocket (06B-1 Z20) with a 1008-12 taper bush. One hub sits between the discs: flange face on top of the lower disc (z = -14.5), boss up to z = +7.8. Four M4 screws hold the lower disc to it. The upper disc is bolted to the lower disc through the sleeves, lowered with three M6 jack screws. A second hub of the same kind carries the Pelton runner.
- Magnets sit directly on the steel. The printed cage surrounds them (polycarbonate recommended, ASA allowed up to 11 m of drop and 35 °C air); its pocket wall takes the centrifugal force, its 0.6 mm lip blocks axial escape. The cage is not press-fitted on the steel.
- The stator is clamped at its outer flange (r >= 105) between the two window rings. Coils are potted in epoxy inside the printed carrier (0.6 mm floor, glass fabric and epoxy on the open side).
- The runner has 18 buckets; `../04-Calculations/bucket_count.py` shows that this is enough at the working speed for every allowed drop.
- Water and wiring are separated by the whole core; the shaft pass-through at the bottom has a slinger and labyrinth, no rubbing seal.
- The DIN 705 collars plus a 12x18x1 shim (13 mm) are compression spacers between disc and bearing. Axial location does not depend on their set screws.
