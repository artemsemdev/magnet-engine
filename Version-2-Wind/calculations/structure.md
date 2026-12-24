# Strength and storm safety

`[CALC]` and `[SIM]` from [structure.py](structure.py), all numbers in [structure.json](structure.json). Run it yourself: it takes less than a minute. **Nothing has been built or tested.** This is not a stability certificate.

## What was chosen, and why

| Part | Choice | Reason |
|---|---|---|
| Wind class | Gust 45 m/s, storm with 32 m/s mean wind. In IEC 61400-2 this is a special class between IV and III | Covers the German mainland with the coast of wind zone 4 (28 to 45 m/s), below 800 m. **Not released for the North Sea islands** |
| Blade | Carbon tubes 30x27, 25x22, 20x17, 15x12 and a solid 10 mm rod, one inside the other, in printed ASA shells. 1.3 kg per blade outside the hub | Every tube ends where the blade gets too thin for it. No tube has a hole |
| Blade root | M16 threaded rod glued 142 mm deep into the tube, screwed into a steel block between two 6 mm hub plates | The pull goes through thread and glue, not through a drilled tube |
| Shaft | Trailer wheel hub 4x100 with stub axle 40x40 | At the edge of the magnet discs it moves 0.14 mm, a 30 mm shaft with pillow blocks about 0.5 mm. No turning, no welding |
| Head | One bent 8 mm steel plate, slide bushes on the mast. Rotor axis 170 mm beside the yaw axis | The large offset makes the tail less sensitive to what we do not know |
| Tail | Hinge 11 degrees inclined, weight moment 71 N m, vane 0.5 m2, travel 112 degrees, then two hard rubber buffers of about 400 N/mm, then steel at 117 | Turns the rotor edge-on to the storm |
| Mast | Tube 76.1 x 3.6, 4 ropes of 8 mm at 7.15 m, turnbuckles M16, anchors 5 m away | A scaffold tube 48.3 x 3.2 fails in the 45 m/s gust. A tube 60.3 x 5 has too little reserve and swings at the working speed |

## How the machine protects itself

![Power, speed and thrust against wind speed](../images/furling.png)

1. **The battery holds the speed.** It keeps the rotor at 170 to 235 rpm. In a gust the blades then lose their grip (stall). Simulated: a gust from 8.5 to 15 m/s with a jammed tail gives at most 26 N m, and after 30 s only 14 N m and 33 W of heat in the coils.
2. **The tail** starts to turn at about 6 m/s. From 25 m/s on almost nothing is left.
3. **The brake** shorts the generator. It gives up to 183 N m and stops the rotor from full speed without load in up to 22 m/s of wind from the front.

**One rule for the controller:** first brake, then connect the load again. If the load meets a rotor that already runs fast, the rotor can stay fast. In 15 m/s wind from the front that means 78 N m and 1,300 W in the coils.

**The end stop decides.** With full travel the rotor without load stays below about 780 rpm in steady wind up to 45 m/s. If the tail stops at 100 degrees, it reaches about 1,370 rpm. So the steel stop has fixed holes and cannot be adjusted.

Nobody can calculate a tail exactly, because the rotor also makes a yaw moment of its own. So there are three cases: expected, late and early. All loads use the worse of "expected" and "late", in six different storms of 5 minutes each per wind speed.

## The proof: every main result, checked in a second way

| Main result | Formula or method | Input | Result | Second, independent check |
|---|---|---|---:|---|
| Push of the wind, 8.5 m/s | Blade elements, 12 blade positions | 236 rpm, no yaw | 134 N | Ring model of [wind_rotor.py](wind_rotor.py): 137 N |
| Rotor torque, 8.5 m/s | same | same | 25.1 N m | same: 25.5 N m |
| Tail starts to turn | Simulation of head, tail and rotor | offset 170 mm, tail 71 N m | 6.1 m/s | Balance by hand, push x offset = tail torque x lever: 5.6 m/s |
| Blade bending, storm without load | Same simulation, 2 ms steps | 32 m/s mean wind | 537 N m | Same storm, 1 ms steps: 539 N m. Largest of all storms: 551 N m |
| Blade bending, 45 m/s gust | Sum over 104 slices | 1.5 x 1,240 Pa x 0.171 m2 | 148 N m | By hand, force x half the length: 166 N m |
| Pull of a blade, 1,200 rpm | Sum over 104 slices | 1.33 kg | 11.4 kN | 13 parts, each m r w2: 11.4 kN |
| Stress in the carbon tubes | Tubes and shell bend together | storm without load | 373 MPa | M / W + F / A of the tubes alone: 399 MPa |
| Tip deflection, 45 m/s gust | Beam elements | blade stands | 33.6 mm | Integral of M / EI: 34.0 mm |
| Blade swings at | Beam elements | tubes, glue, shell | 23.0 Hz | Rayleigh energy formula: 23.1 Hz |
| Magnet disc bends | Plate elements | 2,263 N, 8 mm steel | 0.042 mm | Closed plate formula: 0.041 mm |
| Inductance per phase | Neumann line integral | 40 turns, 36 mm between the discs | 0.468 mH | Magnetic field summed over the windings: 0.481 mH |
| Time to brake | Simulation | 1.64 kg m2, 8.5 m/s | 0.30 s | J w / mean torque: 0.33 s |
| Coil temperature | Heat network | 64 W, 35 C air | 54 C | One surface, 15 W/m2K: 56 C |
| Mast bending at the ropes | Beam elements | 1,208 N at 8.5 m | 1,773 N m | Force x lever + wind: 1,759 N m |
| Rope force | Beam elements | ropes at 7.15 m | 4.4 kN | Moments around the foot: 4.3 kN |
| Mast buckles at | Eigenvalue | 76.1 x 3.6 | 3.2 x load | Euler, pi2 E I / L2: 3.2 x load |
| Mast swings at | Eigenvalue | head 72 kg, from the CAD model | 2.1 Hz | Rayleigh energy formula: 2.0 Hz |

The model of the tail was also set against field tests of a similar 2.4 m machine: see `check_against_field_tests` in structure.json. With that tail it gives 990 W at the shaft in 10 m/s wind and 1,260 W in 12 m/s. The measured values correspond to about 750 to 890 W and 800 to 950 W. So our tail model turns too late, which is cautious for the loads, and it is not proven.

## Safety factors

"Wanted" is our own choice: 3.3 for the simple IEC formulas, 2 for simulated storms, 1.35 to 1.5 for two faults at once, 5 for the pull on the blade root. The full list is in structure.json.

| Part | Worst case | Safety | Wanted |
|---|---|---:|---:|
| Blade tubes | storm of 32 m/s mean wind, charging | 2.6 | 2 |
| Blade tubes | the same storm and no load | 1.6 | 1.5 |
| Blade tubes | 1,177 rpm: 15 m/s, no load, tail jammed | 2.5 | 1.5 |
| Blade root, weakest link (glue) | 1,200 rpm | 6.6 | 5 |
| Last printed segment, glue | 1,200 rpm | 3.7 | 3 |
| Stub axle | storm and no load | 2.2 | 2 |
| Air gap 1.5 mm | bending, play and errors use 0.78 mm | 1.9 | 1.35 |
| Tail boom | hits the end stop, 785 N m | 2.3 | 2 |
| Head frame | twice the weight of the head, 72 kg | 2.0 | 2 |
| Vane stiffeners | 45 m/s across the vane | 1.65 | 1.5 |
| Mast | 45 m/s gust, 1,208 N at the rotor axis | 1.8 | 1.6 |
| Mast | storm and no load | 1.4 | 1.35 |
| Mast | working speed against swinging speeds of 126 and 284 rpm | 1.38 / 1.21 | 1.1 |
| Rope / turnbuckle M16 | 45 m/s gust | 6.9 / 3.4 | 3 / 2 |
| Concrete anchor 0.7 x 0.7 x 0.6 m | 45 m/s gust, 3.6 kN upward | 1.9 | 1.5 |
| Brake | head-on wind it can stop against wind that is there | 2.8 | 1.2 |
| Coils, poor cooling, 35 C air | tail turns late: 58 C, limit 85 C | 2.2 | 1 |
| Coils, poor cooling | tail jammed, 20 m/s: 59 C at 20 C air | 1.7 | 1 |

## Coast and islands

- **Mainland coast of wind zone 4: inside the limits.** The code gives a gust of 44.7 m/s there, the machine is calculated for 45 m/s.
- **Right at the North Frisian shore** two stations measured more in 28 to 29 years: Sankt Peter-Ording 47.7 m/s, Strucklahnungshörn 46.1 m/s. There use a mast of steel S355 (same size) and vane angles 30 x 30 x 3. With these two parts all factors reach the wanted value at 48 m/s too, except the blade in a storm without load: 1.35, wanted 1.5. So close the brake or tilt the mast down before a hurricane there. Check it yourself: `structure.py 48`.
- **North Sea islands: not released.** The code gives 47.3 m/s, but Sylt measured 51 m/s. They would need the parts above, a stronger blade spar, larger anchors and a new calculation.
- Salt air: hot-dip galvanized steel, stainless screws, and a look at the ropes every year.

## Weak or unknown

1. **Jammed tail above 20 m/s:** the coils heat up quickly (170 W at 22 m/s, 280 W at 25 m/s). The brake must close at 85 C and at 340 rpm. In normal operation the simulation never went above 300 rpm.
2. **Cable torn at the head:** then there is no brake, only the tail.
3. **Tail:** a mast that leans by 1 degree, or a stiffer yaw bearing, shifts the largest power by 10 to 25 percent. In one group of similar machines about 20 percent of the hinges jammed.
4. **Carbon tubes:** the seller states 750 and 600 MPa for larger tubes, not for ours. UNVERIFIED.
5. **Trailer hub:** no drawing found. Journal, centering and flange must be measured before anything is cut.
6. **Braking from high speed** drives about 85 A at 340 rpm and 140 A at 800 rpm through coils and relay for a fraction of a second. The contactors are rated for 25 A all the time, two of them in parallel; what they carry for a moment is not confirmed by the maker, UNVERIFIED.
7. **Fatigue** of printed shells and glue joints over years is not calculated. Cooling values, friction and stiffness of the rubber are ESTIMATES. A buffer that is too soft (below 400 N/mm) lets the tail hit the steel: then the boom has 1.9 instead of 2.3.
8. The class numbers and the formula for yaw error of IEC 61400-2 were not checked against a copy of the standard. UNVERIFIED.

## Measure before the first storm

- [ ] Every blade, root clamped, two loads one after the other, one minute each: **61 kg at radius 800 mm**, then **19 kg at radius 1,000 mm**. The second one loads the thin outer rod, which carries the highest stress in a storm. No crack, no lasting bend.
- [ ] Rotor balanced to 10 g at the tip. Air gap at least 1.1 mm all around while you push and pull on a blade.
- [ ] Tail, pin level on the bench: a scale under the vane center (1.5 m) shows **47 N (4.8 kg)**.
- [ ] Tail swings by hand over at least 110 degrees and falls back from every position.
- [ ] Mast upright within 0.5 degrees. Pull test of every anchor with **6.6 kN**. Ropes tight, clips tightened again after a week.
- [ ] Brake: stops the rotor within 2 seconds in 5 to 6 m/s wind.
- [ ] First weeks: coils below 85 C. Battery current below 15 A on average over 10 minutes. If not, take weight off the tail.

## Sources

- Load cases, yaw rate, safety factors: [D. Wood, Improvements to the simplified loads methodology in IEC 61400-2](https://docs.nlr.gov/docs/fy22osti/83708.pdf). It recommends 1.6 for towers, used here
- Field tests and tail data: [Leary, Piggott, Howell, The Scoraig wind trials](https://eprints.whiterose.ac.uk/id/eprint/162396/)
- Wind zones: [DIN EN 1991-1-4/NA, table shown by Dlubal](https://www.dlubal.com/de/support-und-schulungen/support/knowledge-base/001554). Measured gusts: Deutscher Wetterdienst, see [stations.csv](../where/stations.csv)
- Carbon tubes: [30 to 10 mm](https://easycomposites.eu/roll-wrapped-carbon-fibre-tube). Strength: [seller, 50 mm tube](https://www.easycomposites.co.uk/50-3mm-roll-wrapped-carbon-fibre-tube), read in a search result
- Glue: [3M DP490 data sheet, 1996](https://static.rapidonline.com/pdf/87-8005_v1.pdf)
- Mast tube, 6 m: [76.1 x 3.6 S235JRH](https://moris.eu/en/product/2004509/welded-tube-76-1x3-6-s235jrh-l-6-m). Rope 8 mm: strength calculated as 0.332 x d2 x 1,770 MPa; the same formula gives the value of the [6 mm rope of Certex](https://www.certex.de/de_DE/download/productpage/525777). Turnbuckle: [DIN 1480, C. Adolph](https://www.castinfo.de/downloaditem/d/a/datenblatt_firststage_spannschloss_din1480.pdf)
- Rubber buffer 70 x 60, 374 kg: [RS PRO](https://de.rs-online.com/web/p/schwingungsdampfer/1265967), read in a search result
- Trailer hub 4x100: [Knott axle, 57 mm centering](https://unitrailer.ie/product-eng-15127-KNOTT-VR7-unbraked-rigid-axle-spring-axle-for-trailer-750kg-1240mm-1580mm-4x100.html), [stub axle 40x40x270](https://www.ebay.de/itm/144622833904), both read in search results
