"""Wheel hub, blade plates, spars, stator plate. Part frame: z = rotor axis toward the wind, angle 0 = up."""
from parts_generator import *
import parts_blade as B
hb = lambda k: S("hub." + k); bh = lambda k: S("blade_hub." + k)
def src(*k): import windlib; return dict(sources=[q for x in k for q in ([x] if "." in x else [f"{x}.{n}" for n, v in windlib._S[x].items() if isinstance(v, dict)])])
# ------------------------------------------------------------ fasteners: head on z > 0, shank toward -z; nuts and washers stand on z = 0
AF = {4: (7, 2.8, 5), 16: (24, 10, 16), 5: (8, 3.5, 5), 8: (13, 5.3, 8), 10: (16, 6.4, 10), 12: (18, 7.5, 12), 20: (30, 12.5, 20)}; WA = {4: (9, .8), 16: (30, 3), 5: (10, 1), 8: (16, 1.6), 10: (20, 2), 12: (24, 2.5), 20: (34, 2)}; FAST = {}
def fast(kind, d, l, loc, name, group, step): FAST.setdefault((kind, d, l), []).append(I(name, loc, group, step))
def bolted(d, l, loc, grip, name, group, step, thin=0.0, nut=True, head_washer=True):
    """Bolt with washers and lock nut. loc: z = 0 on the surface under the head washer, z up to the head; grip = thickness of all clamped parts."""
    t = WA[d][1]; h = t if head_washer else 0.0; fast("bolt", d, l, loc * T(z=h), name, group, step)
    if h: fast("washer", d, 0, loc, name + "_washer_a", group, step)
    if nut: fast("washer", d, 0, loc * T(z=-grip) * RX(180), name + "_washer_b", group, step); fast("nut", d, 0, loc * T(z=-grip - t) * RX(180), name + "_nut", group, step)
def reg_fast():
    for (k, d, l), inst in sorted(FAST.items(), key=str):
        w, t = WA[d]; af, hh, nh = AF[d]; f = {"bolt": lambda d=d, l=l, af=af, hh=hh: fuse(cyl(d / 2, -l, .1), hexa(af, 0, hh)), "nut": lambda d=d, af=af, nh=nh: cut(hexa(af, 0, nh), cyl(d / 2, -1, nh + 1)), "thin": lambda d=d, af=af: cut(hexa(af, 0, d / 2), cyl(d / 2, -1, d)), "washer": lambda d=d, w=w, t=t: ring(w / 2, d / 2 + .3, 0, t)}[k]
        nm = {"bolt": (f"bolt_m{d}x{l:g}", f"Bolt M{d} x {l:g}, class 8.8, galvanized"), "nut": (f"nut_m{d}", f"Lock nut M{d}, galvanized"), "thin": (f"nut_m{d}_thin", f"Thin nut M{d}, stainless, with thread lock"), "washer": (f"washer_m{d}", f"Washer M{d}, galvanized")}[k]; part(nm[0], nm[1], "fastener", "stainless steel" if k == "thin" else "steel", "Drawn without thread.", inst=inst)(f)
# ------------------------------------------------------------ wheel hub
XF = hb("flange_x"); RB = S("layout.rotor_plane_x"); assert abs(XG - XF - DT - MH - G["running_gap_each_side"] - Z_ST) < .01, "stator position does not match hub flange, disc and magnets"; SQ, SW, SR0, SR1 = bh("sleeve"); AB, ABL, AB0, AB1 = bh("block"); PT = bh("plate_t"); XP1, XP2 = RB - SQ / 2 - PT, RB + SQ / 2
@part("wheel_hub", "Trailer wheel hub 4 x 100, turning part", "bought", "steel", "Ready-made hub with two taper roller bearings and seal, 750 kg axle class. Drawn as one simple body: measure the real one before you order the plates.", inst=[I("wheel_hub", ONAX(XF), "rotor", 1)], **src("hub"))
def wheel_hub():
    t = hb("flange_t"); s = fuse(cyl(hb("flange_od") / 2, -t, 0), cyl(hb("barrel_od") / 2, hb("barrel_x") - XF, -t + 1), cyl(hb("spigot_d") / 2, -1, DT), cyl(hb("cap_d") / 2, DT - 1, hb("cap_x") - XF)); return cut(s, *holes(hb("stud_r"), STUDS, 12, -t - 1, 1))
@part("stub_axle", "Stub axle, square bar 40 x 40", "bought", "steel", "Belongs to the hub, does not turn. Clamped to the frame.", inst=[I("stub_axle", HEAD, "head", 1)], **src("hub.bar", "hub.bar_x"))
def stub_axle(): a, (x0, x1) = hb("bar") / 2, hb("bar_x"); return fuse(box(x0, x1, -a, a, -a, a), rod(17, (x1 - 1, 0, 0), (1, 0, 0), hb("barrel_x") - x1 + .9))
@part("hub_stud", f"Threaded rod M12 x 1.5 x {hb('stud_len'):g}, class 8.8", "bought", "steel", "Screwed into the hub flange with thread lock. Four of them carry both discs and the blades.", inst=[I(f"hub_stud_{k + 1}", ONAX(XF) * T(*pol(hb("stud_r"), a), -hb("flange_t")), "rotor", 2) for k, a in enumerate(STUDS)], **src("hub.stud_len", "hub.stud_r"))
def hub_stud(): return cyl(6, 0, hb("stud_len"))
for k_, a_ in enumerate(STUDS):
    c_ = lambda x, f=False: ONAX(x) * T(*pol(hb("stud_r"), a_)) * (RX(180) if f else RZ(a_))
    fast("nut12f", 12, 0, c_(XG - Z_DI), f"nut_rear_disc_{k_ + 1}", "rotor", 2); fast("washer", 12, 0, c_(XG + Z_DO), f"washer_front_disc_{k_ + 1}", "rotor", 7); fast("nut12f", 12, 0, c_(XG + Z_DO + 2.5), f"nut_front_disc_{k_ + 1}", "rotor", 7)
    fast("washer", 12, 0, c_(XP2 + PT), f"washer_blades_{k_ + 1}", "rotor", 10); fast("nut12f", 12, 0, c_(XP2 + PT + 2.5), f"nut_blades_{k_ + 1}", "rotor", 10); fast("nut12f", 12, 0, c_(XP2 + PT + 12.5), f"locknut_blades_{k_ + 1}", "rotor", 10)
part("nut_m12x1p5", "Nut M12 x 1.5, 10 mm high", "fastener", "steel", "Fine thread like the hub studs. The last one on each stud is a lock nut.", inst=[x for v in [FAST.pop(("nut12f", 12, 0))] for x in v])(lambda: cut(hexa(18, 0, NUT12), cyl(6, -1, 11)))
# ------------------------------------------------------------ blade hub
@part("blade_plate", "Blade plate, three arms", "laser", "steel", "Two equal plates clamp the square sleeves of the blades between them.", inst=[I("blade_plate_rear", ONAX(XP1), "rotor", 8), I("blade_plate_front", ONAX(XP2), "rotor", 10)], **src("blade_hub", "hub.stud_r"))
def blade_plate():
    w, r = bh("arm_w"), bh("arm_r"); s = fuse(cyl(bh("core_r"), 0, PT), *[rbox(r + 30, w, 10, 0, PT, (r - 30) / 2, 0).moved(RZ(a)) for a in BL]); return cut(s, cyl(bh("bore") / 2, -1, 9), *holes(hb("stud_r"), STUDS, bh("stud_hole"), -1, 9), *[cyl(bh("bolt_hole") / 2, -1, 9, x, y).moved(RZ(a)) for a in BL for x, y in bh("bolts")], *[cyl(bh("sleeve_hole") / 2, -1, 9, x, y).moved(RZ(a)) for a in BL for x, y in bh("sleeve_bolts")], *[cyl(2.1, -1, 9, L("dome.screw_r"), 0).moved(RZ(a)) for a in BL])
for j_, a_ in enumerate(BL):
    for n_, (x_, y_) in enumerate(bh("bolts")): bolted(10, 65, ONAX(XP1) * RZ(a_) * T(x_, y_) * RX(180), SQ + 2 * PT, f"blade_bolt_{j_ + 1}_{n_ + 1}", "rotor", 10)
    for n_, (x_, y_) in enumerate(bh("sleeve_bolts")): bolted(8, 60, ONAX(XP1) * RZ(a_) * T(x_, y_) * RX(180), SQ + 2 * PT, f"sleeve_bolt_{j_ + 1}_{n_ + 1}", "rotor", 10)
@part("blade_socket", f"Square sleeve {SQ:g} x {SQ:g} x {SW:g} for the blade root", "bought", "steel", "Square steel tube, cut to length, weld seam inside filed flat. The spar is glued into it.", inst=[I(f"blade_{j + 1}_socket", BLADE(q), "rotor", 9, blade=j + 1) for j, q in enumerate(BL)], **src("blade_hub.sleeve"))
def blade_socket(): return cut(rbox(SQ, SQ, 3, SR0, SR1), rbox(SQ - 2 * SW, SQ - 2 * SW, 1.2, SR0 - 1, SR1 + 1))
@part("anchor_block", f"Anchor block {AB:g} x {AB:g} x {ABL:g} with thread M16", "bought", "steel", "Holds the blade against flying off: two bolts M10 through both plates and the block, thread M16 along the blade axis for the root stud.", inst=[I(f"blade_{j + 1}_anchor", BLADE(q), "rotor", 9, blade=j + 1) for j, q in enumerate(BL)], **src("blade_hub.block", "blade_hub.bolts"))
def anchor_block(): return cut(box(-AB / 2, AB / 2, -ABL / 2, ABL / 2, AB0, AB1), cyl(S("spar.root_stud")[0] / 2, AB0 - 1, AB1 + 1), *[rod(bh("bolt_hole") / 2, (-20, y, x), (1, 0, 0), 40) for x, y in bh("bolts")])
@part("plate_sleeve", "Sleeve between the blade plates", "bought", "steel", "On the hub studs, as long as the square sleeve is thick.", inst=[I(f"plate_sleeve_{k + 1}", ONAX(XP1 + PT) * T(*pol(hb("stud_r"), a)), "rotor", 9) for k, a in enumerate(STUDS)], **src("hub.spacer_od", "hub.spacer_id"))
def plate_sleeve(): return ring(hb("spacer_od") / 2, hb("spacer_id") / 2, 0, SQ)
# ------------------------------------------------------------ spars
TB = S("spar.tubes")
for k_, (od_, id_, a_, b_) in enumerate(TB):
    part(f"spar_{k_ + 1}", f"Carbon tube {od_:g} x {id_:g} mm, {b_ - a_:g} mm long" if id_ else f"Carbon rod {od_:g} mm, {b_ - a_:g} mm long", "bought", "carbon fiber", "Carries the blade. The parts slide into each other with 1 mm of glue gap. No holes in any tube.", inst=[I(f"blade_{j + 1}_spar_{k_ + 1}", BLADE(q), "rotor", 9, blade=j + 1) for j, q in enumerate(BL)], **src("spar.tubes"))(lambda od=od_, id=id_, a=a_, b=b_: ring(od / 2, id / 2, a, b) if id else cyl(od / 2, a, b))
@part("root_stud", "Threaded rod M16 in the blade root, class 8.8", "bought", "steel", "Screwed through the anchor block with thread lock, glued into the carbon tube.", inst=[I(f"blade_{j + 1}_root_stud", BLADE(q), "rotor", 9, blade=j + 1) for j, q in enumerate(BL)], **src("spar.root_stud"))
def root_stud(): d, a, b = S("spar.root_stud"); return cyl(d / 2, a, b)
RI = SQ - 2 * SW - .4; TUB = TB[0][0]
def _ring(outer):
    """Four corner prongs center the round tube in the square sleeve; a thin base closes the glue space."""
    h, b = 14.0, 1.8 if outer else .8; s = cut(rbox(RI, RI, 1.4, 0, h), cyl(TUB / 2 + .15, b, h + 1)); s = cut(s, box(-9.5, 9.5, -20, 20, b, h + 1), box(-20, 20, -9.5, 9.5, b, h + 1)); return cut(fuse(s, rbox(SQ, SQ, 3, 0, b)), cyl(TUB / 2 + .15 if outer else S("spar.root_stud")[0] / 2 + .3, -1, 3))
part("spar_ring_inner", "Centering ring, inner end of the sleeve", "printed", "ASA", "Fills the 1 mm between anchor block and sleeve and keeps the carbon tube in the middle.", inst=[I(f"blade_{j + 1}_ring_inner", BLADE(q) * T(z=SR0 - .8), "rotor", 9, blade=j + 1) for j, q in enumerate(BL)], prnt=PR("Base on the bed", 4, 100, "solid", brim=3), **src("blade_hub.sleeve", "spar.tubes"))(lambda: _ring(False))
part("spar_ring_outer", "Centering ring, outer end of the sleeve", "printed", "ASA", "Closes the sleeve and fills the 2 mm space to the first blade segment.", inst=[I(f"blade_{j + 1}_ring_outer", BLADE(q) * T(z=SR1 + 1.8) * RX(180), "rotor", 9, blade=j + 1) for j, q in enumerate(BL)], prnt=PR("Base on the bed", 4, 100, "solid", brim=3), **src("blade_hub.sleeve", "spar.tubes"))(lambda: _ring(True))
@part("blade_angle_jig", "Blade angle jig", "printed", "PETG", "Slides over the square sleeve and holds the root segment with two 4 mm pins at the right angle while the glue cures. This part decides the angle of all three blades, so use the same jig for all.", role="tool", qty=1, print_loc=RX(180), prnt=PR("Large face on the bed", 4, 50, notes="Square hole +0.3 mm: it must slide without play"), **src("blade_hub.sleeve"))
def blade_angle_jig():
    """Blade frame, moved so that the root face of the blade is z = 0; the collar points to the hub."""
    pn = B.pins(B.R0); d = math.degrees(math.atan2(pn[1][1] - pn[0][1], pn[1][0] - pn[0][0])); m = ((pn[0][0] + pn[1][0]) / 2, (pn[0][1] + pn[1][1]) / 2); w = math.dist(*pn)
    s = fuse(rbox(w + 30, 50, 8, -12, 0).moved(T(*m) * RZ(d)), rbox(SQ + 16, SQ + 16, 5, -45, 0)); return cut(s, rbox(SQ + .3, SQ + .3, 2.6, -46, 1), *[cyl(L("blade.pin_hole") / 2, -13, 1, *p) for p in pn])
# ------------------------------------------------------------ stator plate and studs
XC, CT = S("stator.plate_x"), S("stator.plate_t"); SSR = S("stator.stud_r"); COV = [SH[0] + 30 + 60 * k for k in range(6)]; CSR = S("stator.plate_od") / 2 - L("cover.screw_in"); TLEN = XG - Z_ST - XC - CT
@part("stator_plate", "Stator plate", "laser", "steel", "Carries the stator on six studs. The square hole on the stub axle takes the torque. Steel S235 or aluminum.", inst=[I("stator_plate", ONAX(XC), "head", 3)], **src("stator.plate_t", "stator.plate_od", "stator.bar_hole", "stator.stud_r"))
def stator_plate():
    ro = S("stator.plate_od") / 2; h = S("stator.bar_hole") / 2; ri, rr = L("plate.core_r"), L("plate.ring_r"); w = L("plate.spoke_w") / 2; g = [cut(sector(rr, ri, a - 29.9, a + 29.9, -1, CT + 1), *[box(0, 200, -w, w, -2, CT + 2).moved(RZ(a + q)) for q in (-30, 30)]) for a in COV]; g = [q for x in g for q in x.Solids()]
    return cut(cyl(ro, 0, CT), box(-h, h, -h, h, -1, CT + 1), *g, *holes(SSR, SH, 8.4, -1, CT + 1), *holes(CSR, COV, 5.5, -1, CT + 1), *[cyl(4.5, -1, CT + 1, z, y) for z, y in ANG_P], cyl(L("plate.cable_hole") / 2, -1, CT + 1, *pol(L("stator.exit_r"), SH[CABLE_Q] + L("stator.exit_a"))))
AY, AZ = L("angle.hole"), L("angle.z"); ALEG, AT = S("stator.angle"); ALEN = S("stator.angle_len")                       # two steel angles hold the stator plate on the web of the frame
ANG_P = [(s * AZ + q, -S("frame.web_y")[1] - AY) for s in (1, -1) for q in (-L("angle.pitch") / 2, L("angle.pitch") / 2)]                                                   # part frame: x up, y toward the mast; the angles sit on the side of the axle
@part("stator_tube", f"Distance tube {TLEN:g} mm, stator to stator plate", "bought", "steel", "All six equal within 0.1 mm. Shim washers here set the air gap.", inst=[I(f"stator_tube_{k + 1}", ONAX(XC + CT) * T(*pol(SSR, a)), "head", 4) for k, a in enumerate(SH)], **src("stator.sleeve_od", "stator.sleeve_id"))
def stator_tube(): return ring(S("stator.sleeve_od") / 2, S("stator.sleeve_id") / 2, 0, TLEN)
XS1 = XG + Z_ST
@part("stator_stud", "Threaded rod M8 x 120, stainless", "fastener", "stainless steel", "Six studs carry the stator.", inst=[I(f"stator_stud_{k + 1}", ONAX(XS1 - 120) * T(*pol(SSR, a)), "head", 3) for k, a in enumerate(SH)], **src("stator.stud_r"))
def stator_stud(): return cyl(3.98, 0, 120)
for k_, a_ in enumerate(SH):
    p_ = T(*pol(SSR, a_)); fast("washer", 8, 0, ONAX(XC) * p_ * RX(180), f"stator_washer_a_{k_ + 1}", "head", 3); fast("nut", 8, 0, ONAX(XC - 1.6) * p_ * RX(180), f"stator_nut_a_{k_ + 1}", "head", 3); fast("washer", 8, 0, ONAX(XS1 - ND) * p_, f"stator_washer_b_{k_ + 1}", "head", 4); fast("thin", 8, 0, ONAX(XS1 - ND + 1.6) * p_ * RZ(a_), f"stator_nut_b_{k_ + 1}", "head", 4)
