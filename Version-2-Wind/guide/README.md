# Assembly guide: wind generator

For someone who can drill metal accurately, solder, use a torque wrench and work with epoxy. Two people are needed for the front disc and for the mast.

**Status:** taken from the CAD model and the calculations. Nobody has built this machine yet. **Buy nothing for the generator before tests W1 to W3 in [tests.md](../tests.md) have passed.**

| You need | File |
|---|---|
| All parts and prices | [parts list](../parts/parts.md) |
| Files for the 3D printer | [print](../print) |
| Drawings for the laser shop | [drawings](../drawings) |
| Wiring of the box | [electronics](../electronics/README.md) |
| Loads and safety factors | [structure](../calculations/structure.md) |

**Time, ESTIMATE:** about 160 hours of printing, five to eight weekends for the machine, two more for foundations and mast.

## Dangers

- **The magnets crush fingers.** Finished, the two discs pull at each other with 2,260 N, the weight of 230 kg. Never bring them together by hand. Use the four jack screws.
- **Pacemaker or other implant:** do not handle the magnets, do not stand next to an open rotor.
- Magnets jump and splinter. Wear eye protection, keep loose steel half a meter away, keep children and animals out.
- **A blade that comes off flies far.** Never stand in the plane of the turning rotor. The test weight in step 5 is not optional.
- **Never stand under the mast** while it goes up or down. Nobody within 10 m.
- Dust of carbon tubes and epoxy: mask of class P3, gloves, cut wet.
- The open winding gives more than 60 V when the rotor turns fast. Close the brake and wait until the rotor stands before you touch a wire.

## 0. Measure first, then order steel

1. Buy the **trailer hub** first. Measure the centering collar (57 mm in the model), the bolt circle (4 x 100), the square axle (40 mm), the outer diameter behind the flange (75 mm) and the grease cap (56 mm, 60 mm is the limit). Different sizes? Change them in `cad/cad_local_params.json`, run `cad/build_cad.py`, and only then order the laser parts.
2. Order the steel parts from the DXF files: two magnet discs, stator plate, two blade plates, frame, hinge bracket, two tail plates, clamp bars. The frame and the bracket are also bent. Mark the front disc: only this one has the four jack holes.
3. Galvanize or paint all steel. The faces under the magnets stay thin and even.
4. Print the parts with the settings in `print/print-settings.csv`. Start with the tools and one blade segment. Reject every part whose layers can be pulled apart.

![The generator pulled apart](../images/03_generator_exploded.png)

## 1. Wind and cast the stator

1. **Wind 12 equal coils:** 40 turns, four wires of 1.0 mm side by side, on the printed former. One coil takes four times 7.6 m of wire. All in the same direction. Tie each coil through the four slots and mark start and end.
2. Join the six printed carrier pieces with epoxy on a flat, waxed plate. Lay the coils in: **A, B, C, A, B, C ...**, all starts on the same side.
3. Connect the four coils of each phase in series, end to start. Join the three free ends to the star point, insulate it, leave it inside. The three starts are the three phases.
4. Put two temperature sensors into the pockets between two coils, touching the copper. They cannot be added later.
5. **Measure before casting:** 0.17 ohm per phase at 20 °C, the three within 3 % of each other. Use a current of 1 A and a millivolt meter. No contact between a phase and the rest except at the star point.
6. Set the six steel sleeves into the rim. Glass cloth below and above the coils, fill with epoxy and quartz powder, press flat with a waxed plate.
7. After curing: **13.0 mm thick, 13.3 at most, at 12 places.** Cure it again warm as the resin sheet says. It must stay hard at 100 °C.

## 2. Magnets on the discs

1. Put one spare magnet into the polarity template and glue the slot shut. Now it tells you the pole of every other magnet.
2. Screw four holder quarters on each disc. **The same letters N and S are valid for both discs.** When the front disc is turned over, the opposite poles face each other by themselves.
3. Roughen and degrease steel and magnets. Epoxy over the whole face. Lower each magnet with the inserting tool, never by hand. Let one set before its neighbor goes in.
4. Check all 32 with the template: the poles change from magnet to magnet, all the way around.
5. Screw the jack plate with its four M8 nuts on the **magnet side** of the front disc, inside the ring of magnets. The nuts press against the steel of the disc when the rods carry the load. On the other side the magnets would tear the plate off.

## 3. Head, axle, first disc

1. Clamp the square axle to the frame with four bars and four bolts M12 x 110, 45 N·m.
2. Slide the stator plate over the axle, bolt it to the frame with the two steel angles.
3. Fit the hub with its bearings on the axle. Set the bearing play as the maker says. Turn it: no play that you can feel, no rubbing.
4. Screw the four studs M12 x 1.5 x 150 into the flange with thread lock.
5. Rear disc on the studs, magnets to the front, nuts with 80 N·m. Runout at the rim: 0.3 mm at most.

## 4. Stator and front disc: the dangerous step

1. **Turn the frame so that the axle points straight up.** Clamp it to a heavy bench. Six threaded rods M8 with their 86.5 mm steel distance tubes on the stator plate. Slide the stator on, cable outlet to the back. **Set the gap to the rear magnets with washers: 1.5 mm.** The gauge of 1.2 mm must pass everywhere, 1.8 mm nowhere.
2. Four distance sleeves of steel E355 on the studs. Nut, sleeve and washers together are **36.0 mm, all four equal within 0.05 mm.** They set the distance of the discs.
3. Clear the table of steel. Two people, eye protection.
4. Turn four M8 threaded rods, 150 mm long, into the jack plate until they stick out 80 mm toward the rear disc. Grease the tips. Put the front disc on the four studs. The rods now stand on the steel of the rear disc and hold it.
5. **Turn all four rods back by half a turn at a time, in a circle.** The magnets pull the disc down, the rods hold it. At the end each rod carries about 570 N and needs only about 1 Nm on the wrench. If one turns much harder than the others, stop and look. When the disc rests on the sleeves: washers, nuts, 80 N·m.
6. Take the rods out, keep them for the day you open the machine. Turn by hand: nothing scrapes. Gauge on the front side, the same rule: 1.2 passes, 1.8 does not.
7. Fit the cable with its clamp and the six pieces of the rain cover.

**Now do tests W4 and W5.** 200 turns a minute with a drill must give 21.5 to 26 V between two phases.

## 5. Blades

Make all three at the same time, with the same jig.

![One blade: five printed pieces on a core of carbon tubes](../images/04_blade_segments.png)

1. **Cut the tubes** with a diamond disc, wet. Per blade:

| Tube | Length | Starts at radius | Ends at radius |
|---|---:|---:|---:|
| 30 x 27 | 242 mm | 98 | 340 |
| 25 x 22 | 447 mm | 98 | 545 |
| 20 x 17 | 627 mm | 98 | 725 |
| 15 x 12 | 540 mm | 325 | 865 |
| rod 10 | 530 mm | 500 | 1,030 |

2. Roughen and degrease. Wind glass thread around the inner part as a spacer, so that the glue is 1 mm thick all around. Glue the tubes into each other. **Never drill a hole into a tube.**
3. Screw the M16 rod 35 mm deep into its steel block with thread lock. Glue the other end 142 mm deep into the tube 20 x 17.
4. Glue the square sleeve with its two centering rings on the thick end of the tubes.
5. Slide the jig on the square sleeve. Glue segment 1 on the tubes. Two pins in the jig hold it at the right angle. **This step decides the angle of the blade.**
6. Glue segments 2 to 5, each with two 4 mm pins in the joint. The twist is already in the print. Lay the blade straight while the glue cures.
7. Sand, fill the joints, paint light gray or white. Protective tape on the leading edge of the outer 40 cm.
8. **Test every blade (W6):** clamp the root, hang 61 kg at radius 800 mm for one minute, take it off, then 19 kg at radius 1,000 mm for one minute. No crack, no lasting bend. Stand to the side, not under the weight. A blade that fails is scrap.
9. Weigh them: all three within 5 g. Balance each one on an edge: the point of balance within 2 mm of the others.

**Mount them:** rear blade plate on the studs, the three blades with sleeves and blocks, front plate. Bolts M10 through the blocks 45 N·m, bolts M8 beside the sleeves **only 15 N·m**, more would crush the sleeve. Nuts M12 x 1.5 with 80 N·m, then lock nuts.

**Balance (W7):** the axle lies level, the hub turns freely. The heavy blade goes down. Glue small weights near the root of the light blades until the rotor stays in every position. **Mark each blade and its place on the plate with the same number.** After every removal each blade goes back to its own place. Then the front dome, three M5 screws.

## 6. Tail

![The head seen from behind: hinge, tail plates and the two rubber buffers](../images/cad_head.png)

1. Bolt the hinge bracket to the frame with four M12 x 40. Its holes lean the hinge by 11 degrees: the top points away from the rotor.
2. Two stops: bolt M16 with a thick steel tube through both ears. Two rubber buffers on their bars, hard rubber with at least 400 N/mm each. Softer ones let the tail hit the stop too hard. **The holes of the stops are fixed on purpose. Never file them longer:** with a stop that comes too early the rotor would run at 1,370 turns a minute in a storm.
3. Two tail plates with plastic bushes on the M20 bolt, the aluminum boom between them, six bolts M10.
4. Vane with its two aluminum angles and four U-bolts. The middle of the vane is 1,500 mm behind the hinge.
5. **Weigh it (W11, still in the workshop):** with the hinge level on the bench a scale under the middle of the vane shows 4.8 kg. Too light: add ballast discs at the end of the boom. Too heavy: take some off. This weight sets the wind at which the machine protects itself.
6. Clamp the head upright, as it will stand on the mast. Swing the tail by hand over its whole way, 112 degrees. It must fall back from every position. With the mast tilted down this test says nothing, because the tail then hangs in another direction.

## 7. Foundations and mast

Ask the building office first: [rules by state](../rules.md). Look for cables and pipes before you dig.

1. **Four anchor blocks** of concrete, 0.7 x 0.7 x 0.6 m, about 700 kg each, exactly 5 m from the mast foot, on a square. Two of them stand exactly in line with the hinge of the foot. In each one a rod M16 with an eye. One block for the foot. Fill the soil back firmly, the top of each block level with the ground. The blocks hold with a safety of 1.9 in dry soil, but only about 1.1 in soil full of water. **Wet ground or high groundwater: make them larger, ask a structural engineer.** Let the concrete harden for four weeks.
2. **Mast:** tube 76.1 x 3.6 mm, the lower piece 2.55 m, the upper 6.0 m. Joint: outer tube 88.9 x 5, 800 mm long, four bolts M12, thin sheet in the gap.
3. **Ropes:** four, 8 mm, at a height of 7.15 m, with a thimble and four clips at each end (6 N·m), turnbuckle M16 below. Secure the turnbuckles with wire.
4. **Pull test:** each anchor holds 6.6 kN for one minute, 670 kg on a crane scale. Pull with a hand hoist for 1 t in the direction of the rope, against a beam that stands well away from the block. Nobody stands in line with the chain.
5. **Gin pole:** a scaffold tube of 4 m, fixed to the tilting foot at a right angle to the mast. It turns together with the mast.
   - Two side ropes from its tip to the two side anchors keep it from falling over.
   - A separate lifting rope runs from its tip to the mast at 7.15 m.
   - The winch rope runs from its tip through a pulley at the front anchor to the winch. **The winch stands more than 10 m from the mast**, to the side of the line in which the mast could fall.
   - The winch pulls with up to 2.7 kN, the tube is pressed with up to 2.9 kN.
6. **Practice without the generator (W10):** tilt the mast up and down three times. The two side ropes stay tight all the way, the rear rope stops it at the top. At the top fix the front rope to its anchor **first**. Only then take off the lifting rope.
7. Mast upright within 0.5 degrees. Tighten the ropes to about 800 N each: shake a rope, ten swings take about 3 seconds. Again after a week and after the first storm.
8. Earth rod, connected to the mast and to the steel cabinet. An electrician decides.

## 8. Marriage

1. Lay the mast down on a stand 1.5 m high. No wind. The stand must carry the head: generator, frame, tail and blades weigh 72 kg. Lift it with a hoist or with four people.
2. Pull the cable through the mast. Leave a loose loop at the top, so that it can twist.
3. Lower pipe clamp, plastic washer, lower slide bush, frame, upper slide bush, steel ring, threaded rod M10 through the mast. The head turns freely and cannot lift off.
4. Rain hood, strain relief for the cable. Mount the blades now, not earlier.
5. **Tie the head and the tail:** one thin cord holds the head so that the rotor stands upright, one holds the tail. Use slip knots whose ends reach the ground, so that you can open both from below when the mast stands.
6. **Close the brake before the mast goes up**, and keep it closed: the three phases joined at the foot of the mast.
7. Raise it in less than 3 m/s of wind. Two people, one at the winch, one who watches the side ropes. Pull off the cords when all four ropes are fixed.

## 9. Box, battery, Anker

1. Build and test the box as described in [electronics](../electronics/README.md), with a laboratory supply first (W8, W9).
2. Mast cable (12 m) and sensor cable to the box, 2 x 10 mm² and the control cable (25 m) from the box to the buffer battery next to the Anker. **Fuse at the plus pole of the battery.** Dump load outside in its steel cage, away from everything that burns.
3. **Move the brake from the mast to the box:** connect the three phases to the box with its power off. Now contactor K2 joins them. Only then open the joint at the foot of the mast.
4. Set the converter to power supply mode, 28.0 V. Then connect it to one free solar input of the Anker. Check plus and minus twice.
5. Set the small mains supply to 26.0 V before you connect it to the battery.
6. Lamp blinks slowly: all is well. Press the button, the brake opens. **After every loss of power the brake stays closed until you press the button again.** Look at the machine first.
7. First day, first fresh wind, 30 days: tests W12 to W15.

## 10. Label

The [license](../../LICENSE) requires a permanent label that can be read from outside:

> Magnet Engine, designed by Artem Semenov<br>
> https://github.com/artemsemdev/magnet-engine

If you give the machine to somebody else, add: "Built by [your name and address], not by Artem Semenov".

## Every year

| When | What |
|---|---|
| Every week | Does the lamp blink? |
| Every month | Close the brake for a moment: the rotor stops |
| Before a storm above 32 m/s mean wind, hurricane force | Close the brake, tilt the mast down if you can |
| Once a year, mast down | Tail swings freely, no crack in the blades, tape on the leading edge, bolts, rope clips, slide bushes, bearing play, gap gauge, untwist the cable. In the box: test the trip board with a laboratory supply (W8), check fuse F3 and diode D4 |
| Every 5 years, ESTIMATE | New slide bushes, new grease in the hub, new rope clips where rust shows |

**Stop and tilt the mast down** when it sounds different, when it shakes, or after anything has hit a blade.
