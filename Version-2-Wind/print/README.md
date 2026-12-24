# 3D printing: files, order, settings

**No part has been printed yet.** Shape, fit and closed surface were checked in the model only `[CALC]`.

![All printed parts in print position](../images/cad_printed_parts.png)

- [stl](stl) and [3mf](3mf) hold one file per part, in mm, already in print position. One part fits one bed of 256 x 256 x 256 mm. No supports.
- [print-settings.csv](print-settings.csv) holds all settings with a note for each part.
- Everything comes from `../cad/build_cad.py`. Change the sizes there, not in the files.

## Print these first

1. **`gap_gauge`** (0.6 h). Measure the three tongues with a caliper: 1.2, 1.5 and 1.8 mm. They show whether your printer hits the height.
2. **`magnet_holder`, one piece** (1.6 h). A magnet must fall in or need light finger pressure.
3. **A blade joint.** In the slicer keep only the last 30 mm of `blade_segment_4` and the first 30 mm of `blade_segment_5`. The tongue, the two 4 mm pins and the 10 mm rod must slide in without force, with a gap for glue.
4. **`stator_carrier`, one piece** (3.3 h). It is the most sensitive part, see below.

Then print the tools, then all other parts.

## Parts

| File | Pieces | Material | Walls | Infill | Position on the bed | Mass, g each | Time, h each |
|---|---:|---|---:|---:|---|---:|---:|
| **Tools** | | | | | | | |
| [`coil_former_core`](stl/coil_former_core.stl) | 1 | PETG | 5 | 100% | Cheek on the bed | 51 | 1.5 |
| [`coil_former_cheek`](stl/coil_former_cheek.stl) | 1 | PETG | 5 | 100% | Outer face on the bed | 41 | 1.3 |
| [`drill_template`](stl/drill_template.stl) | 1 | PETG | 4 | 60% | Flat, plug up | 210 | 5.4 |
| [`polarity_stick`](stl/polarity_stick.stl) | 1 | PETG | 4 | 40% | Flat | 48 | 1.4 |
| [`magnet_tool_frame`](stl/magnet_tool_frame.stl) | 1 | PETG | 5 | 50% | Upside down, nut side on the bed | 49 | 1.5 |
| [`magnet_tool_shoe`](stl/magnet_tool_shoe.stl) | 1 | PETG | 5 | 60% | Nut side on the bed | 20 | 0.7 |
| [`gap_gauge`](stl/gap_gauge.stl) | 1 | PETG | 3 | 100% | Flat | 12 | 0.6 |
| [`blade_angle_jig`](stl/blade_angle_jig.stl) | 1 | PETG | 4 | 50% | Large face on the bed | 89 | 2.5 |
| **Machine** | | | | | | | |
| [`magnet_holder`](stl/magnet_holder.stl) | 8 | ASA | 5 | 60% | Flat, letters up | 50 | 1.6 |
| [`jack_plate`](stl/jack_plate.stl) | 1 | PETG | 5 | 100% | Flat, nut pockets up | 67 | 1.9 |
| [`stator_carrier`](stl/stator_carrier.stl) | 5 | ASA | 5 | 100% | Closed floor on the bed | 113 | 3.3 |
| [`stator_carrier_cable`](stl/stator_carrier_cable.stl) | 1 | ASA | 5 | 100% | Closed floor on the bed | 110 | 3.3 |
| [`blade_segment_1`](stl/blade_segment_1.stl) | 3 | ASA | 3 | 10% | Standing on the inner end, tip up | 212 | 6.0 |
| [`blade_segment_2`](stl/blade_segment_2.stl) | 3 | ASA | 3 | 10% | Standing on the inner end, tip up | 212 | 6.0 |
| [`blade_segment_3`](stl/blade_segment_3.stl) | 3 | ASA | 3 | 10% | Standing on the inner end, tip up | 193 | 5.5 |
| [`blade_segment_4`](stl/blade_segment_4.stl) | 3 | ASA | 3 | 10% | Standing on the inner end, tip up | 144 | 4.2 |
| [`blade_segment_5`](stl/blade_segment_5.stl) | 3 | ASA | 3 | 10% | Standing on the inner end, tip up | 108 | 3.2 |
| [`spar_ring_inner`](stl/spar_ring_inner.stl) | 3 | ASA | 4 | 100% | Base on the bed | 3 | 0.3 |
| [`spar_ring_outer`](stl/spar_ring_outer.stl) | 3 | ASA | 4 | 100% | Base on the bed | 3 | 0.3 |
| [`yaw_bush`](stl/yaw_bush.stl) | 2 | plain bearing filament | 5 | 100% | Flange on the bed | 28 | 0.9 |
| [`generator_cover`](stl/generator_cover.stl) | 6 | ASA | 3 | 20% | Standing, screw tab on the bed | 66 | 2.1 |
| [`hub_dome`](stl/hub_dome.stl) | 1 | ASA | 3 | 15% | Open side on the bed | 205 | 5.8 |
| [`yaw_hood`](stl/yaw_hood.stl) | 1 | ASA | 3 | 15% | Closed top on the bed | 140 | 4.1 |
| [`mast_ring`](stl/mast_ring.stl) | 1 | PETG | 4 | 100% | Round edge up, on the tube end | 20 | 0.8 |
| [`cable_grip_base`](stl/cable_grip_base.stl) | 1 | ASA | 4 | 50% | Flat side on the bed | 19 | 0.8 |
| [`cable_grip_cap`](stl/cable_grip_cap.stl) | 1 | ASA | 4 | 50% | Flat side on the bed | 5 | 0.4 |
| [`cable_foot`](stl/cable_foot.stl) | 1 | ASA | 5 | 60% | Large face on the bed | 12 | 0.6 |
| [`cable_grommet`](stl/cable_grommet.stl) | 1 | PETG | 4 | 100% | Flange on the bed | 2 | 0.3 |
| [`vane_saddle`](stl/vane_saddle.stl) | 4 | ASA | 5 | 60% | Flat side on the bed | 39 | 1.3 |
| [`angle_cap`](stl/angle_cap.stl) | 2 | ASA | 3 | 100% | Closed end on the bed | 5 | 0.4 |
| [`angle_cap_mirror`](stl/angle_cap_mirror.stl) | 2 | ASA | 3 | 100% | Closed end on the bed | 5 | 0.4 |
| [`boom_cap`](stl/boom_cap.stl) | 2 | ASA | 3 | 30% | Disc on the bed | 15 | 0.7 |

**Together: 69 pieces, 161 h of printing, 5.3 kg of plastic (ESTIMATE):** ASA 4.68 kg, PETG 0.61 kg, plain bearing filament 0.06 kg. Buy about 15% more for tests and failed parts.

Layer 0.20 mm, line 0.45 mm, 5 closed layers at top and bottom. Mass = (walls + closed layers + infill) x density. Time = volume of plastic / 9 mm³/s + 0.25 h per part. The 9 mm³/s are an ESTIMATE for a fast printer with an enclosure; a slow one needs twice the time. Take the values of your slicer once you have them.

## What decides the quality

| Part | What matters | Accept |
|---|---|---|
| Blades | Layers must bond: dry filament, warm enclosure, little or no fan. All three blades from the same spools | A test piece breaks through the wall, not cleanly between two layers |
| Blades | Weigh the segments and share out the three of each kind, so that the three blades weigh nearly the same | Balance the rotor afterwards in any case |
| Stator carrier | The floor is only 0.6 mm. Level the bed, hold the part against a light | Thickness 13 ±0.1 mm, flat within 0.3 mm, no holes |
| Magnet holders | Flat, corners of the pockets clean | 8.0 ±0.1 mm. They must stay lower than the 10 mm magnets |
| Slide bushes | Filament for plain bearings. PETG is only good for a fitting test | Turns freely on the mast tube of 76.1 mm |
| Front dome | 248 mm wide on a bed of 256 mm: brim 3 mm, no more | |

ASA shrinks by roughly 0.4 to 0.7% (ESTIMATE). Print a bar of 200 mm, measure it and enter the scale in the slicer. The gaps for glue and magnets are already in the files: do not add them again.
Dry ASA at 70 °C for 6 to 7 h. It gives off fumes: use an enclosure and air the room. No PLA: it gets soft in the sun.
