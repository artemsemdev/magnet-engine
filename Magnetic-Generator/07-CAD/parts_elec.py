"""Cover on top of the core: a cap with a lid.  The coil leads are joined to the generator cable in it; all electronics sit in the connection box (06-Electronics/anker)."""
from parts_hydro import *
EW, ECOL, FY, VENTS, GZ, GH = (L("electronics." + k) for k in ("wall", "columns_deg", "front_y", "vents", "gland_z", "gland_holes")); ZL = Z_ET - 3
@part("electronics_cap", "Electronics cap", "printed", "ASA", "Covers the upper end plate and the joint between the coil leads and the generator cable. Tie-rod nuts sit in niches reached from outside; vents feed the cooling-air inlets of the core.", tol=0.02,
      prnt=PR("Core side on the bed", 5, 25, notes="Solid modifiers at inserts and tie rods"), inst=[I("electronics_cap", T(z=Z_PO), "electronics", (0, 0, 205), step=9)])
def electronics_cap():
    z0, w = Z_PO, 9.0; zr = Z_NE + 12.5; add = [ring(RO, GI, z0, z0 + 5)] + [rot(x, a) for a in RODS for x in niche(w + 2.4, z0, zr + 1, RO + 9, 1)]
    for a in ECOL: add += [cyl(5.6, z0, ZL, *pol(110.5, a)), rot(box(110.5, 118, -5.6, 5.6, z0, ZL), a)]
    s = fuse(ring(RO, RO - EW, z0, ZL), *add).intersect(cyl(RO, z0, ZL)); s = one(s.intersect(box(-130, 130, FY, 130, z0, ZL))); s = fuse(s, box(-60, 60, FY, FY + 3, z0, ZL).intersect(cyl(RO - .5, z0, ZL)))
    t = [rot(x, a) for a in RODS for x in niche(w, Z_NE, zr, 160, 1)] + [cyl(5.75, z0 - 1, z0 + LUG_N, *pol(RT, a)) for a in RODS] + holes(RT, RODS, c5, z0 - 1, zr) + [cyl(L("stator.conduit_d") / 2 + .5, z0 - 1, z0 + 6, *pol(RT, COND_DEG))]
    t += [cyl(i4[0] / 2, ZL - i4[1], ZL + 1, *pol(110.5, a)) for a in ECOL] + [rot(box(112, 130, -1.25, 1.25, z0 + z, z0 + z + h), a + d) for a in ECOL if a != 90 for d in (-16, -12, -8, 8, 12, 16) for z, h in VENTS]
    return cut(s, *t, *[rot(rod(g / 2, (100, 0, z0 + GZ), (1, 0, 0), 40), 90 + d) for d, g in zip((-14, 14), GH)]).moved(T(z=z0).inverse)
@part("electronics_lid", "Electronics lid", "printed", "ASA", "Closes the cap with five M4x8 screws.", prnt=PR("Outer face on the bed", 4, 40), inst=[I("electronics_lid", FL(Z_ET), "electronics", (0, 0, 260), step=11)])
def electronics_lid(): return cut(one(cyl(RO, 0, 3).intersect(box(-130, 130, -130, -FY, -1, 4))), *[cyl(c4 / 2, -1, 9, *pol(110.5, -a)) for a in ECOL], *text("MG-40", 15, .4, 0, 0, 0, 0, below=True))
REG["insert_m4"].inst += [I(f"insert_lid_{i + 1}", at(110.5, a, ZL - 8.1), "electronics", (0, 0, 205), step=0) for i, a in enumerate(ECOL)]
REG["screw_m4_button"].inst += [I(f"screw_lid_{i + 1}", at(110.5, a, Z_ET, flip=True), "electronics", (0, 0, 275), step=11) for i, a in enumerate(ECOL)]
REG["screw_m4_button"].purpose = "Joins the lower disc to the hub flange and carries the generator torque (4); closes the electronics lid (5)."
