# Print files for the ram module

**Nothing has been printed yet.** Shape, fit and closed surfaces were checked in the model only `[CALC]`.

[stl](stl) and [3mf](3mf) hold one file per part, in mm, already in print position. Layer 0.20 mm, no supports. The largest part needs a bed of 250 x 250 mm.

| File | Pieces | Walls | Infill | Position on the bed | Size, mm | Mass, g each | Time, h each |
|---|---:|---:|---:|---|---|---:|---:|
| [`disc`](stl/disc.stl) | 4 | 6 | 100% | Flat | 80 x 80 x 12 | 82 | 2.0 |
| [`disc_delivery`](stl/disc_delivery.stl) | 3 | 6 | 100% | Flat | 75 x 75 x 10 | 60 | 1.6 |
| [`cage_waste`](stl/cage_waste.stl) | 1 | 6 | 60% | Upside down, brim 4 mm | 226 x 226 x 105 | 475 | 11.8 |
| [`cage_delivery`](stl/cage_delivery.stl) | 1 | 6 | 60% | Upside down, brim 4 mm | 151 x 153 x 65 | 176 | 4.5 |
| [`knob`](stl/knob.stl) | 3 | 5 | 100% | Upside down, magnet pocket up | 36 x 36 x 26 | 25 | 0.9 |
| [`starter_cup`](stl/starter_cup.stl) | 2 | 5 | 100% | Flat, magnet pocket up | 46 x 46 x 23 | 35 | 1.1 |
| [`starter_cup_high`](stl/starter_cup_high.stl) | (2) | 5 | 100% | Flat, magnet pocket up | 46 x 46 x 29 | 39 | 1.2 |
| [`stroke_ring`](stl/stroke_ring.stl) | 3 | 5 | 100% | Flat | 22 x 22 x 8 | 2 | 0.3 |
| [`chamber_cap`](stl/chamber_cap.stl) | 1 | 4 | 40% | Flat | 247 x 247 x 55 | 317 | 8.0 |
| [`riser_floor_a`](stl/riser_floor_a.stl) | 1 | 4 | 40% | Flat | 186 x 49 x 26 | 40 | 1.2 |
| [`riser_floor_b`](stl/riser_floor_b.stl) | 1 | 4 | 40% | Flat | 186 x 49 x 26 | 40 | 1.2 |
| [`gap_gauges`](stl/gap_gauges.stl) | 1 | 4 | 100% | Flat | 246 x 48 x 11 | 59 | 1.7 |
| [`rubber_template`](stl/rubber_template.stl) | 1 | 4 | 30% | Flat | 80 x 80 x 4 | 18 | 0.7 |

**Together: 22 pieces, 1.8 kg, about 48 h (ESTIMATE).** Mass and time are formulas; take the values of your slicer. `starter_cup_high` has room for two layers of magnets. From 3 m of drop on print it twice in place of `starter_cup`.

## Material

- **ASA** for cages, knobs, magnet cups and stroke rings: they stand in sun, frost and spray, and they get a small hit at every beat. PETG is good enough for the first test.
- **PETG** for everything that stays in the concrete, and for gauges and template.
- **The printed discs are only for the test.** For day and night use discs of POM: four of 80 x 12 mm, three of 75 x 10 mm, cut from a bar, hole 14.3 mm.

## What decides the quality

| Part | What matters | Accept |
|---|---|---|
| `cage_waste`, `cage_delivery` | Bores for the plastic bushes | A bush goes in with thumb pressure. If not, open with a 16 mm drill |
| `cage_waste` | The two bushes of one hub are in line | A tube of 14 mm falls through by its own weight |
| both cages | The feet stand flat on the steel plate | No rocking |
| `disc`, `disc_delivery` | Flat, rubber side without blobs | 0.2 mm |
| `knob` | The magnet lies 0.6 mm below the rim | Epoxy covers it completely |
| `knob` | Hexagon from below | A nut M8 goes in by hand and does not turn |
| `starter_cup` | Slot in the side | A flange nut M8 slides in up to the middle, the rod passes through |
| `starter_cup` | Ring and disc flush with the rim, the disc in the middle | The disc stays in the ring without glue. If it jumps out, turn it over. The two finished cups push each other away |
| `gap_gauges` | Forks from 7 to 12 mm, each 0.6 mm thinner than its number | Measure one with a caliper |
| `stroke_ring` | Height without its rubber ring | 8.0 ±0.2 mm |
| `chamber_cap` | Tight against cement water | Silicone in every gap |

Print one spare `cage_waste` and keep it on the shelf: nobody knows yet how long printed plastic lives under this many small hits.

The parts come from [ram_parts.py](../cad/ram_parts.py): change sizes there, not in the files.
