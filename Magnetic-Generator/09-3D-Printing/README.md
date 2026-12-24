# 3D printing: order, settings, checks

Status: geometry checked in CAD `[CALC]`. No part has been printed yet.
All files come from `../07-CAD/generator_cad.py`. Do not edit them by hand; change the parameters and run the script again.

| Folder or file | Content |
|---|---|
| `STL/`, `3MF/` | One file per printed part, already in print orientation, in mm |
| `3MF/plate_*.3mf` | Ready plates for a 256 x 256 mm bed; `3MF/plates.json` lists the parts of each plate |
| `STEP/` | Every part, also the bought ones, and the whole machine: `_assembly_hydro.step` |
| `print-settings.csv` | Material, walls, infill, orientation, mass, time and cost for each part |

Mass, time and cost in the CSV are estimates from a formula (written in its last two lines). Replace them with the values from your slicer.

## Print order

| Step | Print | Filament, h (ESTIMATE) | Why now |
|---|---|---|---|
| 1 | Calibration coupons, see `materials-study.md`, section 7 | - | Fits and shrinkage decide everything that follows |
| 2 | `plate_tools_PETG_*` | 0.35 kg PETG, 10 h | Coil former, magnet template, pusher and gap gauge are needed first. Skip `drill_jig` if the discs are laser-cut from `../07-CAD/drawings/disc.dxf` |
| 3 | `plate_core_ASA_*`, `plate_core_PETG_1` | 1.8 kg, 50 h | The generator with its cover. Start with the stator carrier: it is the most sensitive part |
| 4 | `plate_hydro_*` | 0.7 kg, 21 h | Water drive |
| 5 | `plate_jet_10p5_*` | 0.1 kg, 6 h | First choice, 100 W: two 10.5 mm nozzle inserts and 18 wide buckets |
| 6 | Nozzle inserts for less water, single files | 20 g, 1 h | Table in `../14-Assembly-Guide/generator-assembly.md`, section 7. Print the 9.2 mm pair too, so that you can change on site |

- **Magnet cages (`cage_lower`, `cage_upper`): polycarbonate is recommended** instead of ASA, same files, both cages from the same spool, about 230 g. The machine runs free for days if the automatic water stop fails; PC keeps enough strength up to 60 °C, ASA only up to 11 m of static drop and 35 °C air `[SIM]`, `05-Simulations/free_running.json`. Leave out their two ASA plates. PC needs an enclosure and a hot bed; follow the sheet of the maker.
- `nozzle_insert_10p5` works only with the 18 `pelton_bucket_wide`. The standard `pelton_bucket` takes jets up to 9.4 mm; `plate_jet_9p2_*` holds this set for a stream with less water.
- `slinger_spacer` keeps the slinger of the water drive at its height.
- `stator_carrier` changed on 2026-12-24: the slots for the inner leads are 6.3 mm wide (4.6 before), for 10 strands. Do not use an older file.
- The vents of the cover and the housing windows are not weatherproof. The generator needs a small roof.

## Settings

| Setting | Value |
|---|---|
| Material | ASA for the machine, PC for the magnet cages, PETG for tools and small parts. No PLA |
| Drying | ASA 70 °C for 6-7 h, PETG 65 °C for 6 h |
| Printer | Enclosure for ASA; ventilate the room, because ASA emits fumes |
| Layer, line width | 0.20 mm, 0.45 mm; see the CSV for walls and infill |
| Supports | None. Horizontal undersides bridge at most 8.4 mm (`hydro_casing`) and 3.1 mm in all other parts |
| Brim | 5 mm where the bed leaves room, against lifting of the large ASA rings |
| Shrinkage | Measure the 200 mm coupon and scale X and Y in the slicer. ASA is roughly 0.4-0.7 % (ESTIMATE), which is 1.0-1.7 mm on the 240 mm parts |
| Holes | Calibrate the flow, then use the hole compensation of the slicer. The fits are already in the CAD files; do not add them again |

## Checks before assembly

| Part | Check | Accept |
|---|---|---|
| `stator_carrier` | Thickness at 12 places; flatness on a glass plate | 11.0 ±0.1 mm; 0.3 mm |
| `stator_carrier` | Hold the 0.6 mm pocket floors against a light | No holes except the lead slots |
| `cage_lower`, `cage_upper` | Thickness; difference in mass | 7.6 ±0.1 mm; below 1 g |
| `cage_*` | Insert one magnet without force | Falls in or needs light finger pressure |
| `window_ring` (2) | Height at the six bolt holes | Both rings equal within 0.1 mm |
| `end_plate_*` | Bearing seat Ø35.2 with the aluminum sleeve | Slides in; bonded later, not pressed |
| `end_plate_*` | Tap the ribs and look at the layer lines at the bearing boss | No cracks or gaps |
| `gap_gauge` | Measure each tongue with a caliper | Write the real value on the tongue |

The running clearance between a cage and the stator is 1.4 mm per side. Reject a warped cage or stator carrier; do not sand it until it fits.
Before the first run, follow the spin test in `materials-study.md`, section 7, behind a metal shield. The 3 mm polycarbonate windows are not proven as burst protection.
