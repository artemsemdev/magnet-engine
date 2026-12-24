"""Generator: steel discs, magnets and their holders, stator with 12 coils, tools for making them.
Part frame: z = rotor axis toward the wind, z = 0 middle of the stator, angle 0 = up, angles count against the clock seen from the wind."""
import re
from windlib import *
NM, NC = G["magnets_total"] // 2, G["coils"] if "coils" in G else 12; MR = G["magnet_center_radius"]; ML, MW, MH = (float(q) for q in re.search(r"block ([\d.]+) x ([\d.]+) x ([\d.]+)", G["magnet"]).groups()); GRADE = re.search(r"N\d+", G["magnet"]).group()
Z_ST = G["stator_thickness"] / 2; Z_MAG = Z_ST + G["running_gap_each_side"]; Z_DI = Z_MAG + MH; DT = G["disc_thickness"]; Z_DO = Z_DI + DT
assert abs(2 * Z_MAG - G["magnet_face_to_face"]) < 1e-6, "air gap does not match the magnet distance"
XG = S("layout.generator_x")                                                    # middle of the stator on the rotor axis
MAGS = [360 / NM * (k + .5) for k in range(NM)]; STUDS = [S("hub.stud_a0") + 90 * k for k in range(4)]
JACKS = [L("disc.jack_a0") + 90 * k for k in range(4)]; PLATE_SCR = [L("disc.plate_screw_a0") + 90 * k for k in range(4)]; HOLD_SCR = [L("holder.screw_a0") + 45 * k for k in range(8)]; VENTS = [11.25 + 22.5 * k for k in range(16)]
def pole(k): return "N" if k % 2 == 0 else "S"                                   # pole that looks at the stator, position k in the frame of the disc. The second disc is the same part turned over: k becomes 15 - k, so opposite poles face each other
REAR, FRONT = ONAX(XG) * T(z=-Z_DI), ONAX(XG) * T(z=Z_DI) * RX(180)              # disc frame: z = 0 magnet side, magnets toward +z
SIDES = (("rear", REAR), ("front", FRONT))

# ------------------------------------------------------------ rotor
def disc_holes(front):
    """(name, radius, angle, diameter) of every hole except the bore, seen from the magnet side. Turned over (angle -> -angle) the pattern of studs, holder screws and vents is the same."""
    h = [("stud M12", S("hub.stud_r"), a, S("hub.stud_hole")) for a in STUDS]
    if front: h += [("jack screw M8", L("disc.jack_r"), a, L("disc.jack_hole")) for a in JACKS] + [("jack plate M4", L("disc.jack_r"), a, L("disc.m4")) for a in PLATE_SCR]
    return h + [("magnet holder M4", L("holder.screw_r"), a, L("disc.m4")) for a in HOLD_SCR] + [("cooling air", L("disc.vent_r"), a, L("disc.vent_d")) for a in VENTS] + [("index", L("disc.index_r"), 0, L("disc.index_d"))]
def _disc(front): return cut(ring(G["disc_od"] / 2, S("disc.bore_front" if front else "disc.bore_rear") / 2, -DT, 0), *[cyl(d / 2, -DT - 1, 1, *pol(r, a)) for _, r, a, d in disc_holes(front)])
part("rotor_disc_rear", "Magnet disc, rear, steel", "laser", "steel", "Sits on the flange of the wheel hub, carries 16 magnets and closes the magnetic circuit.", sources=["hub.stud_r", "hub.stud_hole", "disc.bore_rear"], inst=[I("disc_rear", REAR, "rotor", 2)])(lambda: _disc(False))
part("rotor_disc_front", "Magnet disc, front, steel", "laser", "steel", "Second disc with 16 magnets, turned over. Has holes for the jack screws and the jack plate.", sources=["hub.stud_r", "hub.stud_hole", "disc.bore_front"], inst=[I("disc_front", FRONT, "rotor", 6)])(lambda: _disc(True))
@part("magnet", f"Magnet block {ML:g} x {MW:g} x {MH:g} mm, {GRADE}", "magnet", "NdFeB", "Glued on the disc with epoxy inside the holder, long side radial.", inst=[I(f"magnet_{n}_{k + 1:02d}", l * RZ(a) * T(MR), "rotor", 2 if n == "rear" else 6, polarity=pole(k), disc=n, position=k + 1) for n, l in SIDES for k, a in enumerate(MAGS)])
def magnet(): return box(-ML / 2, ML / 2, -MW / 2, MW / 2, 0, MH)
@part("magnet_holder", "Magnet holder, quarter ring", "printed", "ASA", "Keeps 4 magnets in place and takes their centrifugal force. The same part fits both discs: letters show the pole that looks at the stator, and the turned disc gives the opposite pole by itself.", tol=.02,
      prnt=PR("Flat, letters up", 5, 60, "gyroid", brim=4, notes="Pockets +0.25 mm. Break the corners of the pockets with a file, the magnets are brittle"), inst=[I(f"holder_{n}_{h + 1}", l * RZ(90 * h), "rotor", 2 if n == "rear" else 6) for n, l in SIDES for h in range(4)])
def magnet_holder():
    ro, ri, t, f = L("holder.r_out"), L("holder.r_in"), L("holder.t"), L("holder.pocket_fit"); q = math.degrees(L("holder.joint_gap") / 2 / ro); s = sector(ro, ri, q, 90 - q, 0, t); g = []
    for k in range(NM // 4):
        a = MAGS[k]; q = [box(-ML / 2 - f / 2, ML / 2 + f / 2, -MW / 2 - f / 2, MW / 2 + f / 2, -1, t + 1)] + [cyl(.9, -1, t + 1, x * (ML / 2 + f / 2 - .25), y * (MW / 2 + f / 2 - .25)) for x in (-1, 1) for y in (-1, 1)]; g += [x.moved(RZ(a) * T(MR)) for x in q]
        g += text(pole(k), 8, .8, *pol((ri + MR - ML / 2) / 2, a), t, a - 90) + [box(ro - 1.2, ro + 1, -.6, .6, -1, t + 1).moved(RZ(a))]                 # the notches show where to measure the gap
    for a in HOLD_SCR[:2]: x, y = pol(L("holder.screw_r"), a); g += [cyl(2.3, -1, t + 1, x, y), cone(2.3, 4.6, t - 2.8, t - .5, x, y), cyl(4.6, t - .5, t + 1, x, y)]
    return cut(s, *g)
NUT12 = 10.0                                                                     # height of a nut M12 x 1.5
@part("disc_sleeve", "Sleeve between the discs", "bought", "steel", f"Stands on the nut of the rear disc. Nut, sleeve and shim washers together are {2 * Z_DI:g} mm long, so the magnets stay {2 * Z_MAG:g} mm apart. All four equal within 0.05 mm.", sources=["hub.spacer_od", "hub.spacer_id"], inst=[I(f"disc_sleeve_{k + 1}", ONAX(XG) * RZ(a) * T(S("hub.stud_r")), "rotor", 5) for k, a in enumerate(STUDS)])
def disc_sleeve(): return ring(S("hub.spacer_od") / 2, S("hub.spacer_id") / 2, -Z_DI + NUT12, Z_DI)
def _jack():
    """[CALC] Four rods M8 carry the pull of the discs. The nuts lean on the steel disc, the printed plate only keeps them from turning."""
    F, a, d3, st, dt = D["axial_attraction_N"] / 4, 36.6, 6.47, 80.0, G["disc_thickness"]; i = math.pi * d3 ** 4 / 64; hole = L("disc.jack_hole"); outer = math.sqrt(3) / 2 * 13 ** 2
    return dict(force_per_rod_N=round(F), stress_in_rod_MPa=round(F / a, 1), buckling_load_N=round(math.pi ** 2 * 210000 * i / (2 * st) ** 2), pressure_nut_on_disc_MPa=round(F / (outer - math.pi / 4 * hole ** 2), 1), pressure_tip_on_rear_disc_MPa=round(F / (math.pi / 4 * d3 ** 2), 1), torque_per_rod_Nm=round(.2 * F * 8 / 1000, 1),
                rod_length_mm=150, shortest_rod_mm=math.ceil((st + dt + 25) / 5) * 5, note=f"tip starts {st:g} mm in front of the inner face of the front disc and ends {2 * Z_DI:g} mm in front of it; 25 mm behind the disc for two locked nuts and a wrench; torque with a friction factor of 0.2 (ESTIMATE); buckling with one free end and the full pull at {st:g} mm, which is far on the safe side")
JACK = _jack()
@part("jack_plate", "Jack screw plate", "printed", "PETG", f"Sits on the magnet side of the front disc, inside the ring of magnets, and holds four M8 nuts so that they press on the steel. Four M8 threaded rods, 150 mm long, go through disc and nuts, stand on the rear disc and let the front disc down slowly. The calculated pull at the final gap is {D['axial_attraction_N']:,.0f} N, {D['axial_attraction_N'] / 4:.0f} N for each rod. Stays in the machine and is used again to open the generator.", sources=["hub.stud_r", "hub.spacer_od"], extra=dict(load_check=JACK),
      prnt=PR("Flat, nut pockets up", 5, 100, "solid", notes="The nuts press on the steel disc, not on the plastic"), inst=[I("jack_plate", FRONT, "rotor", 6)])
def jack_plate():
    t = L("tools.jack_plate_t"); r = L("disc.jack_r"); s = ring(r + 11.5, 33.0, 0, t)
    return cut(s, *[cyl(S("hub.spacer_od") / 2 + .4, -1, t + 1, *pol(S("hub.stud_r"), a)) for a in STUDS], *[cyl(4.5, -1, t + 1, *pol(r, a)) for a in JACKS], *[hexa(13.3, -1, 6.6, *pol(r, a), turn=a) for a in JACKS], *[x for a in PLATE_SCR for x in (cyl(2.3, -1, t + 1, *pol(r, a)), cone(2.3, 4.6, t - 2.6, t - .3, *pol(r, a)), cyl(4.6, t - .3, t + 1, *pol(r, a)))])
@part("nut_m8_jack", "Nut M8 of the jack plate", "fastener", "steel", "Takes the jack screws.", inst=[I(f"jack_nut_{k + 1}", FRONT * T(*pol(L("disc.jack_r"), a), 0) * RZ(a), "rotor", 6) for k, a in enumerate(JACKS)])
def nut_m8_jack(): return cut(hexa(13, 0, 6.5), cyl(3.4, -1, 8))
def _csk(l): return cut(fuse(cyl(2, 0, l), cone(2, 4.2, l - 2.2, l)), cyl(1.25, l - 1.5, l + 1))
@part("screw_m4x16_csk", "Screw M4 x 16 countersunk, stainless", "fastener", "stainless steel", "Holds the magnet holder and the jack plate on the disc, with a lock nut on the back.", inst=[I(f"holder_screw_{n}_{k + 1}", l * T(*pol(L("holder.screw_r"), a), L("holder.t") - .6 - 16), "rotor", 2 if n == "rear" else 6) for n, l in SIDES for k, a in enumerate(HOLD_SCR)] + [I(f"plate_screw_{k + 1}", FRONT * T(*pol(L("disc.jack_r"), a), L("tools.jack_plate_t") - .4 - 16), "rotor", 6) for k, a in enumerate(PLATE_SCR)])
def screw_m4x16_csk(): return _csk(16)
@part("locknut_m4", "Lock nut M4, stainless", "fastener", "stainless steel", "Behind the discs.", inst=[I(f"holder_nut_{n}_{k + 1}", l * T(*pol(L("holder.screw_r"), a), -DT) * RX(180) * RZ(a), "rotor", 2 if n == "rear" else 6) for n, l in SIDES for k, a in enumerate(HOLD_SCR)] + [I(f"plate_nut_{k + 1}", FRONT * T(*pol(L("disc.jack_r"), a), -DT) * RX(180), "rotor", 6) for k, a in enumerate(PLATE_SCR)])
def locknut_m4(): return cut(hexa(7, 0, 5), cyl(2, -1, 6))

# ------------------------------------------------------------ stator, part frame: z = 0 on the floor, 0 .. 13 mm
STATOR = ONAX(XG) * T(z=-Z_ST); TS, SK, CH = G["stator_thickness"], G["stator_skin"], G["stator_thickness"] - 2 * G["stator_skin"]; LEG = G["coil_leg_width"]; PH = "ABC"
NQ, AQ = 6, 60.0; COIL_A0 = S("stator.stud_a0") + 15.0; SH = [S("stator.stud_a0") + 60 * k for k in range(S("stator.stud_n"))]
COILS = [COIL_A0 + 360 / NC * i for i in range(NC)]
def coil_shape(off, kind="arc"):
    """Keystone outline around the coil hole, enlarged by off."""
    h = G["coil_hole_radial"] / 2; r0, r1 = MR - h, MR + h; w = lambda r: (G["coil_hole_tangential"] + 2 * (r - MR) * math.tan(math.pi / NC)) / 2; q = cq.Workplane("XY").polyline([(r0, -w(r0)), (r1, -w(r1)), (r1, w(r1)), (r0, w(r0))]).close()
    return q if off == 0 else q.offset2D(off, kind)
@part("coil", f"Coil, {G['turns']} turns of {G['strands']} x {G['wire_d_bare']} mm", "coil", "copper", "Keystone coil without iron. Four coils in series per phase, three phases in star.", mass=D["copper_kg"] * 1000 / NC, mass_note="copper from design_params.json; the solid is the envelope of the winding", tol=.03,
      inst=[I(f"coil_{i + 1:02d}_{PH[i % 3]}", STATOR * RZ(a) * T(z=SK), "head", 4, phase=PH[i % 3], coil_number=i + 1) for i, a in enumerate(COILS)])
def coil(): return cut(coil_shape(LEG).extrude(CH).val(), coil_shape(0).extrude(CH).val())
def _key(a, gap, z0, z1):
    """Dovetail at the joint at angle a, pointing toward larger angles."""
    r, w0, w1, l = L("stator.key_r"), L("stator.key_w0") / 2 + gap, L("stator.key_w1") / 2 + gap, L("stator.key_l") + gap; return prism([(r - w0, -.5), (r + w0, -.5), (r + w1, l), (r - w1, l)], z0, z1).moved(RZ(a))
ND = L("stator.nut_depth")
def _sextant(cable):
    """One sixth, centered at angle 0 with the stud hole in the middle: two coils, one sensor pocket between them."""
    ro, ri = G["stator_od"] / 2, L("stator.bore_r"); g, dr = L("stator.pocket_gap"), L("stator.island_drop"); top = TS + 1; rc = L("stator.channel_r"); zc = TS - L("stator.channel_depth")
    s = cut(fuse(sector(ro, ri, -30, 30, 0, TS), _key(30, 0, 0, TS)), _key(-30, L("stator.key_gap"), -1, top))
    s = cut(s, *[coil_shape(LEG + g).extrude(TS).val().moved(RZ(a) * T(z=SK)) for a in (-45, -15, 15, 45)]); s = cut(s, ring(rc, ri + 3.2, TS - dr, top), ring(rc, G["stator_active_outer_radius"] - 8, zc, top))
    s = fuse(s, *[coil_shape(-g, "intersection").extrude(TS - SK - dr + .2).val().moved(RZ(a) * T(z=SK - .2)) for a in (-15, 15)]); sr = S("stator.stud_r"); s = fuse(s, cyl(L("stator.boss_r"), 1, TS, sr, 0)); s = cut(s, cyl(S("stator.sleeve_od") / 2 + .1, -1, top, sr, 0), cyl(L("stator.nut_d") / 2, TS - ND, top, sr, 0))
    s = cut(s, cyl(L("stator.sensor_d") / 2, 3.0, top, L("stator.sensor_r"), 0), box(L("stator.sensor_r"), rc - 1, -1.6, 1.6, 3.0, top))
    if cable:
        q, x = L("stator.exit_a"), L("stator.exit_r"); w = L("stator.exit_w") / 2; s = cut(s, *[c.moved(RZ(q)) for c in (box(rc - 2, x + 4, -w, w, zc, top), box(x - 4, x + 4, -w, w, -1, top), cyl(2.1, -1, top, x, L("stator.exit_screw")), cyl(2.1, -1, top, x, -L("stator.exit_screw")))])
    return s
_q = dict(prnt=PR("Closed floor on the bed", 5, 100, "solid", brim=0, notes="The floor is only 0.6 mm: level the bed with care. Check it against a light: no holes. Coil pockets +0.3 mm per side"), tol=.02, sources=["stator.stud_r", "stator.sleeve_od"])
CABLE_Q = 0                                                                     # position of the sixth with the cable outlet: at the top
part("stator_carrier", "Stator carrier, one sixth", "printed", "ASA", "Form and carrier in one: six pieces are joined to a ring with dovetails and epoxy, take the 12 coils and are filled with resin and glass cloth. The ring stays in the stator. Pocket for a temperature sensor between the two coils.", inst=[I(f"carrier_{k + 1}", STATOR * RZ(SH[k]), "head", 4) for k in range(NQ) if k != CABLE_Q], print_loc=RZ(90), **_q)(lambda: _sextant(False))
part("stator_carrier_cable", "Stator carrier, one sixth with cable outlet", "printed", "ASA", "The sixth piece: outlet for the three phase wires and the sensor wires toward the back, with two holes for the cable clamp.", inst=[I(f"carrier_{CABLE_Q + 1}", STATOR * RZ(SH[CABLE_Q]), "head", 4)], print_loc=RZ(90), **_q)(lambda: _sextant(True))
@part("stator_resin", "Resin filling of the stator", "cast", "epoxy resin", "Epoxy with glass cloth on both faces and quartz powder for heat flow. Shown as one body.", tol=.04, inst=[I("stator_resin", STATOR, "head", 4)])
def stator_resin():
    s = ring(L("stator.channel_r") + 1, L("stator.bore_r") + .02, 0, TS); s = s.cut(*[_sextant(k == CABLE_Q).moved(RZ(SH[k])) for k in range(NQ)]); s = s.cut(*[coil().moved(RZ(a) * T(z=SK)) for a in COILS]); s = s.cut(*holes(S("stator.stud_r"), SH, L("stator.nut_d"), TS - ND, TS + 1), *holes(S("stator.stud_r"), SH, S("stator.sleeve_od") + .2, -1, TS + 1)); return max(s.Solids(), key=lambda q: q.Volume())
@part("stator_sleeve", "Sleeve in the stator rim", "bought", "steel", f"Tube piece {TS - ND:g} mm long under the sunk nut. The nuts clamp the steel, not the plastic.", sources=["stator.sleeve_od", "stator.sleeve_id", "stator.stud_r"], inst=[I(f"stator_sleeve_{k + 1}", STATOR * T(*pol(S("stator.stud_r"), a), 0), "head", 4) for k, a in enumerate(SH)])
def stator_sleeve(): return ring(S("stator.sleeve_od") / 2, S("stator.sleeve_id") / 2, 0, TS - ND)

# ------------------------------------------------------------ tools
TOOL = dict(role="tool", qty=1)
def _former(core):
    c, x = L("former.cheek"), MR + 4; o = coil_shape(LEG + L("former.cheek_over")).extrude(c).val(); s = fuse(o, coil_shape(0).extrude(c + CH + L("former.height_add")).val()) if core else o; hr = G["coil_hole_radial"] / 2; r0, r1 = MR - hr, MR + hr; hw = G["coil_hole_tangential"] / 2 + .6
    t = [cyl(3.2, -1, 40, x, 0), box(r1 + .5, 200, -1.6, 1.6, -1, c + 1), box(30, r0 - .5, -1.6, 1.6, -1, c + 1), box(MR - 1.6, MR + 1.6, hw, 80, -1, c + 1), box(MR - 1.6, MR + 1.6, -80, -hw, -1, c + 1), box(r1 - 5, r1 - 2, hw + 3.5, 80, -1, c + 1)]
    if not core: t.append(coil_shape(.2).extrude(1.2).val())
    return cut(s, *t).moved(T(-MR))
part("coil_former_core", "Coil winding former, core side", "printed", "PETG", f"Winds the coil to its exact hole and height: {G['turns']} turns of {G['strands']} wires side by side. Four slots take the tying threads, one takes the first lead. Clamp both sides with an M6 bolt in a drill or a hand crank.", prnt=PR("Cheek on the bed", 5, 100, "solid", notes="Wax the faces; round the edges of the core"), **TOOL)(lambda: _former(True))
part("coil_former_cheek", "Coil winding former, loose cheek", "printed", "PETG", "Second side of the winding former.", prnt=PR("Outer face on the bed", 5, 100, "solid"), print_loc=RX(180), **TOOL)(lambda: _former(False))
@part("drill_template", "Drill template for the magnet discs", "printed", "PETG", "Only when the discs are not laser cut: centered in a bore of 57.2 mm, guides a 4.2 mm drill. Drill all holes, then turn the template by 45 degrees, put two drills through the middle ring as pins and drill the other four holes for the magnet holder. Bore the front disc to 62 mm afterwards. Jack holes and jack plate holes are needed in the front disc only.", sources=["disc.bore_rear", "hub.stud_r"], prnt=PR("Flat, plug up", 4, 60, notes="Clear the guide holes with the drill"), print_loc=RZ(67.5) * RX(180), **TOOL)
def drill_template():
    t, r, rs = L("tools.jig_t"), L("tools.jig_r"), L("holder.screw_r"); arms = [a for a in HOLD_SCR if abs(a % 90 - L("holder.screw_a0")) < 1e-6]; s = fuse(cyl(r, 0, t), cyl(S("disc.bore_rear") / 2 - .15, -4, .1), *[rbox(rs + 8, 18, 5, 0, t, (rs + 8) / 2, 0).moved(RZ(a)) for a in arms])
    return cut(s, *[cyl(L("tools.jig_pilot") / 2, -9, t + 1, *pol(rr, a)) for n, rr, a, _ in disc_holes(True) if n != "index" and (rr < r or a in arms)], cyl(20, -9, t + 1), *text("MAGNET SIDE UP", 4.6, .6, 0, 62.5, t))
@part("polarity_stick", "Magnet polarity template", "printed", "PETG", "Holds one spare magnet as a reference. Hold it over a glued magnet: the side that is pulled shows the pole. Check all 32 magnets with it.", prnt=PR("Flat", 4, 40, notes="Slide the reference magnet in with its marked N pole toward the side marked PULLS = S, then glue the slot"), **TOOL)
def polarity_stick():
    x = ML / 2 + 3; s = rbox(ML + 86, MW + 14, 6, 0, 13, 40, 0); return cut(s, box(-x, ML / 2 + .3, -MW / 2 - .15, MW / 2 + .15, 1.4, 11.6), box(-ML, -x + 1, -MW / 2 - .15, MW / 2 + .15, 1.4, 11.6), *text("PULLS = S", 9, .7, 58, 0, 13), *text("PULLS = N", 9, .7, 58, 0, 0, below=True), cyl(3, -1, 14, ML / 2 + 74, 0))
MT = dict(role="tool", qty=1)
@part("magnet_tool_frame", "Magnet inserting tool, frame", "printed", "PETG", "Stands on the holder over one pocket. An M8 threaded rod lets the magnet down slowly on the steel, so it cannot jump out of the hand. Hook at the outer rim of the holder.", prnt=PR("Upside down, nut side on the bed", 5, 50, notes="Fit a long M8 nut in the pocket on top"), print_loc=RX(180), **MT)
def magnet_tool_frame():
    f = .7; h = 46.0; w, l = MW / 2 + f / 2, ML / 2 + f / 2; s = fuse(box(-l - 4, l + 4, -w - 3.6, w + 3.6, 0, h), box(-l - 4, L("holder.r_out") - MR + 6, -w - 3.6, w + 3.6, 0, 6), box(L("holder.r_out") - MR + .3, L("holder.r_out") - MR + 6, -w - 3.6, w + 3.6, -5, 1), cyl(11, h - 1, h + 12))
    return cut(s, box(-l, l, -w, w, -6, h - 8), cyl(4.3, h - 10, h + 13), hexa(13.3, h + 5, h + 13), box(-l + 6, l - 6, -30, 30, 14, h - 16))
@part("magnet_tool_shoe", "Magnet inserting tool, shoe", "printed", "PETG", "Runs in the frame at the end of the M8 rod. The magnet hangs on the steel nut in the shoe; the steel disc pulls stronger and takes it over.", prnt=PR("Nut side on the bed", 5, 60), **MT)
def magnet_tool_shoe(): return cut(box(-ML / 2, ML / 2, -MW / 2, MW / 2, 0, 16), cyl(4.4, -1, 17), hexa(13.3, -1, 7.5), hexa(13.3, 11, 17))
@part("gap_gauge", "Air gap gauge", "printed", "PETG", "Tongues of 1.2, 1.5 and 1.8 mm for the space between magnet and stator. 1.2 must pass everywhere, 1.8 nowhere. Measure at the notches of the holder.", prnt=PR("Flat", 3, 100, "solid", notes="Measure every tongue with a caliper and write the real value on it"), **TOOL)
def gap_gauge():
    g = L("tools.gauge"); n = len(g); s = fuse(cyl(18, 0, 5), *[box(10, 85, -8, 8, 0, t).moved(RZ(360 / n * i)) for i, t in enumerate(g)]); return cut(s, cyl(3, -1, 6), *[x.moved(RZ(360 / n * i) * T(11.5, 0, 0)) for i, t in enumerate(g) for x in text(f"{t:g}", 5.5, .7, 0, 0, 5, -90)])
if __name__ == "__main__":
    import time
    for i, p in REG.items(): t = time.time(); s = p.fn(); b = s.BoundingBox(); print(f"{i:24s} valid {s.isValid()} solids {len(s.Solids())} {s.Volume() / 1e3:8.1f} cm3  {b.xlen:6.1f} {b.ylen:6.1f} {b.zlen:6.1f}  {time.time() - t:.1f} s")
