"""Blade: smooth loft from the blade table, cut into 5 printed segments with spar channel, pins, tongue and groove, glue holes and tip drain.
Blade frame: z = radius from the rotor axis, x = upwind, y = direction of rotation, origin on the spar axis."""
import numpy as np
from windlib import *
ST_ = json.load(open(os.path.join(ROOT, RO["stations"])))["stations"]
R0, R1, NS = RO["blade_root_radius"], RO["diameter"] / 2, RO["segments_per_blade"]; CUT = list(RO["segment_cuts"])
_r = np.array([s["r_mm"] for s in ST_]); _c = np.array([s["chord_mm"] for s in ST_]); _w = np.array([s["twist_deg"] for s in ST_]); _s = np.array([s["share_SG6043"] for s in ST_])
def _smooth(y, lam):
    """Whittaker smoothing: removes the small steps of the table (the profile angles were searched in half degrees)."""
    n = len(y); D3 = np.diff(np.eye(n), 3, axis=0); return np.linalg.solve(np.eye(n) + lam * D3.T @ D3, y)
W_ = np.minimum(_smooth(_w, 0.25), 24.0); TWIST_DEV = float(np.abs(W_ - _w).max())
from scipy.interpolate import PchipInterpolator, CubicSpline
def _ext(y): return np.r_[y[0] + (y[1] - y[0]) / (_r[1] - _r[0]) * (-30), y, y[-1] + (y[-1] - y[-2]) / (_r[-1] - _r[-2]) * (R1 + 5 - _r[-1])]
_rr = np.r_[_r[0] - 30, _r, R1 + 5]; twist = PchipInterpolator(_rr, _ext(W_)); chord_ = PchipInterpolator(_rr, _ext(_c)); share = PchipInterpolator(_rr, np.clip(_ext(_s), 0, 1))
_AF = None
def airfoils(n=33):
    """Both profiles on the same n stations per side (cosine spacing): x, upper and lower ordinates."""
    global _AF
    if _AF is None:
        f = os.path.join(HERE, "airfoils.json")                                   # coordinates as used, so that the CAD runs without the airfoil library
        if not os.path.exists(f):
            import aerosandbox as asb
            x = (1 - np.cos(np.linspace(0, np.pi, n))) / 2; d = dict(source="airfoils SG6040 and SG6043, M. Selig and P. Giguere, coordinates from the library aerosandbox", x=x.round(6).tolist())
            for k in ("sg6040", "sg6043"): a = asb.Airfoil(k).repanel(200); t, c = a.local_thickness(x), a.local_camber(x); d[k] = dict(upper=(c + t / 2).round(6).tolist(), lower=(c - t / 2).round(6).tolist())
            json.dump(d, open(f, "w"), indent=0)
        d = json.load(open(f)); _AF = tuple(np.array(v) for v in (d["x"], d["sg6040"]["upper"], d["sg6040"]["lower"], d["sg6043"]["upper"], d["sg6043"]["lower"]))
    return _AF
def thick(r):
    """Factor on the profile thickness near the root, smooth back to 1."""
    k, a, b = S("spar.profile"); q = min(1.0, max(0.0, (b - r) / (b - a))); return 1 + (k - 1) * q * q * (3 - 2 * q)
def _sides(r):
    """x stations, upper and lower ordinates (share of the chord) at radius r."""
    x, u0, l0, u1, l1 = airfoils(); s = float(share(r)); up, lo = (1 - s) * u0 + s * u1, (1 - s) * l0 + s * l1; m, h = (up + lo) / 2, (up - lo) / 2 * thick(r); return x, m + h, m - h
def chord(r):
    c = float(chord_(r)); q = (r - (R1 - L("blade.tip_round"))) / L("blade.tip_round") * sin(78)
    if q <= 0: return c
    k = L("blade.tip_scale"); return c * (k + (1 - k) * math.sqrt(max(0.0, 1 - q * q)))
def profile(r, scale=1.0):
    """Section at radius r in the blade frame: points from the trailing edge over the upper side (downwind) and the nose to the trailing edge."""
    (x, up, lo), c = _sides(r), chord(r); te = L("blade.te_thickness") / c / 2 * x ** 2
    up, lo = up + te, lo - te; a = L("blade.chord_axis"); m = np.interp(a, x, (up + lo) / 2); X = (np.r_[x[::-1], x[1:]] - a) * c; Y = (np.r_[up[::-1], lo[1:]] - m) * c; return place(X, Y, r)
def place(X, Y, r):
    """Profile coordinates (from nose to tail, toward the upper side) to the blade frame. The nose points in the direction of rotation and a little into the wind, the upper side looks downwind."""
    t = math.radians(float(twist(r))); return np.c_[-X * math.sin(t) - Y * math.cos(t), -X * math.cos(t) + Y * math.sin(t)]
def at_chord(q, r):
    """Middle of the profile thickness at chord share q, blade frame, and the local thickness."""
    (x, up, lo), c = _sides(r), chord(r); a = L("blade.chord_axis"); mid = (up + lo) / 2
    return place(np.array([(q - a) * c]), np.array([(np.interp(q, x, mid) - np.interp(a, x, mid)) * c]), r)[0], float(np.interp(q, x, up - lo)) * c
_par = None
def _wire(r):
    global _par
    p = profile(r)
    if _par is None: d = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(profile(600.0), axis=0), axis=1)))]; _par = (d / d[-1]).tolist()          # same parameters in every section keep the surface light
    e = cq.Edge.makeSpline([Vec(float(a), float(b), r) for a, b in p], parameters=_par); return cq.Wire.assembleEdges([e, cq.Edge.makeLine(Vec(float(p[-1, 0]), float(p[-1, 1]), r), Vec(float(p[0, 0]), float(p[0, 1]), r))])
def loft(ra, rb, n):
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    t = BRepOffsetAPI_ThruSections(True, False, 1e-5); t.CheckCompatibility(False); t.SetMaxDegree(3); [t.AddWire(_wire(float(r)).wrapped) for r in (np.linspace(ra, rb, n) if np.isscalar(n) else n)]; t.Build(); s = cq.Shape.cast(t.Shape()); return s if s.Volume() > 0 else cq.Shape.cast(s.wrapped.Reversed())
def stages():
    """Outer tube along the blade: diameter, from, to."""
    out = []
    for od, _, a, b in S("spar.tubes"):
        if not out or b > out[-1][2]: out.append((od, out[-1][2] if out else a, b))
    return out
def channel_r(d): return d / 2 + L("blade.glue_gap")
def spar_limit(d, wall=None):
    """Largest radius where a straight round channel for a tube of diameter d keeps the wall."""
    w = wall or L("blade.wall_min"); rr = np.arange(R0, R1 - L("blade.tip_round"), 1.0); ok = [r for r in rr if clearance(r) - channel_r(d) >= w]; return float(max(ok)) if ok else None
def clearance(r):
    """Distance from the spar axis to the nearest point of the blade surface in the section at radius r."""
    p = profile(r); a, b = p[:-1], p[1:]; ab = b - a; t = np.clip(-(a * ab).sum(1) / (ab * ab).sum(1), 0, 1); return float(np.linalg.norm(a + t[:, None] * ab, axis=1).min())

# ------------------------------------------------------------ joints
def regions(cs):
    """Polygons of a manifold3d CrossSection as (outer, [holes])."""
    out = []
    for c in cs.decompose():
        p = [np.array(q) for q in c.to_polygons()]; ar = [((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) / 2 for q in p]; o = int(np.argmax(ar)); out.append((p[o], [q for k, q in enumerate(p) if k != o]))
    return out
def extrude_regions(cs, z0, z1):
    r = []
    for o, h in regions(cs):
        w = lambda q: cq.Wire.makePolygon([Vec(float(x), float(y), z0) for x, y in q], close=True); r.append(Solid.extrudeLinear(cq.Face.makeFromWires(w(o), [w(q) for q in h]), Vec(0, 0, z1 - z0)))
    return r
def pins(r):
    """Two alignment pins of a joint: x, y in the blade frame."""
    return [tuple(map(float, at_chord(L(k), r)[0])) for k in ("blade.pin_front", "blade.pin_rear")]
def lip(r, groove):
    """Tongue (or the slightly larger groove) of the joint at radius r, as a flat region. It follows the surface and leaves out spar channel and pins."""
    import manifold3d as mf
    CS, J = mf.CrossSection, mf.JoinType.Round; g = L("blade.lip_gap") if groove else 0.0; p = profile(r); p = p if ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) > 0 else p[::-1]; s = CS([p]); a = L("blade.lip_out")
    q = s.offset(-(a - g), J) - s.offset(-(a + L("blade.lip_w") + g), J); disc = lambda rr, xy: CS.circle(rr, 48).translate(xy); q -= disc(channel_r(bore_d(r)) + 1.6 - g, (0, 0))
    for xy in pins(r): q -= disc(L("blade.pin_hole") / 2 + 1.6 - g, xy)
    c = chord(r); n, t = (place(np.array([(v - L("blade.chord_axis")) * c]), np.array([0.0]), r)[0] for v in (0.0, 0.80)); d = (t - n) / np.linalg.norm(t - n); e = np.array([-d[1], d[0]]) * 60; q ^= CS([np.array([n - 10 * d - e, t - e, t + e, n - 10 * d + e])]) if (np.cross(np.r_[t - n, 0], np.r_[e, 0])[2] > 0) else CS([np.array([n - 10 * d - e, t - e, t + e, n - 10 * d + e])[::-1]])
    return q.offset(-.45, J).offset(.45, J).simplify(.01)
def bore_d(r):
    """Diameter of the tube that leaves the channel at radius r (the outer tube where two overlap)."""
    for d, a, b in stages():
        if r <= b + 1: return d
    return 0.0
def channel():
    """Spar channel over the whole blade with 45 degree steps, then the drain duct to the tip."""
    st = stages(); out = []; z = R0 - 1.0
    for k, (d, a, b) in enumerate(st):
        r = channel_r(d); rn = channel_r(st[k + 1][0]) if k + 1 < len(st) else L("blade.drain_d") / 2; out += [cyl(r, z, b + 1), cone(r, rn, b + 1, b + 1 + r - rn)]; z = b + 1 + r - rn - .01
    out.append(cyl(L("blade.drain_d") / 2, z, R1 - 18)); return out
def windward(r):
    """Direction square to the chord, out of the pressure side (toward the wind)."""
    t = math.radians(float(twist(r))); return math.cos(t), -math.sin(t), 0.0
VENTS = lambda i: [CUT[i] + 32, CUT[i + 1] - 32]
def segment(i):
    """Segment i = 0..4 at its place on the blade; the outer end carries the tongue, the inner end the groove."""
    a, b = CUT[i], CUT[i + 1]; tip = i == NS - 1; tr = L("blade.tip_round")
    s = loft(a, b, 18) if not tip else loft(a, b, list(np.linspace(a, b - tr, 15)) + [b - tr * (1 - sin(q) / sin(78)) for q in (13, 26, 39, 52, 65, 78)])
    if not tip: s = fuse(s, *extrude_regions(lip(b, False), b - .5, b + L("blade.lip_h")))
    t = [c for c in channel() if c.BoundingBox().zmax > a and c.BoundingBox().zmin < b + 6]; pd = L("blade.pin_depth"); ph = L("blade.pin_hole") / 2
    if i: t += extrude_regions(lip(a, True), a - 1, a + L("blade.lip_h") + .4)
    t += [cyl(ph, a - 1, a + pd, *q) for q in pins(a)] + ([] if tip else [cyl(ph, b - pd, b + 9, *q) for q in pins(b)])
    t += [rod(L("blade.vent_d") / 2, (0, 0, r), windward(r), 40) for r in VENTS(i) if r < stages()[-1][2]]
    if tip: t.append(rod(L("blade.drain_d") / 2, (0, 0, R1 - 19.6), windward(R1 - 19.6), 30))
    if i == 0:                                                                   # cut off the corner of the trailing edge
        k = L("blade.root_chamfer"); n, e = (place(np.array([(q - L("blade.chord_axis")) * chord(a)]), np.array([0.0]), a)[0] for q in (0.0, 1.0)); u = (e - n) / np.linalg.norm(e - n); p = lambda b, z: Vec(*(e + u * b), z); f = cq.Face.makeFromWires(cq.Wire.makePolygon([p(-k, a - 1), p(30, a - 1), p(30, a + k + 30), p(-k, a)], close=True)); w = Vec(-u[1] * 200, u[0] * 200, 0); t.append(Solid.extrudeLinear(f.moved(Loc(w * -.5)), w))
    for c in t: s = one(s.cut(c))
    return s
def _reg():
    """Registers the five segments."""
    for i in range(NS):
        part(f"blade_segment_{i + 1}", f"Blade segment {i + 1} of {NS}" + (" (root)" if i == 0 else " (tip)" if i == NS - 1 else ""), "printed", "ASA", f"Radius {CUT[i]:.0f} to {CUT[i + 1]:.0f} mm. Glued to the spar and to its neighbor with epoxy." + (" The corner of the trailing edge is cut off, so that it stays clear of the stator." if i == 0 else ""), tol=.005, ang=.05, vtol=.02, sources=["spar.tubes", "spar.profile"],
             prnt=PR("Standing on the inner end, tip up", 3, 10, "gyroid", brim=5, top_bottom=5, notes="Three walls make the shell and the wall of the spar channel. Dry the filament, no fan or little fan: the layers must bond well"), print_loc=T(z=-CUT[i]),
             extra=dict(from_mm=CUT[i], to_mm=CUT[i + 1]), inst=[I(f"blade_{k + 1}_segment_{i + 1}", BLADE(a), "rotor", 9, blade=k + 1) for k, a in enumerate(BL)])(lambda i=i: segment(i))
_reg()
@part("blade_pin", "Alignment pin 4 x 40 mm", "bought", "glass fiber rod", "Two in every joint between blade segments.", inst=[I(f"blade_{j + 1}_pin_{i}_{n + 1}", BLADE(q) * T(*xy, CUT[i] - L("blade.pin_len") / 2), "rotor", 9, blade=j + 1) for j, q in enumerate(BL) for i in range(1, NS) for n, xy in enumerate(pins(CUT[i]))])
def blade_pin(): return cyl(L("blade.pin_d") / 2, 0, L("blade.pin_len"))
if __name__ == "__main__":
    import time
    print("twist deviation after smoothing", round(TWIST_DEV, 2)); [print(d, "tube fits up to", spar_limit(d)) for d in (25, 22, 20, 18, 16, 15, 14, 12, 10, 8, 6)]
    for i in range(NS): t = time.time(); s = segment(i); bb = s.BoundingBox(); print(i + 1, s.isValid(), len(s.Solids()), [round(v, 1) for v in (bb.xlen, bb.ylen, bb.zlen)], round(time.time() - t, 1), "s")
