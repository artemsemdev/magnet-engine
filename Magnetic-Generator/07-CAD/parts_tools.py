"""Printed assembly tools."""
from parts_elec import *
TX = dict(module="tool")
@part("drill_jig", "Drill jig for ready-made steel discs", "printed", "PETG", "Fallback when the discs are not laser cut: sits on the disc, centered by the 20 mm bore and the rim, and guides a 3 mm pilot drill for every hole.", role="tool", qty=1, extra=TX, prnt=PR("Top face on the bed, plug and rim up", 5, 60, notes="Clear the 3.2 mm guide holes with the pilot drill"))
def drill_jig():
    t = L("tools.jig_t"); r = R["disc_od"] / 2 + .4; s = fuse(cyl(r + 5.6, 0, t), ring(r + 5.6, r, t - 1, t + 3.5), cyl(R["disc_bore"] / 2 - .1, t - 1, t + 3.5)); win = one(ring(82, 56, -1, t + 1).cut(*[rot(box(50, 90, -7, 7, -2, t + 2), 60 * i + 30) for i in range(6)]))
    d = L("tools.jig_drill") / 2; s = cut(s, win, *[cyl(d, -1, 20, *pol(rr, -a)) for _, rr, a, _ in disc_holes()], cyl(1.5, -1, 20))
    return cut(s, *text("TOP", 9, .6, 0, 91, 0, 0, below=True), *text("INDEX", 4.2, .6, *pol(47, -33), 0, -33 + 90, below=True))
@part("magnet_template", "Magnet placement template", "printed", "PETG", "Ring with 16 through holes, screwed to the disc: the magnets are glued to the steel one at a time through it. Letters show the pole that must point up. The same side is up for both discs.", role="tool", qty=1, extra=TX, prnt=PR("Flat on bed, letters up", 4, 60, notes="Holes +0.40 mm; remove before the glue has fully cured"))
def magnet_template():
    t = L("tools.template_t"); s = cut(ring(R["cage_od"] / 2, R["cage_id"] / 2, 0, t), *[cyl(M["diameter"] / 2 + .2, -1, t + 1, *pol(M["center_radius"], a)) for a in MAGS], *holes(R["cage_screw_radius"], CAGE_SCR, c3, -1, t + 1))
    return cut(s, *[x for k, a in enumerate(MAGS) for x in text(pole("lower", k), 6, .6, *pol(95.4, a), t, a - 90)], *text("THIS SIDE UP", 3.6, .6, 0, 62.3, t))
@part("magnet_pusher", "Magnet insertion pusher", "printed", "PETG", "Holds one magnet by a sunk M4 steel screw and guides it down the template hole; tilt it off when the magnet sits on the steel. Keeps fingers out of the gap.", role="tool", qty=1, extra=TX, prnt=PR("Knob on the bed", 4, 60, notes="Fit an M4x12 steel screw, head 1.5 mm below the face"))
def magnet_pusher(): return cut(revolve([(0, 0), (20, 0), (22, 3), (22, 11), (10, 20), (9, 24), (9, 72), (M["diameter"] / 2 - .2, 78), (M["diameter"] / 2 - .2, 92), (0, 92)]), cyl(3.9, 86.5, 93), cyl(1.8, 70, 90))
def _former(core):
    o = coil_shape(COIL["leg_width"] + 3).extrude(5).val(); s = fuse(o, coil_shape(0).extrude(5 + COIL["axial_height"]).val()) if core else o; x = M["center_radius"] + 4; r0, r1 = M["center_radius"] - 10, M["center_radius"] + 10
    t = [cyl(3.2, -1, 30, x, 0), rot(box(r1 + .5, 130, -1.5, 1.5, -1, 6), 0), box(30, r0 - .5, -1.5, 1.5, -1, 6), box(M["center_radius"] - 1.5, M["center_radius"] + 1.5, 6.2, 60, -1, 6), box(M["center_radius"] - 1.5, M["center_radius"] + 1.5, -60, -6.2, -1, 6), box(r1 - 4, r1 - 1.5, 7.6, 60, -1, 6)]
    if not core: t.append(coil_shape(.15).extrude(1.0).val())
    return cut(s, *t).moved(T(-M["center_radius"]))
part("coil_former_core", "Coil winding former, core side", "printed", "PETG", f"Winds the keystone coil to its exact hole and height: {WND['turns']} turns of {WND['strands']} parallel strands. Four slots take the tying threads; clamp with an M6 bolt.", role="tool", qty=1, extra=TX, prnt=PR("Cheek on the bed", 5, 100, "solid", notes="Wax or tape the faces; break the core edges"))(lambda: _former(True))
part("coil_former_cheek", "Coil winding former, loose cheek", "printed", "PETG", "Second cheek of the winding former.", role="tool", qty=1, extra=TX, prnt=PR("Outer face on the bed", 5, 100, "solid"), print_loc=RX(180))(lambda: _former(False))
@part("gap_gauge", "Air-gap gauge", "printed", "PETG", "Four tongues of 1.0, 1.2, 1.4 and 1.6 mm check the running clearance of the UPPER cage: lay the gauge on the stator rim from outside, before the upper window ring is fitted, one tongue pointing to the shaft. The lower gap is measured with a straightedge before the stator goes on.", role="tool", qty=1, extra=TX, prnt=PR("Flat on bed", 3, 100, "solid", notes="Measure every tongue with a caliper before use"))
def gap_gauge():
    g = L("tools.gauge"); n = len(g); s = fuse(cyl(16, 0, 3), *[box(8, 66, -6, 6, 0, t).moved(RZ(360 / n * i)) for i, t in enumerate(g)]); return cut(s, cyl(3, -1, 4), *[x.moved(RZ(360 / n * i) * T(12, 0, 0)) for i, t in enumerate(g) for x in text(f"{t:g}", 4.5, .6, 0, 0, 3, -90)])
