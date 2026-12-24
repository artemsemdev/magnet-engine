# Assembly guide: magnet generator with water drive

For someone who can drill metal accurately, solder, and use a multimeter and a torque screwdriver.

**Status:** derived from the CAD model. Nobody has built this machine yet. It is stage 2 of the system: it charges the Anker battery and needs a stream (`03-Engineering/anker-system.md`). **Do not build it before tests J1 to J4 and J12 of `15-Testing/anker-tests.md` have passed.**

Drawings: `07-CAD/drawings/`. Parts: `13-Bill-of-Materials/bom-generator.md`. The numbers come from `04-Calculations/assembly_checks.py`, `04-Calculations/water_inlet.py`, `05-Simulations/winding_anker60.py`, `05-Simulations/free_running.py` and `05-Simulations/stream_map.py` `[CALC]`. The pictures show the 3D model.

## Measure the drop, choose the winding

Potting cannot be undone. Do this before you cut the first wire.

The **static drop** is the height from the water surface at the intake to the nozzle, measured with standing water. It decides, not the net head while water flows: when a valve is closed, the pipe loss disappears and the wheel can turn faster. Free-running speed = 547 rpm x square root of the static drop in meters, at most.

**The machine is for at most 11 m of static drop.** Check it with a pressure gauge at the closed valve: 1.08 bar = 11 m. More drop at your stream? Take the water 11 m above the machine, not higher.

| Static drop | Turns x strands | Free-running speed | Water | Most power |
|---:|---|---:|---:|---:|
| 4 m | 40 x 6 | 1,094 rpm | 1.3 L/s | 23 W |
| 5 m | 36 x 6 | 1,223 rpm | 1.5 L/s | 32 W |
| 6 m | 33 x 7 | 1,340 rpm | 1.6 L/s | 42 W |
| 8 m | 28 x 8 | 1,547 rpm | 1.9 L/s | 65 W |
| **10 m** | **24 x 10** | **1,730 rpm** | **2.1 L/s** | **90 W** |
| **11 m** | **24 x 10** | **1,815 rpm** | **2.2 L/s** | **104 W** |

`[SIM]` with two 10.5 mm nozzles, wide buckets and 63 mm pipe; the runner efficiency of 65 % is an ESTIMATE.

- An input of the Anker is destroyed above 60 V. Every winding in the table stays below 57 V in the worst case: strongest magnets, -10 °C, closest discs. **More turns than in the table are never allowed.** After the first run the voltage can only be lowered by about 2 V (step 6).
- Why 11 m: above it a printed ASA magnet cage alone does not stand a year of free running at 35 °C.
- All values in this guide are for 24 x 10. For another winding change turns, strands and resistance.

## Dangers

- **Magnets crush fingers.** Two finished rotors pull at each other with about 450 N at the final gap and up to 3.2 kN at 2 mm. Never bring them together by hand. Use the three jack screws.
- **Pacemaker or other implant:** do not handle the magnets, do not stand next to the open rotor.
- Loose magnets jump and splinter. Wear eye protection, keep steel tools 0.5 m away, keep children and animals out. Loose steel nuts and washers jump onto the magnets too.
- Never spin the rotor above 300 rpm with an open housing. The 3 mm windows are not proven as burst protection: stay out of the plane of the rotor during every run.
- The open winding reaches up to 57 V if the machine runs free in hard frost. Close the water valve and wait until the rotor stands before you touch the connections.

## Tools

| Tool | For |
|---|---|
| Printed: coil former, magnet template, magnet pusher, gap gauge, drill jig | steps 0 to 5 |
| Drill press; drills 3.0, 3.3, 3.4, 3.8, 4.0, 4.5, 5.0, 5.5 and 8 mm; taps M4 and M6; reamer 4 H7 | discs and hub |
| Three M6 x 80 screws, fully threaded | lowering the upper rotor |
| Index pin 4 x 70 mm, aluminum or brass | lines up both discs. A steel pin is pulled to the magnets |
| M6 bolt with nut for the coil former, M4 x 12 steel screw for the magnet pusher | winding, magnets |
| Aluminum straightedge 250 mm, plastic or brass feeler gauge | lower air gap. Steel tools stick to the magnets |
| Torque screwdriver 0.5 to 6 N·m | bush, rotor nuts, hub screws |
| Dial gauge on a stand that is not near the magnets, caliper | run-out |
| Two level rods of aluminum or brass, about 300 mm long | balancing |
| Scale with 0.1 g steps | matching cages and buckets |
| Soldering iron, multimeter, compass or marked test magnet | winding, polarity |
| Stand: plywood with a 40 mm hole and three wooden blocks, 80 to 100 mm high, under the rim | the shaft sticks out 71 mm below the lower plate |
| Wooden cradle for the core lying on its side | first runs |
| Two wooden wedges, 15 mm at the thick end | emergency in step 5 |
| Thread locker (medium), PTFE tape, silicone | cage nuts, water fittings, casing |

Time: about 90 hours of printing (ESTIMATE from the CAD volume) and two to three weekends of work (ESTIMATE).

## 0. Prepare the parts

1. Check the printed parts against the table in `09-3D-Printing/README.md`. Reject a warped stator carrier or cage.
2. **Discs, holes.** Use the discs cut from `disc.dxf`, or drill both steel discs with the printed jig: 3.0 mm pilot in every hole, then without the jig to the size in drawing 01. The six dowel holes stay at 3.4 mm for now. Deburr, degrease, mark both discs at the index hole.
3. **Upper disc only:** tap M6 in the three jack holes (5.0 mm). In the lower disc these holes stay plain; the screw tips stand in them.
4. **Centering rings.** Bond one 12 / 20 x 4 mm ring into the bore of each disc. Let it cure on the shaft, so that the ring stands square.
5. **Dowel holes between the discs.** Put both discs with their rings on the 12 mm shaft, index holes in line with the 4 mm pin, and clamp them. Drill 3.8 mm and ream 4 H7 through both discs at the two outer dowel holes (r 39 mm).
6. **Hub.** First check from which side the taper bush enters: its screws must stay reachable. Put the hub with its bush and the lower disc on the shaft. Turn the hub until **a tooth stands under each of the two inner dowel holes (r 26 mm)**: the hole reaches r 28 mm, a tooth gap goes down to r 27.2 mm. Clamp. Mark the four screw holes through the disc, drill 3.3 mm, 7 mm deep, tap M4. Fit the four M4 x 8 screws, then drill 3.8 mm and ream 4 H7 through disc and hub.
7. **Second hub** (runner): the same four M4 holes on the 44 mm circle, no dowels.
8. **Shaft.** Cut to 148 mm with an abrasive disc, break the edges. The bush of the runner will stand 2.3 mm over the lower shaft end; 20 of 22.3 mm are clamped, that is enough.
9. **Bearing sleeves.** Cut two rings of 9.5 mm from the 35 x 1.5 mm tube. The bearing must slide in without a hammer.

## 1. Wind and pot the stator

1. Twist ten 0.5 mm wires together, one full turn every 30 mm, 3.1 m per coil. Untwisted wires lose up to 8 W.
2. Wind 12 identical coils of **24 turns** on the former, all in the same direction. Wind one trial coil first and check that it fits its pocket. Fix each coil with polyimide tape. Mark start (inside) and end (outside).
3. Lay them into the carrier in the order A, B, C, A, B, C ... with all starts on the same side. The inner lead goes through the slot in the floor, its strands flat and side by side. Close the slot from below with polyimide tape.
4. Connect the four coils of each phase in series, end to start. Begin each phase at the coil next to the cable shaft (A3, B2 and C2) and go around once; then at most three bundles run side by side anywhere in the wire channel. Join the three free ends to the star point and bring it out with a thin wire for testing.
5. **Temperature sensors:** put two 100 kΩ NTC beads (B 3950 K) (2.5 mm or smaller) into the lead openings at the end leads of coils B2 and C2, touching the outer side of the winding. Lead their wires through the cable shaft. They cannot be added after potting.
6. **Measure before potting:** each phase **0.098 ohm** at 20 °C, the three within 3 %. The coils alone have 0.090 ohm, links and leads add about 0.9 m of bundle (ESTIMATE). This needs 1 A and a millivolt reading; a normal ohmmeter is not good enough. No connection between phases. Both sensors about 100 kΩ at 25 °C.
7. Fill with epoxy (R&G L + GL 2), lay glass fabric over the coils, press flat with a waxed plate. No epoxy may stand above 11.0 mm.
8. After curing: thickness 10.7 to 11.3 mm at 12 places. Post-cure as the resin sheet says, below the limit of the printed carrier.

## 2. Build the rotors

![Lower rotor](images/step_01.jpg)

1. Mark the north side of all 32 magnets with the test magnet.
2. **Which face gets the magnets:** put both discs on the shaft with the index pin through both index holes. The two faces that look at each other get the magnets. Mark them, take the discs apart.
3. Screw the template to the first disc, "THIS SIDE UP" visible. Roughen and degrease steel and magnets, then glue the magnets one at a time with the pusher, epoxy over the whole face. **This joint matters:** it holds the magnets when the machine runs free. First make one test joint, a spare magnet on scrap steel: after curing it must hold 40 kg sideways, five times the real load. **Follow the letters on the template:** N means that the north side points up, away from the steel. Let the glue set before the next neighbor goes in. Remove the template before the glue is fully hard.
4. Second disc: the same template, the same side up. Its screw holes allow only positions in which the poles are right.
5. Check all 16 changes per disc with the test magnet. Then check the pair with the marked magnet: next to the index hole, one disc must show N and the other S.
6. Screw the cage over the magnets, eight M3 x 14 and nuts per disc, with thread locker. Hold loose nuts with tape: they jump onto the magnets. The two cages should differ by less than 1 g.
7. Lower rotor: put two 4 x 8 dowels in, bolt the hub to the disc with four M4 x 8 screws, 2.5 N·m, thread locker.
8. Push six M5 x 45 bolts through from below, the keeper ring holds their heads. Put a sleeve and four 1 mm washers on each. Sort sleeves and washers so that the six stacks are equal within 0.03 mm, and number them.
9. Clamp the shaft with the taper bush: tighten the two screws in turns to 5.6 N·m. The shaft end below the disc plane must match drawing 06.
10. Face run-out at r = 95 mm: below 0.3 mm.

### Join both rotors once on the bench, without the stator

The complete rotor can only be balanced here. Later the stator lies between the discs.

1. Fit the two 4 x 40 dowels, sleeves and washers on the lower rotor. Lower the upper rotor onto them with the jack screws exactly as in step 5. **The sleeves must be in place first.** Two people.
2. Tighten the six M5 lock nuts crosswise to 4.5 N·m.
3. Face run-out of both discs at r = 95 mm: below 0.3 mm. If not, swap sleeves and washers.
4. Balance: lay the shaft on the two level rods. The heavy side turns down. Put small M3 washers under cage nuts on the light side (r 91 mm) until the rotor stays in every position. Limit 120 g·mm, that is 1.3 g at a cage nut.
5. Mark both discs, number the nuts. Turn the jack screws in until they stand on the lower disc, loosen the M5 nuts, then lift the upper rotor with the jack screws in small equal steps.

## 3. Lower housing

![Lower end plate](images/step_02.jpg)

1. Bond the bearing sleeve into the lower end plate with epoxy. Do not press.
2. Insert the bearing with rubber seals (6201-2RSH) and close it with the labyrinth cap, four M3 x 16 screws into the trapped nuts: snug, then about 30 degrees more.
3. Fit the six tie rods with their lower washers and lock nuts. **18.5 mm of rod must stick out below the plate**; the water drive hangs on them later.
4. Set the plate on the stand: wooden blocks under the rim between the rods, the shaft hole over the hole in the plywood.
5. Put six window panes into the lower window ring and slide the ring over the rods.

![Window ring](images/step_03.jpg)

## 4. Lower rotor and stator

![Lower rotor in place](images/step_04.jpg)

1. Slide collar and shim ring onto the shaft. The shim touches only the inner ring of the bearing.
2. Lower the rotor into the bearing.
3. **Measure the lower gap now; later nothing reaches it.** Lay the aluminum straightedge across the lower window ring, 60 to 90 mm beside the shaft, past hub and sleeves. The ring face is the seat of the stator. Measure from the straightedge down to the cage with the plastic feeler gauge at six places: 1.4 mm wanted, 0.8 mm at least.
4. Wrong by the same amount everywhere: put a thicker or thinner 12 x 18 shim ring under the collar and correct the upper side by the same amount. Different from side to side: check the bush and the run-out.
5. Slide the stator over the tie rods, open side up. Turn the rotor by hand: no contact.

![Stator](images/step_05.jpg)

## 5. Upper rotor: the dangerous step

![Upper rotor](images/step_06.jpg)

1. Clear the table of steel. Two people, eye protection. Lay the two wooden wedges ready.
2. Turn the three M6 x 80 screws into the upper disc until **50 mm** stick out below it. With more, the disc does not reach the shaft end and nothing guides it.
3. Set the disc on the shaft with the screws standing in the plain jack holes of the lower disc. The shaft must be inside the centering ring. Line up the index holes with the 4 x 70 mm pin of aluminum or brass and the two 4 x 40 dowels. The marks from the balancing must match.
4. Turn the three screws back in small equal steps, no more than half a turn each time, 21 turns in all. The magnets pull the disc down; the screws hold it.
5. When the disc rests on the sleeves, tighten the six M5 lock nuts crosswise to 4.5 N·m. Then remove jack screws and index pin.
6. Turn by hand. It must run smoothly. Any scraping or jerk means contact: take it apart again.
7. **Measure the upper gap before the window ring goes on:** lay the printed gauge on the rim of the stator from outside, between two tie rods, one tongue pointing to the shaft. The 1.2 mm tongue must go in, the 1.6 mm tongue must not. Six places. Smallest value allowed: 0.8 mm.
8. Wrong gap: the sum of both gaps is set by the M5 washers on the sleeves, the split between lower and upper gap by the 12 x 18 shim rings. If you change washers, change all six stacks.

**If the pull is too strong for the screws:** stop and turn the three screws back in evenly; that lifts the disc. Push the wedges only between the upper disc and the rim of the stator, never between the two discs: the stator lies there.

## 6. Close the core

![Upper window ring](images/step_07.jpg) ![Upper end plate](images/step_08.jpg)

1. Collar, shim ring, upper window ring with its panes. Lead the three phase wires, the star wire and the sensor wires through the cable shaft.
2. Upper end plate with bonded bearing sleeve, bearing (6201-2Z), wave washer and cap.
3. **Core nuts:** they press on plastic, a torque value would only measure the friction of the lock nut. Turn each nut until the washer cannot be moved, then about 25 degrees more, a little less than half a flat. Work crosswise in three rounds while someone turns the shaft. Stop if the turning gets harder. This gives about 400 N per rod, which settles to about 170 N `[CALC, ESTIMATE of the stiffness]`. Standard M5 washers; larger ones do not fit.
4. Measure again: phase resistance, insulation above 20 Mohm at 250 V.

### Hold point: first runs before the water drive is fitted

After step 7 no shaft end is free any more. Do this now:

1. Lay the core on its side in the wooden cradle, all windows closed. Do not hang it upside down: the rotor weighs more (36 N) than the wave washer presses (30 N).
2. Clamp the drill or the test motor on the free lower shaft end, 55 mm long.
3. Run test stages A and C of `15-Testing/test-protocol.md`, and stage D (load steps) if you have an electronic load. Stage D needs the finished connection box with test J6 passed, so build the box first (step 8). Nobody in the plane of the rotor. **Write down the DC voltage without load and scale it to the free-running speed of your drop:** (measured voltage + 1) x free-running speed / measured speed. **47 to 53 V is good, never above 55 V** (test J5 in `15-Testing/anker-tests.md`).
4. **Too high? Trim it with washers.** Every 0.1 mm more on all six spacer sleeves lowers the voltage by 0.3 V `[CALC]`; at most 0.6 mm more. Open the core, put the jack screws in, loosen the M5 nuts, lift the upper rotor evenly, add the same shim rings (5 x 10 mm, DIN 988) to every sleeve, and lower it again as in step 5. Take the same thickness out of the 12 x 18 mm shim ring under the upper collar: with 0.3 mm of washers use rings of 0.5 + 0.2 mm instead of 1 mm. The gap above the stator is now wider, so the 1.6 mm tongue may go in. Repeat stage C. **If the scaled voltage stays above 55 V, never connect this machine to the Anker battery.**
5. After the first hour of running take off the upper cap and the upper plate and tighten the two bush screws again to 5.6 N·m through the access holes in the disc. Check the core nuts again.
6. Go on only when all tests of both stages have passed, including the overspeed runs C9 and C9a. **No unattended running before that.**

## 7. Water drive

![Modules](images/step_09.jpg) ![Water drive](images/step_10.jpg)

**100 W need all three: 63 mm pipe, two 10.5 mm nozzles and the 18 wide buckets.** Take the smaller nozzles only if the stream does not give 2.2 L/s all year. Static drop 11 m, two equal nozzles, 25 m of pipe `[SIM]`; the runner efficiency of 65 % is an ESTIMATE.

| Nozzles | Pipe | Water | Net head | DC power at the rectifier | Buckets |
|---|---|---:|---:|---:|---|
| **2 x 10.5 mm, first choice** | **63 mm** | **2.21 L/s** | **8.8 m** | **102 W** | wide (`pelton_bucket_wide`) |
| 2 x 9.2 mm, for less water | 63 mm | 1.77 L/s | 9.6 m | 90 W | standard (`pelton_bucket`) |
| 2 x 7.9 mm | 63 mm | 1.34 L/s | 10.1 m | 74 W | standard |
| 2 x 6.5 mm | 63 mm | 0.93 L/s | 10.6 m | 53 W | standard |
| 2 x 4.6 mm | 63 mm | 0.47 L/s | 10.9 m | 27 W | standard |
| 2 x 10.5 mm | 50 mm | 2.06 L/s | 7.7 m | 83 W | wide |
| 2 x 9.2 mm | 50 mm | 1.69 L/s | 8.7 m | 78 W | standard |

By the usual rule a standard bucket of 30 mm takes a jet of 9.4 mm at most, a wide one of 34 mm takes 10.6 mm. The wide buckets fit the smaller jets too, so you can print only them and change nothing but the nozzles; what this costs in efficiency is not known. The stream gives less in summer: close one nozzle, one 10.5 mm nozzle alone gives 57 W from 1.1 L/s.

1. Sand the 18 buckets, seal them with epoxy, weigh them and place equal ones opposite each other.
2. Clamp the buckets between the two hub halves with 18 M4 x 25 screws and lock nuts.
3. Bolt the casing under the core with its own six nuts. Seal the flange with silicone.
4. Slide on the slinger with its O-ring, the spacer ring, then the runner with the second hub and bush (5.6 N·m). The ring keeps the slinger at its height. The jets must hit the splitter edge of the buckets: check with a rod through the nozzle.
5. Fit nozzles, inspection window and feet. PTFE tape on every water thread. Test each nozzle body with water at 1.5 times the working pressure before use.
6. **Water connection:** 63 mm pipe, tee 63 mm x 1 1/2 in, and for each nozzle its own branch: reducer to 1 in, full-bore 1 in hand ball valve, 1 in double nipple, **motorized ball valve** (1 in, 24 V DC, closes without power in 5 s, IP67), 25 mm hose of at most 0.6 m, G3/4 thread into the nozzle body. The motorized valves are in `13-Bill-of-Materials/bom-anker.md`. Their maker does not state the bore: measure it. 25 mm is fine, 20 mm costs 0.6 m of head, 15 mm costs 2.0 m `[CALC, loss factor 1 is an ESTIMATE]`. They need water above +2 °C. Never a 1/2 in fitting: at 1.33 L/s it alone eats about 5.8 m of the drop. **Never make up for pipe loss with more drop:** the static drop stays at 11 m or less.

## 8. Cable, cover and connection box

1. Bolt the cover (`electronics_cap`) to the core with its own six nuts on the tie rods; they sit in niches and are reached from outside. There are no electronics inside. Keep its vents open: they feed the cooling air.
2. Bring the generator cable, 4 x 2.5 mm², in through the M20 gland and the sensor cable through the M12 gland. Solder the three phase leads to three cores, insulate every joint with its own heat-shrink sleeve, and tie the cable down so that nothing pulls on the coil leads. The fourth core stays free. Insulate the star wire and leave it inside.
3. Close the lid with five M4 x 8 screws.
4. The housing is not weatherproof: put a small roof over the machine.
5. **Label.** Fix a permanent, waterproof label where it can be read from outside. The [license](../LICENSE) requires it: "Magnet Engine, designed by Artem Semenov, https://github.com/artemsemdev/magnet-engine". If somebody else gets the machine, add: "Built by [your name and address], not by Artem Semenov".
6. **Connection box:** bridge, capacitors, trip board, fuse, isolator Q1 and the controller of the water valves. Build and connect it as in `14-Assembly-Guide/anker-installation.md`, sections 6 to 8. At most 3 m of cable between generator and box.

## 9. Before the first drop of water

- [ ] Test stages A and C passed and written down (hold point in step 6)
- [ ] Bush screws and core nuts checked after the first hour
- [ ] Voltage scaled to the free-running speed: 47 to 53 V, never above 55 V
- [ ] Static drop measured with standing water: at most 11 m (1.08 bar at the closed valve), and the winding fits the table at the beginning
- [ ] Connection box tested without water (J6), cable to the Anker unplugged
- [ ] Rotor turns freely by hand
- [ ] All windows closed, nobody in the plane of the rotor
- [ ] Both hand valves within reach
- [ ] Both motorized valves close by themselves when the 24 V supply and its buffer battery are unplugged

**The water valves are the only switch.** There is no brake.

- **First runs:** without the Anker, one hand valve, up to 300 rpm only. Press the button S1 at the box first, otherwise the controller closes the water after a minute. Then follow `14-Assembly-Guide/anker-installation.md`, section 8.
- **Start by hand:** the rotor stands still, Q1 is closed, the controller has opened the motorized valves. Press the button S1. Open one hand valve slowly, then the second. After that the hand valves stay open.
- **Stop by hand:** close both hand valves. The rotor needs one to two minutes to stand still `[SIM]`.
- **Automatic:** the controller closes the motorized valves above 32 V (nobody takes the power) below 12 V (no water or a fault) and when a coil gets hotter than about 62 °C, and tries again later. The full program is in `14-Assembly-Guide/anker-installation.md`, section 7.
- **Operate Q1 or a plug only when the rotor stands still and the box shows less than 5 V.** If Q1 closes while the generator runs, cable and capacitors ring. With an old or missing damper that goes above 60 V `[SIM, audit pass 5]` and destroys the Anker input.

**Running free for a few minutes is normal.** When the Anker takes no power, the rotor runs up to 1,815 rpm until the motorized valves close after 5 minutes. The voltage is then 47 V at 10 m and 50 V at 11 m of static drop (20 °C), and stays below 57 V even with a machine at the 55 V limit at -10 °C. Nobody has to do anything.

**If the water stop fails, the machine still stands days without load** `[SIM]`, at 1,815 rpm:

| Air | Coil | Rotor | Cage stress if the glue holds nothing | One-year limit of ASA | of polycarbonate |
|---|---:|---:|---:|---:|---:|
| 25 °C | 47 °C | 41 °C | 4.1 MPa | 5.9 MPa | 13 MPa |
| 35 °C | 57 °C | 51 °C | 4.1 MPa | 4.2 MPa | 11 MPa |
| 35 °C, cooling 40 % worse than assumed | 70 °C | 61 °C | 4.1 MPa | 2.2 MPa: 3 days allowed | 7.9 MPa |

- The glue holds the magnets first: then the cage carries only 0.8 MPa and the glue 0.15 MPa. The cage is the second hold.
- **Print the two magnet cages in polycarbonate (PC).** Same files, about 230 g of filament. It keeps almost a factor of 2 on top of the safety factor even in the worst line of the table. With ASA cages the water stop must work when the air is warmer than 35 °C.

## Taking it apart

Work in reverse order. Put the three jack screws in **before** loosening the six M5 nuts of the rotor. Without them the discs snap together or jump.
