# Materials and additive-manufacturing study

Scope: design-independent choices for FDM parts of the axial-flux generator. Printer: 256 x 256 x 256 mm, 0.4 mm nozzle.
All sources accessed 2026-12-23. **No physical test has been performed.**

Labels: `[DS]` manufacturer datasheet, `[LIT]` published test by others, `[CALC]` calculated here, `ESTIMATE` engineering judgment without direct data. Source numbers `[n]` are listed in section 8.

## 1. Main conclusions

1. **Creep sets the limit, not short-term strength.** For ABS and ASA at 60 °C the allowable stress for one year is about 1/5 to 1/6 of the short-term value at room temperature `[CALC]`.
2. **Layers are the weak direction.** Never carry a sustained or cyclic main load across layers.
3. **ASA is the default structural material**, up to a part temperature of 70 °C. PLA is excluded from every loaded or warm part.
4. **Plastic must not hold the rotor gap.** Attraction between rotors is hundreds of newtons and permanent (section 5). Steel or aluminum must carry it.
5. **Carbon-fiber nylon is not automatically better.** PA6-CF loses half its strength and 70 % of its stiffness when wet [6].

## 2. Material comparison

Values are for printed specimens at 100 % infill. "XY" is in the layer plane, "Z" is across layers.

| Material (reference grade) | Density g/cm³ | UTS XY / Z, MPa | E XY / Z, MPa | Tg, °C | HDT 0.45 / 1.8 MPa, °C | Water uptake, % | Price, EUR/kg |
|---|---|---|---|---|---|---|---|
| PLA (PolyLite) [1] | 1.17 | 52.3 / 40.5 | 3427 / 3065 | 61 | 60 / 58 | 0.43 [12] | 15-24 |
| PLA+ (PolyLite PLA Pro) [2] | 1.23 | 49.8 / 36.5 | 2932 / 2633 | 62 | 59 / 58 | 0.29 | 11-32 |
| PETG (PolyLite) [3] | 1.25 | 50.8 / 42.8 | 2117 / 1899 | 81 | 78 / 75 | 0.54 | 20 |
| ABS (PolyLite) [4] | 1.04 | 33.4 / 29.7 | 2247 / 2081 | 101 | 100 / 98 | 0.35 | 20 |
| ASA (PolyLite) [5] | 1.13 | 43.8 / 32.0 | 2379 / 1965 | 98 | 103 / 100 | 0.45 [12] | 25 |
| PC (PolyLite) [7] | 1.19 | 69.1 / 52.8 | 2497 / 2371 | 113 | 111 / 107 | 0.25 [12] | 35 |
| PA6/6.6 (PolyMide CoPA), dry [8] | 1.12 | 78.0 / 45.8 | 2703 / 2209 | 66 | 111 / 70 | 2.82 | 93 |
| same, **wet** | | 34.3 / 13.7 | 724 / 660 | | | | |
| PA12-CF10, dry [9] | 1.06 | 77.4 / 52.2 | 3311 / 1807 | 55 | 131 / 105 | 1.5 | 140 |
| same, **wet** | | 71.7 / 42.1 | 3132 / 1622 | | | | |
| PA6-CF20, dry [6] | 1.17 | 109.3 / 54.0 | 8637 / 3760 | 74 | 215 / 173 | 3.3 | 90 |
| same, **wet** | | 54.7 / 25.5 | 2508 / 1056 | | | | |
| PET-CF17, annealed [10] | 1.34 | 65.9 / 27.9 | 5481 / 3559 | 79 | 147 / 105 | 0.53 | 50 |
| PET-GF15, annealed [11] | 1.43 | 59.9 / 48.2 | 4144 / 3429 | 59.5 | 134 / 87 | 0.32 | 30 |
| PPS-CF10, annealed [13] | 1.29 | 59.4 / 32.0 | 5447 / 2790 | 98 | 252 / 133 | 0.23 | 160 |

Water uptake is not measured identically: Polymaker 70 % RH at 23 °C, Bambu [12] 55 % RH at 25 °C. "Wet" means immersed at 60 °C for 48 h (stated for the CF grades). Prices are single 3DJake.de listings including VAT [14].

**Datasheet scatter is large.** An older revision of the same PETG datasheet gives 31.9 / 13.4 MPa instead of 50.8 / 42.8 [15]. Do not treat one datasheet as a property of the material class.

| Material | Creep | Fatigue data found | UV and water | Printing |
|---|---|---|---|---|
| PLA, PLA+ | Worst tested. Ruptured in < 3 h at 60 °C / 10 MPa [16] | 10 % of UTS at 2x10⁶ cycles, Ps ≥ 90 % [17] | Hydrolyzes in warm water [20] | Open printer |
| PETG | 21 °C: near-linear to about 50 % of UTS, tested up to 20 h [18]. Copolyester (CPE) held 60 °C / 10 MPa, ruptured at 20 MPa in < 3 h [16] | No usable limit found | UTS -36 % after 24 h UV-B [21]; suitable in cool water (ESTIMATE) | Open printer |
| ABS | Ruptured in about 3 min at 60 °C / 20 MPa [16]; long-term equation in [19] | Tested only to 17,500 cycles [22] | Surface degrades in sun [19] | Enclosure needed |
| ASA | No ASA creep data found; assumed equal to ABS | 25 % of UTS at 10⁶ [23] | Generally rated best of the unfilled group for UV (not measured in an opened source); little change in marine exposure [20] | Enclosure needed, passive is enough [5] |
| PC | Best tested: no rupture at 60 °C / 20 MPa in 3 h [16] | Poor: 7 % of UTS at 10⁶ [23] | Needs UV protection (ESTIMATE) | Chamber 70-100 °C [7] |
| PA6, PA12 | Largest creep strain of the tested group, but no rupture [16] | Nylon 12: 17 % of UTS at 10⁶ [23] | Flexural modulus down as much as 60 % after 7 days in water [20] | Dry box mandatory |
| PA12-CF, PA6-CF | No printed long-term data found. PA12-CF15 keeps 67 % of UTS at 60 °C, 54 % at 80 °C [24] | PA12-CF15: no failure to 10⁶ at ≤ 60-70 % of UTS, above 80 °C, 2 Hz [24] | PA12 far better than PA6 | 280-300 °C, hardened nozzle, room-temperature chamber |
| PET-CF | Ruptured in < 3 h at 30 MPa, room temperature, 0° raster [25] | None found | Low uptake | 270-300 °C, hardened nozzle, anneal |
| PET-GF | None found | None found | Low uptake | 280-310 °C, hardened nozzle, anneal |
| PPS-CF | None found | None found | Very low uptake | 310-350 °C; brittle (1.4 % elongation) |

## 3. Allowable stresses

Script: `04-Calculations/materials/derive_allowables.py`. Output: `allowables.json`.

`allowable = datasheet UTS x print factor x time/temperature ratio / safety factor`

| Factor | Value | Basis |
|---|---|---|
| Print quality, XY | 0.70 | ESTIMATE. Independent PAHT-CF test: supplier UTS was about 45 % above the measured value, ratio 0.69 [26]. ASA: 31.7 [23] vs. 43.8 [5], ratio 0.72 |
| Print quality, Z | 0.50 | ESTIMATE. Old vs. new PETG datasheet: ratio 0.31 [15]. After the safety factor, the PETG Z allowable (10.7 MPa) is still below the worst published 13.4 MPa |
| Safety factor, short-term | 2.0 | ESTIMATE |
| Safety factor, creep | 2.0 | Matches pipe practice: 1.8-2.1 for ABS [19], design factor 0.50 in PPI TR-4 [27] |
| Safety factor, fatigue | 1.5 | ESTIMATE, on stress |
| Extra factor, cyclic load across layers | 0.70 | ESTIMATE. The 90° raster had the shortest life at equal % UTS [22] |

**Creep ratio, 1 year.**
- *ABS, ASA, PC:* rupture equation for ABS pipe from EN ISO 15493 [19], valid 10-60 °C. Check: it predicts 4.3 min at 60 °C / 20 MPa `[CALC]`; a separate study on printed ABS measured about 3 min [16]. ASA and PC are shifted by their Tg difference (3 K and 12 K).
- *PLA, PETG:* ESTIMATE factors on the ABS ratio. I tried the same Tg shift here and rejected it: it predicts 2 MPa where printed bars held 20 MPa (PLA, 40 °C) and 10 MPa (CPE, 60 °C).
- *Nylons:* long-term hydrostatic strength of PA12 pipe, 21.7 / 13.8 MPa at 23 / 60 °C for 100,000 h [27], divided by its yield stress of 39 MPa [28].
- *PET and PPS composites:* ESTIMATE factors on the PA12 ratio. **Weakest part of the table.**

**Fatigue.** Values are the maximum stress in the cycle. Published curves end at 1-2x10⁶ cycles; 10⁷ and 10⁸ are extrapolated down the same slope, without assuming an endurance limit. PETG, ABS, PET and PPS borrow the PLA curve.

Results in MPa `[CALC]`:

| Material | Short XY | Short Z | Creep 40 °C XY / Z | Creep 60 °C XY / Z | Fatigue 10⁷, 40 °C XY | Fatigue 10⁸, 40 °C XY | Fatigue 10⁸, 60 °C XY / Z | T max, °C |
|---|---|---|---|---|---|---|---|---|
| PLA | 18.3 | 10.1 | 2.7 / 1.5 | 0 / 0 | 1.4 | 0.9 | 0 / 0 | 35 |
| PLA+ | 17.4 | 9.1 | 2.6 / 1.4 | 0 / 0 | 1.3 | 0.9 | 0 / 0 | 35 |
| PETG | 17.8 | 10.7 | 5.3 / 3.2 | 1.7 / 1.0 | 1.4 | 0.9 | 0.6 / 0.2 | 55 |
| ABS | 11.7 | 7.4 | 5.0 / 3.1 | 2.3 / 1.4 | 1.1 | 0.7 | 0.6 / 0.3 | 70 |
| **ASA** | 15.3 | 8.0 | **6.0 / 3.1** | **2.4 / 1.2** | 3.1 | 2.2 | 1.7 / 0.6 | 70 |
| PC | 24.2 | 13.2 | 12.9 / 7.0 | 8.2 / 4.5 | 1.1 | 0.6 | 0.6 / 0.2 | 85 |
| PA6/6.6 (wet) | 12.0 | 3.4 | 4.3 / 1.2 | 3.4 / 1.0 | 1.3 | 0.7 | 0.6 / 0.1 | 50 |
| PA12-CF (wet) | 25.1 | 10.5 | 11.2 / 4.7 | 8.9 / 3.7 | 2.8 | 1.5 | 1.2 / 0.4 | 85 |
| PA6-CF (wet) | 19.1 | 6.4 | 6.8 / 2.3 | 5.4 / 1.8 | 2.1 | 1.1 | 0.9 / 0.2 | 100 |
| PET-CF | 23.1 | 7.0 | 7.2 / 2.2 | 5.7 / 1.7 | 1.9 | 1.2 | 1.0 / 0.2 | 85 |
| PET-GF | 21.0 | 12.1 | 6.5 / 3.8 | 3.7 / 2.1 | 1.7 | 1.1 | 0.9 / 0.4 | 65 |
| PPS-CF | 20.8 | 8.0 | 7.4 / 2.9 | 5.9 / 2.3 | 1.7 | 1.1 | 0.9 / 0.2 | 110 |

How to use the JSON:
- One top-level key per material (`ASA`, `PA12_CF`, ...), plus `_meta`. Skip keys that start with `_`.
- Default keys are the conservative case: `allow_creep_*` is 1 year at 60 °C and `allow_fatigue_*` is 10⁸ cycles at 60 °C. `allow_short_*` is at 23 °C. Other cases have explicit suffixes, e.g. `allow_creep_xy_40C_MPa`.
- `0.0` means "do not use".
- Values are for solid, unnotched material. Apply stress concentration at holes and corners yourself.
- For deflection under permanent load use E/3 at 40 °C and E/5 at 60 °C (ESTIMATE).
- T max is for loaded parts: HDT at 1.8 MPa minus 20 K (ESTIMATE). ABS and ASA are capped at 70 °C because the 1-year rupture stress of ABS falls from 5.6 MPa at 60 °C to 2.1 at 70 °C and 0.1 at 80 °C (the last two are extrapolated).

**Cycle count.** Running 24/7, one load cycle per revolution reaches 10⁸ in 58 days at 1200 rpm and 231 days at 300 rpm `[CALC]`. One year at 1200 rpm is 6.3x10⁸ cycles, beyond this table. Parts that see a cyclic load every revolution, mainly the runner buckets and coupling, need inspection or scheduled replacement.

## 4. Recommendation per function

| Function | First choice | Alternative | Reason and limits |
|---|---|---|---|
| Magnet retention ring | **ASA**, printed flat so hoop stress is in-plane | PA12-CF or PET-CF if > 60 °C or higher speed | Ring locates the magnets and carries centrifugal load. The magnets must also be bonded to the steel disc. Example below |
| Stator coil carrier | **ASA** with epoxy-embedded coils, **if measured part temperature stays ≤ 70 °C** | PET-GF15 annealed, or PC if a hot chamber is available | Low stress, but ASA has no margin at 80 °C. See note |
| Housing, frame covers | **ASA** | PETG indoors, below 55 °C | UV, heat, cost |
| Base | **PETG** or ASA, plus metal rails or a plywood plate | | Low stress, mass is welcome |
| Clear cover | **Bought polycarbonate sheet**, 2-3 mm, in a printed ASA frame | Clear PETG print (translucent only) | It is also the fragment guard; printed layers are not suited to that. Thickness is an ESTIMATE |
| Bearing seats | **Metal** flange unit or machined sleeve | ASA pocket with sleeve, only for light, cool, low-speed parts | Section 5 |
| Drive coupling | **Bought metal jaw coupling** | PA12-CF body with metal hubs, for tests | About 2.7 Nm at 300 rpm (60 W, 70 % efficiency assumed) `[CALC]`; higher at start and jam |
| Pelton buckets | **ASA**, printed singly, load in-plane, bolted to a metal hub disc | PETG for trials | Best measured fatigue curve of the unfilled group. No nylon. Erosion life unknown |
| Nozzle, water fittings | **PETG** or ASA, axis vertical, solid | Brass or PVC fittings for the pressure side | Hoop stress is then in-plane. Test with water at 1.5 x working pressure, never with air |
| Knobs, cable clips | **PETG** | ASA near heat | Tough, cheap |

**Magnet ring example** (assumed geometry, not the design): 0.48 kg of magnets at 85 mm radius, ring section 8 x 8 mm, magnets held by the ring alone. Hoop stress is 1.8 MPa at 1200 rpm and 4.1 MPa at 1800 rpm `[CALC]`. ASA allows 6.0 MPa at 40 °C but only 2.4 MPa at 60 °C. The mechanical design must check real geometry, bending between magnets and overspeed.

**Stator note.**
- Torque reaction is small: about 34 N at 80 mm radius, or 0.18 MPa on six M4 bolts through 8 mm `[CALC]`. Heat, not force, decides the material.
- Set the thermal target at ≤ 70 °C in the plastic and fit a temperature sensor. The magnets need this too: 80 °C is typical for standard grades and one supplier lists 65 °C for N52 [29].
- PET-GF15 prints without a hot chamber but must be annealed at 120 °C for 16 h, and thin flat parts can warp. Clamp it between flat plates and measure.
- Avoid carbon-fiber grades against bare or thinly insulated wire. The fiber is abrasive, and one PA-CF measured only about 10⁴ Ω·cm [30]. This depends on the grade: the PPS-CF10 datasheet states > 10¹² Ω surface resistivity [13].

## 5. Where metal is mandatory

| Load path | Why plastic fails | Use |
|---|---|---|
| **Rotor-to-rotor attraction** (spacer, hub, shaft shoulders) | F = B²A/2µ₀ gives 300-1170 N for 0.5-0.7 T over 30-60 cm² `[CALC]`. It never switches off. Creep closes the gap, which raises the force, until magnets hit the stator | Steel back-iron discs, metal spacer tube, metal shaft with shoulders or clamping hubs |
| **Clamped joints in that path** | Plastic under a bolt head relaxes and the preload is lost | Metal-to-metal contact, or metal compression sleeves |
| **Torque into the shaft** | Cyclic load at a key or flat, at a stress raiser | Metal hub, clamp or keyed; plastic only bolted to a flange at a large radius |
| **Bearing seats under heat** | An ASA bore grows 0.07 mm more than a steel 32 mm ring for +40 K `[CALC]`, so a press fit becomes loose. The seat also creeps | Flange bearing unit, or aluminum/steel sleeve bolted or bonded in |
| **Rotating guard** | A lost magnet is a projectile | Metal or solid polycarbonate shield |

A 200 mm ASA ring grows about 0.46 mm in diameter more than the steel disc for +40 K `[CALC]`. **Do not rely on a press fit between ring and disc.** Locate the ring with pins or screws in radially slotted holes, or at the inner diameter.

## 6. FDM design rules

All fit values are **starting values, ESTIMATE**, given as CAD diameter minus nominal. Replace them with coupon results. Background: Prusa states 0.2 mm accuracy and at least 0.3 mm for moving parts [31]; one guide gives press 0.05-0.1, snug 0.1-0.2, sliding 0.2-0.3 mm [32]; holes usually print undersized, e.g. 5.2 mm came out at 4.8 mm [33].

| Feature | CAD offset, mm | Note |
|---|---|---|
| Light press fit, plastic on metal pin | +0.05 to +0.10 | Location only; relaxes with time |
| Snug fit, hand assembly | +0.15 to +0.20 | |
| Sliding fit | +0.30 | +0.40 if the axis is horizontal |
| Magnet pocket, bonded | +0.20 per dimension, depth +0.10 | Leaves room for adhesive. Break corners 0.3 mm. Magnets are brittle; do not press |
| Clearance hole M3 / M4 / M5 / M6 | 3.4 / 4.5 / 5.5 / 6.6 diameter | Print, then drill if critical |
| Sleeve pocket, bonded | +0.20 | |

**Bearings**

| Type | d x D x B, mm [34] | Printed seat, CAD diameter | Static rating C₀, N (SKF stainless W series) [34] |
|---|---|---|---|
| 608 | 8 x 22 x 7 | 22.10 | 780 |
| 6001 | 12 x 28 x 8 | 28.10 | 2360 |
| 6201 | 12 x 32 x 10 | 32.10 | 3000 |
| 6202 | 15 x 35 x 11 | 35.10 | 3600 |

- The housing shoulder must touch only the outer ring. For the 608, SKF gives a maximum abutment diameter of 20 mm: make the shoulder bore 19.5-20 mm. Look up the value for the other sizes.
- Fix one bearing axially and let the other slide. Metal sleeve: H7 is a common start, J7 if the ring creeps in aluminum [35].
- Retain with a bolted cap, not by friction in plastic.

**Heat-set inserts** (CNC Kitchen style) [36]

| Thread | Insert L x OD, mm | Hole, mm | Hole depth |
|---|---|---|---|
| M3 | 5.7 x 4.6 | 4.0 | L + 1 mm |
| M4 | 8.1 x 6.3 | 5.7 | L + 1 mm |
| M5 | 9.5 x 7.1 | 6.5 | L + 1 mm |

The source states the depth rule for M3 only; M4 and M5 follow by analogy. Boss outer diameter at least 2 x insert OD (ESTIMATE). Install at print temperature +10 to +20 °C. Load the insert toward the part, not out of it. Never use inserts in the rotor attraction path.

**Orientation**
- Rings and discs: flat on the bed, so hoop and bending stress stay in-plane.
- Brackets: L-profile in the layer plane.
- Buckets: load direction in-plane, even if supports are needed.
- Bosses that see tension: through-bolt them so the layers are compressed.

**Walls and infill** (0.45 mm line width)
- Structural: ≥ 5 walls (2.25 mm), 6 top/bottom layers, 40-60 % gyroid. Treat only solid zones as load-bearing.
- Magnet ring, buckets, nozzle, coupling: 100 % solid.
- Put modifier meshes with 100 % infill around bolts, inserts and bearings.
- Root fillets ≥ 2 mm. Layer height 0.2 mm; 0.16 mm for fits.

**Hole compensation**
- Calibrate flow first, then use the slicer XY hole compensation for the whole material. Do not also change CAD.
- Set elephant-foot compensation to about 0.15-0.2 mm (ESTIMATE) or chamfer the bottom edge 0.4 mm.
- Compensate shrinkage per material. ASA is roughly 0.4-0.7 % (ESTIMATE), up to 1.4 mm on 200 mm.
- Bolt circles: use slotted holes in one part.

**Drying and annealing**

| Material | Dry | Anneal |
|---|---|---|
| PETG | 65 °C, 6 h | none |
| ABS / ASA | 70 °C, 6 h / 7 h | none (optional 80-90 °C stress relief [12]) |
| PC | 75 °C, 6 h | 90 °C, 2 h, right after printing |
| CoPA | 100 °C, 8 h | 80 °C, 6 h |
| PA12-CF, PA6-CF | 100 °C, 10 h | 100 °C, 16 h |
| PET-CF / PET-GF | 100 °C, 10 h | 120 °C, 10 h / 16 h |
| PPS-CF | 100 °C, 10 h | 125 °C, 16 h |

- Data from the datasheets in section 8. Use an oven not used for food.
- Annealed parts change size: print a coupon, anneal it, measure, then scale X, Y and Z separately.
- Composites need a hardened nozzle; a brass one lasts about 9 h [9]. Bambu recommends 0.6 mm for its PAHT-CF, so expect a higher clog risk at 0.4 mm.
- ABS and ASA emit fumes: ventilate.

## 7. Calibration-coupon procedure

Print with the same spool, dryness, orientation, wall count and chamber state as the real part.

1. **Flow and size.** 40 mm cube. Accept ±0.10 mm in X and Y. Otherwise correct flow and shrinkage.
2. **Long bar.** 200 x 15 x 5 mm. Measure shrinkage and lift at the ends. Lift > 0.5 mm: improve chamber or brim.
3. **Bearing ladder.** Rings with bores at D + 0.00 to + 0.25 mm in 0.05 steps, 7-11 mm high. Choose the size that seats by hand pressure and does not rock. Repeat after 24 h at 60 °C.
4. **Magnet pocket ladder.** +0.10 to +0.30 mm in 0.05 steps, tested with a real magnet or an equal steel block.
5. **Pin and slide ladder.** 8 mm holes at 0.0 to +0.4 mm, vertical and horizontal axis.
6. **Insert block.** Three holes per thread: nominal, +0.1, +0.2 mm. Load a screw with a known weight.
7. **Strength bars.** Five flat and five upright bars, section 10 x 4 mm, pulled with a luggage scale and lever or a lab machine. Compare with *UTS x 0.70* (XY) and *x 0.50* (Z). If the mean is lower, scale the allowables down by the same ratio.
8. **Creep bars.** Three flat bars in the final material at the allowable stress and real temperature. Log the length at 1, 10, 100 and 1000 h. Reject if strain keeps accelerating.
9. **Spin test.** Any magnet ring: run at 1.2 x maximum speed for 10 min behind a metal shield, with nobody in the plane of rotation, then inspect.

Record every result with date, spool, slicer profile and room conditions. Only these results may later be labeled `[TEST]`.

**`print-settings-template.csv`:** settings are filled in per function, and `material` uses the keys of `allowables.json`. `qty`, `dimensions_mm`, `mass_g`, `print_time_h` and `filament_cost_eur` are filled in by `../07-CAD/generator_cad.py`. Cost = mass_g / 1000 x `price_eur_kg`; take mass and time from the slicer.

## 8. Sources

Status: **O** = page or PDF opened, **S** = only a search excerpt was seen (check before relying on it).

1. O - PolyLite PLA TDS: https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/pla/polylite-tm-pla
2. O - PolyLite PLA Pro TDS V5.6: https://polymaker.com/wp-content/uploads/TDS_Polymaker_PolyLite-PLA-Pro_V5.6_2026-01-05_EN.pdf
3. O - PolyLite PETG TDS: https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/petg-pet/polylite-tm-petg (water uptake from [15])
4. O - PolyLite ABS TDS V5.6: https://polymaker.com/wp-content/uploads/lana-downloads/TDS_Polymaker_PolyLite-ABS_V5.6_2025-12-30_EN.pdf
5. O - PolyLite ASA TDS: https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/abs-asa/polylite-tm-asa
6. O - Fiberon PA6-CF20 TDS V1.1: https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PA6-CF20_V1.1_EN.pdf
7. O - PolyLite PC TDS: https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/polycarbonate/polylite-tm-pc
8. O - PolyMide CoPA TDS V5.5: https://polymaker.com/wp-content/uploads/lana-downloads/TDS_Polymaker_PolyMide-CoPA_V5.5_2026-01-06_EN.pdf
9. O - Fiberon PA12-CF10 TDS V1.1: https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PA12-CF10_V1.1_EN.pdf
10. O - Fiberon PET-CF17 TDS V1.0: https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PET-CF17_V1.0_EN.pdf
11. O - Fiberon PET-GF15 TDS V1.0: https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PET-GF15_V1.0_EN.pdf
12. O - Bambu Lab filament guide: https://cdn1.bambulab.com/filament/a5e185aed14e6/filament-guide-en-4.pdf
13. O - Fiberon PPS-CF10 TDS V1.1: https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PPS-CF10_V1.1_EN-1.pdf
14. O - 3DJake.de listings: https://www.3djake.de/3d-drucker-filamente-und-resin/asa-filament (also abs-, pc-, nylon-, pla-filament), https://www.3djake.de/polymaker, https://www.3djake.de/polymaker/fiberon-pet-cf17-black, https://www.3djake.de/polymaker/fiberon-pps-cf10-black, https://www.3djake.de/polymaker/polymide-copa-black
15. O - PolyLite PETG TDS V5.2 (older): https://cdn.shopify.com/s/files/1/0789/2979/files/PolyLite_PETG_TDS_V5.2.pdf
16. O - Dogan 2022, short-term creep of printed polymers at 25/40/60 °C: https://ojs30.sv-jme.eu/index.php/sv-jme/article/download/191/118/2454
17. O - Ezeh and Susmel 2019, fatigue of printed PLA: https://eprints.whiterose.ac.uk/146276/1/3D-printed%20PLA_plain%20Fatigue_IJFatigue.pdf
18. O - Stankevics et al. 2025, creep of printed PETG: https://www.mdpi.com/2073-4360/17/15/2075
19. O - GF Planning Fundamentals, ABS long-term behavior, pp. III-100 to III-103: https://www.gfps.com/content/dam/gfps/com/planning-fundamentals/en/gfps-planning-fundamentals-industry-design-installation-en.pdf
20. S - Water and marine exposure: https://doaj.org/article/31754603a92d445d836bba57c5ae992b (nylon, PLA immersion), https://apps.dtic.mil/sti/pdfs/AD1084556.pdf (listed by the search). The excerpts did not always tie a statement to one URL.
21. S - Amza et al. 2021, UV-B aging of PLA and PETG: https://pmc.ncbi.nlm.nih.gov/articles/PMC8659210
22. O - Ziemian et al. 2014, fatigue of printed ABS: https://utw10945.utweb.utexas.edu/sites/default/files/2014-044-Ziemian.pdf
23. O - Fatigue of printed ASA, Nylon 12, PC, PC-ABS (Polymers 2026, 18, 302): https://pmc.ncbi.nlm.nih.gov/articles/PMC12845617/
24. O - Printed PA12-CF15, 23-120 °C (Polymers 2026, 18, 563): https://www.mdpi.com/2073-4360/18/5/563
25. O - Gebrehiwot et al. 2024, creep of printed CF-PET: https://acris.aalto.fi/ws/portalfiles/portal/164003634/1-s2.0-S2666682024000999-main.pdf
26. O - Printed PAHT-CF, 25-150 °C: https://mdpi.com/2073-4360/17/13/1732
27. O - PPI TR-4 (2024), PA 42316 listings: https://plasticpipe.org/common/Uploaded%20files/Technical/PPI-TR-04-2024.pdf
28. S - Evonik VESTAMID NRG pipe data, yield 39 MPa: https://products.evonik.com/assets/33/18/VESTAMID_NRG_for_gas_pipes_EN_EN_243318.pdf
29. S - Magnet temperature limits: https://www.supermagnete.ch/eng/faq/What-temperatures-can-magnets-withstand, https://e-magnetsuk.com/introduction-to-neodymium-magnets/temperature-ratings/
30. S - Resistivity of printed PA-CF: https://link.springer.com/article/10.1007/S11665-021-05635-1
31. O - Prusa, modeling with 3D printing in mind: https://help.prusa3d.com/en/article/modeling-with-3d-printing-in-mind_164135/
32. S - Fit values: https://printpal.io/docs/3d-printing-design-guide
33. S - Undersized holes: https://forum.prusa3d.com/forum/english-forum-general-discussion-announcements-and-releases/hole-size-issues/
34. O - SKF bearing brochure and product sheets via RS: https://docs.rs-online.com/6050/A700000014719571.pdf, https://docs.rs-online.com/91da/A700000016222618.pdf
35. S - SKF bearings in electric motors: https://issuu.com/eriksbv/docs/skf_rolling-bearings-seals-in-elect/74
36. O - Insert table: https://qidi3d.com/blogs/guides/heat-set-inserts-3d-prints
37. O - CTE of ASA 69.4 and ABS 60.8 µm/m/K (Stratasys): https://prod.stratasys.com/contentassets/6da978b5d061469987285d6d62171061/mds_fdm_asa_0824a.pdf, https://www.stratasys.co.jp/contentassets/5460e85552cf40a097148d125e8be84f/mds_fdm_abs-m30_0925a.pdf

## 9. Open points

- Creep of ASA, PET-CF, PET-GF and PPS-CF rests on analogy. No direct long-term data was found.
- No fatigue data was found beyond 2x10⁶ cycles for any candidate, nor any usable fatigue limit for PETG.
- CTE values other than ABS and ASA, all Poisson ratios and all fit offsets are ESTIMATE.
- Erosion and fatigue life of printed Pelton buckets is unknown.
- The user's printer model, enclosure and maximum nozzle temperature are not known. ASA needs an enclosure; PA-CF, PET-CF and PET-GF need up to 300 °C.
- Prices are a single-day snapshot from mainly one retailer.
