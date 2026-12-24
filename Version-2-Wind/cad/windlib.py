"""Shared sizes, helpers and part registry for the CAD of the wind generator WG-24.
Assembly coordinates in mm: origin where the height of the rotor axis meets the yaw axis, x along the rotor axis into the wind, y to the right for a person who looks downwind, z up.
Rotor frame: origin on the rotor axis, x upwind along the (tilted) axis. Seen from the wind side the rotor turns clockwise, that is negative about x.
Sizes: design_params.json (whole machine), cad_local_params.json (CAD details), structure_sizes.json (tubes, plates, bolts from the structure calculation)."""
import os, sys, json, math
import cadquery as cq
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
P = json.load(open(os.path.join(ROOT, "design_params.json"))); RO, G, D, TW = P["rotor"], P["generator"], P["derived"], P["tower"]; BED = P["printer"]["bed"][0]
_L = json.load(open(os.path.join(HERE, "cad_local_params.json"))); _S = json.load(open(os.path.join(HERE, "structure_sizes.json")))
def L(key): g, k = key.split("."); return _L[g][k]["value"]
def S(key): g, k = key.split("."); return _S[g][k]["value"]
def assumed(): return [dict(size=f"{g}.{k}", value=v["value"], note=v.get("note", "")) for g, d in _S.items() if isinstance(d, dict) for k, v in d.items() if isinstance(v, dict) and v.get("source") == "assumed"]
Vec, Solid, Loc = cq.Vector, cq.Solid, cq.Location
sin = lambda a: math.sin(math.radians(a)); cos = lambda a: math.cos(math.radians(a))

# ------------------------------------------------------------ geometry helpers (axis z unless stated)
def cyl(r, z0, z1, x=0, y=0): return Solid.makeCylinder(r, z1 - z0, Vec(x, y, z0))
def cone(r0, r1, z0, z1, x=0, y=0): return cyl(r0, z0, z1, x, y) if abs(r0 - r1) < 1e-9 else Solid.makeCone(r0, r1, z1 - z0, Vec(x, y, z0))
def ring(ro, ri, z0, z1, x=0, y=0): return cyl(ro, z0, z1, x, y).cut(cyl(ri, z0 - 1, z1 + 1, x, y))
def box(x0, x1, y0, y1, z0, z1): return Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vec(x0, y0, z0))
def rod(r, p, d, h): return Solid.makeCylinder(r, h, Vec(*p), Vec(*d))
def tube(ro, ri, p, d, h): return rod(ro, p, d, h).cut(rod(ri, tuple(a - b for a, b in zip(p, d)), d, h + 2))
def rot(s, a): return s.rotate(Vec(0, 0, 0), Vec(0, 0, 1), a)
def pol(r, a): return r * cos(a), r * sin(a)
def holes(r, angs, d, z0, z1): return [cyl(d / 2, z0, z1, *pol(r, a)) for a in angs]
def prism(pts, z0, z1): return cq.Workplane("XY", origin=(0, 0, z0)).polyline([tuple(map(float, p)) for p in pts]).close().extrude(z1 - z0).val()
def hexa(af, z0, z1, x=0, y=0, turn=0): return prism([(x + af / math.sqrt(3) * cos(60 * i + turn), y + af / math.sqrt(3) * sin(60 * i + turn)) for i in range(6)], z0, z1)
def one(r):
    s = r.Solids(); return s[0] if len(s) == 1 else r
def fuse(a, *b): return one(a.fuse(*b).clean())
def cut(a, *b): return one(a.cut(*b).clean())
def inter(a, b): return one(a.intersect(b).clean())
def revolve(pts_rz): return cq.Workplane("XZ").polyline(pts_rz).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
def sector(ro, ri, a0, a1, z0, z1):
    """Ring sector from angle a0 to a1 (less than 180 degrees)."""
    m = (a0 + a1) / 2; w = cq.Workplane("XY", origin=(0, 0, z0)).moveTo(*pol(ri, a0)).lineTo(*pol(ro, a0)).threePointArc(pol(ro, m), pol(ro, a1)).lineTo(*pol(ri, a1)).threePointArc(pol(ri, m), pol(ri, a0)).close(); return w.extrude(z1 - z0).val()
def rbox(lx, ly, r, z0, z1, x=0, y=0):
    """Plate with rounded corners, centered at x, y."""
    return cq.Workplane("XY", origin=(x, y, z0)).rect(lx, ly).extrude(z1 - z0).edges("|Z").fillet(r).val()
def text(t, size, depth, x, y, z, turn=0, below=False):
    """Letters cut into a face at height z. below = the face looks down."""
    out = []
    for s in cq.Workplane("XY").text(t, size, depth + .01, font="Arial", kind="bold", combine=False).vals():
        s = s.moved(RX(180)).moved(T(z=depth)) if below else s.moved(T(z=-depth)); out.append(s.moved(T(x, y, z) * RZ(turn)))
    return out

# ------------------------------------------------------------ placements
def T(x=0, y=0, z=0): return Loc(Vec(x, y, z))
def RZ(a): return Loc(Vec(0, 0, 0), Vec(0, 0, 1), a)
def RX(a): return Loc(Vec(0, 0, 0), Vec(1, 0, 0), a)
def RY(a): return Loc(Vec(0, 0, 0), Vec(0, 1, 0), a)
AX = Loc(cq.Plane(origin=(0, 0, 0), xDir=(0, 0, 1), normal=(1, 0, 0)))              # turns a part with axis z into a part on the rotor axis: z -> x, x -> z, y -> -y ... see check in verify_cad.py
FLIP = RX(180)

# ------------------------------------------------------------ registry
RHO = {"ASA": 1.13, "PETG": 1.25, "steel": 7.85, "stainless steel": 7.9, "aluminum": 2.70, "NdFeB": 7.5, "copper": 8.96, "epoxy resin": 1.15, "glass fiber rod": 1.9, "rubber": 1.2, "POM": 1.41, "cast iron": 7.2, "carbon fiber": 1.6, "plain bearing filament": 1.4, "aluminum composite": 1.27}
REG = {}
class Part:
    def __init__(s, id, name, cat, mat, purpose, fn, mass=None, mass_note=None, inst=(), role="product", prnt=None, print_loc=None, tol=0.05, vtol=0.12, qty=None, sources=(), extra=None, ang=.15):
        s.__dict__.update(id=id, name=name, cat=cat, mat=mat, purpose=purpose, fn=fn, rho=RHO[mat], mass=mass, mass_note=mass_note, inst=list(inst), role=role, prnt=prnt, print_loc=print_loc, tol=tol, vtol=vtol, ang=ang, qty=qty, sources=list(sources), extra=extra or {})
def part(id, name, cat, mat, purpose, **kw):
    """cat: printed, laser, bought, coil, magnet, cast, fastener.   sources: names of the structure sizes that the part uses."""
    def deco(fn):
        assert id not in REG, id
        REG[id] = Part(id, name, cat, mat, purpose, fn, **kw); return fn
    return deco
def I(name, loc, group, step=0, **kw): return dict(name=name, loc=loc, group=group, step=step, **kw)             # group: rotor (turns), head (yaws), tail (swings on the hinge), mast (fixed)
def PR(orient, walls=4, infill=40, pattern="gyroid", supports="no", layer=0.20, brim=0, top_bottom=5, notes=""): return dict(orient=orient, walls=walls, infill=infill, pattern=pattern, supports=supports, layer=layer, brim=brim, top_bottom=top_bottom, notes=notes)

# ------------------------------------------------------------ main positions (assembly coordinates)
FRAME = T(0, S("layout.rotor_offset_y"), 0)                                                       # frame H of the structure calculation (origin on the rotor axis beside the yaw axis) -> assembly
HEAD = FRAME * RY(-RO["tilt_deg"])                                                               # rotor frame R -> assembly; the axis rises toward the wind
def ONAX(x=0.0, a=0.0): return HEAD * RX(a) * T(x) * AX                                          # part with axis z -> rotor axis, its z = 0 at position x on the axis. Angle 0 is up, positive angles go to the left for a person who looks downwind
def BLADE(a): return HEAD * RX(-a) * T(S("layout.rotor_plane_x"))                                # blade frame -> assembly; blade 1 points up, a counts in the direction of rotation
BL = [360 / RO["blades"] * k for k in range(RO["blades"])]
