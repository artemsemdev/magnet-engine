# Assembly guide: one ram module

**None of this has been done yet.** If a step does not work as written, please note it and open an [issue](https://github.com/artemsemdev/magnet-engine/issues).

You need: a drill, a saw, a jigsaw, a file, an angle grinder, a torque wrench from 5 to 60 Nm, a tap G 1/4, a 3D printer with a bed of 250 x 250 mm, a chain hoist or a long lever, and two helpers for the block.

## Safety

- **208 kg.** The block can crush a hand or a foot. Hoist or lever, three people, safety shoes. Never reach under it.
- **Compressed air.** The vessel holds 12 L of air at 1 to 1.5 bar. Open the vent cock and wait for zero on the gauge before you loosen any nut.
- **The safety valve is there from the first start, set to 1.3 bar.** No tap between it and the vessel. Never plug it. If the outlet is shut and this valve sticks, the concrete cracks.
- **Not for drinking water.** The water touches sewer pipe, epoxy and magnets.
- **Concrete burns the skin.** Gloves and goggles.
- **Magnets.** The two big rings of the starter jump at each other and at steel tools. They pinch fingers and break into sharp pieces. Keep away with a pacemaker.
- **Glue** for the pipe and epoxy for the plates: outdoors or with open windows, gloves on.

## 1. Print and order

1. Order the three plates with the DXF files, [sheet 4](drawings/4_plates.pdf), and the steel tube of the vessel, both ends cut square within 0.5 mm.
2. Print the parts, [settings](print/README.md). Print one `disc` and the `cage_delivery` first and try them on the plates.
3. Press the plastic bushes 14/16 x 20 into the cages: two into each hub of the waste side, one into each hub of the delivery side. A tube of 14 mm must slide through by its own weight.
4. Put a rubber ring of 5 mm into the pocket of each hub of `cage_waste`, and the zinc-plated steel washer M14 on it. Do not glue them: the rubber has to give way. Test the washers with a magnet first, stainless ones do not work.
5. Put a nut M8 from below into the hexagon of each of the three knobs. Then glue one ring magnet 27/16 x 5 in front of it, down to the bottom of the pocket.
6. Starter magnet: first glue the ring 40/23 x 6 into both cups, the same pole up in both. When the glue is hard, lay a strip of tape and the disc 20 x 5 into the ring **without glue and let go**. It must stay in by itself: with the right poles the ring pulls it in with 15 to 60 N `[CALC]`. If it jumps out, turn it over. Mark its upper face, lift it out with the tape, and glue it in the same way round. Do not hold down a disc that wants to jump out: with wrong poles only 64 N push in place of 111, and the ram never starts again.
7. At 3 to 4 m of drop use `starter_cup_high` and two layers of ring and disc. The layers pull each other together.
8. Cover all magnets with epoxy. A scratched magnet rusts in weeks.

## 2. Plates and vessel

1. Round the edges of the valve holes by 1 mm on the side of the water. Break all other edges.
2. Tap G 1/4: the holes G1 and G2 of the top plate and G1 of the lid.
3. Use lid and delivery plate now as drilling templates for the form, see step 3. Paint them after that.
4. Blast plates and vessel. Then two-part epoxy for steel under water, 0.5 mm in all, inside and outside. No runs where the rubber will sit. The ends of the tube stay flat and smooth.

**Why so much paint?** Dry steel can take these small loads for ever. Rusty steel in water cannot. The paint is part of the strength.

## 3. Cast the block

Follow [sheet 3](drawings/3_form.pdf). The block is cast upside down, so its upper face becomes as flat as the board. Cut the two sewer pipes with the paper templates of [sheet 6](drawings/6_templates.pdf).

![The form](drawings/3_form.png)

Before you pour, check:

| Check | Good when |
|---|---|
| Distance between the centers of chamber and riser | 322 ±1 mm |
| Drive pipe in the chamber | Its end looks out of the wall all around. Nothing stands before the opening |
| All joints of chamber, riser and pipe | Sealed with silicone, a lamp inside shows no light |
| Pipe | 22 degrees, the middle of its end 255 mm above the board |
| Foam around pipe and collar | Everywhere except below the riser and on the two ends of the collar |
| Reinforcing steel | 5 closed rings, 3 bars. Nowhere closer than 20 mm to the form |
| Rods M16 | Upright, 65 mm stick out through the board, nuts tight, wrapped with tape |
| Coupling nuts M12 | Flush with the board, a greased screw M12 x 40 from below holds each one |
| Air tube | Its end closed with tape and level with the board |

Wait 7 days before you turn the block over, 28 days before the ram runs.

After turning: cut both sewer pipes flush. Look into the chamber with a lamp. Fill holes in the wall with cement paste.

**Why so much care?** The water pulls at the concrete 38 million times a year. Our first shape would have cracked: 1.37 MPa of tension for each bar in the chamber. The slope at the bottom of the chamber, the foam and the thicker walls bring this down to 0.60 `[SIM]`. At a usual hit that is 1.1 MPa. We allow 1.28, an ESTIMATE, because nobody has tested concrete this long. If a crack comes after years, the steel rings alone still hold the block together ([numbers](proof/e4b_strength.json)).

## 4. Valves

Follow [sheet 5](drawings/5_valves.pdf), and [sheet 7](drawings/7_starter.pdf) for valve 1.

![Waste valves with the starter magnet](images/waste_valves.png)

1. Screw the cages on: five hexagon screws M6 x 140 through the lid, four M6 x 100 through the delivery plate, heads on the side of the water, a little silicone under each head, lock nuts on top. Finger-tight and half a turn more.
2. Cut the rubber with the printed template. Two layers of 5 mm for each waste valve, one for each delivery valve.
3. Cut the tubes 14 x 2 square, within 0.1 mm of each other. Break the edges.

| Tube | Pieces | Length |
|---|---:|---:|
| Waste valves 2, 3, 4, above the disc | 3 | 134 mm |
| Waste valve 1, above the disc | 1 | 140 mm |
| Waste valves, inside disc and rubber | 4 | 21.5 mm |
| Delivery valves, above the disc | 3 | 58 mm |
| Delivery valves, inside disc and rubber | 3 | 14.5 mm |

4. **Waste valve.** On a rod M8 x 220 for valves 2, 3, 4 and M8 x 210 for valve 1: nut, thick washer 21 x 4, disc and two rubbers with the short tube inside, thick washer. Push it **from below through the lid**. From above slide the long tube over the rod and through both bushes. Then a rubber ring of 3 mm, washer 24 x 2, nut. The length of the tube sets the stroke of 15 mm.
5. Valve 1 is far from the air vessel, on the left when you look with the water. [Sheet 7](drawings/7_starter.pdf) shows all four numbers. It gets three rubber rings of 3 mm in place of one, because it opens harder.
6. **Delivery valve.** Rod M8 x 110, the same order with the short tube of 14.5 mm. Around the long tube follow the stroke ring with its rubber and the spring. The stroke is 10 mm.
7. **Tighten every rod with 8 Nm** and thread lock on both nuts. All tubes must touch the washers. The rubber is squeezed by 0.5 mm, the steel carries the load.
8. **Knobs of valves 2, 3, 4.** Turn them on and set the gaps to 9, 8 and 7 mm with the printed forks. The fork must just slide between knob and cage. It already contains the 0.6 mm by which the magnet lies deeper. Then washer 24 x 2 and lock nut on top, hold the knob while you tighten. Now the plastic is squeezed between two nuts, so the magnet cannot pull the knob down.
9. **Lower cup on valve 1.** Push a flange nut M8 from the side into the slot of the cup. Turn a lock nut on the rod, then the cup, until the rod looks 1 mm out of the flange nut. Hold the flange nut with a screwdriver in the slot and tighten the lock nut from below against the cup. Thread lock on both.

**Point 7 decides about the life of the valve.** Without the tube the thread carries every hit alone, 82 MPa. Then the rod breaks within days. With the tube it is 10 MPa on valves 2, 3 and 4. Valve 1 shuts last and takes the hard hit: 20 to 21 MPa, right at the limit of 20 that steel can take for ever. With the usual reserve that gives about 6 months, so this rod is changed together with the rubber `[CALC]`. [Our check](proof/e4d_valve_hit.py)

| Check | Good when |
|---|---|
| Every valve falls by its own weight | 10 times out of 10 |
| Shut valve against a lamp | No light |
| Stroke of the four waste valves | 15 mm, all within 0.5 mm |
| Rod held, tube turned by hand | It does not turn |

## 5. Put it together

1. Set the block on a level bed of gravel. The lid must stay above the water in the ditch. Drive four steel stakes of 1 m around it, two of them behind it.
2. On the bench: tank connector with dip tube, gauge and vent cock go into the top plate. The end of the dip tube hangs 145 mm above the delivery plate later. This sets the water level in the vessel.
3. Rubber, delivery plate, vessel ring, air vessel, vessel ring, top plate. Screw the four rods M12 into the coupling nuts, at least 15 mm deep. Tighten the upper nuts crosswise to 6 Nm, not more: the thin edge of the tube would cut into the rubber. Once more after the first day.
4. Rubber, lid, washers and nuts M16. Tighten crosswise to 60 Nm. Tighten again after the first hour and after the first day.
5. Pressure sensor or plug into the hole G 1/4 of the lid.
6. Tee with the safety valve, then the hose of 1 1/4 inch, the ball valve at its end. Later the generator takes the place of the ball valve.
7. Air sip: sleeve and tube on the air tube, check valve so that air can only go in, clamp. Leave it open by about one turn.
8. **Water test before anything runs.** Turn the safety valve up to 2.5 bar. Fill the vessel and the hose completely with water, vent cock open until no bubble comes. Press with a hand pump to 2.2 bar and hold it for 10 minutes: no drop falls. Water stores almost no energy, air does. That is why the first test is done without air. **Then set the safety valve to 1.3 bar:** turn it back until it opens at this value on the gauge, three times in a row, and lock it. Let the water out of the vessel, so that air comes in again.

   This tests only the vessel. The delivery valves shut against the pressure, so block, lid and drive pipe feel nothing. They see their first load at the first start. That is why nobody stands near it then.
9. Drive pipe: glue the pieces from the block upward. The first joint lies 250 mm outside the block, so the pipe can be changed later. Length for your drop: [sheet 1](drawings/1_site.pdf). It must fall all the way without a hump, and rest on the ground over its whole length. No scratches: they are where cracks start. Let the glue dry for 24 hours.
10. Round the pipe mouth inside with a file. Put the screen around it: a sheet with holes of 3 mm, 0.3 m² or more. The nozzles of the generator are only 7.5 to 9.2 mm wide, so nothing bigger may come through. The mouth needs 300 mm of water above it.
11. **Flap,** [sheet 1](drawings/1_site.pdf). Push a board of 300 x 300 mm with a hole of 110 mm over the end of the pipe and seal it. A flap of 160 x 160 mm with rubber on its face hangs in front of the hole, a strip of rubber along its upper edge is the hinge. Screw a stick of 1.2 m on it, turned 65 degrees away from the flap, so that it reaches above the water. Pull the stick to the dam: open, hook it on. Let go and push it away: shut. The full pipe sucks the flap shut with 144 N at 2 m of drop and 289 N at 4 m. With the stick you need less than 20 N `[CALC]`.
12. **Cover.** Boards on four legs above the lid: they keep sun, ice and hands away from the magnets. Leave the sides open, the waste water has to leave.
13. **Starter magnet, after the first tests.** Two coupling nuts M16 and two rods M16 x 215 on the two lid rods of [sheet 7](drawings/7_starter.pdf), then the bar, then the upper cup with its flange nut, back up. Set the gap as on the sheet.

The torques of 6 and 60 Nm are an ESTIMATE for rods in A2 steel on soft rubber.

## 6. First start

1. **Everybody 3 m away** for the first ten minutes, except for one person with a long piece of wood, goggles on.
2. Flap shut. Ball valve open by a quarter. Vent cock shut. Then open the flap. Water fills the pipe and the chamber. After a beat or two all valves stay shut.
3. Push the rod of valve 1 down with a long piece of wood, hold it until no more air bubbles come, let go. Push again. One good push should start it. It needs about 100 to 150 N, the weight of 10 to 15 kg `[SIM]`.
4. The gauge climbs. Stay at 0.5 bar for ten minutes. Then flap shut, and look for cracks and wet spots.
5. Start again and turn the ball valve until the gauge shows 0.96 bar. Listen: a dull knock is right, a metallic bang is not. Look at the sensor: more than 3 bar, shut the flap and read the [rules](procedure.md#the-rules-for-the-decision).
6. Now follow the [test procedure](procedure.md).

**Stop:** shut the flap. Do not hold one valve open to stop it. That empties the pond, and afterwards all valves hang open.

## 7. Upkeep

| When | What |
|---|---|
| First hour, first day, first week | Nuts M16 and M12, stakes, leaks |
| Every month | Screen, gaps of the knobs, 1.5 mm of air between the starter magnets, gauge needle quiet |
| Every 6 months | New rubber on all seven valves, about 2 EUR, and a new rod with nuts for valve 1. Later when your own numbers allow it. The rubber of valve 1 wears first |
| Every year | New rods M8 on the other valves. Rubber rings. Look at cages, paint and seats. Play in the guides: 0.5 mm at most. Measure the push of the starter magnet again |
| Every 2 years | Look at the POM discs |
| Always on the shelf | One printed `cage_waste`, one set of rubber, one rod M8 |

All lives are ESTIMATES. Nobody publishes how many beats rubber or printed plastic survives in a ram.

**Frost.** Moving water does not freeze, but its splashes do: ice on the magnets or rods can hold a valve. Keep the cover on, look at it every day, and take the gauge off, its water stands still. If the ram has to stop in hard frost: shut the flap, take out the sensor and suck the chamber empty through its hole with a thin tube. Do the same with the vessel through the hole of the vent cock: about 4 L stay below the dip tube. Then drain the hose.

**Heat.** The starter magnets work against each other. At 20 °C grade N42 just holds, at 60 °C its edges lose a part of their strength for good `[CALC]`. Splash water and the cover keep it cool. N42H would hold 60 °C.
