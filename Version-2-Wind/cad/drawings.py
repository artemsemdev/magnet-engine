"""Drawings (PDF) and laser cutting files (DXF) of the steel plates and of the two bent parts (about 20 seconds).
    ../../Magnetic-Generator/.venv/bin/python -B drawings.py
Results: ../drawings/*.pdf and *.dxf. All contours and dimensions are read from the solids. Flat patterns: [CALC] with the K factor of cad_local_params.json (ESTIMATE, the bending shop has its own value).
Checks: closed contours, enough steel between the contours, area x thickness = volume of the solid. Nothing has been cut or tested."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from windlib import *
import parts_all, parts_frame as A
OUT = os.path.join(ROOT, "drawings"); plt.rcParams.update({"font.size": 7.5, "font.family": "Arial", "pdf.fonttype": 42}); K, BL, OR = "#1a1a1a", "#1f4e8c", "#b05a00"
KF = L("frame.k"); MAN = {d["id"]: d for d in json.load(open(os.path.join(HERE, "parts_manifest.json")))["parts"]}; rep = {}

# ------------------------------------------------------------ contours: lists of (x, y, bulge); circles as (x, y, radius)
def arr(p): return np.array(p.toTuple() if hasattr(p, "toTuple") else p, float)
def cutface(shape, p, n): return [f for f in cq.Face.makePlane(3000, 3000, Vec(*map(float, p)), Vec(*map(float, n))).intersect(shape).Faces()]
def edges2d(face, to2):
    seg, circ = [], []
    for w in face.Wires():
        for e in w.Edges():
            g = e.geomType(); a, m, b = (np.array(to2(arr(e.positionAt(t))), float) for t in (0, .5, 1))
            if g == "ELLIPSE" and np.linalg.norm(a - b) < 1e-6:                    # hole a hair off square to the sheet
                P = np.array([to2(arr(e.positionAt(t))) for t in np.linspace(0, 1, 73)[:-1]]); c = P.mean(0); r = np.linalg.norm(P - c, axis=1); assert np.ptp(r) < .02, ("hole not square to the sheet", np.ptp(r)); circ.append((float(c[0]), float(c[1]), float(r.mean()))); continue
            if g == "CIRCLE" and np.linalg.norm(a - b) < 1e-6: c = np.array(to2(arr(e.arcCenter())), float); circ.append((float(c[0]), float(c[1]), float(e.radius())))
            else:
                assert g in ("LINE", "CIRCLE"), g; d = b - a; q = m - (a + b) / 2; seg.append((a, b, 0.0 if g == "LINE" else -2 * (d[0] * q[1] - d[1] * q[0]) / float(d @ d)))
    return seg, circ
def chain(seg, tol=.02):
    seg = list(seg); loops = []
    while seg:
        a, b, k = seg.pop(0); pts = [(a, k)]; first, end = a, b
        while np.linalg.norm(end - first) > tol:
            i = next((i for i, (p, q, _) in enumerate(seg) if np.linalg.norm(p - end) < tol or np.linalg.norm(q - end) < tol), None); assert i is not None, ("open contour", end); p, q, h = seg.pop(i)
            if np.linalg.norm(p - end) >= tol: p, q, h = q, p, -h
            pts.append((p, h)); end = q
        loops.append([(float(p[0]), float(p[1]), float(h)) for p, h in pts])
    return loops
def fine(loop, n=24):
    """Points along a contour, arcs in small steps."""
    o = []
    for (x, y, h), (x1, y1, _) in zip(loop, loop[1:] + loop[:1]):
        a, b = np.array([x, y]), np.array([x1, y1])
        if abs(h) < 1e-9: o.append(a); continue
        th = 4 * math.atan(h); d = b - a; c = (a + b) / 2 + np.array([-d[1], d[0]]) / math.tan(th / 2) / 2; a0 = math.atan2(*(a - c)[::-1]); r = np.linalg.norm(a - c); o += [c + r * np.array([math.cos(a0 + th * i / n), math.sin(a0 + th * i / n)]) for i in range(n)]
    return np.array(o)
def area(P): x, y = P[:, 0], P[:, 1]; return abs(x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2
def size(loops): P = np.vstack([fine(l) for l in loops]); return P.min(0), P.max(0)
def flat_plate(s, t, turn=False):
    """turn: the part axis x (angle 0) points up in the drawing."""
    b = s.BoundingBox(); f = cutface(s, (0, 0, (b.zmin + b.zmax) / 2), (0, 0, 1)); assert abs(b.zlen - t) < .01 and len(f) == 1; seg, circ = edges2d(f[0], (lambda p: (-p[1], p[0])) if turn else (lambda p: (p[0], p[1]))); return chain(seg), circ, []
def unfold(s, t, base, bends, k, step=5.0):
    """Flat pattern from the middle surfaces. base: point, u, v; bends: point and direction before (p0, d0) and after the bend (p1, d1), direction of the bend line w, angle, inner radius r."""
    o, u, v = map(np.array, base); n = np.cross(u, v); f2 = lambda p: np.array([(p - o) @ u, (p - o) @ v]); vec = lambda d: np.array([d @ u, d @ v]); seg, circ, lines = [], [], []
    def region(p, nn, cuts):
        c = cutface(s, p, nn)
        for q, d in cuts: h = Solid.makeBox(4000, 4000, 4000, Vec(-2000, -2000, 0)).moved(Loc(cq.Plane(origin=tuple(map(float, q)), normal=tuple(map(float, d))))); c = [g for x in c for g in x.intersect(h).Faces()]
        assert len(c) == 1, len(c); return c[0]
    def take(face, to2, tangents):
        a, b = edges2d(face, to2); circ.extend(b); ends = [[] for _ in tangents]
        for p, q, h in a:
            for i, (c, d) in enumerate(tangents):
                if abs((p - c) @ d) < 1e-3 and abs((q - c) @ d) < 1e-3: ends[i].append((p, q)); break
            else: seg.append((p, q, h))
        for i, (c, d) in enumerate(tangents):                                     # touching pieces on a bend line become one
            w = np.array([-d[1], d[0]]); pts = sorted((x for e in ends[i] for x in e), key=lambda x: x @ w); span = (pts[-1] - pts[0]) @ w; assert abs(sum(np.linalg.norm(p - q) for p, q in ends[i]) - span) < .02, "bend line with a hole in it"; ends[i] = (pts[0], pts[-1])
        return ends
    B = [dict(b, **{x: np.array(b[x], float) for x in ("p0", "d0", "p1", "d1", "w")}, ba=math.radians(b["angle"]) * (b["r"] + k * t)) for b in bends]
    e0 = take(region(o, n, [(b["p0"], -b["d0"]) for b in B]), f2, [(f2(b["p0"]), vec(b["d0"])) for b in B])
    for b, a in zip(B, e0):
        D0, W, P0 = vec(b["d0"]), vec(b["w"]), f2(b["p0"]); to2 = lambda p, b=b, D0=D0, W=W, P0=P0: P0 + (b["ba"] + (p - b["p1"]) @ b["d1"]) * D0 + ((p - b["p0"]) @ b["w"]) * W; (c,) = take(region(b["p1"], np.cross(b["d1"], b["w"]), [(b["p1"], b["d1"])]), to2, [(P0 + b["ba"] * D0, D0)])
        a, c = (sorted(e, key=lambda p: p @ W) for e in (a, c)); mid = []
        for p, q in zip(a, c):
            if abs((p - q) @ W) > step: p2 = p + ((q - p) @ W) * W; seg.append((p, p2, 0.0)); p = p2
            seg.append((p, q, 0.0)); mid.append((p + q) / 2)
        lines.append((mid[0], mid[1], b["angle"]))
    return chain(seg), circ, lines
def check(name, loops, circ, t, vol, tol, web=2.0):
    ring_ = lambda x, y, r: np.c_[x + r * np.cos(np.linspace(0, 2 * np.pi, 48, endpoint=False)), y + r * np.sin(np.linspace(0, 2 * np.pi, 48, endpoint=False))]
    P = sorted((fine(l) for l in loops), key=area, reverse=True); cs = sorted(circ, key=lambda c: -c[2]); outer = P[0] if P and (not cs or area(P[0]) > math.pi * cs[0][2] ** 2) else None; inner = P[1:] if outer is not None else P
    if outer is None: total, outer, cs = math.pi * cs[0][2] ** 2, ring_(*cs[0]), cs[1:]
    else: total = area(outer)
    ar = total - sum(area(p) for p in inner) - sum(math.pi * r * r for _, _, r in cs); err = ar * t / vol - 1; assert abs(err) < tol, (name, "area", round(err, 4))
    dens = lambda p: np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / 2)))[:, None] for a, b in zip(p, np.roll(p, -1, 0))]); C = [dens(ring_(*c)) for c in cs] + [dens(p) for p in inner]; O = dens(outer); w = [np.linalg.norm(a[:, None] - b[None], axis=2).min() for i, a in enumerate(C) for b in [O] + C[:i]]; m = min(w) if w else None; assert m is None or m > web, (name, "steel between contours", m)
    rep[name] = dict(contours=len(loops) + len(circ), size_mm=[round(float(x), 1) for x in outer.max(0) - outer.min(0)], smallest_web_mm=round(float(m), 1) if w else None, area_times_thickness_against_solid_pct=round(100 * err, 2) + 0.0)
def dxf(name, loops, circ, lines=()):
    import ezdxf
    from ezdxf import units
    d = ezdxf.new("R2010", setup=False); d._update_ezdxf_metadata = lambda: None; d.rootdict.discard("EZDXF_META"); d.units = units.MM; d.header["$MEASUREMENT"] = 1; d.layers.add("CUT", color=7); m = d.modelspace(); [m.add_lwpolyline(l, format="xyb", close=True, dxfattribs={"layer": "CUT"}) for l in loops]; [m.add_circle((x, y), r, dxfattribs={"layer": "CUT"}) for x, y, r in circ]
    if lines: d.layers.add("BEND", color=1); [m.add_line(tuple(map(float, a)), tuple(map(float, b)), dxfattribs={"layer": "BEND"}) for a, b, _ in lines]
    a = d.audit(); assert not a.errors, a.errors; f = os.path.join(OUT, name + ".dxf"); d.saveas(f); q = open(f, encoding="utf-8").read().split("\n"); q = q[2:] if q[0].strip() == "999" else q; s = "\n".join(q).replace("\nEZDXF\n", "\nWG24\n").replace("\nezdxf\n", "\nArtem Semenov\n"); assert "ezdxf" not in s.lower(), name; open(f, "w", encoding="utf-8").write(s); b = ezdxf.readfile(f).modelspace(); assert len(b.query("LWPOLYLINE")) == len(loops) and len(b.query("CIRCLE")) == len(circ)

# ------------------------------------------------------------ sheet and dimensions
THIN = "Too small for the laser? Mark and drill."
def sheet(title, no, mat, notes=(), scale="1:2", tol="General tolerance ISO 2768-m"):
    f = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([8, 412, 412, 8, 8], [8, 8, 289, 289, 8], color=K, lw=1); ax.plot([262, 262, 412], [8, 40, 40], color=K, lw=1); ax.plot([262, 412], [24, 24], color=K, lw=.5); ax.plot([345, 345], [8, 24], color=K, lw=.5)
    ax.text(265, 32, title, fontsize=11, weight="bold", va="center"); ax.text(265, 20, mat, va="center", fontsize=7); ax.text(265, 12.5, tol, va="center"); ax.text(348, 20, f"WG-24-{no}    {scale}    A3", va="center"); ax.text(348, 12.5, "mm    [CALC], nothing cut or tested", va="center", fontsize=7)
    for i, n in enumerate(notes): ax.text(265, 46 + 4.6 * (len(notes) - 1 - i), n, va="center", fontsize=7.2)
    return f, ax
def save(f, n): f.savefig(os.path.join(OUT, n + ".pdf"), metadata={"CreationDate": None, "Creator": None, "Producer": None, "Author": "Artem Semenov", "Title": "WG-24 " + n}); plt.close(f); print("drawing", n)
def draw(ax, loops, circ, ox, oy, k, lines=()):
    V, C = [], []
    for P in [fine(l) for l in loops] + [np.c_[x + r * np.cos(q), y + r * np.sin(q)] for x, y, r in circ for q in [np.linspace(0, 2 * np.pi, 240, endpoint=False)]]:
        if P[:, 0] @ np.roll(P[:, 1], -1) < P[:, 1] @ np.roll(P[:, 0], -1): P = P[::-1]
        V += [(x * k + ox, y * k + oy) for x, y in P] + [(P[0][0] * k + ox, P[0][1] * k + oy)]; C += [Path.MOVETO] + [Path.LINETO] * (len(P) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(V, C), fc="none", ec=K, lw=.8, zorder=1)); [ax.plot([a[0] * k + ox, b[0] * k + ox], [a[1] * k + oy, b[1] * k + oy], color="#c02020", lw=.7, ls=(0, (8, 3, 2, 3)), zorder=3) for a, b, _ in lines]
def dim(ax, a, b, off, txt, vert=False):
    kw = dict(color=BL, lw=.5); i = 1 if vert else 0; p0, p1 = sorted((a[i], b[i])); small = p1 - p0 < 13; P = (lambda s, o: (o, s)) if vert else (lambda s, o: (s, o)); [ax.plot(*zip(P(q[i], q[1 - i]), P(q[i], off)), **kw) for q in (a, b)]
    for u, v in (((p0 - 6, p0), (p1 + 6, p1)) if small else ((p1, p0), (p0, p1))): ax.annotate("", P(v, off), P(u, off), arrowprops=dict(arrowstyle="-|>", color=BL, lw=.5, mutation_scale=6, shrinkA=0, shrinkB=0))
    if vert: ax.text(off - 1.2, (p0 + p1) / 2 if not small else p1 + 8, txt, rotation=90, ha="right", va="center" if not small else "bottom", color=BL)
    else: ax.text((p0 + p1) / 2 if not small else p1 + 7.5, off + (1 if not small else 0), txt, ha="center" if not small else "left", va="bottom" if not small else "center", color=BL)
def lead(ax, p, q, txt, ha="left"): ax.annotate(txt, p, q, ha=ha, va="center", color=BL, arrowprops=dict(arrowstyle="-|>", color=BL, lw=.5, mutation_scale=6), bbox=dict(fc="white", ec="none", pad=.6), zorder=9)
def axis(ax, x, y): ax.plot(x, y, color=OR, lw=.4, ls=(0, (10, 3, 2, 3)), zorder=2)
def center(ax, r, ox, oy): axis(ax, [ox - r, ox + r], [oy, oy]); axis(ax, [ox, ox], [oy - r, oy + r])
def wrap(t, n=60):
    o = []
    while len(t) > n and "  " in t[:n]: i = t.rfind("  ", 0, n); o.append(t[:i]); t = t[i:].strip()
    return o + [t]
def table(ax, circ, ox, oy, k, use, polar, x=265, y=282):
    """Hole table and the letters beside the holes. use: {diameter or (diameter, radius): text}."""
    g = {}; [g.setdefault((round(2 * r, 2), round(math.hypot(a, b), 1) if polar else 0), []).append((a, b)) for a, b, r in circ]; ax.text(x, y, "Holes" + (" (angle from the top, against the clock)" if polar else " (x | y from the cross in the drawing)"), weight="bold")
    for n, ((d, rr), pts) in enumerate(sorted(g.items(), key=lambda q: (q[0][1], -q[0][0]))):
        y -= 5.6; c = chr(65 + n); ax.text(x, y, c, color=BL, weight="bold"); ax.text(x + 7, y, f"{len(pts)} x Ø{d:g}"); w = use.get((d, rr)) or use.get(d, "")
        if polar: an = sorted(round((math.degrees(math.atan2(b, a)) - 90) % 360, 2) % 360 for a, b in pts); reg = len(an) > 4 and np.ptp(np.diff(an)) < .02; pos = "center" if rr < .1 else f"r {rr:g}   " + (f"{an[0]:g}° + every {an[1] - an[0]:g}°" if reg else ",  ".join(f"{q:g}°" for q in an))
        else: pos = "  ".join(f"({a + 0:.1f} | {b + 0:.1f})" for a, b in sorted(pts, key=lambda q: (round(q[0], 1), q[1])))
        for i, line in enumerate(wrap(pos)): y -= 4.2 * (i > 0); ax.text(x + 27, y, line)
        if w: y -= 4.2; ax.text(x + 27, y, w, color="#555", fontsize=6.8)
        for a, b in pts:
            e = np.array([a, b]) / math.hypot(a, b) if polar and rr > .1 else np.array([.7, .7]); q = np.array([a, b]) * k + e * (d / 2 * k + 2.2); ax.text(ox + q[0], oy + q[1], c, color=BL, fontsize=6, ha="center", va="center", zorder=5)
def hlr(shape):
    """Visible, hidden and tangent edges seen from +z, as polylines."""
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
    from OCP.BRepLib import BRepLib
    a = HLRBRep_Algo(); a.Add(shape.wrapped); a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1), gp_Dir(1, 0, 0)))); a.Update(); a.Hide(); h = HLRBRep_HLRToShape(a); r = []
    for q in ((h.VCompound(), h.OutLineVCompound()), (h.HCompound(), h.OutLineHCompound()), (h.Rg1LineVCompound(),)):
        o = []
        for c in q:
            if c is None or c.IsNull(): continue
            BRepLib.BuildCurves3d_s(c)
            for e in cq.Shape.cast(c).Edges(): n = 2 if e.geomType() == "LINE" else max(8, int(e.Length() / 1.2)); o.append(np.array([p.toTuple()[:2] for p in e.positions(np.linspace(0, 1, min(n, 220)))]))
        r.append(o)
    return r
def view(ax, s, right, up, ox, oy, k):
    """View with the given directions of the part to the right and up."""
    n = np.cross(right, up); s = s.moved(Loc(cq.Plane(origin=(0, 0, 0), xDir=tuple(map(float, right)), normal=tuple(map(float, n)))).inverse); v, h, g = hlr(s)
    for P, kw in ((v, dict(color=K, lw=.8)), (h, dict(color="#888", lw=.35, ls=(0, (4, 3)))), (g, dict(color="#777", lw=.35))): [ax.plot(p[:, 0] * k + ox, p[:, 1] * k + oy, **kw) for p in P]
def mass(i): return f"{MAN[i]['mass_g'] / 1000:.2f} kg"
def solid(i): return REG[i].fn()

# ------------------------------------------------------------ plates
def disc(i, no, title, extra):
    s = solid(i); t = G["disc_thickness"]; lo, ci, _ = flat_plate(s, t, True); check(i, lo, ci, t, s.Volume(), .002); od = max(ci, key=lambda q: q[2]); rest = [c for c in ci if c is not od]; dxf(i, lo, ci); k = .75; ox, oy = 133, 158
    f, ax = sheet(title, no, f"S235, {t:g} mm, laser cut, 1 piece, {mass(i)}", (f"1  Seen from the magnet side. Contours: {i}.dxf.", f"2  Deburr both sides. Flatness 0.2 mm: the air gap is only {G['running_gap_each_side']:g} mm.", "3  Zinc or paint, but no thick paint under the magnets.", "    Holes Ø3 and Ø4.5: " + THIN[0].lower() + THIN[1:]) + extra, scale="1:1.33"); draw(ax, lo, ci, ox, oy, k); center(ax, od[2] * k + 6, ox, oy); dim(ax, (ox - od[2] * k, oy), (ox + od[2] * k, oy), oy - od[2] * k - 14, f"Ø{2 * od[2]:g}")
    jr = L("disc.jack_r"); table(ax, rest, ox, oy, k, {S("hub.stud_hole"): "studs M12 x 1.5", (L("disc.jack_hole"), jr): "jack screws M8", (L("disc.vent_d"), L("disc.vent_r")): "cooling air", (L("disc.m4"), jr): "jack plate, M4", (L("disc.m4"), L("holder.screw_r")): "magnet holder, M4", L("disc.index_d"): "index mark for balancing", S("disc.bore_rear"): "sits on the centering of the hub: measure the hub first", S("disc.bore_front"): "free of the hub"}, True); save(f, f"{no}_{i}")
def blade_plate():
    s = solid("blade_plate"); t = S("blade_hub.plate_t"); lo, ci, _ = flat_plate(s, t, True); check("blade_plate", lo, ci, t, s.Volume(), .002); dxf("blade_plate", lo, ci); k = .75; ox, oy = 130, 142; a, b = size(lo); w = S("blade_hub.arm_w") / 2; ar = S("blade_hub.arm_r"); cr = S("blade_hub.core_r")
    f, ax = sheet("Blade plate", "03", f"S235 or S355, {t:g} mm, laser cut, 2 equal pieces, {mass('blade_plate')} each", ("1  Contours: blade_plate.dxf. Both plates are the same.", "2  Holes Ø4.2: thread M5 for the dome, front plate only. " + THIN, "3  Drill nothing by hand here: the angle between the blades follows from these holes.", "4  Deburr well, round the edges at the square sleeves. Zinc or paint."), scale="1:1.33"); draw(ax, lo, ci, ox, oy, k); center(ax, 128, ox, oy)
    dim(ax, (ox + a[0] * k, oy - 60), (ox + b[0] * k, oy - 60), 22, f"{b[0] - a[0]:.1f}"); dim(ax, (ox - w * k, oy + 145 * k), (ox + w * k, oy + 145 * k), oy + b[1] * k + 8, f"{2 * w:g}"); dim(ax, (ox, oy), (ox - (w - 12) * k, oy + ar * k), ox - 48, f"{ar:g}", True); q = pol(cr * k, 25); lead(ax, (ox + q[0], oy + q[1]), (ox + 82, oy + 62), f"R{cr:g}")
    table(ax, ci, ox, oy, k, {12.5: "studs M12 x 1.5", 10.5: "M10 through plates and anchor block", 8.5: "M8 beside the square sleeve", 4.2: "thread M5 for the dome, front plate only", 62.0: "free of the hub"}, True); save(f, "03_blade_plate")
def stator_plate():
    s = solid("stator_plate"); t = S("stator.plate_t"); lo, ci, _ = flat_plate(s, t, True); check("stator_plate", lo, ci, t, s.Volume(), .002); dxf("stator_plate", lo, ci); od = max(ci, key=lambda q: q[2]); rest = [c for c in ci if c is not od]; k = .6; ox, oy = 133, 158; h = S("stator.bar_hole"); q = pol(L("plate.ring_r") * k, 72)
    f, ax = sheet("Stator plate", "04", f"S235, {t:g} mm, laser cut, 1 piece, {mass('stator_plate')}", ("1  Seen from the wind side, up is up on the machine. Contours: stator_plate.dxf.", "2  The square hole carries the torque: test it with the real bar, 0.5 mm play.", "3  Flatness 0.5 mm. The stator must stand square to the axle within 0.3 mm.", "4  Zinc or paint."), scale="1:1.67"); draw(ax, lo, ci, ox, oy, k); center(ax, od[2] * k + 6, ox, oy)
    dim(ax, (ox - od[2] * k, oy), (ox + od[2] * k, oy), oy - od[2] * k - 12, f"Ø{2 * od[2]:g}"); lead(ax, (ox + h / 2 * k, oy - h / 2 * k), (ox + 18, oy - 28), f"square hole {h:g}"); lead(ax, (ox + q[0], oy + q[1]), (ox + 66, oy + 120), f"windows R{L('plate.core_r'):g} to R{L('plate.ring_r'):g},\nspokes {L('plate.spoke_w'):g} wide")
    table(ax, rest, ox, oy, k, {8.4: "stator studs M8", 5.5: "rain cover M5", 9.0: "steel angles, M8", 19.0: "cable, with printed guide"}, True); save(f, "04_stator_plate")
def tail_plate():
    s = solid("tail_plate"); t = S("tail.plate")[2]; lo, ci, _ = flat_plate(s, t); check("tail_plate", lo, ci, t, s.Volume(), .002); dxf("tail_plate", lo, ci); k = 1 / 1.5; ox, oy = 45, 175; a, b = size(lo); n = L("tail.nose")
    f, ax = sheet("Tail plate", "05", f"S235, {t:g} mm, laser cut, 2 equal pieces, {mass('tail_plate')} each", ("1  Contours: tail_plate.dxf. Cross = axis of the hinge pin.", "2  The long edges hit the steel stops: keep them straight and deburred.", "3  Hole for the plain bush: ream to 23 H7 after the zinc.", "4  Zinc or paint, but not in the hole for the bush."), scale="1:1.5"); draw(ax, lo, ci, ox, oy, k); axis(ax, [ox - 25, ox + b[0] * k + 5], [oy, oy]); axis(ax, [ox, ox], [oy - 38, oy + 38])
    dim(ax, (ox + a[0] * k, oy), (ox + b[0] * k, oy - 33), oy - 58, f"{b[0] - a[0]:g}"); dim(ax, (ox + a[0] * k, oy), (ox, oy), oy - 46, f"{-a[0]:g}"); dim(ax, (ox + b[0] * k, oy + a[1] * k), (ox + b[0] * k, oy + b[1] * k), ox + b[0] * k + 12, f"{b[1] - a[1]:g}", True); dim(ax, (ox + a[0] * k, oy - n * k), (ox + a[0] * k, oy + n * k), ox + a[0] * k - 6, f"{2 * n:g}", True)
    table(ax, ci, ox, oy, k, {23.04: "plain bush of the hinge pin, 23 H7", 10.5: "bolts M10 through and beside the boom"}, False); save(f, "05_tail_plate")
def small():
    f, ax = sheet("Small plates", "06", "S235, laser cut or from flat steel", ("Contours: bar_clamp.dxf, lift_ring.dxf, ballast_disc.dxf.", "Deburr, zinc or paint.", "Ballast discs are an option: they set the wind speed at which the tail turns the", "rotor out of the wind."), scale="1:1"); c_ = solid("bar_clamp").moved(RX(90)); c_ = c_.moved(T(z=-c_.BoundingBox().zmin))
    for i, s, t, ox, txt in (("bar_clamp", c_, S("frame.counter")[2], 60, "Clamp bar of the stub axle, 4 pieces"), ("lift_ring", solid("lift_ring"), S("yaw.stop")[2], 160, "Stop ring on the upper slide bush, 1 piece"), ("ballast_disc", solid("ballast_disc"), 6.0, 262, "Ballast disc, up to 6 pieces")):
        oy = 190; lo, ci, _ = flat_plate(s, t); check(i, lo, ci, t, s.Volume(), .003); dxf(i, lo, ci); ci = sorted(ci, key=lambda q: (-q[2], -q[1])); draw(ax, lo, ci, ox, oy, 1.0); ax.text(ox, oy - 78, f"{txt}\n{t:g} mm thick, {MAN[i]['mass_g']:.0f} g each", ha="center", va="top")
        if lo: a, b = size(lo); dim(ax, (ox + a[0], oy + a[1]), (ox + b[0], oy + a[1]), oy + a[1] - 12, f"{b[0] - a[0]:g}"); dim(ax, (ox + a[0], oy + a[1]), (ox + a[0], oy + b[1]), ox + a[0] - 8, f"{b[1] - a[1]:g}", True); dim(ax, (ox + ci[0][0], oy + ci[0][1]), (ox + ci[1][0], oy + ci[1][1]), ox + b[0] + 10, f"{abs(ci[0][1] - ci[1][1]):g}", True); lead(ax, (ox + 4.8, oy + ci[0][1] + 4.8), (ox + 12, oy + b[1] + 12), f"2 x Ø{2 * ci[0][2]:g}, corners R5")
        else: R, r = ci[0][2], ci[1][2]; dim(ax, (ox - R, oy), (ox + R, oy), oy - R - 10, f"Ø{2 * R:g}"); lead(ax, (ox + r * .7, oy + r * .7), (ox + R * .8, oy + R + 10), f"Ø{2 * r:g}")
    save(f, "06_small_plates")

# ------------------------------------------------------------ bent parts
def frame_flat(k):
    r, t = A.fr("bend_r"), A.FT; a = r + t; y = (A.WY0 + A.WY1) / 2; E = np.array([*A.E1[:2], 0.0]); th = math.degrees(math.acos(-E[0])); c = np.array([*A._A, 0.0]); td = (r + t / 2) * math.tan(math.radians(th / 2)); X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.])
    up = [dict(p0=(0, y, s * (A.HZ - a)), d0=s * Z, p1=(0, A.WY1 - a, s * (A.HZ - t / 2)), d1=(0, -1, 0), w=X, angle=90.0, r=r) for s in (1, -1)]; return unfold(solid("frame"), t, ((0, y, 0), -X, Z), up + [dict(p0=c + td * X, d0=-X, p1=c + td * E, d1=E, w=Z, angle=th, r=r)], k)
def bracket_flat(k):
    r, t = A.fr("bend_r"), A.EART; a = r + t; x = -A.GAP; Y, Z = np.array([0, 1., 0]), np.array([0, 0, 1.]); return unfold(solid("hinge_bracket"), t, ((x + t / 2, 0, 0), -Y, Z), [dict(p0=(x + t / 2, 0, s * (A.EZ - a)), d0=s * Z, p1=(x + a, 0, s * (A.EZ - t / 2)), d1=(1, 0, 0), w=Y, angle=90.0, r=r) for s in (1, -1)], k, step=1e9)
def frame_views():
    s = solid("frame"); r = A.fr("bend_r"); bb = s.BoundingBox(); k = .4; th = math.degrees(math.acos(-A.E1[0])); x0, y1, x2, yt = 110, 100, 236, 268; zr = L("frame.rear_z"); xr = L("frame.relief_x")
    f, ax = sheet("Frame, bent", "07", f"S235, {A.FT:g} mm, laser cut and bent, 1 piece, {mass('frame')}", ("1  Flat pattern: sheet 08 and frame_flat.dxf. All holes are cut there.", f"2  All bends to the same side, inner radius {r:g}.", "3  The holes for the two slide bushes must be in line within 0.3 mm: put a straight", "    tube through both before the first use. If they are off, ream both together.", "4  The front edges are cut parallel to the stator plate: 4° tilt of the axle.", "5  Deburr, then hot-dip zinc or paint."), scale="1:2.5", tol="Bent part: ±0.5 mm, angles ±0.5°")
    view(ax, s, (1, 0, 0), (0, 0, 1), x0, y1, k); ax.text(x0 - 25, 22, "Seen from the side of the mast", ha="center"); view(ax, s, (1, 0, 0), (0, 1, 0), x0, yt, k); ax.text(x0 + 62, yt + 8, "Seen from above, the wind comes from the right"); view(ax, s, (0, 1, 0), (0, 0, 1), x2, y1, k); ax.text(x2 - 50, 22, "Seen from the wind side", ha="center")
    dim(ax, (x0 + bb.xmin * k, y1 - zr * k), (x0 + bb.xmax * k, y1 - A.HZ * k), 34, f"{bb.xlen:.0f}"); dim(ax, (x0 + xr * k, y1 - A.HZ * k), (x0 + xr * k, y1 + A.HZ * k), x0 + bb.xmin * k - 16, f"{2 * A.HZ:g}", True); dim(ax, (x0 + bb.xmin * k, y1 - zr * k), (x0 + bb.xmin * k, y1 + zr * k), x0 + bb.xmin * k - 7, f"{2 * zr:g}", True); dim(ax, (x2 + bb.ymin * k, y1 - A.HZ * k), (x2 + bb.ymax * k, y1 - A.HZ * k), 34, f"{bb.ylen:.0f}")
    lead(ax, (x0 + 12, yt + A.YA * k - 12), (x0 + 52, yt - 88), f"Ø{A.fr('yaw_hole'):g} in the top and the bottom flange"); axis(ax, [x0 - 24, x0 + 40], [yt + A.YA * k] * 2); axis(ax, [x0] * 2, [yt - 98, yt - 2]); dim(ax, (x0, yt + A.YA * k), (x0 + bb.xmax * k, yt + A.WY1 * k), x0 + bb.xmax * k + 14, f"{A.WY1 - A.YA:g}", True); dim(ax, (x0, yt + A.YA * k), (x0 + bb.xmax * k, yt - 60), yt - 104, f"{bb.xmax:.0f}")
    lead(ax, (x0 + (A._P[0] + A._Q[0]) / 2 * k, yt + (A._P[1] + A._Q[1]) / 2 * k), (x0 - 92, yt - 6), f"rear flange, bent {th:.1f}°"); save(f, "07_frame")
def flats():
    out = {}
    for i, fn, t in (("frame", frame_flat, A.FT), ("hinge_bracket", bracket_flat, A.EART)):
        s = solid(i); lo, ci, li = fn(.5); check(i + "_flat", lo, ci, t, s.Volume(), .008); lo, ci, li = fn(KF); dxf(i + "_flat", lo, ci, li); a, b = size(lo); rep[i + "_flat"].update(size_mm=[round(float(x), 1) for x in b - a], check="area compared with K = 0.5, where the flat area must match the volume", k_factor_of_the_file=KF); out[i] = (lo, ci, li)
    kf = (f"3  Inner radius {A.fr('bend_r'):g} mm. K factor {KF:g} (ESTIMATE): let the bending shop put in its own", "    value and correct the pattern before cutting.")
    lo, ci, li = out["frame"]; a, b = size(lo); k = .4; ox, oy = 100, 152; f, ax = sheet("Frame, flat pattern", "08", f"S235, {A.FT:g} mm, laser cut, 1 piece, {mass('frame')}", ("1  Contours: frame_flat.dxf, layer CUT. Red lines: layer BEND, do not cut.", "2  Seen from the outside. Bend all three flanges away from you.") + kf + ("4  Holes Ø4.2, top flange only: cut thread M5. " + THIN, "5  The shop may add a relief hole at the two inner corners between the bends.",), scale="1:2.5", tol="Laser: ISO 9013-321"); draw(ax, lo, ci, ox, oy, k, li); center(ax, 8, ox, oy)
    dim(ax, (ox + a[0] * k, oy - 60), (ox + b[0] * k, oy), 14, f"{b[0] - a[0]:.1f}"); dim(ax, (ox, oy + a[1] * k), (ox, oy + b[1] * k), 20, f"{b[1] - a[1]:.1f}", True); labels(ax, li, ox, oy, k); table(ax, ci, ox, oy, k, {13.5: "M12: clamp bars of the axle, hinge bracket", 9.0: "M8: steel angles of the stator plate", 86.2: "slide bushes on the mast", 4.2: "thread M5: rain hood and strain relief"}, False); save(f, "08_frame_flat")
    lo, ci, li = out["hinge_bracket"]; a, b = size(lo); ox, oy = 122, 158; f, ax = sheet("Hinge bracket", "09", f"S235, {A.EART:g} mm, laser cut and bent, 1 piece, {mass('hinge_bracket')}", ("1  Contours: hinge_bracket_flat.dxf, layer CUT. Red lines: layer BEND, do not cut.", "2  Seen from the outside. Bend both ears 90° away from you.") + kf + (f"4  Free width between the ears {A.EARG:g} mm: the stop tubes and the bars must fit.", "5  The holes for pin and stops must be in line in both ears within 0.2 mm."), scale="1:2.5", tol="Laser: ISO 9013-321, bent ±0.5 mm"); draw(ax, lo, ci, ox, oy, k, li); center(ax, 8, ox, oy)
    dim(ax, (ox + a[0] * k, oy), (ox + b[0] * k, oy), oy + a[1] * k - 10, f"{b[0] - a[0]:.1f}"); dim(ax, (ox, oy + a[1] * k), (ox, oy + b[1] * k), ox + a[0] * k - 10, f"{b[1] - a[1]:.1f}", True); labels(ax, li, ox, oy, k); table(ax, ci, ox, oy, k, {20.5: "hinge pin M20", 16.5: "stop bolts M16", 13.5: "M12 to the frame", 8.6: "M8: bars of the rubber buffers"}, False); view(ax, solid("hinge_bracket"), (1, 0, 0), (0, 0, 1), 345, 118, k); ax.text(345, 90, "Bent, seen from the side", ha="center"); dim(ax, (345 - A.GAP * k + 8, 118 - A.EZ * k), (345 - A.GAP * k + 8, 118 + A.EZ * k), 345 - A.GAP * k - 8, f"{2 * A.EZ:g}", True); save(f, "09_hinge_bracket")
def labels(ax, li, ox, oy, k):
    for p, q, an in li: m, flat = (p + q) / 2, abs(p[1] - q[1]) < 1; ax.text(ox + m[0] * k + (0 if flat else -1.5), oy + m[1] * k + (1.2 if flat else 0), f"bend {an:.1f}°", color="#c02020", fontsize=6.5, ha="center" if flat else "right", va="bottom" if flat else "center", rotation=0 if flat else 90)
def main():
    os.makedirs(OUT, exist_ok=True); disc("rotor_disc_rear", "01", "Magnet disc, rear", ("4  Balance the finished rotor before the first run.",)); disc("rotor_disc_front", "02", "Magnet disc, front", ("4  This disc is mounted turned over: its magnet side looks at the rear disc.",)); blade_plate(); stator_plate(); tail_plate(); small(); frame_views(); flats()
    json.dump(dict(about="Checks of the laser files by cad/drawings.py. [CALC], nothing has been cut.", files=rep), open(os.path.join(OUT, "drawings_check.json"), "w"), indent=1); [print(k, v) for k, v in rep.items()]
if __name__ == "__main__": main()
