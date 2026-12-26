"""Helpers and part registry for the test rig (CadQuery). Lengths in mm.
Assembly coordinates: z = shaft axis, z = 0 front (wet) face of the board, +z toward the person who looks at the wheel, x to the right, y up."""
import math, os, sys
import cadquery as cq
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BED = 256.
Vec, Solid, Loc = cq.Vector, cq.Solid, cq.Location
rad, deg = math.radians, math.degrees
sin = lambda a: math.sin(rad(a)); cos = lambda a: math.cos(rad(a))

# ------------------------------------------------------------ solids
def cyl(r, z0, z1, x=0, y=0): return Solid.makeCylinder(r, z1 - z0, Vec(x, y, z0))
def cone(r0, r1, z0, z1): return Solid.makeCone(r0, r1, z1 - z0, Vec(0, 0, z0))
def ring(ro, ri, z0, z1): return cyl(ro, z0, z1).cut(cyl(ri, z0 - 1, z1 + 1))
def box(x0, x1, y0, y1, z0, z1): return Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vec(x0, y0, z0))
def rod(r, p, d, h): return Solid.makeCylinder(r, h, Vec(*p), Vec(*d))
def pol(r, a): return r * cos(a), r * sin(a)
def prism(pts, z0, z1): return cq.Workplane("XY", origin=(0, 0, z0)).polyline([tuple(map(float, p)) for p in pts]).close().extrude(z1 - z0).val()
def prism_y(pts_xz, y0, y1): return Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon([Vec(x, y0, z) for x, z in pts_xz], close=True)), Vec(0, y1 - y0, 0))
def prism_x(pts_yz, x0, x1): return Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon([Vec(x0, y, z) for y, z in pts_yz], close=True)), Vec(x1 - x0, 0, 0))
def hexa(af, z0, z1, x=0, y=0): return prism([(x + af / math.sqrt(3) * cos(60 * i), y + af / math.sqrt(3) * sin(60 * i)) for i in range(6)], z0, z1)
def rbox(x0, x1, y0, y1, r, z0, z1): return cq.Workplane("XY", origin=((x0 + x1) / 2, (y0 + y1) / 2, z0)).rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges("|Z").fillet(r).val()
def revolve(pts_rz): return cq.Workplane("XZ").polyline(pts_rz).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
def one(r):
    s = r.Solids(); return s[0] if len(s) == 1 else r
def fuse(a, *b): return one(a.fuse(*b).clean())
def cut(a, *b): return one(a.cut(*b).clean())
def inter(a, b): return one(a.intersect(b).clean())
def rrect(x, y0, y1, z0, z1, r):
    """Rounded rectangle in the plane x = constant, always four lines and four arcs, so that a loft from round to square stays clean."""
    r = min(r, (y1 - y0) / 2 - .02, (z1 - z0) / 2 - .02); q = r * (1 - math.sqrt(.5)); P = lambda y, z: Vec(x, y, z); L, A = cq.Edge.makeLine, cq.Edge.makeThreePointArc
    return cq.Wire.assembleEdges([L(P(y0 + r, z0), P(y1 - r, z0)), A(P(y1 - r, z0), P(y1 - q, z0 + q), P(y1, z0 + r)), L(P(y1, z0 + r), P(y1, z1 - r)), A(P(y1, z1 - r), P(y1 - q, z1 - q), P(y1 - r, z1)),
                                  L(P(y1 - r, z1), P(y0 + r, z1)), A(P(y0 + r, z1), P(y0 + q, z1 - q), P(y0, z1 - r)), L(P(y0, z1 - r), P(y0, z0 + r)), A(P(y0, z0 + r), P(y0 + q, z0 + q), P(y0 + r, z0))])
def loft(wires): return Solid.makeLoft(wires, True)
def hermite(p0, m0, p1, m1, n=24):
    """Smooth curve y(x) between two points with given slopes."""
    (x0, y0), (x1, y1) = p0, p1; h = x1 - x0; o = []
    for i in range(n + 1):
        u = i / n; o.append((x0 + h * u, (2 * u ** 3 - 3 * u ** 2 + 1) * y0 + (u ** 3 - 2 * u ** 2 + u) * h * m0 + (3 * u ** 2 - 2 * u ** 3) * y1 + (u ** 3 - u ** 2) * h * m1))
    return o
def smooth(r0, r1, z0, z1, n=20):
    """Points (radius, height) of a round contraction without a kink."""
    return [(r, z) for z, r in hermite((z0, r0), 0, (z1, r1), 0, n)]

# ------------------------------------------------------------ placements
def T(x=0, y=0, z=0): return Loc(Vec(x, y, z))
def RZ(a): return Loc(Vec(0, 0, 0), Vec(0, 0, 1), a)
def RX(a): return Loc(Vec(0, 0, 0), Vec(1, 0, 0), a)
def RY(a): return Loc(Vec(0, 0, 0), Vec(0, 1, 0), a)
def frame(origin, z, y):
    """Place a part so that its z axis points along z and its y axis along y."""
    x = Vec(*y).cross(Vec(*z)); return Loc(cq.Plane(origin=tuple(origin), xDir=x.toTuple(), normal=tuple(z)))

# ------------------------------------------------------------ registry
RHO = {"PETG": 1.27, "steel": 7.85, "stainless steel": 7.9, "aluminum": 2.70, "NdFeB": 7.5, "bearing steel": 6.0, "plywood": .68}
REG = {}
class Part:
    def __init__(s, id, name, mat, purpose, fn, inst=(), prnt=None, print_loc=None, qty=None, tol=.04, ang=.12, moves=False):
        s.__dict__.update(id=id, name=name, mat=mat, rho=RHO[mat], purpose=purpose, fn=fn, inst=list(inst), prnt=prnt, print_loc=print_loc, qty=qty or len(inst), tol=tol, ang=ang, moves=moves)
def part(id, name, mat, purpose, **kw):
    def deco(fn):
        assert id not in REG, id
        REG[id] = Part(id, name, mat, purpose, fn, **kw); return fn
    return deco
def I(loc, heads="ABC"): return dict(loc=loc, heads=heads)                      # heads: in which of the three set-ups this copy is present
def PR(orient, walls=4, infill=25, brim=0, layer=.2, notes=""): return dict(orient=orient, walls=walls, infill=infill, brim=brim, layer=layer, supports="no", pattern="gyroid", top_bottom=5, notes=notes)
