"""Generator core: rotor, stator, housing, fasteners.  Printed parts are modeled in print orientation (z = 0 on the bed) unless print_loc is given."""
from cadlib import *
c3, c4, c5 = (L("fits.clear_m%d" % i) for i in (3, 4, 5)); i3, i4, i5 = (L("fits.insert_m%d" % i) for i in (3, 4, 5))
UP, DN = 1, -1

# ================================================================ rotor, metal
@part("disc_steel", "Steel rotor disc", "metal", "steel", "Back iron of one rotor; closes the magnetic circuit and carries the attraction between the rotors. Laser cut from disc.dxf; the same cut fits both rotors, only the upper disc gets M6 threads in the jack holes.",
      inst=[I("disc_lower", T(z=-Z_DO), "rotor", (0, 0, -60), rotating=True, step=1), I("disc_upper", T(z=Z_DI), "rotor", (0, 0, 60), rotating=True, step=6)])
def disc_steel():
    s = cut(cyl(R["disc_od"] / 2, 0, R["disc_thickness"]), cyl(R["disc_bore"] / 2, -1, 9), *[cyl(d / 2, -1, 9, *pol(r, a)) for _, r, a, d in disc_holes()])
    return s

def _mags():
    out = []
    for rotor, sg in (("lower", -1), ("upper", 1)):
        for k, a in enumerate(MAGS):
            p = pole(rotor, k); up = (p == "N") == (rotor == "lower")          # north pole points to +z
            z = -Z_DI if rotor == "lower" else Z_MAG
            out.append(I(f"magnet_{rotor}_{k + 1:02d}", at(M["center_radius"], a, z if up else z + M["thickness"], flip=not up), "rotor", (0, 0, sg * 42), rotating=True, step=1 if rotor == "lower" else 6,
                         polarity=p, polarity_note="pole facing the stator", rotor=rotor, position=k, magnetization="+z" if up else "-z"))
    return out
@part("magnet", f"NdFeB magnet D{M['diameter']:g} x {M['thickness']:g}", "magnet", "NdFeB", "Field source. Local +z is the north pole. Sits directly on the steel disc; the printed cage carries the centrifugal force.", mass=M["mass_g"], mass_note="supplier value from design_params.json", inst=_mags())
def magnet(): return cq.Workplane("XY").circle(M["diameter"] / 2).extrude(M["thickness"]).edges().chamfer(0.3).val()

Z20 = int(re.search(r"Z(\d+)", HUB["type"]).group(1)) if re.search(r"Z(\d+)", HUB.get("type", "")) else 0
@part("hub_sprocket", "Flange hub (sprocket 06B-1 Z20 for taper bush 1008)", "metal", "steel", "Clamps the shaft through the taper bush and carries torque by metal only. One sits between the rotor discs, a second one carries the Pelton runner. Four M4 holes are drilled and tapped at home.",
      inst=[I("hub_rotor", T(z=-Z_DI), "rotor", (0, 0, -25), rotating=True, step=1), I("hub_runner", FL(Z_RUN - RUN_T), "hydro", (0, 0, -190), config="hydro", rotating=True, step=10)])
def hub_sprocket():
    fr, ft = HUB["flange_od"] / 2, HUB["flange_t"]
    s = revolve([(0, 0), (fr - 1.2, 0), (fr, 1.2), (fr, ft - 1.2), (fr - 1.2, ft), (0, ft)])
    if Z20:
        pr = 9.525 / 2 / sin(180 / Z20); s = s.cut(*[cyl(3.2, -1, ft + 1, *pol(pr, 360 / Z20 * (i + .5))) for i in range(Z20)])     # 06B: pitch 9.525, roller 6.35
    return cut(fuse(s, cyl(HUB["boss_od"] / 2, 0, HUB["length"])), cyl(HUB["bush_od"] / 2, -1, HUB["length"] + 1), *holes(HUB["bolt_pcd"] / 2, HUBS, 4.0, -1, HUB["tapped_depth"] + 1.7), *holes(L("disc.dowel_hub")[0], L("disc.dowel_hub")[1:], L("disc.dowel_d"), -1, 9))
@part("taper_bush", f"Taper bush {HUB['bush']}, bore {HUB['bore']:g}", "metal", "cast iron", "Slotted cone sleeve; two grub screws pull it into the hub and clamp the shaft without a key. Taper simplified to a cylinder in the model.",
      inst=[I("bush_rotor", T(z=-Z_DI), "rotor", (0, 0, 5), rotating=True, step=1), I("bush_runner", FL(Z_RUN - RUN_T), "hydro", (0, 0, -230), config="hydro", rotating=True, step=10)])
def taper_bush():
    r = HUB["bush_od"] / 2; h = HUB["bush_length"]; g = [cyl(3.1, h - 9, h + 1, *pol(R["access_hole_pcd"] / 2, a)) for a in (0, 180)]
    return cut(cyl(r, 0, h), cyl(HUB["bore"] / 2, -1, h + 1), box(0, 30, -.9, .9, -1, h + 1).moved(RZ(90)), *g)
@part("shaft", f"Precision shaft {SH['diameter']:g} h6", "metal", "steel", "Common shaft of rotor and drive module; runs in two 6201 bearings.", inst=[I("shaft", T(z=SH["z_bottom"]), "core", (0, 0, 0), rotating=True, step=1)])
def shaft(): return cq.Workplane("XY").circle(SH["diameter"] / 2).extrude(SH["z_top"] - SH["z_bottom"]).edges().chamfer(0.8).val()
@part("collar", CO["type"], "metal", "steel", "Spacer between disc and inner bearing ring, pressed in the axial stack; the set screw only holds it during assembly.",
      inst=[I("collar_lower", FL(-Z_DO), "core", (0, 0, -95), rotating=True, step=1), I("collar_upper", T(z=Z_DO), "core", (0, 0, 95), rotating=True, step=7)])
def collar():
    w = CO["width"]; return cut(cq.Workplane("XY").circle(CO["od"] / 2).extrude(w).edges().chamfer(0.5).val(), cyl(CO["bore"] / 2, -1, w + 1), rod(3, (0, 0, w / 2), (1, 0, 0), 20))
@part("ring_shim", "Shim ring 12x18x1", "metal", "steel", "Keeps the collar away from the bearing shield; only the inner ring is loaded.", inst=[I("ring_shim_lower", FL(-Z_DO - CO["width"]), "core", (0, 0, -105), rotating=True, step=1), I("ring_shim_upper", T(z=Z_DO + CO["width"]), "core", (0, 0, 105), rotating=True, step=7)])
def ring_shim(): return ring(RING_SHIM[1] / 2, RING_SHIM[0] / 2, 0, RING_SHIM[2])
@part("sleeve", f"Spacer sleeve {R['spacer_sleeve_od']:g} x {R['spacer_sleeve_len']:g}, bore 5.4", "metal", "brass", "Sets the distance between the discs; carries the magnetic attraction in compression.", inst=[I(f"sleeve_{i + 1}", at(RS, a, -Z_DI), "rotor", (0, 0, 15), rotating=True, step=1) for i, a in enumerate(SPACERS)])
def sleeve(): return ring(R["spacer_sleeve_od"] / 2, 2.7, 0, R["spacer_sleeve_len"])
SHZ = -Z_DI + R["spacer_sleeve_len"]
@part("washer_m5", "Washer M5 DIN 125 (10 x 5.3 x 1.0)", "fastener", "stainless A2", "Four per sleeve as air-gap shims (remove or add to set the gap), one under every M5 lock nut.",
      inst=[I(f"gap_shim_{i + 1}_{j + 1}", at(RS, a, SHZ + j), "rotor", (0, 0, 25 + 3 * j), rotating=True, step=1) for i, a in enumerate(SPACERS) for j in range(len(R["spacer_shim_mm"]))]
      + [I(f"washer_rotor_{i + 1}", at(RS, a, Z_DO), "rotor", (0, 0, 75), rotating=True, step=6) for i, a in enumerate(SPACERS)]
      + [I(f"washer_core_{n}_{i + 1}", at(RT, a, z, flip=f), "core", (0, 0, e), step=8) for n, z, f, e in (("top", Z_PO, False, 165), ("bottom", -Z_PO, True, -120)) for i, a in enumerate(RODS)]
      + [I(f"washer_module_top_{i + 1}", at(RT, a, Z_NE), "core", (0, 0, 215), step=9) for i, a in enumerate(RODS)] + per(("hydro",), *[I(f"washer_module_bottom_{i + 1}", at(RT, a, Z_NH, flip=True), "core", (0, 0, -150), step=9) for i, a in enumerate(RODS)]))
def washer_m5(): return ring(5, 2.65, 0, 1)

# ================================================================ rotor, printed
def _cage(rotor):
    t, d = R["cage_thickness"], L("cage.mark_depth"); sg = 1 if rotor == "upper" else -1; lip = M["lip_thickness"]; rc = M["center_radius"]
    s = ring(R["cage_od"] / 2, R["cage_id"] / 2, 0, t); tools = []
    for a in MAGS: tools += [cyl(M["pocket_diameter"] / 2, lip, t + 1, *pol(rc, a)), cyl(M["lip_inner_diameter"] / 2, -1, lip + 1, *pol(rc, a))]
    ck, sl, dk = 0.2, L("cage.slot"), L("cage.csk_d"); hc = (dk - c3) / 2
    for a in CAGE_SCR:
        w = cq.Workplane("XY", origin=(0, 0, 0)); L0 = RZ(sg * a) * T(R["cage_screw_radius"])
        tools += [w.slot2D(dk + sl, dk).extrude(ck).val().moved(L0), cq.Workplane("XY", origin=(0, 0, ck)).slot2D(dk + sl, dk).workplane(offset=hc).slot2D(c3 + sl, c3).loft(ruled=True).val().moved(L0), w.slot2D(c3 + sl, c3).extrude(t + 1).val().moved(L0)]
    for k, a in enumerate(MAGS):
        q = pole(rotor, k); aa = sg * a; x, y = pol(95.4, aa)
        tools += text(q, 6, d, x, y, t, aa - 90) + text(q, 6, d, x, y, 0, aa - 90, below=True)
    x, y = pol(62.3, 11.25 * sg); tools += text("UP" if rotor == "upper" else "LOW", 3.6, d, x, y, t, 11.25 * sg - 90)
    return cut(s, *tools)
_cp = "Holds 16 magnets in place: the pocket wall takes the centrifugal force, a 0.6 mm lip on the air-gap side stops axial escape. N/S marks (engraved) show the pole that faces the stator."
_cpr = PR("Air-gap face (lip) on the bed; pockets open upward; hoop stress in-plane", 6, 100, "solid", notes="Polycarbonate recommended instead of ASA, both cages from the same spool (05-Simulations/free_running.json). Magnet pockets +0.20 mm; radially slotted screw holes; no press fit on the steel disc; weigh both cages")
part("cage_lower", "Magnet cage, lower rotor", "printed", R["cage_material"], _cp, prnt=_cpr, inst=[I("cage_lower", FL(-Z_LIP), "rotor", (0, 0, -28), rotating=True, step=1)])(lambda: _cage("lower"))
part("cage_upper", "Magnet cage, upper rotor", "printed", R["cage_material"], _cp + " Same body as the lower cage, turned by one pole, so that opposite poles face each other.", prnt=_cpr, inst=[I("cage_upper", T(z=Z_LIP), "rotor", (0, 0, 28), rotating=True, step=6)])(lambda: _cage("upper"))
@part("centering_ring", "Centering ring 12 / 20 x 4", "metal", "brass", "Turned metal ring, bonded into every laser-cut disc bore; centers the disc on the shaft before the dowel holes are drilled and reamed.",
      inst=[I("centering_ring_lower", T(z=-Z_DO), "rotor", (0, 0, -70), rotating=True, step=1), I("centering_ring_upper", T(z=Z_DI), "rotor", (0, 0, 50), rotating=True, step=6)])
def centering_ring(): return ring(R["disc_bore"] / 2 - .01, SH["diameter"] / 2 + .01, 0, R["disc_thickness"])
DH, DD = L("disc.dowel_hub"), L("disc.dowel_disc")
@part("dowel_4x8", "Dowel pin 4 x 8 ISO 2338", "fastener", "steel", "Two pins fix the hub to the lower disc after the holes have been reamed together.", inst=[I(f"dowel_hub_{i + 1}", at(DH[0], a, -Z_DO), "rotor", (0, 0, -92), rotating=True, step=1) for i, a in enumerate(DH[1:])])
def dowel_4x8(): return cq.Workplane("XY").circle(2).extrude(8).edges().chamfer(.4).val()
@part("dowel_4x40", "Dowel pin 4 x 40 ISO 2338", "fastener", "steel", "Two pins, pressed into the lower disc and sliding in the upper one, keep both discs concentric and allow only one position.", inst=[I(f"dowel_disc_{i + 1}", at(DD[0], a, -Z_DO), "rotor", (0, 0, 45), rotating=True, step=1) for i, a in enumerate(DD[1:])])
def dowel_4x40(): return cq.Workplane("XY").circle(2).extrude(40).edges().chamfer(.4).val()
@part("bolt_keeper", "Bolt-head keeper ring", "printed", "PETG", "Hex pockets stop the six M5 heads from turning, so the rotor nuts can be tightened from above. Bonded to the lower disc; outside the clamped joint.", prnt=PR("Flat on bed", 4, 100, "solid", notes="Hex pockets +0.2 mm"), inst=[I("bolt_keeper", FL(-Z_DO), "rotor", (0, 0, -78), rotating=True, step=1)])
def bolt_keeper(): h = L("spacer_bolt.keeper_h"); return cut(ring(RS + 6, RS - 6, 0, h), *[hexa(8.2, -1, h + 1, *pol(RS, a), turn=a + 30) for a in SPACERS])

# ================================================================ stator
def coil_shape(off, kind="arc"):
    r0, r1 = M["center_radius"] - S["coil_hole_radial"] / 2, M["center_radius"] + S["coil_hole_radial"] / 2; w0, w1 = COIL["hole_width_inner_end"] / 2, COIL["hole_width_outer_end"] / 2
    w = cq.Workplane("XY").polyline([(r0, -w0), (r1, -w1), (r1, w1), (r0, w0)]).close()
    return w if off == 0 else w.offset2D(off, kind)
COILS = [360 / S["coils"] * i for i in range(S["coils"])]; PH = "ABC"
WND = P["derived"]["windings"][S["main_winding"]]
@part("coil", f"Stator coil, {WND['turns']} turns x {WND['strands']} strands", "coil", "copper", "Keystone coil without iron core. Four coils in series per phase, three phases in star. The coil body is the same for every winding variant.", mass=WND["mass_copper_kg"] * 1000 / S["coils"], mass_note="copper only, from design_params.json; the solid model is the winding envelope", tol=0.02,
      inst=[I(f"coil_{i + 1:02d}_{PH[i % 3]}", at(0, a, -Z_ST + S["skin"]), "stator", (0, 0, 14), step=5, phase=PH[i % 3], coil_number=i + 1) for i, a in enumerate(COILS)])
def coil(): h = COIL["axial_height"]; return coil_shape(COIL["leg_width"]).extrude(h).val().cut(coil_shape(0).extrude(h).val())
CH = L("stator.channel")
@part("stator_carrier", "Stator carrier", "printed", "ASA", "Holds the 12 coils in epoxy between the magnet rotors, guides the leads in a ring channel and is clamped at its rim between the window rings.", tol=0.02,
      prnt=PR("Closed floor on the bed", 5, 100, "solid", notes="Coil pockets +0.30 mm; check flatness; ASA only if the part stays <= 70 C, otherwise annealed PET-GF"), inst=[I("stator_carrier", T(z=-Z_ST), "stator", (0, 0, 0), step=5)])
def stator_carrier():
    t = S["thickness"]; f = L("fits.coil_pocket") / 2; s = ring(S["od"] / 2, S["id"] / 2, 0, t)
    pocket = coil_shape(COIL["leg_width"] + f).extrude(t).val().cut(coil_shape(-f, "intersection").extrude(t + 1).val()).moved(T(z=S["skin"])); z = t - CH[2]
    tools = [rot(pocket, a) for a in COILS] + [ring(CH[1], CH[0], z, t + 1)] + holes(RT, RODS, c5, -1, t + 1)
    g0, g1, gw = L("stator.lead_groove"); tools += [rot(x, a) for a in COILS for x in (box(g0, g1, -4 - gw / 2, -4 + gw / 2, -1, S["skin"] + .01), box(g1 - 2.8, g1, -4 - gw / 2, -4 + gw / 2, -1, z + .5))]   # inner lead crosses under the winding; closed with tape from below
    tools += [rot(box(100, CH[0] + 1, y - 1.75, y + 1.75, z, t + 1), a) for a in COILS for y in (-4, 4)]                             # start and end lead of every coil
    r = L("stator.conduit_d") / 2; tools += [rot(box(CH[0] + 1, RT, -r, r, z, t + 1), COND_DEG), cyl(r, z, t + 1, *pol(RT, COND_DEG))]  # lead exit into the cable shaft
    s = cut(s, *tools)
    return cut(s, *[x for i, a in enumerate(COILS) for q in [-7.5 if abs(a + 7.5 - COND_DEG) < 6 else 7.5] for x in text(f"{PH[i % 3]}{i // 3 + 1}", 4.2, .4, *pol(116.2, a + q), t, a + q - 90)])

# ================================================================ housing
def _plate(upper):
    sg = 1 if upper else -1; t = HO["plate_thickness"]; zb = Z_B1 - Z_PI - (0 if upper else 0.2); rt = Z_PO + 12.5 - Z_PI; rb = L("bearing.cap_bolt_r"); w = L("end_plate.rib_w") / 2; n = L("end_plate.ribs")
    rib = prism_y([(23, t - 1), (23, zb), (24.4, zb), (24.4, rt), (84, rt), (102, t + 2), (102, t - 1)], -w, w); g = (RS - 6, RS + 6.5); gd = HO["bolt_groove_depth"]
    add = [cyl(HO["boss_od"] / 2, 0, zb)] + [rot(rib, 180 / n + 360 / n * i) for i in range(n)]
    if upper: add.append(ring(g[1] + 2, g[0] - 2, t - 1, t + gd + 1))
    s = fuse(cyl(RO, 0, t), *add); z0 = Z_B0 - Z_PI
    tools = [cyl(L("bearing.shoulder_bore") / 2, -1, z0 + 1), cyl(L("bearing.sleeve_od") / 2 + .1, z0, 40)] + holes(RT, RODS, c5, -1, 40)
    tools += [x for a in HUBS for x in (hexa(5.7, -1, z0 - .4, *pol(rb, a), turn=a), cyl(c3 / 2, -1, 40, *pol(rb, a)))]
    if upper:
        gh = 2.5 + gd + .3; tools += [revolve([(RS - gh - 1, -1), (RS + gh + 1, -1), (RS + .5, gh - .5), (RS - .5, gh - .5)])] + [slot(16, L("end_plate.vent_w"), -1, 40, 58, 360 / L("end_plate.vent_n") * i, 0) for i in range(L("end_plate.vent_n"))]
        tools += [cyl(L("stator.conduit_d") / 2, -1, 40, *pol(RT, COND_DEG))]
    return cut(s, *tools)
_ep = PR("Inner face on the bed, ribs and bearing seat upward", 6, 100, "solid", notes="Solid because of creep; bearing sleeve pocket +0.20 mm, bond the sleeve; M3 nut traps from below")
part("end_plate_lower", "End plate, lower (drive side)", "printed", "ASA", "Closes the core toward the drive module, carries the lower bearing and the weight of the rotor.", prnt=_ep, inst=[I("end_plate_lower", FL(-Z_PI), "core", (0, 0, -110), step=2)])(lambda: _plate(False))
part("end_plate_upper", "End plate, upper (electronics side)", "printed", "ASA", "Closes the core toward the electronics, carries the upper bearing, the cable shaft and the cooling-air inlets.", prnt=_ep, inst=[I("end_plate_upper", T(z=Z_PI), "core", (0, 0, 130), step=8)])(lambda: _plate(True))
@part("bearing_sleeve", "Bearing seat sleeve, tube 35 x 1.5", "metal", "aluminum", "Metal seat for the outer bearing ring; bonded into the printed boss so that heat and creep of the plastic do not loosen the bearing.", inst=[I("bearing_sleeve_lower", FL(-Z_B0), "core", (0, 0, -122), step=2), I("bearing_sleeve_upper", T(z=Z_B0), "core", (0, 0, 142), step=8)])
def bearing_sleeve(): return ring(L("bearing.sleeve_od") / 2, BR["od"] / 2, 0, L("bearing.sleeve_len"))
@part("bearing", f"Deep-groove ball bearing {BR['type']}", "metal", "bearing steel", "Carries shaft, rotor and drive. The lower one is fixed, the upper one slides and is preloaded by the wave washer.", mass=37, mass_note="ESTIMATE: usual catalog value for a 6201, not looked up", extra=dict(note="Hydro version: " + BR["type_lower_hydro"] + " in the lower seat"), inst=[I("bearing_lower", T(z=-Z_B1), "core", (0, 0, -132), step=2), I("bearing_upper", T(z=Z_B0), "core", (0, 0, 152), step=8)])
def bearing():
    a, b, w = BR["bore"] / 2, BR["od"] / 2, BW
    return revolve([(a, 0), (9.1, 0), (9.1, .7), (13.9, .7), (13.9, 0), (b, 0), (b, w), (13.9, w), (13.9, w - .7), (9.1, w - .7), (9.1, w), (a, w)])
@part("wave_washer", "Wave washer for 32 mm bore", "metal", "steel", "Presses the upper outer ring down with about 30 N so that both bearings run without play. Shape simplified; part data UNVERIFIED.", inst=[I("wave_washer", T(z=Z_B1), "core", (0, 0, 165), step=8)])
def wave_washer():
    h, t, n = L("bearing.wave_h"), .35, 72; amp = (h - t) / 2 - .02; f = lambda r, a, up: Vec(r * cos(a), r * sin(a), h / 2 + amp * sin(3 * a) + (t / 2 if up else -t / 2)); F = []
    def quad(a, b, c, d): F.extend([cq.Face.makeFromWires(cq.Wire.makePolygon([a, b, c], close=True)), cq.Face.makeFromWires(cq.Wire.makePolygon([a, c, d], close=True))])
    for i in range(n):
        a, b = 360 / n * i, 360 / n * ((i + 1) % n); q = {(r, x, u): f(r, x, u) for r in (13.9, 15.8) for x in (a, b) for u in (0, 1)}
        quad(q[13.9, a, 1], q[15.8, a, 1], q[15.8, b, 1], q[13.9, b, 1]); quad(q[13.9, a, 0], q[13.9, b, 0], q[15.8, b, 0], q[15.8, a, 0])
        quad(q[15.8, a, 0], q[15.8, b, 0], q[15.8, b, 1], q[15.8, a, 1]); quad(q[13.9, a, 0], q[13.9, a, 1], q[13.9, b, 1], q[13.9, b, 0])
    s = Solid.makeSolid(cq.Shell.makeShell(F)); return s if s.Volume() > 0 else cq.Shape.cast(s.wrapped.Reversed())
def _cap_bolts(z0, z1): return [x for a in HUBS for x in (cyl(c3 / 2, -1, 20, *pol(L("bearing.cap_bolt_r"), a)), cyl(2.9, z0, z1, *pol(L("bearing.cap_bolt_r"), a)), rot(box(L("bearing.cap_bolt_r"), 26, -2.9, 2.9, z0, z1), a))]
@part("bearing_cap_upper", "Bearing cap, upper", "printed", "ASA", "Holds the wave washer on the upper bearing.", prnt=PR("Outer face on the bed", 5, 100, "solid"), print_loc=FL(L("bearing.cap_upper_t")), inst=[I("bearing_cap_upper", T(z=Z_B1), "core", (0, 0, 180), step=8)])
def bearing_cap_upper(): t = L("bearing.cap_upper_t"); return cut(cyl(HO["boss_od"] / 2, 0, t), cyl(16.3, -1, L("bearing.wave_h")), cyl(7, -1, t + 1), *_cap_bolts(t - 2, t + 1))
@part("bearing_cap_lower", "Bearing cap with labyrinth, lower", "printed", "ASA", "Clamps the outer ring of the lower bearing. Its ring groove and the slinger form a non-contact water seal. The bearing can be changed from outside without opening the magnet rotors.", prnt=PR("Bearing side on the bed", 5, 100, "solid"), inst=[I("bearing_cap_lower", FL(-Z_B1), "core", (0, 0, -145), step=2)])
def bearing_cap_lower(): t = L("bearing.cap_lower_t"); return cut(cyl(HO["boss_od"] / 2, 0, t), cone(13.8, 6.8, -.001, t - .1), cyl(6.8, -1, t + 1), ring(16.8, 13, t - 3.3, t + 1), *_cap_bolts(t - 3, t + 1))

WIN = [30 + 60 * i for i in range(HO["window_count"])]; PW, PRAD, SW = L("window.panel_w"), L("window.panel_r"), SHEET + L("window.slot_clear"); HW = Z_PI - Z_ST
@part("window_ring", "Window ring", "printed", "ASA", "Distance ring between stator rim and end plate with six windows; the solid posts carry the tie rods. Two equal parts; the cable shaft is used in the upper one only.", tol=0.02,
      prnt=PR("Stator side on the bed; window slots open upward", 5, 60, notes="Solid modifiers around the tie rods; window slot = sheet + 0.30 mm"), inst=[I("window_ring_lower", FL(-Z_ST), "core", (0, 0, -55), step=3), I("window_ring_upper", T(z=Z_ST), "core", (0, 0, 80), step=7)])
def window_ring():
    s = ring(RO, HO["inner_radius"], 0, HW); tools = holes(RT, RODS, c5, -1, HW + 1); h = PW / 2 + .2
    for a in WIN: tools += [rot(box(PRAD - SW / 2, PRAD + SW / 2, -h, h, 1.5, HW + 1), a), rot(box(95, 130, -h + 4.2, h - 4.2, 4, HW + 1), a)]
    tools += [rot(box(95, 130, y - 1.5, y + 1.5, 4, 16), a) for a in RODS for y in (-10, -16)] + [cyl(L("stator.conduit_d") / 2, -1, HW + 1, *pol(RT, COND_DEG))]
    return cut(s, *tools)
@part("window_panel", f"Window panel, {HO['window_sheet']}", "cover", "polycarbonate", "Flat clear strip; shows the moving magnets and keeps fingers and chips out. Not proven as a burst guard.", inst=[I(f"window_panel_{n}_{i + 1}", RZ(a) * T(PRAD, 0, Z_ST + 1.55) if n == "upper" else FL(-Z_ST - 1.55) * RZ(-a) * T(PRAD), "core", (0, 0, 80 if n == "upper" else -55), step=7 if n == "upper" else 3) for n in ("lower", "upper") for i, a in enumerate(WIN)])
def window_panel(): return box(-SHEET / 2, SHEET / 2, -PW / 2, PW / 2, 0, HW - 1.7)

# ================================================================ fasteners
def shcs(d, L_, k, dk, key): return cut(fuse(cyl(d / 2, 0, L_), cyl(dk / 2, -k, 0)), hexa(key, -k - 1, -k * .45))               # under-head plane at z = 0, thread toward +z
def nut(af, h, d): return cut(hexa(af, 0, h), cyl(d / 2 + .02, -1, h + 1))
@part("tie_rod", f"Tie rod M5 x {ROD_TOP - ROD_BOT:.1f}", "fastener", "stainless A2", "Threaded rod, cut to length; clamps the core on its own and carries the modules at both ends.", inst=per(("hydro",), *[I(f"tie_rod_{i + 1}", at(RT, a, ROD_BOT), "core", (0, 0, 0), step=3) for i, a in enumerate(RODS)]))
def tie_rod(): return cq.Workplane("XY").circle(2.5).extrude(ROD_TOP - ROD_BOT).edges().chamfer(.6).val()
@part("locknut_m5", "Lock nut M5 DIN 985", "fastener", "stainless A2", "Rotor bolts (6), core stack (12) and modules (12).", inst=[I(f"nut_rotor_{i + 1}", at(RS, a, Z_DO + 1, spin=30), "rotor", (0, 0, 85), rotating=True, step=6) for i, a in enumerate(SPACERS)]
      + [I(f"nut_core_{n}_{i + 1}", at(RT, a, z, flip=f), "core", (0, 0, e), step=8) for n, z, f, e in (("top", Z_PO + 1, False, 172), ("bottom", -Z_PO - 1, True, -126)) for i, a in enumerate(RODS)]
      + [I(f"nut_module_top_{i + 1}", at(RT, a, Z_NE + 1), "core", (0, 0, 222), step=9) for i, a in enumerate(RODS)] + per(("hydro",), *[I(f"nut_module_bottom_{i + 1}", at(RT, a, Z_NH - 1, flip=True), "core", (0, 0, -156), step=9) for i, a in enumerate(RODS)]))
def locknut_m5(): return cut(fuse(hexa(8, 0, 3.6), cyl(3.7, 3, 5)), cyl(2.52, -1, 9))
SBL = bolt_len(R["spacer_bolt"])
@part("bolt_m5_hex", f"Hex bolt M5x{SBL} DIN 933", "fastener", "steel", "Clamps the two rotor discs on the sleeves; all magnetic attraction goes through these six bolts and sleeves.", inst=[I(f"bolt_rotor_{i + 1}", at(RS, a, -Z_DO), "rotor", (0, 0, -90), rotating=True, step=1) for i, a in enumerate(SPACERS)])
def bolt_m5_hex(): return fuse(cyl(2.5, 0, SBL), hexa(8, -3.5, 0, turn=30))
HBL = bolt_len(HUB["bolt"])
@part("screw_m4_button", f"Button-head screw M4x{HBL:g} ISO 7380", "fastener", "steel", "Joins the lower disc to the hub flange; carries the generator torque.", inst=[I(f"screw_hub_{i + 1}", at(HUB["bolt_pcd"] / 2, a, -Z_DO), "rotor", (0, 0, -88), rotating=True, step=1) for i, a in enumerate(HUBS)])
def screw_m4_button(): return cut(fuse(cyl(1.98, 0, HBL), cone(2.4, 3.8, -2.2, 0)), hexa(2.5, -3, -.9))
CSL = bolt_len(R["cage_screw"])
@part("screw_m3_csk", f"Countersunk screw M3x{CSL:g} ISO 10642", "fastener", "stainless A2", "Holds the magnet cage on the steel disc.", inst=[I(f"screw_cage_{n}_{i + 1}", at(R["cage_screw_radius"], a, sg * (Z_LIP + .2), flip=sg < 0), "rotor", (0, 0, sg * 12), rotating=True, step=1 if sg < 0 else 6) for n, sg in (("lower", -1), ("upper", 1)) for i, a in enumerate(CAGE_SCR)])
def screw_m3_csk(): return cut(fuse(cyl(1.5, 0, CSL), cone(3.0, 1.5, 0, 1.5)), hexa(2, -1, 1.0))
def _capn(): return [("lower", -1), ("upper", 1)]
@part("nut_m3", "Nut M3 DIN 934", "fastener", "stainless A2", "Cage screws (with thread locker, 16) and trapped nuts of the bearing caps (8).", inst=[I(f"nut_cage_{n}_{i + 1}", at(R["cage_screw_radius"], a, sg * Z_DO, flip=sg < 0), "rotor", (0, 0, sg * 70), rotating=True, step=1 if sg < 0 else 6) for n, sg in _capn() for i, a in enumerate(CAGE_SCR)]
      + [I(f"nut_cap_{n}_{i + 1}", at(L("bearing.cap_bolt_r"), a, sg * (Z_B0 - .4), flip=sg > 0), "core", (0, 0, sg * 100), step=2 if sg < 0 else 8) for n, sg in _capn() for i, a in enumerate(HUBS)])
def nut_m3(): return nut(5.5, 2.4, 3)
@part("screw_m3x16", "Socket screw M3x16 DIN 912", "fastener", "stainless A2", "Bearing caps, through the boss into trapped nuts, so the printed layers are compressed.", inst=[I(f"screw_cap_{n}_{i + 1}", at(L("bearing.cap_bolt_r"), a, sg * (Z_B1 + 3), flip=sg > 0), "core", (0, 0, sg * 190), step=2 if sg < 0 else 8) for n, sg in _capn() for i, a in enumerate(HUBS)])
def screw_m3x16(): return shcs(3, 16, 3, 5.5, 2.5)
@part("jack_screw", "Jack screw M6x80, full thread", "fastener", "steel", "Assembly tool: three screws in the tapped holes of the upper disc lower it against the magnetic attraction. Start with 50 mm of screw below the disc. Removed afterwards.", role="tool", qty=3)
def jack_screw(): return fuse(cyl(3, 0, 80), hexa(10, -4, 0))
@part("index_pin", f"Index pin {L('tools.index_pin')[0]:g} x {L('tools.index_pin')[1]:g}, not magnetic", "metal", "aluminum", "Assembly tool: goes through the index holes of both discs while the upper disc is lowered. Aluminum or brass, never steel.", role="tool", qty=1)
def index_pin(): d, l = L("tools.index_pin"); return cq.Workplane("XY").circle(d / 2 - .05).extrude(l).edges().chamfer(.5).val()
