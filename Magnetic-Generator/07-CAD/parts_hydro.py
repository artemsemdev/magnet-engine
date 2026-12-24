"""Water drive: Pelton runner, casing, nozzles, seal, feet.  Bodies are written in assembly coordinates and moved into their print frame."""
from parts_core import *
GI = L("hydro.flange_inner_r")
PSI = L("hydro.nozzle_turn_deg"); RP = HY["runner_pitch_diameter"] / 2; NB = HY["buckets"]; YF = L("hydro.bucket_face"); BB = L("hydro.bucket_bolt_r"); FT = L("hydro.foot_t") / 2; PT = L("hydro.runner_plate_t")
YT, YI, YP, YO = (L("hydro." + k) for k in ("tip_y", "body_inner_y", "port_y", "body_outer_y")); FEET = L("hydro.feet_deg"); IW, IH, IA = L("hydro.inspection"); FL_S, FB = L("hydro.flange"); GR = (43.8, 49.2, FT - .35 + 0)
def prism_x(pts_yz, x0, x1):
    f = cq.Face.makeFromWires(cq.Wire.makePolygon([Vec(x0, y, z) for y, z in pts_yz], close=True)); return Solid.extrudeLinear(f, Vec(x1 - x0, 0, 0))
def niche(w, z0, z1, x1, sg):
    """Pocket around a tie rod, open to the outside, from z0 to z1, closed by a 45 deg roof (prints without supports). sg = direction of z."""
    a, b = min(z0, z1), max(z0, z1); e = z1 + sg * (w - .05)
    c = Solid.makeCone(w, .05, w - .05, Vec(RT, 0, z1), Vec(0, 0, sg)); return [cyl(w, a, b, RT, 0), box(RT, x1, -w, w, a, b), c, prism_x([(-w, z1), (w, z1), (.05, e), (-.05, e)], RT, x1)]
@part("hydro_casing", "Hydro casing", "printed", "ASA", "Catches the spray around the Pelton runner, holds two tangential nozzles and three feet; the water leaves through the open bottom. Tie-rod nuts sit in dry niches that are reached from outside.", tol=0.02,
      prnt=PR("Core side on the bed", 5, 25, notes="Solid modifiers at inserts and tie rods; seal the flange with silicone"), inst=[I("hydro_casing", FL(Z_HT), "hydro", (0, 0, -170), config="hydro", step=9)])
def hydro_casing():
    zt, zb = Z_HT, Z_HB; ri = RO - L("hydro.wall"); w = 9.0; zr = Z_NH - 12.5
    shell = [ring(RO, ri, zb, zt), ring(RO, GI, zt - 5, zt)]; hs = [rot(x, a) for a in RODS for x in niche(w + 2.4, zt, zr - 1, RO + 9, -1)]
    cols = [x for a in FEET for x in (cyl(7.5, zb, zt - 1, *pol(108, a)), rot(box(108, 118, -7.5, 7.5, zb, zt - 1), a))]; cols = [c.cut(cyl(102.6, -200, 0)) for c in cols]   # clear of the end-plate ribs (r 102)
    pb = box(RP - FL_S / 2, RP + FL_S / 2, 60, YP, Z_RUN - 25, zt).cut(cyl(112, -200, 0)); ports = [pb.moved(RZ(PSI + 180 * n)) for n in (0, 1)]
    pad = rot(box(100, RO - 1, -37, 37, zb, zt).cut(cyl(111, -200, 0)), IA)
    body = fuse(shell[0], shell[1], *hs, *cols).intersect(cyl(RO, zb, zt)); body = fuse(body, *ports, pad); zc = Z_RUN - 5
    tools = [rot(x, a) for a in RODS for x in niche(w, Z_NH, zr, 160, -1)] + [cyl(5.75, zt - LUG_N, zt + 1, *pol(RT, a)) for a in RODS] + holes(RT, RODS, c5, zr, zt + 1) + [cyl(i5[0] / 2, zb - 1, zb + i5[1], *pol(108, a)) for a in FEET]
    for n in (0, 1): tools += [x.moved(RZ(PSI + 180 * n)) for x in [rod(15.5, (RP, 72, Z_RUN), (0, 1, 0), 60)] + [rod(i4[0] / 2, (RP + u, YP - i4[1], Z_RUN + v), (0, 1, 0), 20) for u in (-FB, FB) for v in (-FB, FB)] + [box(RP - FL_S / 2 - .5, 140, YP, 150, Z_RUN - 25.1, Z_RUN + 25.1)]]
    tools += [rot(prism_x([(-IW / 2, zc + IH / 2), (IW / 2, zc + IH / 2), (IW / 2, zc - IH / 2 + 14), (IW / 2 - 14, zc - IH / 2), (14 - IW / 2, zc - IH / 2), (-IW / 2, zc - IH / 2 + 14)], 90, 140), IA)] + [rot(box(RO - 1, 130, -37.2, 37.2, zc - 26.2, zc + 26.2), IA)] + [x.moved(RZ(IA)) for u in (-32.5, 32.5) for v in (-22, 22) for x in (rod(i3[0] / 2, (RO - 1 - i3[1], u, zc + v), (1, 0, 0), 20), rod(1.6, (RO - 9.5, u, zc + v), (1, 0, 0), 20))]
    return cut(body, *tools).moved(FL(zt).inverse)
@part("inspection_window", f"Inspection window 74 x 52, {HO['window_sheet']}", "cover", "polycarbonate", "Shows the runner; removed for cleaning.", inst=[I("inspection_window", RZ(IA) * T(RO - 1, 0, Z_RUN - 5), "hydro", (0, -60, -170), config="hydro", step=10)])
def inspection_window(): return cut(box(0, SHEET, -37, 37, -26, 26), *[rod(c3 / 2, (-1, u, v), (1, 0, 0), 9) for u in (-32.5, 32.5) for v in (-22, 22)])
@part("foot", "Foot", "printed", "ASA", "Lifts the open casing bottom 60 mm above the ground so that the water can run off.", prnt=PR("On its side, load in the layer plane", 6, 60), print_loc=RX(90), inst=[I(f"foot_{i + 1}", RZ(a), "hydro", (*pol(30, a), -230), config="hydro", step=10) for i, a in enumerate(FEET)])
def foot():
    z = Z_HB; e = L("hydro.foot_reach"); b = z - HO["feet_height"]
    return cut(prism_y([(98, z), (125, z), (e, b + 6), (e, b), (e - 24, b), (e - 24, b + 4.5), (e - 12, b + 8), (117.5, z - 14), (113, z - 8), (98, z - 8)], -11, 11), cyl(c5 / 2, z - 20, z + 1, 108, 0))
@part("screw_m5x16", "Socket screw M5x16 DIN 912", "fastener", "stainless A2", "Holds the feet.", inst=[I(f"screw_foot_{i + 1}", at(108, a, Z_HB - 9), "hydro", (0, 0, -250), config="hydro", step=10) for i, a in enumerate(FEET)])
def screw_m5x16(): return shcs(5, 16, 5, 8.5, 4)
for _x in [I(f"washer_foot_{i + 1}", at(108, a, Z_HB - 9), "hydro", (0, 0, -245), config="hydro", step=10) for i, a in enumerate(FEET)]: REG["washer_m5"].inst.append(_x)
@part("insert_m5", "Heat-set insert M5x9.5", "fastener", "brass", "Threads for the feet; loaded in compression.", inst=[I(f"insert_foot_{i + 1}", at(108, a, Z_HB), "hydro", (0, 0, -170), config="hydro", step=0) for i, a in enumerate(FEET)])
def insert_m5(): return ring(i5[0] / 2 - .02, 2.52, 0, 9.5)
# ---------------------------------------------------------------- seal
Z_SL = -Z_B1 - L("bearing.cap_lower_t") - 1.5
@part("slinger", "Slinger with labyrinth ring", "printed", "ASA", "Turns with the shaft, throws off water and closes the labyrinth below the lower bearing without rubbing.", prnt=PR("Lower face on the bed", 5, 100, "solid"), inst=[I("slinger", T(z=Z_SL - 9), "hydro", (0, 0, -120), config="hydro", rotating=True, step=10)])
def slinger(): return cut(fuse(cq.Workplane("XY").circle(L("hydro.slinger_r")).extrude(9).edges("<Z").chamfer(1.5).val(), ring(16, 14, 8.5, 12)), cyl(SH["diameter"] / 2 + .15, -1, 13), ring(7.6, 5, 3.2, 5.8))
@part("oring_12x2", "O-ring 12 x 2", "fastener", "NBR rubber", "Holds the slinger on the shaft and seals the joint; drawn compressed.", inst=[I("oring_slinger", T(z=Z_SL - 9 + 4.5), "hydro", (0, 0, -125), config="hydro", rotating=True, step=10)])
def oring_12x2(): return Solid.makeTorus(6.8, .78)
_sd, _sD, _sp = L("hydro.slinger_spacer"); Z_SP = Z_RUN + RUN_T
@part("slinger_spacer", f"Slinger spacer ring {_sd:g} x {_sD:g} x {Z_SL - 9 - Z_SP - _sp:g}", "printed", "ASA", "Stands on the runner hub and keeps the slinger at its height, so that the labyrinth stays closed even if the O-ring lets go.", prnt=PR("Flat on bed", 5, 100, "solid"), inst=[I("slinger_spacer", T(z=Z_SP), "hydro", (0, 0, -131), config="hydro", rotating=True, step=10)])
def slinger_spacer(): return ring(_sD / 2, _sd / 2, 0, Z_SL - 9 - Z_SP - _sp)
# ---------------------------------------------------------------- runner
def _bolts(r, z0, z1): return [cyl(r, z0, z1, BB, YF - 6).moved(RZ(360 / NB * k)) for k in range(NB)]
@part("runner_plate_upper", "Runner hub, upper half", "printed", "ASA", "Clamps the 18 bucket roots; ring grooves lock them against centrifugal force.", prnt=PR("Outer face on the bed, groove up", 6, 100, "solid"), inst=[I("runner_plate_upper", FL(Z_RUN + RUN_T), "hydro", (0, 0, -142), config="hydro", rotating=True, step=10)])
def runner_plate_upper():
    z = Z_RUN; s = fuse(cyl(64, z + FT, z + RUN_T), cyl(39.4, z - FT, z + FT + 1)); hb = HUB["bolt_pcd"] / 2
    return cut(s, ring(GR[1], GR[0], z, z + FT + 2.65), cyl(SH["diameter"] / 2 + .15, z - 20, z + 20), *_bolts(c4 / 2, z - 20, z + 20), *holes(hb, HUBS, c4, z - 20, z + 20), *holes(hb, HUBS, 9.5, z + RUN_T - 1, z + 20)).moved(FL(z + RUN_T).inverse)
@part("runner_plate_lower", "Runner hub, lower half", "printed", "ASA", "Second half of the bucket clamp; bolted to the metal hub.", prnt=PR("Outer face on the bed, groove up", 6, 100, "solid"), inst=[I("runner_plate_lower", T(z=Z_RUN - RUN_T), "hydro", (0, 0, -178), config="hydro", rotating=True, step=10)])
def runner_plate_lower():
    z = Z_RUN; return cut(cyl(64, z - RUN_T, z - FT), ring(GR[1], GR[0], z - FT - 2.65, z), cyl(SH["diameter"] / 2 + .15, z - 20, z), *_bolts(c4 / 2, z - 20, z), *holes(HUB["bolt_pcd"] / 2, HUBS, c4, z - 20, z)).moved(T(z=z - RUN_T).inverse)
_bpr = PR("Rim plane (front face) on the bed; root tension in-plane", 6, 100, "solid", layer=0.16, notes="Sand the cups, seal with epoxy; weigh and match; first splitter line needs a clean bed")
def _bucket(width, depth, notch):
    W = width / 2; wl = L("hydro.bucket_wall"); up = 1.8; b = depth + up; q = math.sqrt(1 - (up / b) ** 2); a = (W - wl - .4) / 2 / q; zc = .4 + a * q; rt = HY["runner_od"] / 2 - wl; r0 = 67.0; e = 8.0
    def capsule(a, b, e, x0, x1):                                      # ellipsoid ends (e, b, a) and an elliptic cylinder between x0 + e and x1 - e
        n = 10.0; h = (x1 - x0 - 2 * e) * n / e; c = cyl(n, 0, h).fuse(Solid.makeSphere(n, Vec(0, 0, 0), angleDegrees1=-90), Solid.makeSphere(n, Vec(0, 0, h), angleDegrees1=-90)).clean()
        m = cq.Matrix([[0, 0, e / n, x0 + e], [0, b / n, 0, 0], [-a / n, 0, 0, 0]]); return one(c.transformGeometry(m))
    half = box(0, 200, -60, YF, -60, 60); out = capsule(a + wl, b + wl, e + wl, r0 - wl, rt + wl); inn = capsule(a, b, e, r0, rt); yc = YF + up
    f0 = box(40, 70, YF - 12, YF, -FT, FT); ridge = ring(GR[1] - .2, GR[0] + .2, -FT - 2.4, FT + 2.4).intersect(box(40, 55, YF - 12, YF, -9, 9))
    web = prism([(62, YF - 12), (62, YF), (84, YF), (84, YF - 9), (76, YF - 11.5)], -2.2, 2.2); sh = prism_y([(64.6, -FT), (71, -11), (74, -11), (74, 11), (71, 11), (64.6, FT)], YF - 8.5, YF)
    s = fuse(f0, web, sh, ridge, *[out.moved(T(0, yc, sg * zc)).intersect(half) for sg in (-1, 1)])
    s = cut(s, *[inn.moved(T(0, yc, sg * zc)) for sg in (-1, 1)]); nw, nr = notch / 2, L("hydro.notch_r")
    return cut(s, rod(nw, (nr + nw, -40, 0), (0, 1, 0), 80), box(nr + nw, 120, -40, 40, -nw, nw), cyl(c4 / 2, -20, 20, BB, YF - 6))
part("pelton_bucket", "Pelton bucket, standard, 30 mm", "printed", "ASA", "For streams with less water: exchange set for the nozzles of 4.6 to 9.2 mm. Same root, screws and hub plates as the wide bucket. Always change all 18 buckets.", tol=0.02, role="option", qty=NB, extra=dict(config="hydro", module="hydro"), prnt=_bpr, print_loc=RX(-90))(
     lambda: _bucket(HY["bucket_width"], L("hydro.bucket_depth"), L("hydro.notch_w")))
part("pelton_bucket_wide", f"Pelton bucket, wide, {L('hydro.wide_bucket_width'):g} mm", "printed", "ASA", "Splits the jet and turns it back. First choice, for the 10.5 mm nozzles. Printed singly so that a worn or broken bucket can be replaced. 18 pieces, matched by weight.", tol=0.02, prnt=_bpr, print_loc=RX(-90),
     inst=[I(f"bucket_{k + 1:02d}", RZ(360 / NB * k) * T(z=Z_RUN), "hydro", (*pol(45, 360 / NB * k), -160), config="hydro", rotating=True, step=10) for k in range(NB)])(lambda: _bucket(L("hydro.wide_bucket_width"), L("hydro.wide_bucket_depth"), L("hydro.wide_notch_w")))
@part("screw_m4x25", "Socket screw M4x25 DIN 912", "fastener", "stainless A2", "Clamp the bucket roots between the hub halves.", inst=[I(f"screw_bucket_{k + 1}", RZ(360 / NB * k) * T(BB, YF - 6, Z_RUN + RUN_T + .8) * RX(180), "hydro", (0, 0, -130), config="hydro", rotating=True, step=10) for k in range(NB)])
def screw_m4x25(): return shcs(4, 25, 4, 7, 3)
@part("locknut_m4", "Lock nut M4 DIN 985", "fastener", "stainless A2", "Bucket screws.", inst=[I(f"nut_bucket_{k + 1}", RZ(360 / NB * k) * T(BB, YF - 6, Z_RUN - RUN_T - .8) * RX(180), "hydro", (0, 0, -188), config="hydro", rotating=True, step=10) for k in range(NB)])
def locknut_m4(): return cut(fuse(hexa(7, 0, 3.6), cyl(3.2, 3, 5)), cyl(2.02, -1, 9))
@part("screw_m4x20", "Socket screw M4x20 DIN 912", "fastener", "stainless A2", "Runner hub to the metal hub flange.", inst=[I(f"screw_runner_{i + 1}", at(HUB["bolt_pcd"] / 2, a, Z_RUN + RUN_T - .2, flip=True), "hydro", (0, 0, -128), config="hydro", rotating=True, step=10) for i, a in enumerate(HUBS)])
def screw_m4x20(): return shcs(4, 20, 4, 7, 3)
# ---------------------------------------------------------------- nozzles.  Local +z = flow direction
BL = YO - YI; NF = lambda n, z=0: RZ(PSI + 180 * n) * T(RP, YO - z, Z_RUN) * RX(90); FZ = YO - YP; HTH = 14.0; TIN = 12.0
def _dirv(n, d): v = Vec(-d * sin(PSI + 180 * n), d * cos(PSI + 180 * n), 0); return v.toTuple()
def _ex(n, d): x, y, _ = _dirv(n, d); return (x, y, -170)
@part("nozzle_body", "Nozzle body, G3/4 inlet", "printed", "PETG", "Leads the water from a G3/4 hose fitting to the exchangeable nozzle insert; bolted to the casing from outside.", tol=0.02,
      prnt=PR("Inlet on the bed, flow axis vertical", 6, 100, "solid", layer=0.16, notes="PTFE tape on both threads; pressure test with water at 1.5 x working pressure; brass G3/4-G1/2 reducer as metal alternative"), inst=[I(f"nozzle_body_{'AB'[n]}", NF(n), "hydro", _ex(n, 60), config="hydro", step=10) for n in (0, 1)])
def nozzle_body():
    f0 = FZ - 7; sq = cq.Workplane("XY", origin=(0, 0, f0)).rect(FL_S, FL_S).extrude(7).edges("|Z").fillet(4).val(); gus = cone(18, 18 + f0 - 2, 2, f0).intersect(box(-FL_S / 2, FL_S / 2, -FL_S / 2, FL_S / 2, 0, f0))
    s = fuse(cyl(18, 0, f0 + 1), gus, sq, cyl(14.9, FZ - 1, BL)); s = cut(s, *[x for u in (-FB, FB) for v in (-FB, FB) for x in (cyl(c4 / 2, 0, FZ + 1, u, v), cyl(4.4, -1, f0, u, v))])
    g1, h1 = female_tools("G3/4", 16.5); g2, h2 = female_tools("G1/2", HTH); z2 = T(z=BL - HTH)
    s = cut(s, g1, g2.moved(z2).fuse(cyl(9.3, BL - 1, BL + 1)), cone(L("thread.G3/4")[1] / 2 + .2, 8.3, 16.4, 23), cyl(8.3, 22, BL - HTH + 1)); return cut(cut(s, h1), h2.moved(z2))
def _nozzle(d):
    s = male_thread("G1/2", TIN); LN = YI - YT + TIN; hx = TIN + 5; ro = d / 2 + 1.8; land = max(2.0, d / 2)
    s = fuse(s, hexa(22, TIN - .01, hx), cone(10.6, ro, hx - .5, LN)); return cut(s, cyl(7.25, -1, 3), cone(7.25, d / 2, 2.999, LN - land), cyl(d / 2, LN - land - .01, LN + 1))
_pp = L("thread.G1/2")[2]; _spin = 360 * (((BL - TIN) - (BL - HTH)) % _pp) / _pp
for _d in HY["nozzle_diameters"]:
    _use = _d == HY["nozzle_fitted"]
    part(f"nozzle_insert_{str(_d).replace('.', 'p')}", f"Nozzle insert {_d} mm, G1/2", "printed", "PETG", f"Forms the {_d} mm jet. " + ("First choice, with the wide buckets. " if _use else "For another flow, with the standard buckets. ") + "Screws into the nozzle body or into a standard G1/2 female fitting.", tol=0.02, role="product" if _use else "option", qty=2, extra=dict(config="hydro", module="hydro"),
         prnt=PR("Thread end on the bed, tip up", 6, 100, "solid", layer=0.12, notes=f"Ream the outlet to {_d} mm"), inst=[I(f"nozzle_insert_{'AB'[n]}", NF(n, BL - TIN) * RZ(_spin), "hydro", _ex(n, 30), config="hydro", step=10) for n in (0, 1)] if _use else [])(lambda d=_d: _nozzle(d))
@part("screw_m4x16", "Socket screw M4x16 DIN 912", "fastener", "stainless A2", "Nozzle flanges.", inst=[I(f"screw_nozzle_{'AB'[n]}{i + 1}", NF(n, FZ - 7) * T(u, v), "hydro", _ex(n, 85), config="hydro", step=10) for n in (0, 1) for i, (u, v) in enumerate([(FB, FB), (-FB, FB), (-FB, -FB), (FB, -FB)])])
def screw_m4x16(): return shcs(4, 16, 4, 7, 3)
@part("screw_m3x8", "Socket screw M3x8 DIN 912", "fastener", "stainless A2", "Inspection window.", inst=[I(f"screw_window_{i + 1}", RZ(IA) * T(RO - 1 + SHEET, u, Z_RUN - 5 + v) * RY(-90), "hydro", (0, -80, -170), config="hydro", step=10) for i, (u, v) in enumerate([(32.5, 22), (-32.5, 22), (-32.5, -22), (32.5, -22)])])
def screw_m3x8(): return shcs(3, 8, 3, 5.5, 2.5)
@part("insert_m3", "Heat-set insert M3x5.7", "fastener", "brass", "Threads for the inspection window.", inst=[I(f"insert_window_{i + 1}", RZ(IA) * T(RO - 1 - 5.7, u, Z_RUN - 5 + v) * RY(90), "hydro", (0, 0, -170), config="hydro", step=0) for i, (u, v) in enumerate([(32.5, 22), (-32.5, 22), (-32.5, -22), (32.5, -22)])])
def insert_m3(): return ring(i3[0] / 2 - .02, 1.52, 0, 5.7)
@part("washer_m4", "Washer M4 DIN 125 (9 x 4.3 x 0.8)", "fastener", "stainless A2", "Under screw heads and nuts on plastic: runner hub (4) and buckets (36).", inst=[I(f"washer_runner_{i + 1}", at(HUB["bolt_pcd"] / 2, a, Z_RUN + RUN_T - .2, flip=True), "hydro", (0, 0, -135), config="hydro", rotating=True, step=10) for i, a in enumerate(HUBS)]
      + [I(f"washer_bucket_{n}_{k + 1}", RZ(360 / NB * k) * T(BB, YF - 6, Z_RUN + (RUN_T if n == "top" else -RUN_T - .8)), "hydro", (0, 0, -138 if n == "top" else -182), config="hydro", rotating=True, step=10) for n in ("top", "bottom") for k in range(NB)])
def washer_m4(): return ring(4.5, 2.15, 0, .8)
@part("insert_m4", "Heat-set insert M4x8.1", "fastener", "brass", "Nozzle flanges (8) and electronics lid (5).", inst=[I(f"insert_port_{'AB'[n]}{i + 1}", RZ(PSI + 180 * n) * T(RP + x, YP - 8.1, Z_RUN + z) * RX(-90), "hydro", (0, 0, -80), config="hydro", step=0) for n in (0, 1) for i, (x, z) in enumerate([(q * FB, w * FB) for q, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))])])
def insert_m4(): return ring(i4[0] / 2 - .02, 2.02, 0, 8.1)
