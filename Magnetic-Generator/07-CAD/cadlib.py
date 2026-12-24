"""Shared helpers and derived levels for the MG-40 CAD.  Coordinates: z = shaft axis, z = 0 stator mid plane, +z up."""
import os, json, math, re
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
P = json.load(open(os.path.join(ROOT, "03-Engineering/design_params.json")))
_L = json.load(open(os.path.join(HERE, "cad_local_params.json")))
def L(key):
    g, k = key.split(".", 1); return _L[g][k]["value"]
M, R, S, HUB, SH, BR, CO, HO, HY, EC = (P[k] for k in ("magnets", "rotor", "stator", "hub", "shaft", "bearings", "collars", "housing", "hydro", "electronics_cap"))
COIL = P["derived"]["coil"]
Vec, Solid, Loc = cq.Vector, cq.Solid, cq.Location
sin = lambda a: math.sin(math.radians(a)); cos = lambda a: math.cos(math.radians(a))

# ------------------------------------------------------------ levels (all derived from the two parameter files)
Z_ST = S["thickness"] / 2                                   # stator face
Z_MAG = Z_ST + M["magnet_to_stator_gap"]                    # magnet face
Z_DI = Z_MAG + M["thickness"]                               # disc inner face
Z_DO = Z_DI + R["disc_thickness"]                           # disc outer face
Z_LIP = Z_DI - R["cage_thickness"]                          # cage face toward the stator
Z_PI, Z_PO = HO["plate_inner_z"], HO["plate_inner_z"] + HO["plate_thickness"]
BW = BR["width"]; Z_B0, Z_B1 = BR["z_upper"] - BW / 2, BR["z_upper"] + BW / 2
RO = HO["od"] / 2; RT = HO["tie_rod_radius"]; RODS = [360 / HO["tie_rods"] * i for i in range(HO["tie_rods"])]
RS = R["spacer_pcd"] / 2; SPACERS = [360 / R["spacer_count"] * i for i in range(R["spacer_count"])]
JACKS = [180 / R["spacer_count"] + 120 * i for i in range(3)]
HUBS = [45 + 360 / HUB["bolts"] * i for i in range(HUB["bolts"])]
CAGE_SCR = [R["cage_screw_phase_deg"] + 360 / R["cage_screw_count"] * i for i in range(R["cage_screw_count"])]
NM = M["count_per_rotor"]; MAGS = [M["pole_pitch_deg"] * i for i in range(NM)]
SHEET = float(re.match(r"[\d.]+", HO["window_sheet"]).group())
Z_HT, Z_HB = -Z_PO, -Z_PO - HY["casing_height"]             # water drive top and bottom
Z_ET = Z_PO + EC["height"]                                  # electronics cap top
LUG_N, LUG_H, LUG_E = L("tie_rod.lug_floor")
Z_NE = Z_PO + LUG_N + LUG_E; Z_NH = Z_HT - LUG_N - LUG_H    # seats of the module nuts
ROD_TOP = Z_NE + 1 + 5 + L("tie_rod.tail"); ROD_BOT = Z_NH - 1 - 5 - L("tie_rod.tail")
COND_DEG = 120 + L("stator.conduit_offset_deg")
RUN_T = L("hydro.foot_t") / 2 + L("hydro.runner_plate_t"); Z_RUN = HY["z_runner"]
RING_SHIM = L("bearing.ring_shim")
R_BRK = R["disc_od"] / 2
bolt_len = lambda txt: float(re.search(r"x([\d.]+)", txt).group(1))
def pole(rotor, k):
    """Pole that faces the stator. Lower rotor: N on even positions. Upper rotor: S on even positions."""
    return ("N" if k % 2 == 0 else "S") if rotor == "lower" else ("S" if k % 2 == 0 else "N")
assert abs(R["spacer_sleeve_len"] + sum(R["spacer_shim_mm"]) - 2 * Z_DI) < 1e-6, "spacer stack does not match the disc spacing"
assert abs((Z_B0 - Z_DO) - CO["width"] - RING_SHIM[2]) < 1e-6, "collar + shim do not fill the space between disc and bearing"
def disc_holes():
    """(name, radius, angle, diameter) of every hole except the bore; angles seen from +z. Same for both discs."""
    h = [("spacer M5", RS, a, L("fits.clear_m5")) for a in SPACERS] + [("hub M4", HUB["bolt_pcd"] / 2, a, L("fits.clear_m4")) for a in HUBS]
    h += [("jack M6", R["jack_pcd"] / 2, a, L("disc.jack_drill")) for a in JACKS] + [("cage M3", R["cage_screw_radius"], a, L("fits.clear_m3")) for a in CAGE_SCR]
    h += [("dowel hub", L("disc.dowel_hub")[0], a, L("disc.dowel_d")) for a in L("disc.dowel_hub")[1:]] + [("dowel disc", L("disc.dowel_disc")[0], a, L("disc.dowel_d")) for a in L("disc.dowel_disc")[1:]]
    h += [("bush access", R["access_hole_pcd"] / 2, L("disc.access_deg") + 360 / R["access_holes"] * i, R["access_hole_d"]) for i in range(R["access_holes"])]
    return h + [("index", L("disc.index_r"), L("disc.index_deg"), L("disc.index_d"))]

# ------------------------------------------------------------ geometry helpers
def cyl(r, z0, z1, x=0, y=0): return Solid.makeCylinder(r, z1 - z0, Vec(x, y, z0))
def cone(r0, r1, z0, z1, x=0, y=0): return cyl(r0, z0, z1, x, y) if abs(r0 - r1) < 1e-9 else Solid.makeCone(r0, r1, z1 - z0, Vec(x, y, z0))
def ring(ro, ri, z0, z1, x=0, y=0): return cyl(ro, z0, z1, x, y).cut(cyl(ri, z0 - 1, z1 + 1, x, y))
def box(x0, x1, y0, y1, z0, z1): return Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vec(x0, y0, z0))
def rod(r, p, d, h): return Solid.makeCylinder(r, h, Vec(*p), Vec(*d))
def rot(s, a): return s.rotate(Vec(0, 0, 0), Vec(0, 0, 1), a)
def pol(r, a): return r * cos(a), r * sin(a)
def holes(r, angs, d, z0, z1): return [cyl(d / 2, z0, z1, *pol(r, a)) for a in angs]
def prism(pts, z0, z1): return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0).val()
def hexa(af, z0, z1, x=0, y=0, turn=0): return prism([(x + af / math.sqrt(3) * cos(60 * i + turn), y + af / math.sqrt(3) * sin(60 * i + turn)) for i in range(6)], z0, z1)
def prism_y(pts_xz, y0, y1):
    """Polygon given in (x, z), extruded along y."""
    f = cq.Face.makeFromWires(cq.Wire.makePolygon([Vec(x, y0, z) for x, z in pts_xz], close=True)); return Solid.extrudeLinear(f, Vec(0, y1 - y0, 0))
def one(r):
    s = r.Solids(); return s[0] if len(s) == 1 else r
def fuse(a, *b): return one(a.fuse(*b).clean())
def cut(a, *b): return one(a.cut(*b).clean())
def revolve(pts_rz): return cq.Workplane("XZ").polyline(pts_rz).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
def slot(length, w, z0, z1, r, a, along=90):
    """Slot of total length centered at polar (r, a), long axis turned by `along` from the radial direction."""
    return cq.Workplane("XY", origin=(0, 0, z0)).slot2D(length, w).extrude(z1 - z0).val().moved(RZ(a) * T(r) * RZ(along))
def text(t, size, depth, x, y, z, turn=0, below=False):
    """Letters cut into a face at height z. below = face looks down (letters readable from below)."""
    out = []
    for s in cq.Workplane("XY").text(t, size, depth, font="Arial", kind="bold", combine=False).vals():
        s = s.moved(RX(180)).moved(T(z=depth)) if below else s.moved(T(z=-depth))
        out.append(s.moved(T(x, y, z) * RZ(turn)))
    return out
def _helix(r_open, r_tip, pitch, h):
    """Helical ridge with 55 deg flanks, open side at r_open (0.15 mm extra overlap), tip at r_tip, clipped to z = 0..h."""
    d = abs(r_tip - r_open); t = math.tan(math.radians(27.5)); w0, w1 = pitch / 2 + d * t + 0.3 * t, pitch / 2 - d * t
    r0 = r_open - 0.15 * (1 if r_tip > r_open else -1); n = h + 2 * pitch
    H = [cq.Wire.makeHelix(pitch, n, r).moved(T(z=o - pitch)) for r, o in ((r0, -w0 / 2), (r_tip, -w1 / 2), (r_tip, w1 / 2), (r0, w0 / 2))]
    F = [cq.Face.makeRuledSurface(H[i], H[(i + 1) % 4]) for i in range(4)]
    cap = lambda q: cq.Face.makeFromWires(cq.Wire.makePolygon([getattr(w, q)() for w in H], close=True))
    s = Solid.makeSolid(cq.Shell.makeShell(F + [cap("startPoint"), cap("endPoint")]))
    s = s if s.Volume() > 0 else cq.Shape.cast(s.wrapped.Reversed())
    return s.intersect(cyl(max(r_open, r_tip) + 3, 0, h))
def male_thread(size, h):
    D1, D0, p = L("thread." + size); a = L("thread.allow")
    return one(cyl(D0 / 2 - a, 0, h).fuse(_helix(D0 / 2 - a, D1 / 2 - a, p, h)))
def female_tools(size, h):
    """Bore and helix to cut, one after the other, from a body at z = 0..h (the helix start matches male_thread, turned by half a pitch)."""
    D1, D0, p = L("thread." + size); a = L("thread.allow")
    return cyl(D0 / 2 + a, -0.01, h), _helix(D0 / 2 + a, D1 / 2 + a, p, h)

# ------------------------------------------------------------ placements
def T(x=0, y=0, z=0): return Loc(Vec(x, y, z))
def RZ(a): return Loc(Vec(0, 0, 0), Vec(0, 0, 1), a)
def RX(a): return Loc(Vec(0, 0, 0), Vec(1, 0, 0), a)
def RY(a): return Loc(Vec(0, 0, 0), Vec(0, 1, 0), a)
def FL(z=0): return T(z=z) * RX(180)                         # upside down at height z; angle a becomes -a
def at(r, a, z, flip=False, spin=0): return RZ(a) * T(r, 0, z) * (RX(180) if flip else RZ(0)) * RZ(spin)

# ------------------------------------------------------------ registry
RHO = {"ASA": 1.13, "PETG": 1.25, "steel": 7.85, "stainless A2": 7.9, "aluminum": 2.70, "brass": 8.5, "polycarbonate": 1.20, "NBR rubber": 1.3, "cast iron": 7.2, "NdFeB": 7.5, "bearing steel": 7.8, "copper": 8.96}
REG = {}
class Part:
    def __init__(s, id, name, cat, mat, purpose, fn, rho=None, mass=None, mass_note=None, inst=(), role="product", prnt=None, print_loc=None, tol=0.03, vtol=0.12, qty=None, extra=None):
        s.__dict__.update(id=id, name=name, cat=cat, mat=mat, purpose=purpose, fn=fn, rho=RHO[rho or mat], mass=mass, mass_note=mass_note, inst=list(inst), role=role, prnt=prnt, print_loc=print_loc, tol=tol, vtol=vtol, qty=qty, extra=extra or {})
def part(id, name, cat, mat, purpose, **kw):
    def deco(fn):
        assert id not in REG, id
        REG[id] = Part(id, name, cat, mat, purpose, fn, **kw); return fn
    return deco
def I(name, loc, module, explode, config="core", rotating=False, step=0, **kw): return dict(name=name, loc=loc, module=module, config=config, explode=[float(x) for x in explode], rotating=rotating, step=step, **kw)
def per(cfgs, *inst):
    """Copies of an instance for several configurations; the configuration name is added to the instance name."""
    return [dict(x, name=f"{x['name']}_{c}", config=c) for c in cfgs for x in inst]
def PR(orient, walls=5, infill=40, pattern="gyroid", supports="no", layer=0.20, notes=""): return dict(orient=orient, walls=walls, infill=infill, pattern=pattern, supports=supports, layer=layer, notes=notes)
