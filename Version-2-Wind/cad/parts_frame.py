"""Frame, yaw bearing, tail with hinge, mast top. Frame H: like the assembly, but y = 0 on the rotor axis and the yaw axis at y = -170."""
from parts_hub import *
fr = lambda k: S("frame." + k); yw = lambda k: S("yaw." + k); bk = lambda k: L("bracket." + k)
H_ = FRAME; YA = -S("layout.rotor_offset_y"); FT = fr("t"); WY0, WY1 = fr("web_y"); FX1 = fr("web_x")[1]; HZ = fr("half_z"); XR = L("frame.relief_x"); TILT = RY(-RO["tilt_deg"])
CLAMPX = [fr("clamp_x")[0], fr("clamp_x")[1] + fr("clamp_shift")]
def unit(v): n = math.sqrt(sum(c * c for c in v)); return tuple(c / n for c in v)
def dot(a, b): return sum(p * q for p, q in zip(a, b))
_P, _Q = (fr("web_x")[0], (WY0 + WY1) / 2), tuple(fr("rear_to")); E1 = unit((_Q[0] - _P[0], _Q[1] - _P[1])); NR = (E1[1], -E1[0], 0.0)                     # two points on the outer face of the rear flange; E1 along the flange away from the web, NR its outer normal
_A, _C = (_P[0] - FT / 2 / NR[0], _P[1]), (_Q[0] - FT / 2 * NR[0], _Q[1] - FT / 2 * NR[1])                                                        # the same for the middle of the sheet

# ------------------------------------------------------------ hinge frame: z = pin axis, x = square to the rear flange (outward), y along the flange away from the web
HV = unit(S("tail.axis")); PP = S("tail.point"); HG = H_ * Loc(cq.Plane(origin=tuple(PP), xDir=NR, normal=HV)); XH = unit(tuple(n - dot(NR, HV) * h for n, h in zip(NR, HV))); 
YH = (HV[1] * XH[2] - HV[2] * XH[1], HV[2] * XH[0] - HV[0] * XH[2], HV[0] * XH[1] - HV[1] * XH[0]); GAP = (PP[0] - _P[0]) * NR[0] + (PP[1] - _P[1]) * NR[1]; assert abs(GAP - S("tail.pin_front")) < 1.5                              # GAP: pin axis to the outer face of the rear flange
def _phi(plan): d = (plan[0], plan[1], -(plan[0] * HV[0] + plan[1] * HV[1]) / HV[2]); return math.degrees(math.atan2(dot(d, YH), dot(d, XH)))
PHI0 = _phi(S("tail.rest_dir")); PHI1 = PHI0 - S("tail.travel")                                                                                                          # boom angle in the hinge frame at rest and at the end
def TAIL(phi=None): return HG * RZ(PHI0 if phi is None else phi)
HINGE = dict(point=[PP[0], round(PP[1] - YA, 3), PP[2]], axis=[round(v, 6) for v in HV], rest_deg=0.0, end_deg=round(PHI1 - PHI0, 2), steel_stops_deg=[-v for v in S("tail.travel_steel")], turn="turn the group tail by 0 (rest, as drawn) to end_deg about the axis, right-hand rule")
EARG, EART = S("tail.ears"); EZ = EARG / 2 + EART

# ------------------------------------------------------------ frame
HRO = L("hood.r") + L("hood.wall"); HOOD_TABS = [((HRO + 7) * cos(a), YA + (HRO + 7) * sin(a), a) for a in (225.0, 135.0)] + [(-16.0, L("hood.nose_y") + L("hood.wall") + 7, 90.0)]; HOOD_SCR = [q[:2] for q in HOOD_TABS]; GX, GY, GZ = L("frame.grip"); GRIP_SCR = [(GX, GY + s * 12.0) for s in (1, -1)]
def rods(r, y, z): return rod(r, (-GAP - 25, y, z), (1, 0, 0), 45)
def frame_holes():
    """Cutting tools of all holes, H frame."""
    c = [rod(6.75, (x, WY0 - 5, s * fr("clamp_z")), (0, 1, 0), 20).moved(TILT) for x in CLAMPX for s in (1, -1)] + [rod(4.5, (XC - AY, WY0 - 5, s * AZ + q), (0, 1, 0), 20).moved(TILT) for s in (1, -1) for q in (-L("angle.pitch") / 2, L("angle.pitch") / 2)]
    c += [cyl(fr("yaw_hole") / 2, -HZ - 5, HZ + 5, 0, YA)] + [cyl(2.1, 100, HZ + 5, x, y) for x, y in HOOD_SCR + GRIP_SCR]; inv = H_.inverse * HG
    return c + [rods(6.75, sy * bk("bolt_y"), sz * bk("bolt_z")).moved(inv) for sy in (1, -1) for sz in (1, -1)]
def _corner():
    """From the corner of the middle lines of web and rear flange to the corner of the outer faces, for a distance of 1."""
    n, m = (0.0, 1.0), NR[:2]; d = dot(n, m); return ((n[0] + m[0]) / (1 + d), (n[1] + m[1]) / (1 + d))
@part("frame", "Frame, bent from 8 mm steel", "laser", "steel", "One laser cut and bent part: holds the stub axle with the generator, turns on the mast and carries the tail hinge.", inst=[I("frame", H_, "head", 0)], **src("frame"))
def frame():
    r = fr("bend_r"); sel = cq.selectors.BoxSelector; y0 = fr("flange_y")
    o = cq.Workplane(obj=box(XR, FX1, y0, WY1, -HZ, HZ)).edges("|X").edges(">Y").fillet(r + FT).val(); i = cq.Workplane(obj=box(XR - 1, FX1 + 1, y0 - 1, WY0, -HZ + FT, HZ - FT)).edges("|X").edges(">Y").fillet(r).val(); c = cut(o, i)
    h, zr = FT / 2, L("frame.rear_z"); q = _corner(); po, pi = [(_A[0] + s * h * q[0], _A[1] + s * h * q[1]) for s in (1, -1)]; co, ci = [(_C[0] + s * h * NR[0], _C[1] + s * h * NR[1]) for s in (1, -1)]
    w = cq.Workplane("XY", origin=(0, 0, -zr)).polyline([(XR + 2, WY1), po, co, ci, pi, (XR + 2, WY0)]).close().extrude(2 * zr); near = lambda p: sel((p[0] - .6, p[1] - .6, -zr - 1), (p[0] + .6, p[1] + .6, zr + 1)); w = w.edges(near(po)).fillet(r + FT); w = w.edges(near(pi)).fillet(r)
    return cut(fuse(c, w.val()), box(XC - L("frame.front_gap"), 400, -400, 100, -300, 300).moved(TILT), *frame_holes())
@part("bar_clamp", "Clamp bar for the stub axle", "laser", "steel", "Flat bars 60 x 20 x 100 mm, two on each side: they press the square bar on the frame. Cut from flat steel or laser cut.", inst=[I(f"bar_clamp_{k + 1}_{n}", HEAD * T(x, y, 0), "head", 1) for k, x in enumerate(CLAMPX) for n, y in (("a", hb("bar") / 2), ("b", WY0 - fr("counter")[2]))], **src("frame.counter", "frame.clamp_z"))
def bar_clamp(): w, l, t = fr("counter"); s = cq.Workplane(obj=box(-w / 2, w / 2, 0, t, -l / 2, l / 2)).edges("|Y").fillet(5).val(); return cut(s, *[rod(6.75, (0, -1, z), (0, 1, 0), t + 2) for z in (-fr("clamp_z"), fr("clamp_z"))])
YP = Loc(cq.Plane(origin=(0, 0, 0), xDir=(1, 0, 0), normal=(0, 1, 0)))                                                      # turns z to +y
for k_, x_ in enumerate(CLAMPX):
    for j_, s_ in enumerate((1, -1)): bolted(12, 110, HEAD * T(x_, hb("bar") / 2 + fr("counter")[2], s_ * fr("clamp_z")) * YP, hb("bar") + 2 * fr("counter")[2] + FT, f"bar_bolt_{k_ + 1}_{j_ + 1}", "head", 1)
@part("plate_angle", "Steel angle 60 x 60 x 6, 60 mm long", "bought", "steel", "Two angles hold the stator plate on the web of the frame, so that it cannot slide on the bar.", inst=[I(f"plate_angle_{k + 1}", HEAD * T(XC, WY1, s * AZ), "head", 3) for k, s in enumerate((1, -1))], **src("stator.angle", "stator.angle_len"))
def plate_angle():
    a, t, l = ALEG, AT, ALEN / 2; q = L("angle.pitch") / 2; return cut(fuse(box(-a, 0, 0, t, -l, l), box(-t, 0, 0, a, -l, l)), *[x for z in (-q, q) for x in (rod(4.5, (-AY, -2, z), (0, 1, 0), 12), rod(4.5, (-9, AY, z), (1, 0, 0), 12))])
for k_, s_ in enumerate((1, -1)):
    for j_, q_ in enumerate((-L("angle.pitch") / 2, L("angle.pitch") / 2)):
        bolted(8, 30, HEAD * T(XC - AY, WY1 + AT, s_ * AZ + q_) * YP, FT + AT, f"angle_bolt_a_{k_ + 1}_{j_ + 1}", "head", 3); bolted(8, 30, HEAD * T(XC + CT, WY1 + AY, s_ * AZ + q_) * AX, CT + AT, f"angle_bolt_b_{k_ + 1}_{j_ + 1}", "head", 3)

# ------------------------------------------------------------ yaw
BI, BO, BF, BT, BLN = yw("bush"); YAWP = H_ * T(0, YA, 0); ZCU, ZCL = HZ + BT + 1.0, -HZ - BT - yw("washer_t")
@part("yaw_bush", "Slide bush for the yaw bearing", "printed", "plain bearing filament", "Lets the frame turn on the mast tube. Print it from filament for plain bearings (iglidur type) or have it turned from POM-C; PETG only for a fitting test.", inst=[I("yaw_bush_top", YAWP * T(z=HZ + BT), "head", 0), I("yaw_bush_bottom", YAWP * T(z=-HZ - BT) * RX(180), "head", 0)], prnt=PR("Flange on the bed", 5, 100, "solid", notes="Filament for plain bearings, for example iglidur type. PETG only for a fitting test. Ream or scrape until it turns freely on the tube"), print_loc=RX(180), **src("yaw.bush"))
def yaw_bush(): return cut(fuse(cyl(BF / 2, -BT, 0), cyl(BO / 2 - .05, -BLN, 0)), cyl(BI / 2, -BLN - 1, 1))
@part("yaw_washer", "Thrust washer, 3 mm POM", "bought", "POM", "Carries the weight of the head on the lower pipe clamp.", inst=[I("yaw_washer", YAWP * T(z=ZCL), "mast", 0)], **src("yaw.washer_t"))
def yaw_washer(): return ring(BF / 2, BI / 2, 0, yw("washer_t"))
@part("pipe_clamp", f"Pipe clamp for {yw('mast_od'):g} mm, pair of halves", "bought", "steel", "Type DIN 3567. Carries the weight of the head under the lower flange.", inst=[I("pipe_clamp_bottom", YAWP * T(z=ZCL - yw("clamp_w")), "mast", 0)], extra=dict(note="two halves drawn as one body"), **src("yaw"))
def pipe_clamp():
    w, t, p = yw("clamp_w"), yw("clamp_t"), yw("clamp_pitch"); r = yw("mast_od") / 2; s = fuse(cyl(r + t, 0, w), box(-t - 1.5, t + 1.5, -p / 2 - 13, p / 2 + 13, 0, w)); s = cut(s, cyl(r + .02, -1, w + 1), *[rod(5.5, (-30, y, w / 2), (1, 0, 0), 60) for y in (-p / 2, p / 2)])
    return cut(s, box(-1.5, 1.5, r + t + 3, 100, -1, w + 1), box(-1.5, 1.5, -100, -r - t - 3, -1, w + 1))
for n_, z_ in (("bottom", ZCL - yw("clamp_w")),):
    for j_, s_ in enumerate((1, -1)): bolted(10, 40, YAWP * T(yw("clamp_t") + 1.5, s_ * yw("clamp_pitch") / 2, z_ + yw("clamp_w") / 2) * RY(90), 2 * yw("clamp_t") + 3, f"clamp_bolt_{n_}_{j_ + 1}", "mast", 0)
MAST_DRAWN = 1500.0; BS = yw("stop"); ZST = ZCU + BS[2] + 9.6
@part("lift_ring", f"Ring {BS[3]:g} x {BI:g} x {BS[2]:g} mm over the upper slide bush", "laser", "steel", "Lies under the stop rod, so that the head cannot lift off the mast.", inst=[I("lift_ring", YAWP * T(z=ZCU), "mast", 0)], **src("yaw.stop"))
def lift_ring(): return ring(BS[3] / 2, BI / 2, 0, BS[2])
@part("lift_rod", "Threaded rod M10 x 90, stainless", "fastener", "stainless steel", "Goes through the mast top, a thin lock nut at each end.", inst=[I("lift_rod", YAWP * T(-BS[1] / 2, 0, ZST) * RY(90), "mast", 0)], **src("yaw.stop"))
def lift_rod(): return cyl(BS[0] / 2 - .02, 0, BS[1])
for s_ in (1, -1): fast("thin", 10, 0, YAWP * T(s_ * (yw("mast_od") / 2 + .6), 0, ZST) * RY(90 * s_), f"lift_nut_{s_}", "mast", 0)
@part("mast_tube", f"Mast tube {yw('mast_od'):g} x {(yw('mast_od') - yw('mast_id')) / 2:.1f}, upper end", "bought", "steel", f"Drawn {MAST_DRAWN:g} mm long. The real mast is about 8.65 m high and held by four ropes.", inst=[I("mast_tube", YAWP, "mast", 0)], **src("yaw.mast_od", "yaw.mast_id", "yaw.mast_top_z"))
def mast_tube(): z = yw("mast_top_z"); return cut(ring(yw("mast_od") / 2, yw("mast_id") / 2, z - MAST_DRAWN, z), rod(BS[0] / 2 + .25, (-60, 0, ZST), (1, 0, 0), 120))

# ------------------------------------------------------------ tail hinge
PD, PL = S("tail.pin"); BOD, BID, BS0, BLEN = S("tail.boom"); PW, PLN, PTH = S("tail.plate"); PF = L("tail.plate_front"); ZP = BOD / 2 + .1; THR = L("tail.through"); BES = [(x, s * y) for x, y in L("tail.beside") for s in (1, -1)]
SD, SOD, SRR = S("tail.stop"); TS0, TS1 = S("tail.travel_steel"); SA = math.degrees(math.asin((PW / 2 + SOD / 2) / SRR)); STOPS = [("rest", PHI0 - TS0 + SA), ("end", PHI0 - TS1 - SA)]                      # the edges of the tail plates run against the steel tubes
RD, RL, RX_ = S("tail.rubber"); BB, BE = bk("block"); RUB = [("rest", HG * RZ(PHI0), 1), ("end", HG * RZ(PHI1), -1)]                                                                                    # frames of the two rubber buffers: x along the boom at the moment of contact, y toward the buffer
def flat_hull(pts, z0, z1):
    from scipy.spatial import ConvexHull
    import numpy as np
    p = np.array(pts); return prism(p[ConvexHull(p).vertices], z0, z1)
@part("hinge_bracket", "Hinge bracket, bent from 8 mm steel", "laser", "steel", "U with two ears for the hinge pin, the two steel stops and the bars of the rubber buffers. Its holes in the rear flange of the frame are turned by 11 degrees, so the pin leans.", inst=[I("hinge_bracket", HG, "head", 0)], **src("tail.ears", "tail.axis", "tail.pin_front", "tail.stop", "tail.rubber"))
def hinge_bracket():
    r = fr("bend_r"); x0 = -GAP; ya, yb = bk("web_y"); u = lambda a, bz, rr: cq.Workplane(obj=box(a, 260, -260, 260, -bz, bz)).edges("|Y").edges("<X").fillet(rr).val(); c = cut(u(x0, EZ, r + EART), u(x0 + EART, EARG / 2, r)); R_ = bk("ear_r"); ST = [pol(SRR, a) for _, a in STOPS]
    circ = lambda p: [(p[0] + R_ * cos(q), p[1] + R_ * sin(q)) for q in range(0, 360, 12)]; core = [(x0 - .01, ya), (x0 - .01, yb)] + [q for p in [(0, 0)] + ST for q in circ(p)]; arms = []; hl = []
    for (n, _, s), a, st in zip(RUB, (PHI0, PHI1), ST):                           # arm to the bar that carries the rubber buffer
        w = lambda x, y: (x * cos(a) - s * y * sin(a), x * sin(a) + s * y * cos(a)); m = (RX_, PW / 2 + RL + BB / 2); arms.append(inter(flat_hull(circ(st) + [w(m[0] + i * BE, m[1] + j * BE) for i in (1, -1) for j in (1, -1)], -EZ - 1, EZ + 1), box(x0 + r + EART + .5, 300, -300, 300, -EZ - 1, EZ + 1))); hl += [w(m[0] + i * bk("block_screw"), m[1]) for i in (1, -1)]
    return cut(inter(c, fuse(flat_hull(core, -EZ - 1, EZ + 1), *arms)), cyl(PD / 2 + .25, -60, 60), *holes(SRR, [a for _, a in STOPS], SD + .5, -60, 60), *[cyl(4.3, -60, 60, *p) for p in hl], *[rods(6.75, sy * bk("bolt_y"), sz * bk("bolt_z")) for sy in (1, -1) for sz in (1, -1)])
for j_, (a_, c_) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))): bolted(12, 40, HG * T(-GAP + EART, a_ * bk("bolt_y"), c_ * bk("bolt_z")) * RY(90), EART + FT, f"bracket_bolt_{j_ + 1}", "head", 0)
bolted(20, PL, HG * T(z=EZ), 2 * EZ, "hinge_pin", "head", 11)
for n_, a_ in STOPS: bolted(16, 120, HG * T(*pol(SRR, a_), EZ), 2 * EZ, f"stop_bolt_{n_}", "head", 11)
@part("stop_tube", "Steel tube 30 x 6 on the stop bolt", "bought", "steel", "Hard stop at both ends of the way of the tail. Fits between the ears without play.", inst=[I(f"stop_tube_{n}", HG * T(*pol(SRR, a)), "head", 11) for n, a in STOPS], **src("tail.stop"))
def stop_tube(): h = EARG / 2 - .1; return ring(SOD / 2, SD / 2 + .6, -h, h)
@part("rubber_buffer", f"Rubber buffer {RD:g} x {RL:g} mm, M12", "bought", "rubber", "Meets the tail plates softly 5 degrees before the steel stop.", inst=[I(f"rubber_buffer_{n}", l * T(RX_, s * (PW / 2 + RL), 0) * RX(90 * s), "head", 11) for n, l, s in RUB], **src("tail.rubber"))
def rubber_buffer(): return cyl(RD / 2, 0, RL)
@part("buffer_bar", f"Square bar {BB:g} x {BB:g} x {EARG:g} mm for the rubber buffer", "bought", "steel", "Between the ears, thread M12 in the middle and two threads M8 in each end.", inst=[I(f"buffer_bar_{n}", l * T(RX_, s * (PW / 2 + RL + BB / 2), 0) * RZ(0 if s > 0 else 180), "head", 11) for n, l, s in RUB], **src("tail.rubber", "tail.ears"))
def buffer_bar(): h = EARG / 2; q = bk("block_screw"); return cut(box(-BB / 2, BB / 2, -BB / 2, BB / 2, -h, h), rod(5.1, (0, -30, 0), (0, 1, 0), 60), *[cyl(4, z - 9, z + 9, s * q, 0) for s in (1, -1) for z in (-h - 1, h + 1)])
for n_, l_, s_ in RUB:
    for i_ in (1, -1):
        for z_ in (1, -1): q_ = l_ * T(RX_ + i_ * bk("block_screw"), s_ * (PW / 2 + RL + BB / 2), z_ * EZ) * (RX(0) if z_ > 0 else RX(180)); fast("washer", 8, 0, q_, f"bar_washer_{n_}_{i_}_{z_}", "head", 11); fast("bolt", 8, 16, q_ * T(z=1.6), f"bar_screw_{n_}_{i_}_{z_}", "head", 11)
@part("tail_plate", "Tail plate", "laser", "steel", "Two plates turn on the hinge pin and hold the boom between them. Their edges meet the stops.", inst=[I("tail_plate_top", TAIL() * T(z=ZP), "tail", 11), I("tail_plate_bottom", TAIL() * T(z=-ZP - PTH), "tail", 11)], **src("tail.plate", "tail.bush_od"))
def tail_plate():
    w, n = PW / 2, L("tail.nose"); s = prism([(-PF, -n), (-PF, n), (w - n - PF, w), (PLN - PF, w), (PLN - PF, -w), (w - n - PF, -w)], 0, PTH); return cut(s, cyl(S("tail.bush_od") / 2 + .02, -1, 9), *[cyl(5.25, -1, 9, x, 0) for x in THR], *[cyl(5.25, -1, 9, *q) for q in BES])
@part("hinge_bush", "Flanged plain bush 20 x 23, flange 30 mm", "bought", "POM", "Ready-made plastic bearing (iglidur G type), one in each tail plate.", inst=[I("hinge_bush_top", TAIL() * T(z=ZP + PTH), "tail", 11), I("hinge_bush_bottom", TAIL() * T(z=-ZP - PTH) * RX(180), "tail", 11)], **src("tail.bush_od", "tail.pin"))
def hinge_bush(): return cut(fuse(cyl(15, 0, 1.5), cyl(S("tail.bush_od") / 2, -10, .1)), cyl(PD / 2 + .02, -11, 2))
@part("hinge_spacer", "Tube on the hinge pin", "bought", "steel", "Tube 26.9 x 2.6 mm between the bushes, keeps the plates parallel.", inst=[I("hinge_spacer", TAIL(), "tail", 11)])
def hinge_spacer(): h = ZP + PTH - 10 - .3; return ring(13.45, 10.85, -h, h)
@part("tail_boom", f"Tail boom, aluminum tube {BOD:g} x {(BOD - BID) / 2:g}", "bought", "aluminum", "EN AW-6082 T6, with two cross holes for the plates and one for the ballast.", inst=[I("tail_boom", TAIL(), "tail", 11)], **src("tail.boom"))
def tail_boom(): return cut(tube(BOD / 2, BID / 2, (BS0, 0, 0), (1, 0, 0), BLEN), *[cyl(5.25, -40, 40, x, 0) for x in THR], cyl(4.2, -40, 40, L("tail.ballast_x"), 0))
for j_, q_ in enumerate([(x, 0.0) for x in THR] + BES): bolted(10, 90, TAIL() * T(*q_, ZP + PTH), 2 * (ZP + PTH), f"boom_bolt_{j_ + 1}", "tail", 11)

# ------------------------------------------------------------ vane frame: x along the boom, z as steep as possible in the rest position, y sideways
_i = RZ(-PHI0) * HG.inverse * H_; _p, _q = (cq.Vertex.makeVertex(0, 0, z).moved(_i).toTuple() for z in (0, 1)); VROT = math.degrees(math.atan2(-(_q[1] - _p[1]), _q[2] - _p[2])); VANE = TAIL() * RX(VROT)
VL, VH, VT, VX = S("tail.vane"); VY = BOD / 2 + L("tail.saddle"); AL_, AT_, VAL = S("tail.angle"); VAX = S("tail.angle_x"); UBX = L("tail.ubolt_x"); UH = BOD / 2 + 4.5; RIV = [-440.0, -230.0, 230.0, 440.0]; AH = AL_ / 2
@part("tail_vane", "Tail vane, aluminum composite sheet 3 mm", "bought", "aluminum composite", "500 x 1000 mm with round corners.", mass=round(VL * VH * VT * 1.27e-3), mass_note="3.8 kg/m2, usual value for 3 mm composite sheet", inst=[I("tail_vane", VANE, "tail", 12)], **src("tail.vane"))
def tail_vane(): s = cq.Workplane(obj=box(VX - VL / 2, VX + VL / 2, VY, VY + VT, -VH / 2, VH / 2)).edges("|Y").fillet(L("tail.corner")).val(); return cut(s, *[rod(4.5, (x, VY - 1, z), (0, 1, 0), 9) for x in UBX for z in (UH, -UH)], *[rod(2.75, (x, VY - 1, z), (0, 1, 0), 9) for x in VAX for z in RIV])
@part("vane_angle", "Aluminum angle 25 x 25 x 3, 970 mm", "bought", "aluminum", "Two angles stiffen the vane and hold it on the boom.", inst=[I(f"vane_angle_{k + 1}", VANE * T(x, VY + VT, 0), "tail", 12) for k, x in enumerate(VAX)], **src("tail.angle"))
def vane_angle(): h = VAL / 2; return cut(fuse(box(-AH, AH, 0, AT_, -h, h), box(AH - AT_, AH, 0, AL_, -h, h)), *[rod(4.5, (0, -1, z), (0, 1, 0), 9) for z in (UH, -UH)], *[rod(2.75, (0, -1, z), (0, 1, 0), 9) for z in RIV])
@part("u_bolt", f"U-bolt M8 for {BOD:g} mm tube", "bought", "steel", "Four pieces with lock nuts hold the vane on the boom, two of them through the aluminum angles.", inst=[I(f"u_bolt_{k + 1}", VANE * T(x), "tail", 12) for k, x in enumerate(UBX)])
def u_bolt(): y1 = VY + VT + AT_ + 14; t = Solid.makeTorus(UH, 4, Vec(0, 0, 0), Vec(1, 0, 0)).intersect(box(-10, 10, -80, 0, -80, 80)); return fuse(one(t), rod(4, (0, -.05, UH), (0, 1, 0), y1), rod(4, (0, -.05, -UH), (0, 1, 0), y1))
for k_, x_ in enumerate(UBX):
    for j_, z_ in enumerate((UH, -UH)): q_ = VANE * T(x_, VY + VT + (AT_ if x_ in VAX else 0), z_) * YP; fast("washer", 8, 0, q_, f"u_washer_{k_ + 1}_{j_ + 1}", "tail", 12); fast("nut", 8, 0, q_ * T(z=1.6), f"u_nut_{k_ + 1}_{j_ + 1}", "tail", 12)
for k_, x_ in enumerate(VAX):
    for j_, z_ in enumerate(RIV): bolted(5, 16, VANE * T(x_, VY, z_) * YP * RX(180), VT + AT_, f"vane_screw_{k_ + 1}_{j_ + 1}", "tail", 12)

part("ballast_disc", "Ballast disc for the tail, 70 x 6 mm", "laser", "steel", "Up to six discs with one M8 bolt at the end of the boom. They set the wind speed at which the tail turns the rotor out of the wind.", role="option", qty=6)(lambda: ring(35, 4.25, 0, 6))
