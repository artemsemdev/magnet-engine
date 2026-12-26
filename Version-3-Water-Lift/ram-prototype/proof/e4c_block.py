"""Experiment 4c: does the concrete block crack at the hit of the water?   [SIM]
Finite elements, half of the block (it is the same left and right), second order tetrahedra. 1 bar of water pushes on chamber, riser and pipe; the rods pull at their lower nuts; the block lies on soil.
Compared: the first shape (an independent check found its wall beside the riser too thin) and the shape we build. Checked against the exact solution of a thick pipe. Writes e4c_block.json, about 1 minute."""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, gmsh
from scipy.sparse import diags
from scipy.sparse.linalg import cg
from skfem import *
from skfem.helpers import *
from skfem.models.elasticity import linear_elasticity, lame_parameters
H = os.path.dirname(os.path.abspath(__file__)); E, NU, BAR, SLOPE = 30e3, .2, .1, math.radians(22.)      # MPa; bar in MPa
FIRST = dict(name="first shape", rc=130., deep=265., zw=-215., xr=-322., rr=100., x0=-452., x1=205., by=205., z0=-330., bolt=170., nut=-275., bevel=0., foam=False, angles=(22.5, 67.5, 112.5, 157.5))
BUILD = dict(name="shape we build", rc=125., deep=350., zw=-242.5, xr=-322., rr=100., x0=-490., x1=200., by=200., z0=-415., bolt=165., nut=-275., bevel=30., foam=True, angles=(27., 63., 117., 153.))      # bevel: slope at the bottom of the chamber. foam: 3 mm of soft foam around the pipe except below the riser, so the plastic pipe carries its pressure alone
RP = 55.                                                                                       # radius of the drive pipe: the plastic does not help, on the safe side
def mesh(g, h, clip=None):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); o = gmsh.model.occ; c, s = math.cos(SLOPE), math.sin(SLOPE)
    if g == "ring": v = [(3, o.addCylinder(0, 0, 0, 0, 0, 100, 200))]; o.cut(v, [(3, o.addCylinder(0, 0, -1, 0, 0, 102, 100)), (3, o.addBox(-300, -300, -5, 600, 300, 110))])
    else:
        zp = lambda x: g["zw"] + (-g["rc"] - x) * s / c; v = [(3, o.addBox(g["x0"], 0, g["z0"], g["x1"] - g["x0"], g["by"], -g["z0"]))]; e = -g["rc"] + (35. if g["foam"] else 5.); a = g["x0"] - 80.; k = g["bevel"]
        cut = [(3, o.addCylinder(0, 0, -g["deep"] + k, 0, 0, g["deep"] - k + 1, g["rc"])), (3, o.addCylinder(a, 0, zp(a), e - a, 0, zp(e) - zp(a), RP))] + ([(3, o.addCone(0, 0, -g["deep"], 0, 0, k, g["rc"] - k, g["rc"]))] if k else []); up = o.addCylinder(g["xr"], 0, zp(g["xr"]) - 60, 0, 0, 61 - zp(g["xr"]), g["rr"]); low = o.addBox(g["xr"] - 300, -300, zp(g["xr"]) - 400, 600, 600, 400); o.rotate([(3, low)], g["xr"], 0, zp(g["xr"]), 0, 1, 0, SLOPE)
        w, _ = o.cut([(3, up)], [(3, low)]); o.cut(v, cut + w)                                  # the floor of the riser follows the middle of the pipe
    o.synchronize(); F = gmsh.model.mesh.field
    if g != "ring":
        near = []
        for _, q in gmsh.model.getEntities(1):
            b = gmsh.model.getBoundingBox(1, abs(q))
            if b[0] > g["x0"] + 1 and b[3] < g["x1"] - 1 and b[2] > g["z0"] + 1 : near.append(abs(q))
        f = F.add("Distance"); F.setNumbers(f, "CurvesList", near); F.setNumber(f, "Sampling", 80); t = F.add("Threshold"); F.setNumber(t, "InField", f); [F.setNumber(t, k, v_) for k, v_ in dict(SizeMin=h * .35, SizeMax=h, DistMin=8, DistMax=90).items()]; F.setAsBackgroundMesh(t)
    for k, v_ in {"Mesh.MeshSizeExtendFromBoundary": 0, "Mesh.MeshSizeFromPoints": 0, "Mesh.MeshSizeMax": h, "Mesh.Algorithm3D": 10}.items(): gmsh.option.setNumber(k, v_)
    gmsh.model.mesh.generate(3); nt, xyz, _ = gmsh.model.mesh.getNodes(); ix = {int(n): i for i, n in enumerate(nt)}; _, en = gmsh.model.mesh.getElementsByType(4); T = np.array([ix[int(n)] for n in en]).reshape(-1, 4).T; gmsh.finalize(); return MeshTet(np.asarray(xyz).reshape(-1, 3).T, T)
def solve(m, wet, pulls, soil):
    """wet(x): faces with 1 MPa of water. pulls: (x, y, z, N) at the nuts. soil: spring of the ground, N/mm3 (0: only held on the planes y = 0 and z = 0)."""
    e = ElementVector(ElementTetP2()); b = Basis(m, e, intorder=3); K = linear_elasticity(*lame_parameters(E, NU)).assemble(b); fb = FacetBasis(m, e, facets=m.facets_satisfying(wet, boundaries_only=True), intorder=4)
    f = LinearForm(lambda v, w: -dot(v, w.n)).assemble(fb); X = b.doflocs; k = np.arange(b.N) % 3; area = [float(np.sum(LinearForm(lambda v, w, i=i: -w.n[i] * v.value[i]).assemble(fb))) for i in range(3)]
    for x, y, z, F in pulls: sel = lambda q: ((q[0] - x) ** 2 + (q[1] - y) ** 2 < 25. ** 2) & (abs(q[2] - z) < 14.); vol = float(np.sum(LinearForm(lambda v, w: sel(w.x) * v.value[2]).assemble(b))); f += LinearForm(lambda v, w: F / vol * sel(w.x) * v.value[2]).assemble(b)
    D = (abs(X[1]) < 1e-6) & (k == 1)
    if soil: bot = X[2].min(); gb = FacetBasis(m, e, facets=m.facets_satisfying(lambda x: abs(x[2] - bot) < 1e-3, boundaries_only=True), intorder=4); K = K + BilinearForm(lambda u, v, w: soil * dot(u, v)).assemble(gb)
    else: D |= (abs(X[2]) < 1e-6) & (k == 2) | (abs(X[0]) < 1e-6) & (k == 0)
    A, r, u, I = condense(K, f, D=np.where(D)[0]); A = A.tocsr(); d = diags(1 / A.diagonal()); y, info = cg(A, r, rtol=1e-7, maxiter=20000, M=d); assert info == 0; u[I] = y
    g = grad(b.interpolate(u)); ep = .5 * (g + np.transpose(g, (1, 0, 2, 3))); la, mu = lame_parameters(E, NU); S = 2 * mu * ep; tr = ep[0, 0] + ep[1, 1] + ep[2, 2]
    for i in range(3): S[i, i] = S[i, i] + la * tr
    return np.moveaxis(np.asarray(S), (0, 1), (2, 3)), np.asarray(b.global_coordinates()), np.asarray(b.dx), area
def ring_check():
    """Pipe 200 / 400 mm under 1 bar inside: exact stress around the inner wall p (b² + a²) / (b² - a²)."""
    m = mesh("ring", 16.); S, X, _, _ = solve(m, lambda x: abs(np.hypot(x[0], x[1]) - 100.) < 1.2, [], 0.); r = np.hypot(X[0], X[1]); a = np.linalg.eigvalsh(S)[..., 2]; k = r < 104; rm = float(r[k].mean()); return round(float(a[k].mean()) * BAR, 4), round(BAR * 100 ** 2 / (200 ** 2 - 100 ** 2) * (1 + 200 ** 2 / rm ** 2), 4)
def block(g, h=34.):
    m = mesh(g, h); c, s = math.cos(SLOPE), math.sin(SLOPE); zp = lambda x: g["zw"] + (-g["rc"] - x) * s / c
    inch = lambda x: np.hypot(x[0], x[1]) < g["rc"] + .8; inr = lambda x: (np.hypot(x[0] - g["xr"], x[1]) < g["rr"] + .8) & (x[2] > zp(x[0]) - 1); pipe = lambda x: (np.hypot(x[1], (x[2] - zp(x[0])) * c) < RP + .8) & (x[0] < 0)
    wet = lambda x: (inch(x) | inr(x) | pipe(x) & ((abs(x[0] - g["xr"]) < g["rr"]) | (not g["foam"]))) & (abs(x[2]) > .5) & (abs(x[2] - g["z0"]) > .5) & (abs(x[0] - g["x0"]) > .5) & (x[1] > 1e-3)
    A, B = math.pi * (g["rc"] + 5) ** 2 / 8, math.pi * g["rr"] ** 2 / 4; pulls = [(g["bolt"] * math.cos(a), g["bolt"] * math.sin(a), g["nut"], A) for a in map(math.radians, g["angles"])] + [(g["xr"] + q * 92., 92., g["nut"], B) for q in (-1, 1)]
    S, X, dx, area = solve(m, wet, pulls, .05); p = np.linalg.eigvalsh(S)[..., 2] * BAR; away = np.all([(X[0] - q[0]) ** 2 + (X[1] - q[1]) ** 2 > 32. ** 2 for q in pulls], axis=0) | (X[2] > g["nut"] + 45)
    p = p * away; i = np.unravel_index(np.argmax(p), p.shape); reg = {"wall beside the riser, upstream": (X[0] < g["xr"] - g["rr"] * .8) & (X[2] > zp(g["x0"]) + RP / c), "strip above the pipe at the upstream face": (X[0] < g["x0"] + 25) & (X[1] < 40) & (X[2] > zp(g["x0"])), "edge where the pipe enters the chamber": (abs(np.hypot(X[0], X[1]) - g["rc"]) < 12) & (X[0] < 0) & (X[2] < g["zw"] + 80), "between riser and chamber": (X[0] > g["xr"] + g["rr"]) & (X[0] < -g["rc"]) & (X[1] < 60), "chamber wall, downstream": X[0] > 60, "bottom of the chamber": X[2] < -g["deep"]}
    mid = X[1] < 6                                                                               # force that wants to split the block along its middle, and the crack volume
    top = lambda k: float(np.sort(p[k])[-max(3, int(.002 * k.sum())):].mean()) if k.any() else 0.
    return dict(shape=g["name"], tets=int(m.nelements), concrete_l=round(float(dx.sum()) * 2e-6, 1), split_force_n_per_bar=round(area[1] * BAR), push_n_per_bar=round(2 * area[0] * BAR), highest_mpa_per_bar=round(float(p.max()), 3), at_mm=[round(float(X[k][i])) for k in range(3)], places_mpa_per_bar={k: round(top(v & away), 3) for k, v in reg.items()}, volume_above_0_4_mpa_per_bar_cm3=round(float((dx * (p > .4)).sum()) * 2e-3, 1))
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: q = ex.submit(ring_check); R = list(ex.map(block, [FIRST, BUILD])); a, b = q.result()
    print("thick pipe, 1 bar: simulated", a, "MPa, exact", b, "MPa"); [print(json.dumps(r, indent=1)) for r in R]
    json.dump(dict(evidence="[SIM]", check_thick_pipe_mpa=dict(simulated=a, exact=b), shapes=R), open(H + "/e4c_block.json", "w"), indent=1)
