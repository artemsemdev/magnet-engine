"""Dimensioned drawings (SVG and PDF) and laser-cutting files (DXF) from the CAD model.  Dimensions come from the parameter files and the solids, nothing is typed in twice."""
import os, sys, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cadlib import *
import parts_core as C
import parts_tools
OUT = os.path.join(HERE, "drawings"); os.makedirs(OUT, exist_ok=True); plt.rcParams.update({"font.size": 7.5, "svg.fonttype": "none", "font.family": "Arial", "hatch.linewidth": .35})
K = "#1a1a1a"; BL = "#1f4e8c"

def hlr(shape):
    """Visible and hidden edges seen from +z, as polylines."""
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
    from OCP.BRepLib import BRepLib
    a = HLRBRep_Algo(); a.Add(shape.wrapped); a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1), gp_Dir(1, 0, 0)))); a.Update(); a.Hide(); h = HLRBRep_HLRToShape(a); r = []
    for q in ((h.VCompound(), h.Rg1LineVCompound(), h.OutLineVCompound()), (h.HCompound(), h.OutLineHCompound())):
        o = []
        for c in q:
            if c is None or c.IsNull(): continue
            BRepLib.BuildCurves3d_s(c)
            for e in cq.Shape.cast(c).Edges(): n = 2 if e.geomType() == "LINE" else max(8, int(e.Length() / 1.2)); o.append(np.array([p.toTuple()[:2] for p in e.positions(np.linspace(0, 1, min(n, 220)))]))
        r.append(o)
    return r
def view(ax, shape, ox=0, oy=0, s=1.0, hidden=True):
    v, h = hlr(shape)
    for p in v: ax.plot(p[:, 0] * s + ox, p[:, 1] * s + oy, color=K, lw=.7)
    if hidden:
        for p in h: ax.plot(p[:, 0] * s + ox, p[:, 1] * s + oy, color="#888", lw=.35, ls=(0, (4, 3)))
_TS = {}
def section(shape, tr=None, tol=.05, key=None):
    """Cut with the plane y = 0; returns closed loops in (x, z)."""
    import trimesh
    if key is None or key not in _TS: v, f = shape.tessellate(tol, .15); _TS[key] = trimesh.Trimesh([p.toTuple() for p in v], f)
    m = _TS[key].copy()
    if tr is not None: m.apply_transform(tr)
    if m.bounds[0][1] > 0 or m.bounds[1][1] < 0: return []
    s = m.section(plane_origin=(0, 1e-4, 0), plane_normal=(0, 1, 0)); return [] if s is None else [np.asarray(d)[:, [0, 2]] for d in s.discrete]
def fill(ax, loops, ox=0, oy=0, s=1.0, fc="white", hatch="////", lw=.6, ec=K, z=2):
    if not loops: return
    V, Cd = [], []
    for l in loops: V += [(x * s + ox, y * s + oy) for x, y in l]; Cd += [Path.MOVETO] + [Path.LINETO] * (len(l) - 2) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(V, Cd), fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z))
def dim(ax, a, b, off, txt, vert=False, fs=7.5):
    """Linear dimension between a and b; off = coordinate of the dimension line."""
    kw = dict(color=BL, lw=.5)
    if vert:
        ax.plot([a[0], off], [a[1], a[1]], **kw); ax.plot([b[0], off], [b[1], b[1]], **kw); small = abs(b[1] - a[1]) < 9; y0, y1 = sorted((a[1], b[1]))
        if small: [ax.annotate("", (off, y), (off, y + d), arrowprops=dict(arrowstyle="-|>", color=BL, lw=.5, mutation_scale=6)) for y, d in ((y0, -6), (y1, 6))]
        else: ax.annotate("", (off, y0), (off, y1), arrowprops=dict(arrowstyle="<|-|>", color=BL, lw=.5, mutation_scale=6, shrinkA=0, shrinkB=0))
        ax.text(off + 1.2 if small else off - 1.2, (y0 + y1) / 2 if not small else y1 + 6.5, txt, rotation=90 if not small else 0, ha="right" if not small else "center", va="center" if not small else "bottom", color=BL, fontsize=fs)
    else:
        ax.plot([a[0], a[0]], [a[1], off], **kw); ax.plot([b[0], b[0]], [b[1], off], **kw); small = abs(b[0] - a[0]) < 12; x0, x1 = sorted((a[0], b[0]))
        if small: [ax.annotate("", (x, off), (x + d, off), arrowprops=dict(arrowstyle="-|>", color=BL, lw=.5, mutation_scale=6)) for x, d in ((x0, -6), (x1, 6))]
        else: ax.annotate("", (x0, off), (x1, off), arrowprops=dict(arrowstyle="<|-|>", color=BL, lw=.5, mutation_scale=6, shrinkA=0, shrinkB=0))
        ax.text((x0 + x1) / 2 if not small else x1 + 7, off + (1 if not small else 0), txt, ha="center" if not small else "left", va="bottom" if not small else "center", color=BL, fontsize=fs)
def lead(ax, p, q, txt, ha="left"): ax.annotate(txt, p, q, ha=ha, va="center", color=BL, fontsize=7.5, arrowprops=dict(arrowstyle="-|>", color=BL, lw=.5, mutation_scale=6), bbox=dict(fc="white", ec="none", pad=.6), zorder=9)
def pcd(ax, r, ox=0, oy=0, s=1.0): t = np.linspace(0, 2 * np.pi, 200); ax.plot(ox + r * s * np.cos(t), oy + r * s * np.sin(t), color="#b05a00", lw=.4, ls=(0, (10, 3, 2, 3)))
def center(ax, r, ox=0, oy=0): [ax.plot(*q, color="#b05a00", lw=.4, ls=(0, (10, 3, 2, 3))) for q in (([ox - r, ox + r], [oy, oy]), ([ox, ox], [oy - r, oy + r]))]
def sheet(title, no, mat, notes=(), scale="1:1", tol="General tolerance ISO 2768-m"):
    f = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([8, 412, 412, 8, 8], [8, 8, 289, 289, 8], color=K, lw=1); ax.plot([262, 262, 412], [8, 40, 40], color=K, lw=1); ax.plot([262, 412], [24, 24], color=K, lw=.5); ax.plot([350, 350], [8, 24], color=K, lw=.5)
    ax.text(265, 32, title, fontsize=11, weight="bold", va="center"); ax.text(265, 19, f"Material: {mat}", va="center"); ax.text(265, 12.5, tol, va="center"); ax.text(353, 19, f"MG-40-{no}   rev. {P['meta']['revision']}   {scale}", va="center"); ax.text(353, 12.5, "mm   A3   [CALC] not tested", va="center")
    for i, n in enumerate(notes): ax.text(265, 46 + 4.6 * (len(notes) - 1 - i), n, va="center", fontsize=7.3)
    return f, ax
def save(f, n): f.savefig(os.path.join(OUT, n + ".pdf")); plt.close(f); print("drawing", n)
def mats(loc): t = loc.wrapped.Transformation(); return np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]])

def disc():
    s = REG["disc_steel"].fn(); r = R["disc_od"] / 2; h = disc_holes(); f, ax = sheet("Rotor disc", "01", "S235, 4 mm, laser cut from disc.dxf (2 pieces, same cut)", ("1  Cut both discs from the same file. This view: side toward the electronics (+z) up.", "2  Deburr both sides; flatness 0.2 mm; zinc-nickel or paint after drilling, not under the magnets.", "3  Bond the centering ring (20 / 12 x 4) into the bore. Put both discs with their rings on the 12 mm shaft,",
        "    clamp them, drill 3.8 and ream 4 H7 through both discs (dowel disc) and through lower disc and hub (dowel hub).", "4  Jack holes: tap M6 in the upper disc only.   5  Index hole: 4 mm pin, not magnetic, 70 mm long.", "6  Balance both rotors bolted together, without the stator, on their own shaft: limit 120 g.mm."))
    ox, oy = 125, 160; view(ax, s, ox, oy); center(ax, r + 6, ox, oy); [pcd(ax, q, ox, oy) for q in (R["cage_screw_radius"], RS, HUB["bolt_pcd"] / 2)]
    dim(ax, (ox - r, oy), (ox + r, oy), oy - r - 14, f"Ø{2 * r:g} ±0.2"); lead(ax, (ox + 7.1, oy + 7.1), (ox + 30, oy + 118), f"Ø{R['disc_bore']:g} +0.1/0"); fill(ax, section(s, mats(RY(90))), 247, oy); dim(ax, (247, oy + r), (247 + 4, oy + r), oy + r + 8, "4")
    seen = {}
    for i, (n, rr, a, d) in enumerate(h): seen.setdefault((n, rr, d), []).append(a)
    ax.text(265, 282, "Hole table (polar, angle from +x counterclockwise, seen from +z)", weight="bold"); y = 275; ax.text(265, y, "ID"); ax.text(275, y, "qty"); ax.text(284, y, "finished"); ax.text(306, y, "DXF cut"); ax.text(322, y, "radius"); ax.text(335, y, "angles")
    for i, ((n, rr, d), aa) in enumerate(seen.items()):
        y -= 6; ID = chr(65 + i); cutd = PILOT if n.startswith("dowel") else d; fin = {"jack M6": "M6 (upper)", "dowel hub": "Ø4 H7", "dowel disc": "Ø4 H7"}.get(n, f"Ø{d:g}"); ax.text(265, y, ID, color=BL, weight="bold"); ax.text(275, y, str(len(aa))); ax.text(284, y, fin); ax.text(306, y, f"Ø{cutd:g}"); ax.text(322, y, f"{rr:g}"); ax.text(335, y, ", ".join(f"{q:g}" for q in aa) + "°   " + n, fontsize=6.4)
        for q in aa: x_, y_ = pol(rr + d / 2 + 2.4, q) if not (ID in "EFG" and q % 90 == 0) else np.add(pol(rr, q), (3.4, 0) if q == 90 else (0, d / 2 + 2.2)); ax.text(ox + x_, oy + y_, ID, color=BL, fontsize=5.5, ha="center", va="center")
    save(f, "01_disc")
PILOT = 3.4
def dxf():
    import ezdxf
    from ezdxf import units
    def w(name, od, hs):
        d = ezdxf.new("R2010", setup=False); d.units = units.MM; d.header["$MEASUREMENT"] = 1; d.header["$INSUNITS"] = 4; d.layers.add("CUT", color=7); m = d.modelspace(); m.add_circle((0, 0), od / 2, dxfattribs={"layer": "CUT"})
        for x, y, q in hs: m.add_circle((x, y), q / 2, dxfattribs={"layer": "CUT"})
        a = d.audit(); assert not a.errors, a.errors
        for i in range(len(hs)):                                           # no two contours may touch
            assert math.hypot(*hs[i][:2]) + hs[i][2] / 2 < od / 2 - 2, (name, hs[i])
            for j in range(i): assert math.dist(hs[i][:2], hs[j][:2]) - hs[i][2] / 2 - hs[j][2] / 2 > 1.5, (name, hs[i], hs[j])
        d.saveas(os.path.join(OUT, name)); b = ezdxf.readfile(os.path.join(OUT, name)); n = len(b.modelspace().query("CIRCLE")); print(name, "contours", n, "units", b.units, "min web ok"); return n
    n = w("disc.dxf", R["disc_od"], [(0, 0, R["disc_bore"])] + [(*pol(r, a), PILOT if n.startswith("dowel") else d) for n, r, a, d in disc_holes()])
    return n
def stator():
    s = REG["stator_carrier"].fn(); t = S["thickness"]; f, ax = sheet("Stator carrier", "02", "ASA, printed solid, closed floor on the bed", ("1  12 coil pockets, coil +0.30 mm; order A B C repeated, marks engraved.", f"2  Inner coil lead runs in the {L('stator.lead_groove')[2]:g} mm slot through the {S['skin']:g} mm floor, strands side by side;", "    close it from below with 0.05 mm polyimide tape before potting.", "3  Pot with post-cured epoxy; no filler above the rim faces.", "4  Held at the rim by the six M5 tie rods: 30 N.m (dead short) = 44 N per rod, 0.8 MPa [CALC].", "5  Coil limit 65 °C: put two NTC beads at the end leads of coils B2 and C2 before potting."), tol="Printed: ±0.2 mm, thickness ±0.1 mm, flatness 0.3 mm")
    ox, oy = 133, 160; view(ax, s, ox, oy, hidden=False); center(ax, 126, ox, oy); pcd(ax, M["center_radius"], ox, oy); pcd(ax, RT, ox, oy); dim(ax, (ox - 120, oy), (ox + 120, oy), 20, f"Ø{S['od']:g}"); lead(ax, (ox + 35.4, oy + 35.4), (ox - 15, oy + 8), f"Ø{S['id']:g}", "right"); lead(ax, (ox + pol(RT, 60)[0], oy + pol(RT, 60)[1]), (ox + 92, oy + 122), f"6 x Ø{C.c5:g} on Ø{2 * RT:g}"); lead(ax, (ox, oy + M["center_radius"]), (ox + 14, oy + 45), f"coil circle r {M['center_radius']:g}")
    q = 1.0; sx, sy = 340, 215; loops = [l for l in section(s) if l[:, 0].min() > 0]; fill(ax, [(l - [85, 0]) * [1.6, 1.6] for l in loops], sx, sy); ax.text(sx, sy + 30, "Section through coil A1 (y = 0), 1.6:1", ha="center"); dim(ax, (sx - 56, sy), (sx - 56, sy + t * 1.6), sx - 62, f"{t:g} ±0.1", True); ax.text(sx, sy - 10, f"floor {S['skin']:g}, wire channel {C.CH[2]:g} deep, r {C.CH[0]:g} to {C.CH[1]:g}", ha="center", color=BL); save(f, "02_stator_carrier")
def cage():
    s = REG["cage_upper"].fn(); t = R["cage_thickness"]; f, ax = sheet("Magnet cage", "03", f"{R['cage_material']}, printed solid, lip side on the bed (2 pieces)", ("1  Upper and lower cage are the same body; only the UP / LOW mark differs.", "2  No press fit on the disc: ASA grows about 0.46 mm more than steel at +40 K.", "3  Letters N / S: pole that faces the stator. Weigh both cages, difference below 1 g.", "4  Polycarbonate recommended. ASA only up to 11 m of static drop (05-Simulations/free_running.json)."), tol="Printed: ±0.2 mm, pockets +0.2/0")
    ox, oy = 125, 160; view(ax, s, ox, oy, hidden=False); center(ax, 106, ox, oy); pcd(ax, M["center_radius"], ox, oy); dim(ax, (ox - 100, oy), (ox + 100, oy), 40, f"Ø{R['cage_od']:g}"); lead(ax, (ox + pol(59, 200)[0], oy + pol(59, 200)[1]), (ox - 10, oy), f"Ø{R['cage_id']:g}", "left")
    a = 22.5 * 3; p = pol(M["center_radius"], a); lead(ax, (ox + p[0] + 9, oy + p[1] + 9), (ox + 75, oy + 112), f"16 x Ø{M['pocket_diameter']:g} +0.2/0, {t - M['lip_thickness']:g} deep; Ø{M['lip_inner_diameter']:g} through; r {M['center_radius']:g}"); p = pol(R["cage_screw_radius"], 11.25); lead(ax, (ox + p[0], oy + p[1]), (ox + 112, oy + 32), f"8 x slot {C.c3:g} x {C.c3 + L('cage.slot'):g} radial,\ncountersunk Ø{L('cage.csk_d'):g}, r {R['cage_screw_radius']:g}")
    sc = 4; loops = [l[(l[:, 0] > 55)] for l in section(s)]; loops = [l for l in section(s) if l[:, 0].min() > 50]; fill(ax, loops, 275 - 59 * sc / 1.6, 215, sc / 1.6 * 1.0); ax.text(330, 245, "Section through a pocket, 2.5:1", ha="center"); k = sc / 1.6; x0 = 275 - 59 * k; dim(ax, (x0 + 100 * k, 215), (x0 + 100 * k, 215 + t * k), x0 + 100 * k + 8, f"{t:g}", True); dim(ax, (x0 + 59 * k, 215), (x0 + 59 * k, 215 + M["lip_thickness"] * k), x0 + 59 * k - 8, f"lip {M['lip_thickness']:g}", True); save(f, "03_magnet_cage")
def plate():
    s = REG["end_plate_upper"].fn(); f, ax = sheet("End plate, upper", "04", "ASA, printed solid, inner face on the bed", ("1  Lower plate (MG-40-04 L): same, without cable shaft, vents and bolt groove; boss 0.2 mm lower.", "2  Bond the aluminum sleeve 35 x 1.5 into the seat; bearing 6201 must slide in by hand.", "3  M3 nuts are trapped from the inner side.", f"4  Bolt groove: at least {HO['bolt_groove_depth']:g} mm deep over the M5 bolt circle, 45° roof (no supports)."), tol="Printed: ±0.2 mm; seat concentric to Ø226 within 0.2 mm")
    ox, oy = 133, 160; view(ax, s, ox, oy, hidden=False); center(ax, 126, ox, oy); pcd(ax, RT, ox, oy); dim(ax, (ox - 120, oy), (ox + 120, oy), 20, f"Ø{HO['od']:g}"); lead(ax, (ox + pol(RT, 60)[0], oy + pol(RT, 60)[1]), (ox + 92, oy + 122), f"6 x Ø{C.c5:g} on Ø{2 * RT:g}"); lead(ax, (ox + pol(RT, COND_DEG)[0], oy + pol(RT, COND_DEG)[1]), (ox - 108, oy + 122), f"Ø{L('stator.conduit_d'):g} cable shaft", "left")
    k = 1.0; x0, y0 = 338, 205; loops = section(s.moved(RZ(-15))); fill(ax, [l * [.55, 1.6] for l in loops], x0, y0); ax.text(x0, y0 + 44, "Section through a rib (width 0.55:1, height 1.6:1)", ha="center"); sb = L("bearing.sleeve_od") / 2 + .1; dim(ax, (x0 - sb * .55, y0 + 29), (x0 + sb * .55, y0 + 29), y0 + 34, f"Ø{2 * sb:g}"); b = L("bearing.shoulder_bore") / 2; dim(ax, (x0 - b * .55, y0), (x0 + b * .55, y0), y0 - 8, f"Ø{b * 2:g}"); dim(ax, (x0 + 66, y0), (x0 + 66, y0 + HO["plate_thickness"] * 1.6), x0 + 69, f"{HO['plate_thickness']:g}", True); dim(ax, (x0 - 14, y0), (x0 - 14, y0 + (Z_B0 - Z_PI) * 1.6), x0 - 70, f"{Z_B0 - Z_PI:g} to bearing face", True)
    save(f, "04_end_plate")
def coil():
    s = REG["coil"].fn(); c = COIL; w = C.WND; f, ax = sheet("Stator coil", "05", "Copper, enameled grade 2, class 180", (f"1  {w['turns']} turns of {w['strands']} parallel strands, {S['wire_d_bare']:g} mm bare / {S['wire_d_insulated']:g} mm insulated.", f"2  Twist the strands one full turn every {S['strand_twist_pitch']:g} mm.",
        f"3  {w['bundle_per_coil_without_leads_m']:g} m of bundle in the coil, cut {w['bundle_per_coil_with_leads_m']:g} m with both leads; mean turn {c['mean_turn_length']:g} mm. Wind a trial coil first.", "4  Wind all 12 coils in the same direction; mark start (inner) and end (outer).", f"5  Coil without leads: {w['phase_resistance_20C_ohm'] / 4 * 1000:.1f} mΩ at 20 °C [CALC]; difference between coils below 3 %."), scale="2.6:1", tol="Outline +0/-0.3 (pocket has +0.3)")
    k = 2.6; rc = M["center_radius"]; ox, oy = 130 - rc * k, 165; view(ax, s, ox, oy, k, False); X = lambda r: ox + r * k; r0, r1 = rc - 10, rc + 10
    dim(ax, (X(c["r_inner"]), oy), (X(c["r_outer"]), oy), oy - 78, f"{c['r_outer'] - c['r_inner']:g}  (r {c['r_inner']:g} to {c['r_outer']:g})"); dim(ax, (X(r0), oy), (X(r1), oy), oy + 70, f"{S['coil_hole_radial']:g}"); w0, w1 = c["hole_width_inner_end"] / 2, c["hole_width_outer_end"] / 2; dim(ax, (X(r0), oy - w0 * k), (X(r0), oy + w0 * k), X(c["r_inner"]) - 10, f"{2 * w0:g}", True); dim(ax, (X(r1), oy - w1 * k), (X(r1), oy + w1 * k), X(c["r_outer"]) + 12, f"{2 * w1:g}", True)
    y = w0 + (w1 - w0) / 2; lead(ax, (X(rc) , oy + (y + c["leg_width"] * .6) * k), (X(rc) + 45, oy + 85), f"leg {c['leg_width']:g} wide, {c['axial_height']:g} high (axial)"); fill(ax, section(s.moved(T(-rc)).moved(RZ(90))), 330, 190, k); ax.text(330, 230, "Section across both legs", ha="center"); dim(ax, (302, 190), (302, 190 + c["axial_height"] * k), 270, f"{c['axial_height']:g}", True); ax.text(265, 90, f"Winding {S['main_winding']}: {w['turns']} x {w['strands']}, for a 60 V solar input", fontsize=11, weight="bold"); save(f, "05_coil")
def shaft():
    s = REG["shaft"].fn(); l = SH["length"]; f, ax = sheet("Shaft with positions", "06", SH["material"], ("1  Buy cut to length, both ends chamfered 0.8. No keyway, no flats, no drilling.", "2  Axial stack per side: disc, collar DIN 705 A 12, shim 12 x 18 x 1, bearing 6201. The stack locates the rotor;", "    the set screws of the collars only hold it during assembly.", "3  Taper bush 1008-12: tighten both screws evenly, then check the gap again, because the bush pulls in axially.", "4  The runner bush stands 2.3 mm over the lower shaft end; 20 of 22.3 mm are clamped. Accepted [CALC]."), scale="1.6:1", tol="Diameter h6, length ±0.3")
    k = 1.6; x0 = 60; y0 = 200; X = lambda z: x0 + (z - SH["z_bottom"]) * k; fill(ax, [np.c_[l_[:, 1], l_[:, 0]] for l_ in section(s)], x0, y0, k, hatch=None); ax.plot([x0 - 8, x0 + l * k + 8], [y0, y0], color="#b05a00", lw=.4, ls=(0, (10, 3, 2, 3))); dim(ax, (x0, y0), (x0 + l * k, y0), y0 + 40, f"{l:g}"); dim(ax, (x0 + l * k, y0 - 6 * k), (x0 + l * k, y0 + 6 * k), x0 + l * k + 16, f"Ø{SH['diameter']:g} h6", True)
    for n, (z0, z1, t) in enumerate([(-Z_B1, -Z_B0, "bearing"), (-Z_B0, -Z_DO, "shim + collar"), (-Z_DO, -Z_DI, "disc"), (-Z_DI, -Z_DI + HUB["length"], "hub, taper bush"), (Z_DI, Z_DO, "disc"), (Z_DO, Z_B0, "collar + shim"), (Z_B0, Z_B1, "bearing")]):
        yy = y0 - 22 - 11 * (n % 2 if n != 3 else 2); ax.plot([X(z0)] * 2, [y0 - 6 * k, yy], color=BL, lw=.35); ax.plot([X(z1)] * 2, [y0 - 6 * k, yy], color=BL, lw=.35); ax.plot([X(z0), X(z1)], [yy, yy], color=BL, lw=1.4); ax.text((X(z0) + X(z1)) / 2, yy - 3.4, f"{t}\n{z0:g} … {z1:g}", ha="center", va="top", fontsize=5.8, color=BL)
    ax.text(X((SH["z_bottom"] - Z_B1) / 2), y0 + 16, "drive module end", ha="center"); ax.plot([X(0)] * 2, [y0 - 14, y0 + 30], color="#c02020", lw=.6, ls="--"); ax.text(X(0) + 2, y0 + 28, "z = 0, stator middle", color="#c02020"); save(f, "06_shaft")
def assembly():
    col = dict(printed="#c9d6e6", magnet="#d95f5f", coil="#e0a060", metal="#9aa3ad", fastener="#5f6670", cover="#e6e0c8"); f, ax = sheet("Assembly section", "08", "see parts list", ("Section along the shaft through two tie rods, magnets and coils (y = 0).", "Levels in mm from the stator middle plane. Bearing balls and connection box not shown."), scale="0.88:1", tol="Running clearance cage to stator 1.4 per side"); ox, oy = 150, 158; k = .88
    order = dict(cover=1, printed=2, metal=3, coil=4, magnet=5, fastener=6); cache = {}
    for i, p in REG.items():
        if not p.inst: continue
        sh = p.fn()
        for x in p.inst:
            lo = section(sh, mats(x["loc"]), .15, i)
            if lo: fill(ax, lo, ox, oy, k, fc=col[p.cat], hatch=None, lw=.25, z=order[p.cat])
    ax.plot([ox] * 2, [oy - 170 * k, oy + 140 * k], color="#b05a00", lw=.4, ls=(0, (10, 3, 2, 3)), zorder=9); lv = [(Z_ST, "stator"), (Z_LIP, "cage"), (Z_DI, "disc inner"), (Z_DO, "disc outer"), (Z_PI, "plate"), (Z_PO, "plate"), (Z_ET, "cap top"), (-Z_ST, "stator"), (-Z_DO, "disc outer"), (Z_HT, "water drive"), (Z_HB, "casing end"), (SH["z_bottom"], "shaft end")]; yp = None
    for z, t in sorted(lv, key=lambda q: -q[0]):
        y = oy + z * k; yt = y if yp is None else min(y, yp - 4.2); yp = yt; ax.plot([ox + 121 * k, ox + 140, ox + 146], [y, yt, yt], color=BL, lw=.35); ax.text(ox + 147, yt, f"{z:+.1f}  {t}", color=BL, va="center", fontsize=6.5)
    dim(ax, (ox - 120 * k, oy), (ox + 120 * k, oy), 16, f"Ø{HO['od']:g}"); yy = 250
    for c, h in col.items(): ax.add_patch(plt.Rectangle((330, yy), 7, 4, fc=h, ec=K, lw=.3)); ax.text(340, yy + 2, {"printed": "printed plastic", "metal": "metal", "cover": "clear sheet, bought panels"}.get(c, c), va="center"); yy -= 7
    save(f, "08_assembly_hydro")
JOBS = dict(disc=disc, dxf=dxf, stator=stator, cage=cage, plate=plate, coil=coil, shaft=shaft, hydro=assembly)
def run(n): JOBS[n](); return n
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as ex: list(ex.map(run, sys.argv[1:] or list(JOBS)))
