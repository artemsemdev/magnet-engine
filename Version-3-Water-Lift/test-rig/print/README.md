# Print files for the test rig

**Nothing has been printed yet.** Shape, fit and closed surfaces were checked in the model only `[CALC]`.

![All printed parts as they lie on the bed](../images/printed_parts.png)

[stl](stl) and [3mf](3mf) hold one file per part, in mm, already in print position, for a bed of 256 x 256 x 256 mm. No supports. All settings: [print-settings.csv](print-settings.csv). The parts come from [rig_parts.py](../cad/rig_parts.py): change sizes there, not in the files.

## Print these first

1. **`B_standoff`, one piece.** An M6 rod must pass. It tells you that the holes are not too small.
2. **`bearing_block`.** A bearing 6001 must slide in with hand pressure and must not rattle.
3. **`B_front_disc`.** The 12 mm shaft must slide through. When the M5 screw is tight, you must not be able to turn the disc by hand.

## Parts

| File | Pieces | Walls | Infill | Position on the bed | Size, mm | Mass, g each | Time, h each |
|---|---:|---:|---:|---|---|---:|---:|
| **Common parts: bearing and brake** | | | | | | | |
| [`bearing_block`](stl/bearing_block.stl) | 1 | 6 | 40% | Flange on the bed | 100 x 100 x 100 | 186 | 4.8 |
| [`brake_arm`](stl/brake_arm.stl) | 1 | 6 | 50% | Flat, bearing boss up | 244 x 196 x 24 | 155 | 4.0 |
| [`caliper_inner`](stl/caliper_inner.stl) | 1 | 5 | 50% | Face toward the disc on the bed | 156 x 91 x 18 | 172 | 4.4 |
| [`caliper_outer`](stl/caliper_outer.stl) | 1 | 5 | 50% | Face toward the disc on the bed | 156 x 91 x 18 | 172 | 4.4 |
| [`caliper_spacer`](stl/caliper_spacer.stl) | 1 | 5 | 100% | Flat | 156 x 20 x 8 | 30 | 1.0 |
| [`brake_hub`](stl/brake_hub.stl) | 1 | 6 | 60% | Flange on the bed | 60 x 60 x 36 | 47 | 1.4 |
| [`disc_spacer`](stl/disc_spacer.stl) | 1 | 5 | 100% | Standing | 17 x 17 x 10 | 1 | 0.3 |
| **Wheel A, copy of the published wheel** | | | | | | | |
| [`A_nozzle`](stl/A_nozzle.stl) | 1 | 5 | 20% | Standing on the pipe end | 93 x 75 x 235 | 335 | 8.4 |
| [`A_body`](stl/A_body.stl) | 1 | 4 | 25% | Back wall on the bed | 174 x 199 x 99 | 316 | 7.9 |
| [`A_cover`](stl/A_cover.stl) | 1 | 4 | 30% | Flat | 132 x 199 x 6 | 73 | 2.0 |
| [`A_wheel`](stl/A_wheel.stl) | 1 | 5 | 100% | Disc on the bed | 100 x 100 x 88 | 166 | 4.3 |
| [`A_front_disc`](stl/A_front_disc.stl) | 1 | 5 | 100% | Blade side on the bed | 100 x 100 x 24 | 73 | 2.0 |
| [`A_standoff`](stl/A_standoff.stl) | 4 | 5 | 100% | Standing | 16 x 16 x 23 | 5 | 0.4 |
| **Wheel B, new nozzle** | | | | | | | |
| [`B_body`](stl/B_body.stl) | 1 | 5 | 30% | Back wall on the bed | 185 x 179 x 43 | 225 | 5.7 |
| [`B_cover`](stl/B_cover.stl) | 1 | 5 | 30% | Outer face on the bed | 166 x 170 x 13 | 91 | 2.5 |
| [`B_adapter`](stl/B_adapter.stl) | 1 | 5 | 25% | Standing on the pipe end | 84 x 80 x 175 | 205 | 5.2 |
| [`B_wheel`](stl/B_wheel.stl) | 1 | 5 | 100% | Disc on the bed | 100 x 100 x 31 | 62 | 1.8 |
| [`B_front_disc`](stl/B_front_disc.stl) | 1 | 5 | 100% | Blade side on the bed | 100 x 100 x 24 | 75 | 2.1 |
| [`B_standoff`](stl/B_standoff.stl) | 4 | 5 | 100% | Standing | 16 x 16 x 52 | 11 | 0.5 |
| **Wheel C, Turgo** | | | | | | | |
| [`C_blade`](stl/C_blade.stl) | 11 | 4 | 100% | Standing on the root | 25 x 50 x 65 | 16 | 0.6 |
| [`C_hub`](stl/C_hub.stl) | 1 | 5 | 40% | Closed side on the bed | 123 x 123 x 80 | 301 | 7.6 |
| [`C_ring`](stl/C_ring.stl) | 1 | 5 | 100% | Lying flat | 244 x 244 x 50 | 168 | 4.3 |
| [`C_nozzle`](stl/C_nozzle.stl) | 1 | 5 | 30% | Standing on the pipe end | 75 x 84 x 160 | 127 | 3.3 |
| [`C_aim_gauge`](stl/C_aim_gauge.stl) | 1 | 4 | 20% | Standing | 35 x 35 x 135 | 42 | 1.3 |

**Together: 40 pieces, 3.3 kg of PETG, about 89 h (ESTIMATE).** Wheel A needs 26 h, B 19 h, C 23 h, the common parts 20 h.

Material: PETG, because it shrinks little and the gap at wheel B is only 0.5 mm. Layer 0.20 mm, line 0.45 mm. Mass and time are formulas for a fast printer (9 mm³/s); take the values of your slicer.

## What decides the quality

| Part | What matters | Accept |
|---|---|---|
| `A_wheel`, `B_wheel` | Measure the outside diameter in three directions | 100.0 mm, +0.1 / -0.3 |
| `B_body`, `B_adapter` | The channel is as smooth as a finger can feel. Printed lines are allowed, steps are not | Filled and sanded where layers have shifted |
| `C_nozzle` | The mouth decides how much water flows | 30.0 ±0.2 mm, round, no blob at the edge. Write down what you measure: 0.2 mm change the water by 1.3 % |
| `C_blade` | All eleven from one spool, one print | Weights within 0.5 g of each other |
| `caliper_inner`, `caliper_outer` | Floor in front of the magnets | 1.4 ±0.1 mm |
