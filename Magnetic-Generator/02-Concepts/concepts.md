# Generator concepts

Seven concepts on one common duty: 40 W DC at 500 rpm and 60 W DC at 1000 rpm, copper at 70 °C. Values are `[CALC]` with the 3-D field model in `04-Calculations/afpm_core.py`; the script of this comparison belonged to the design phase and is not kept. Only magnet, copper and eddy effects are included; bearings are common to all. Mechanical costs, C5 iron loss and C7 motor data are ESTIMATES.

**Result: C1 was selected.** The first scoring put C2 ahead because it needs half the magnets. The deeper model reversed that order: C2 loses about three times as much power in its copper and cannot supply 40 W at wind-rotor speed. It would save about 26 EUR.

![Sections](concept_sections.png)

Schematic sections, not to scale.

## Comparison

| | Concept | Efficiency 40 W, 500 rpm | Efficiency 60 W, 1000 rpm | Gap field | Rotor pull | Magnets | Magnets cost | Other mechanics (EST) | Speed range (rpm) | Size (mm) | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | Axial flux, two magnet rotors on steel, coreless stator | 95.4 % | 96.0 % | 0.48 T | 446 N | 0.82 kg | 53 EUR | 105 EUR | 300-1200 | D230 x 95 | 4.26 |
| C2 | Axial flux, one magnet rotor + plain steel rotor | 88.1 % | 94.9 % | 0.32 T | 111 N | 0.41 kg | 26 EUR | 105 EUR | 300-1200 | D230 x 90 | 4.46 |
| C3 | Axial flux, dual Halbach rotors, no steel | 93.9 % | 96.2 % | 0.59 T | n/a | 1.22 kg | 138 EUR | 70 EUR | 300-1200 | D220 x 100 | 3.50 |
| C4 | Radial flux, magnets in an outer steel ring, coreless winding, inner steel ring | 92.7 % | 95.5 % | 0.28 T | 0 N | 0.36 kg | 79 EUR | 160 EUR | 300-1200 | D190 x 110 | 3.05 |
| C5 | Radial flux, slotted iron core (reused hoverboard hub motor) | 85.6 % | 71.1 % | n/a | 0 N | n/a | 0 EUR | 35 EUR | 200-800 | D170 x 80 | 3.13 |
| C6 | Axial flux, two-stage stack (3 rotors, 2 stators), small diameter | 90.3 % | 95.2 % | 0.46 T | 210 N | 0.68 kg | 77 EUR | 135 EUR | 400-1500 | D170 x 130 | 3.62 |
| C7 | Small high-speed BLDC motor behind a 1:6 belt step-up | 88.3 % | 78.2 % | n/a | 0 N | n/a | 0 EUR | 110 EUR | 300-1000 in / 1800-6000 motor | D120 x 160 | 2.85 |

Score: 0 to 5. Weights: efficiency 30 %, home build 20 %, cost 15 %, low risk 15 %, noise 10 %, printable share 10 %. Efficiency and cost come from the model; the other four are the team's judgment.

## Closer look at the three best printable concepts

Generator only, copper and eddy loss. The drive points belong to an earlier version with pedals, a wind rotor and a USB output. The machine that is built now works at 822 to 865 rpm and 40 to 100 W DC; that is close to the hydro lines, where C1 also wins.

| Drive point | C2 | C1 | C6 |
|---|---|---|---|
| Hydro, 796 rpm, 40 W USB | 94.2 %, copper loss 2.4 W | 96.2 %, copper loss 0.7 W | 94.8 %, copper loss 1.9 W |
| Hydro, 796 rpm, 60 W USB | 91.8 %, copper loss 5.8 W | 96.1 %, copper loss 1.8 W | 93.1 %, copper loss 4.6 W |
| Pedal, 720 rpm, 40 W USB | 93.2 %, copper loss 3.0 W | 96.2 %, copper loss 0.9 W | 94.1 %, copper loss 2.3 W |
| Wind, 271 rpm, 20 W USB | 70.2 %, copper loss 10.2 W | 91.9 %, copper loss 2.0 W | 78.1 %, copper loss 6.6 W |
| Wind, 341 rpm, 40 W USB | **not reachable** | 89.8 %, copper loss 5.3 W | 68.8 %, copper loss 21.7 W |

C1 is the only one that stays usable over the whole speed range, so it goes into detailed design.

## Concept sheets

### C1: Axial flux, two magnet rotors on steel, coreless stator

- **Principle:** Magnets on two steel discs face each other across a flat ring of coils. Turning the discs changes the flux through every coil.
- **Magnets and field:** 16 discs per rotor, N and S alternating; opposite poles face each other, so flux runs straight through the stator and returns through the steel.
- **Rotor:** Two 200 x 4 mm steel discs with printed magnet cages, joined by steel sleeves.
- **Stator:** 12 keystone coils in a printed carrier, potted in epoxy, no iron.
- **Drive:** Direct drive. Working speed 300-1200 rpm.
- **Materials:** S235, N42, copper, ASA, epoxy. 32 x D25x7 N42; zero cogging; steel hub takes the axial force.
- **Advantages:** Highest efficiency at low speed; no cogging; flat, easy winding; nearly all plastic parts printable.
- **Disadvantages:** About 446 N of attraction between the rotors during assembly.
- **Main risk:** Pinched fingers at assembly; stator flatness against the 1.4 mm running gap.

### C2: Axial flux, one magnet rotor + plain steel rotor

- **Principle:** Same as C1, but only one rotor carries magnets. The second disc is plain steel and closes the magnetic circuit.
- **Magnets and field:** 16 discs on one rotor, N and S alternating.
- **Rotor:** One magnet disc, one plain steel disc.
- **Stator:** 12 coils, 9 mm thick stator.
- **Drive:** Direct drive. Working speed 300-1200 rpm.
- **Materials:** As C1, half the magnets. 16 x D25x7 N42; half the magnets.
- **Advantages:** Cheapest magnets; low axial force (111 N); easier to assemble.
- **Disadvantages:** A third less field in the gap, so about three times the copper loss at the same torque.
- **Main risk:** Cannot reach 40 W at wind-rotor speed.

### C3: Axial flux, dual Halbach rotors, no steel

- **Principle:** Halbach arrays push the flux to the stator side, so no steel is needed and the rotors are printed.
- **Magnets and field:** 24 cubes per rotor in a repeating axial, tangential, axial, tangential pattern.
- **Rotor:** Two printed discs; the magnets must be held against strong mutual forces.
- **Stator:** As C1.
- **Drive:** Direct drive. Working speed 300-1200 rpm.
- **Materials:** N42 cubes of 15 mm, PA12-CF, copper. 48 cubes of 15 mm; 2.88 EUR each (Maqna 15 mm N42, shop page); magnets repel their neighbors during assembly.
- **Advantages:** No steel, light, sinusoidal field.
- **Disadvantages:** Magnets cost 2.6 times C1; neighbors push each other out during bonding.
- **Main risk:** Plastic carries permanent magnetic load and creeps; hard to assemble at home.

### C4: Radial flux, magnets in an outer steel ring, coreless winding, inner steel ring

- **Principle:** Cylindrical machine. Magnets sit inside a rotating steel ring; the winding stands in the gap to an inner steel ring.
- **Magnets and field:** 16 blocks of 40 x 15 x 5 mm, radial field, alternating.
- **Rotor:** Outer and inner steel ring on one end disc.
- **Stator:** 12 thin coils on a printed cup.
- **Drive:** Direct drive. Working speed 300-1200 rpm.
- **Materials:** Machined S235 rings, N40, copper. 16 x Q-40-15-05-N; machined steel rings D180 needed (EST).
- **Advantages:** No axial force, small diameter.
- **Disadvantages:** Needs two machined steel rings; the thin cup winding is hard to make.
- **Main risk:** Concentricity cannot be held with home tools.

### C5: Radial flux, slotted iron core (reused hoverboard hub motor)

- **Principle:** Uses the finished hub motor of a hoverboard as a generator.
- **Magnets and field:** 30 poles inside the steel ring (factory made).
- **Rotor:** Factory outer rotor.
- **Stator:** 27-slot iron core (typical).
- **Drive:** Direct drive. Working speed 200-800 rpm.
- **Materials:** Reused part. R and pole count from ODrive docs; KV 16 community value; iron and cogging loss 6 W at 500 rpm EST; not printable.
- **Advantages:** Very cheap and ready to run.
- **Disadvantages:** Cogging torque and iron loss reduce efficiency at light load; nothing to print; starts poorly in weak flow.
- **Main risk:** Quality of used parts; iron loss is an estimate, not a measurement.

### C6: Axial flux, two-stage stack (3 rotors, 2 stators), small diameter

- **Principle:** Two C1 stages on one shaft. The middle rotor serves both stators.
- **Magnets and field:** 48 discs of 20 x 6 mm in four rings of 12.
- **Rotor:** Three rotors; the middle one needs no steel.
- **Stator:** Two stators with 9 coils each.
- **Drive:** Direct drive. Working speed 400-1500 rpm.
- **Materials:** As C1. 48 x S-20-06-N; the middle rotor needs no steel.
- **Advantages:** Only 170 mm diameter.
- **Disadvantages:** More parts, two gaps to set; lower radius costs torque.
- **Main risk:** Tolerance chain over three rotors.

### C7: Small high-speed BLDC motor behind a 1:6 belt step-up

- **Principle:** A belt drives a small brushless motor at six times the shaft speed.
- **Magnets and field:** Inside the purchased motor.
- **Rotor:** Purchased.
- **Stator:** Purchased.
- **Drive:** Two-stage HTD belt, 1:6. Working speed 300-1000 in / 1800-6000 motor rpm.
- **Materials:** Purchased motor, printed pulleys. Motor constants typical of a 270 KV outrunner (EST); belt loss about 6 % not included in eta; belt noise and wear.
- **Advantages:** Small, few magnets.
- **Disadvantages:** Belt noise, about 6 % belt loss on top of the listed efficiency, belt wear.
- **Main risk:** Not suited to quiet 24/7 operation.

## Benchmark note

C5 deserves a mention for anyone who only wants cheap electricity: a used hub motor is the lowest-cost generator here. It was not selected because it cannot be printed, cogs, and its losses at light load are unknown until measured.

Sources for C5: ODrive hoverboard guide (phase resistance 0.179 ohm, inductance 0.336 mH, 15 pole pairs), https://docs.odriverobotics.com/v/0.5.5/hoverboard.html, seen as a search result on 2026-12-23. The 16 rpm/V figure comes from community code and is unverified.
