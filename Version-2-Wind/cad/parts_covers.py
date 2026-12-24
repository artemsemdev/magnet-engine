"""Printed covers, cable parts and small printed parts of the tail."""
from parts_frame import *
# ------------------------------------------------------------ rain cover of the generator, part frame: z = 0 on the stator plate, toward the wind, angle 0 = middle of the piece
CR = S("stator.plate_od") / 2 + L("cover.gap"); CW = L("cover.wall"); CH_ = XG + Z_ST - .3 - XC - CT
@part("generator_cover", "Rain cover of the generator, one sixth", "printed", "ASA", "Six equal pieces make a ring from the stator plate to the stator. Rain stays out, cooling air comes in through the windows of the stator plate and leaves through the gap in front. The joint at the bottom lets water out.", inst=[I(f"generator_cover_{k + 1}", ONAX(XC + CT) * RZ(a), "head", 5) for k, a in enumerate(COV)],
      prnt=PR("Standing, screw tab on the bed", 3, 20, brim=5, notes="Press an M5 nut into the pocket of the tab"), **src("stator.plate_od", "stator.plate_x"))
def generator_cover():
    g = math.degrees(.2 / CR); e = 30 + math.degrees(L("cover.lap") / CR); s = fuse(sector(CR + CW, CR, -30 + g, 30 - g, 0, CH_), sector(CR + 2 * CW + .2, CR + CW - .3, 25, 30 - g, 0, CH_), sector(CR + 2 * CW + .2, CR + CW + .25, 29, e, 0, CH_))
    sr = CSR; s = fuse(s, inter(box(sr - 9, CR + 1, -11, 11, 0, 9), cyl(CR + 1, 0, 9))); return cut(s, cyl(2.75, -1, 10, sr, 0), hexa(8.3, 3.8, 10, sr, 0))
for k_, a_ in enumerate(COV): p_ = T(*pol(CSR, a_)) * RZ(a_); fast("bolt", 5, 16, ONAX(XC - 1) * p_ * RX(180), f"cover_screw_{k_ + 1}", "head", 5); fast("washer", 5, 0, ONAX(XC) * p_ * RX(180), f"cover_washer_{k_ + 1}", "head", 5); fast("nut", 5, 0, ONAX(XC + CT + 3.85) * p_, f"cover_nut_{k_ + 1}", "head", 5)
# ------------------------------------------------------------ front dome
XD = XP2 + PT; DR, DW, DS, DN = (L("dome." + k) for k in ("r", "wall", "skirt", "nose_r")); DSR = L("dome.screw_r"); DF = 10.5
def _dome(r, z1, n):
    """Straight skirt, 45 degree cone, round nose."""
    q = n * math.sqrt(2); zc = z1 + r - 2 * n; return cq.Workplane("XZ").moveTo(0, 0).lineTo(r, 0).lineTo(r, z1).lineTo(n, z1 + r - n).threePointArc((q * cos(67.5), zc + q * sin(67.5)), (0, zc + q)).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
@part("hub_dome", "Front dome over the hub", "printed", "ASA", "Keeps rain off the nuts of the hub and leads the wind to the blades. Three screws M5 in the front blade plate.", inst=[I("hub_dome", ONAX(XD), "rotor", 13)], prnt=PR("Open side on the bed", 3, 15, brim=3, notes="All slopes are 45 degrees, no supports. 248 mm wide: set the brim to 3 mm"), **src("blade_hub.plate_t"))
def hub_dome():
    o = _dome(DR, DS, DN); i = _dome(DR - DW, DS - DW * math.tan(math.radians(22.5)), DN - DW * sin(45)); s = o.cut(i.moved(T(z=-.001))); col = [inter(cyl(8.5, 0, 60, *pol(DSR, a)), o) for a in BL]; return cut(fuse(s, *col), *[x for a in BL for x in (cyl(2.75, -1, 60, *pol(DSR, a)), cyl(5.6, DF, 80, *pol(DSR, a)))])
for k_, a_ in enumerate(BL): p_ = ONAX(XD + DF) * T(*pol(DSR, a_)); fast("washer", 5, 0, p_, f"dome_washer_{k_ + 1}", "rotor", 13); fast("bolt", 5, 16, p_ * T(z=1), f"dome_screw_{k_ + 1}", "rotor", 13)
# ------------------------------------------------------------ hood over the mast top, frame H
@part("yaw_hood", "Rain hood over the mast top", "printed", "ASA", "Covers the upper bearing, the clamp and the open mast tube where the cable goes down. Turns with the frame.", inst=[I("yaw_hood", H_ * T(z=HZ), "head", 8)], prnt=PR("Closed top on the bed", 3, 15, brim=3), print_loc=RX(180), **src("yaw"))
def yaw_hood():
    r, yn, xn, h, w = (L("hood." + k) for k in ("r", "nose_y", "nose_x", "h", "wall")); body = lambda o, z0, z1: fuse(cyl(r + o, z0, z1, 0, YA), rbox(2 * (xn + o), yn - YA + o, 12 + o, z0, z1, 0, (yn + YA + o) / 2))
    wedge = prism([(-9, 0), (7, 0), (7, 5), (-7, 26), (-9, 26)], -8, 8).moved(RX(90)); s = fuse(body(w, 0, h), *[wedge.moved(T(x, y) * RZ(a)) for x, y, a in HOOD_TABS]); s = cut(s, body(0, -1, h - 3)); gx, q, gz = L("hood.slot")
    return cut(s, box(gx - q, gx + q, yn - 5, yn + 4, -1, gz), rod(q, (gx, yn - 5, gz), (0, 1, 0), 9), *[c for a, b in HOOD_SCR for c in (cyl(2.75, -1, 40, a, b), cyl(5.6, 5, 40, a, b))])
for k_, (a_, b_) in enumerate(HOOD_SCR): p_ = H_ * T(a_, b_, HZ + 5); fast("washer", 5, 0, p_, f"hood_washer_{k_ + 1}", "head", 8); fast("bolt", 5, 16, p_ * T(z=1), f"hood_screw_{k_ + 1}", "head", 8)
@part("mast_ring", "Cable guide in the mast top", "printed", "PETG", "Round edge, so that the cable does not rub on the steel tube. Glued on the tube end.", inst=[I("mast_ring", YAWP * T(z=yw("mast_top_z")), "mast", 8)], prnt=PR("Round edge up, on the tube end", 4, 100, "solid", brim=3), **src("yaw.mast_id", "yaw.mast_od"))
def mast_ring(): ri, ro = yw("mast_id") / 2 - 3.4, yw("mast_od") / 2; q = ro - ri; return cq.Workplane("XZ").moveTo(ri, -9).lineTo(ri + 3.2, -9).lineTo(ri + 3.2, 0).lineTo(ro, 0).lineTo(ro, 1.5).threePointArc((ro - q * (1 - cos(45)), 1.5 + q * sin(45)), (ri, 1.5 + q)).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
# ------------------------------------------------------------ cable
CD = L("cable.d"); QA = SH[CABLE_Q] + L("stator.exit_a"); QR = L("stator.exit_r")
@part("cable_grip_base", "Strain relief on the frame, lower half", "printed", "ASA", "Clamps the generator cable on the top flange in front of the hood. Two screws M5.", inst=[I("cable_grip_base", H_ * T(GX, GY, HZ), "head", 8)], prnt=PR("Flat side on the bed", 4, 50))
def cable_grip_base(): return cut(rbox(18, 38, 4, 0, GZ - .8), _cg(), *[cyl(2.75, -1, 60, 0, s * 12.0) for s in (1, -1)])
def _cg(): return rod(CD / 2 - .2, (-20, 0, GZ), (1, 0, 0), 40)
@part("cable_grip_cap", "Strain relief on the frame, upper half", "printed", "ASA", "Upper half of the strain relief.", inst=[I("cable_grip_cap", H_ * T(GX, GY, HZ), "head", 8)], prnt=PR("Flat side on the bed", 4, 50), print_loc=RX(180))
def cable_grip_cap(): return cut(rbox(18, 38, 4, GZ + .8, GZ + 11.5), _cg(), *[cyl(2.75, -1, 60, 0, s * 12.0) for s in (1, -1)])
for k_, (a_, b_) in enumerate(GRIP_SCR): p_ = H_ * T(a_, b_, HZ + GZ + 11.5); fast("washer", 5, 0, p_, f"grip_washer_{k_ + 1}", "head", 8); fast("bolt", 5, 60, p_ * T(z=1), f"grip_screw_{k_ + 1}", "head", 8)
@part("cable_foot", "Cable clamp on the stator", "printed", "ASA", "Sits behind the cable outlet of the stator and clamps the jacket of the cable, so that no pull reaches the coil wires.", inst=[I("cable_foot", STATOR * RZ(QA) * T(QR) * RX(180), "head", 5)], prnt=PR("Large face on the bed", 5, 60))
def cable_foot():
    w = L("stator.exit_screw"); s = fuse(rbox(22, 2 * w + 11, 4, 0, 7), rbox(22, 22, 4, 0, 26)); s = cut(s, cyl(CD / 2 + .15, 8, 27), cone(CD / 2 + 3, CD / 2 + .15, 3, 8), cyl(CD / 2 + 3, -1, 3.01), box(0, 20, -.9, .9, 10, 27), *[cyl(2.2, -1, 9, 0, y) for y in (-w, w)]); return s
for k_, y_ in enumerate((-1, 1)): bolted(4, 30, STATOR * T(z=TS) * RZ(QA) * T(QR, y_ * L("stator.exit_screw")), TS + 7, f"foot_screw_{k_ + 1}", "head", 5)
@part("cable_tie", "Cable tie 4.8 mm, stainless", "bought", "stainless steel", "Tightens the split neck of the cable clamp on the stator.", inst=[I("cable_tie", STATOR * RZ(QA) * T(QR) * RX(180) * T(z=17), "head", 5)])
def cable_tie(): return cut(rbox(24.4, 24.4, 5.2, 0, 4.8), rbox(22.1, 22.1, 4.05, -1, 6))
@part("cable_grommet", "Cable guide in the stator plate", "printed", "PETG", "Protects the cable at the hole in the stator plate. Slit, so that it can be put around the cable.", inst=[I("cable_grommet", ONAX(XC + CT) * T(*pol(QR, QA)) * RZ(QA), "head", 5)], prnt=PR("Flange on the bed", 4, 100, "solid"), print_loc=RX(180))
def cable_grommet(): return cut(fuse(cyl(L("plate.cable_hole") / 2 + 2, 0, 2), cyl(L("plate.cable_hole") / 2 - .15, -CT - 2, .1)), cyl(CD / 2 + .25, -20, 9), box(0, 30, -.7, .7, -20, 9))
def bent_rod(corners, radii, r, step=7.5):
    """Round rod along straight lines with a bend of the given radius at every inner corner."""
    import numpy as np
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    P = [np.array(p, float) for p in corners]; u = lambda v: v / np.linalg.norm(v); path = [(P[0], u(P[1] - P[0]))]
    for a, b, c, R in zip(P, P[1:], P[2:], radii):
        d0, d1 = u(b - a), u(c - b); th = math.acos(float(np.clip(d0 @ d1, -1, 1))); t = R * math.tan(th / 2); n = u(d1 - d0 * (d0 @ d1)); o = b - d0 * t + n * R
        for k in range(int(math.degrees(th) / step) + 2): q = th * k / (int(math.degrees(th) / step) + 1); path.append((o - n * R * math.cos(q) + d0 * R * math.sin(q), d0 * math.cos(q) + n * math.sin(q)))
    path.append((P[-1], u(P[-1] - P[-2]))); x = u(np.cross(path[0][1], (0, 0, 1))); t = BRepOffsetAPI_ThruSections(True, True, 1e-4)
    for p, d in path: x = u(x - d * (x @ d)); t.AddWire(cq.Workplane(cq.Plane(origin=tuple(map(float, p)), xDir=tuple(map(float, x)), normal=tuple(map(float, d)))).circle(r).val().wrapped)
    t.Build(); s = cq.Shape.cast(t.Shape()); return s if s.Volume() > 0 else cq.Shape.cast(s.wrapped.Reversed())
CABLE_R = 36.0, 42.0                                                             # bends at the strain relief and over the mast top
def _corners(): q = cq.Vertex.makeVertex(144.5, -QR * sin(QA), QR * cos(QA)).moved(RY(-RO["tilt_deg"])).toTuple(); z = HZ + GZ; return [q, (GX, GY, z), (GX - 40, GY, z + 3), (0, YA - 17, z + 24), (0, YA - 17, -330)]
@part("generator_cable", "Rubber cable 4 x 4 mm2 with sensor wires", "bought", "rubber", "From the stator over the mast top and down inside the mast. Shown as a short piece. Leave a loose loop in the hood and untwist it at the yearly check.", mass=350, mass_note="shown piece, about 0.4 kg per meter (ESTIMATE)", inst=[I("generator_cable", H_, "head", 8)])
def generator_cable(): return bent_rod(_corners(), (200.0, *CABLE_R), CD / 2 - .25)
# ------------------------------------------------------------ tail
@part("vane_saddle", "Saddle between boom and vane", "printed", "ASA", "Fits the round boom to the flat vane under each U-bolt.", inst=[I(f"vane_saddle_{k + 1}", VANE * T(x), "tail", 12) for k, x in enumerate(UBX)], prnt=PR("Flat side on the bed", 5, 60), print_loc=RX(-90), **src("tail.boom"))
def vane_saddle(): return cut(box(-18, 18, 9, VY, -41, 41), rod(BOD / 2 + .1, (-30, 0, 0), (1, 0, 0), 60), *[rod(4.4, (0, 0, z), (0, 1, 0), 60) for z in (UH, -UH)])
@part("angle_cap", "End cap of the vane angles", "printed", "ASA", "Covers the sharp ends of the two aluminum angles. Glued.", inst=[I(f"angle_cap_{k + 1}", VANE * T(x, VY + VT, VAL / 2), "tail", 12) for k, x in enumerate(VAX)], prnt=PR("Closed end on the bed", 3, 100, "solid"), print_loc=RX(180))
def angle_cap(): a, t = AH, AT_; return cut(box(-a - 2.6, a + 2.6, 0, AL_ + 2.4, -18, 2.4), box(-a - .2, a + .2, -1, t + .2, -19, 0), box(a - t - .2, a + .2, -1, AL_ + .2, -19, 0), box(-a - 4, a - t - 2.6, t + 2.6, 60, -19, 9))
part("angle_cap_mirror", "End cap of the vane angles, lower ends", "printed", "ASA", "Mirror image for the lower ends.", inst=[I(f"angle_cap_mirror_{k + 1}", VANE * T(x, VY + VT, -VAL / 2), "tail", 12) for k, x in enumerate(VAX)], prnt=PR("Closed end on the bed", 3, 100, "solid"))(lambda: one(angle_cap().mirror("XY")))
@part("boom_cap", "Cap for the boom tube", "printed", "ASA", "Closes both ends of the tail boom. Glued.", inst=[I("boom_cap_front", TAIL() * T(BS0) * RY(-90), "tail", 11), I("boom_cap_rear", TAIL() * T(BS0 + BLEN) * RY(90), "tail", 11)], prnt=PR("Disc on the bed", 3, 30), print_loc=RX(180), **src("tail.boom"))
def boom_cap(): return cut(fuse(cyl(BOD / 2, 0, 2.5), cyl(BID / 2 - .25, -16, .1)), cyl(BID / 2 - 3, -17, -1.5), cyl(1.5, -5, 5))
reg_fast()
