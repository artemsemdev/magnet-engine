"""Experiment 4: does the steel lid of the valve chamber survive 55 million beats a year?   [SIM]
Finite elements, whole plate, second order tetrahedra. The water pushes the lid up, eight M16 bolts hold it, the four shut discs push on the edges of their holes, a small hole G 1/4 holds the pressure sensor. Checked against the exact solution of a round plate. Writes e4_lid.json, about 20 s."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, gmsh
from skfem import *
from skfem.helpers import *
from skfem.models.elasticity import linear_elasticity, lame_parameters
H = os.path.dirname(os.path.abspath(__file__)); E, NU, BAR = 210e3, .3, .1                    # MPa, bar in MPa
def grid(size, t, holes, bolts, h, round_=False):
    """holes: (x, y, r); bolts the same. Returns the mesh in mm."""
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); o = gmsh.model.occ
    p = o.addCylinder(0, 0, 0, 0, 0, t, size / 2) if round_ else o.addBox(-size / 2, -size / 2, 0, size, size, t); cut = [(3, o.addCylinder(x, y, -1, 0, 0, t + 2, r)) for x, y, r in holes + bolts]
    if cut: o.cut([(3, p)], cut)
    o.synchronize(); F = gmsh.model.mesh.field; cs = [abs(c) for _, c in gmsh.model.getEntities(1)]; near = []
    for c in cs:
        a = gmsh.model.getBoundingBox(1, c)
        if a[3] - a[0] < 100 and a[5] - a[2] < 1: near.append(c)
    if near: f = F.add("Distance"); F.setNumbers(f, "CurvesList", near); F.setNumber(f, "Sampling", 60); g = F.add("Threshold"); F.setNumber(g, "InField", f); [F.setNumber(g, k, v) for k, v in dict(SizeMin=h * .5, SizeMax=h, DistMin=4, DistMax=30).items()]; F.setAsBackgroundMesh(g)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0); gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0); gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.Algorithm3D", 10); gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes(); ix = {int(n): i for i, n in enumerate(nt)}; _, en = gmsh.model.mesh.getElementsByType(4); T = np.array([ix[int(n)] for n in en]).reshape(-1, 4).T; gmsh.finalize(); return MeshTet(np.asarray(xyz).reshape(-1, 3).T, T)
def solve(m, t, area, hold, extra=None):
    """area(x, y): lower face under pressure. hold(x, y, z): points that cannot move up. extra: list of (selector, force N)."""
    e = ElementVector(ElementTetP2()); b = Basis(m, e, intorder=3); K = linear_elasticity(*lame_parameters(E, NU)).assemble(b); f = np.zeros(b.N)
    def push(sel, p): fb = FacetBasis(m, e, facets=m.facets_satisfying(sel, boundaries_only=True), intorder=4); one = LinearForm(lambda v, w: p * v.value[2]).assemble(fb); return one, float(np.sum(LinearForm(lambda v, w: 1. * v.value[2]).assemble(fb)))
    on = lambda x: (abs(x[2]) < 1e-6); v, A = push(lambda x: on(x) & area(x[0], x[1]), 1.); f += v; total = A
    for sel, F in extra or []: v, a = push(lambda x, s=sel: on(x) & s(x[0], x[1]), 1.); f += v * F / a; total += F
    X = b.doflocs; fix = hold(X); D = np.where(fix & (np.arange(b.N) % 3 == 2))[0]; z = [int(np.argmin(np.hypot(X[0], X[1] - y0) + abs(X[2]) + 1e6 * (np.arange(b.N) % 3 != k))) for k, y0 in ((0, 150.), (1, 150.), (0, -150.))]
    u = __import__("skfem").solve(*condense(K, f, D=np.unique(np.r_[D, z]))); g = grad(b.interpolate(u)); ep = .5 * (g + np.transpose(g, (1, 0, 2, 3))); la, mu = lame_parameters(E, NU); s = 2 * mu * ep; tr = ep[0, 0] + ep[1, 1] + ep[2, 2]
    for i in range(3): s[i, i] = s[i, i] + la * tr
    S = np.moveaxis(np.asarray(s), (0, 1), (2, 3)); xq = np.asarray(b.global_coordinates()); return total, u, S, xq, X
def disc_check():
    """Round plate, 300 mm, 10 mm, held at its rim, 1 bar. Exact: 3 (3 + v) p R² / (8 t²) in the middle."""
    m = grid(300, 10., [], [], 14., True); F, u, S, X, _ = solve(m, 10., lambda x, y: x * 0 == 0, lambda X: np.hypot(X[0], X[1]) > 149.); mid = np.hypot(X[0], X[1]) < 12; top = X[2] > 0; z = X[2] - 5; s = S[..., 0, 0]; k = np.sum((s * z)[mid]) / np.sum((z * z)[mid]) * 5; return round(float(k * BAR), 2), round(3 * (3 + NU) * BAR * 150 ** 2 / (8 * 100), 2)
def lid(t, size=370., chamber=125., pitch=66., hole=31.5, disc=40., bolt=165., h=11.):
    H4 = [(pitch * math.cos(a), pitch * math.sin(a), hole) for a in (math.pi / 4 + k * math.pi / 2 for k in range(4))]; B8 = [(bolt * math.cos(a), bolt * math.sin(a), 8.75) for a in (math.radians(q + 90 * k) for k in range(4) for q in (27, 63))]
    port = (100. * math.cos(math.radians(202.)), 100. * math.sin(math.radians(202.)), 6.6); m = grid(size, t, H4 + [port], B8, h); r2 = lambda x, y, q: (x - q[0]) ** 2 + (y - q[1]) ** 2; wet = lambda x, y: (x * x + y * y < (chamber + 5) ** 2) & np.all([r2(x, y, q) > disc ** 2 for q in H4], axis=0)
    seats = [(lambda x, y, q=q: r2(x, y, q) < disc ** 2, math.pi * disc ** 2) for q in H4]; F, u, S, X, _ = solve(m, t, wet, lambda X: (abs(X[2] - t) < 1e-6) & np.any([(X[0] - q[0]) ** 2 + (X[1] - q[1]) ** 2 < 15. ** 2 for q in B8], axis=0), seats)
    p = np.linalg.eigvalsh(S); far = np.all([r2(X[0], X[1], q) > 19. ** 2 for q in B8], axis=0); s1 = np.abs(p).max(-1) * far; i = np.unravel_index(np.argmax(s1), s1.shape); atb = np.abs(p).max(-1) * ~far
    return dict(thickness_mm=t, tets=m.nelements, load_n_per_bar=round(F * BAR), bolt_n_per_bar=round(F * BAR / 8), stress_mpa_per_bar=round(float(s1.max()) * BAR, 1), at_mm=[round(float(X[k][i])) for k in range(3)], stress_at_bolts_mpa_per_bar=round(float(np.percentile(atb[atb > 0], 99.5)) * BAR, 1), bends_mm_per_bar=round(float(np.abs(u[2::3]).max()) * BAR, 3), weight_kg=round((size ** 2 - sum(math.pi * q[2] ** 2 for q in H4 + B8)) * t * 7.85e-6, 1))
if __name__ == "__main__":
    a, b = disc_check(); print("round plate, 1 bar: simulated", a, "MPa, exact", b, "MPa"); R = []
    ts = [float(sys.argv[1])] if len(sys.argv) > 1 else [10., 12., 15.]
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(lid, ts))
    [print(q) for q in R]
    if len(sys.argv) == 1: json.dump(dict(evidence="[SIM]", check_round_plate_mpa=dict(simulated=a, exact=b), lids=R), open(H + "/e4_lid.json", "w"), indent=1)
