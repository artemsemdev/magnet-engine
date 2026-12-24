"""3-D nonlinear magnetostatic FEM of the AFPM air gap (gmsh + scikit-fem).   [SIM]

Total scalar potential phi, H = -grad(phi), B = mu(H) H + Br in the magnet.
Symmetry: half a pole pitch in theta (pole axis: natural, pole boundary: phi = 0) and
half the machine in z (stator mid plane: phi = 0). Steel uses a B-H curve, Picard iteration.
Purpose: test the mu -> infinity image model in afpm_core.py and read the real steel flux density.  Output: em_fem3d.json
"""
import os, sys, json, math, tempfile, time
os.environ.setdefault("OMP_NUM_THREADS", "4")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../04-Calculations"))
import numpy as np, gmsh
from skfem import *
from skfem.helpers import dot, grad
from skfem.io.meshio import from_meshio
import meshio
from afpm_core import Geom, build, coil_data, coil_leg_width, b_field, _dist_outside, _hole_polygon, MU0

# Typical low-carbon hot-rolled steel (S235 / AISI 1010 class) initial magnetization curve, textbook values
BH_B = np.array([0, 0.3, 0.6, 0.9, 1.1, 1.3, 1.45, 1.55, 1.65, 1.75, 1.85, 2.0, 2.15])
BH_H = np.array([0, 100, 170, 260, 370, 620, 1200, 2200, 4200, 7500, 13000, 30000, 80000.0])

def mu_of_H(H):
    Hs = np.maximum(H, 1.0)
    B = np.where(Hs < BH_H[-1], np.interp(Hs, BH_H, BH_B), BH_B[-1] + MU0 * (Hs - BH_H[-1]))
    return B / Hs

def mesh(g: Geom, r_i, r_o, lc=1.5, path=os.path.join(tempfile.gettempdir(), "afpm.msh"), shaft_hole=None):
    """z = 0 stator mid plane, rotor above. Wedge 0..pi/poles, theta = 0 is the pole axis."""
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("m"); o = gmsh.model.occ
    a = math.pi / g.poles; z1 = g.gap_mm / 2; z2 = z1 + g.mag_h; z3 = z2 + g.iron_h; Zt = z3 + 30; Ro = r_o + 35; Ri = max(r_i - 25, 4)
    def wedge(r0, r1, za, zb):
        p = [o.addPoint(r * math.cos(t), r * math.sin(t), za) for r, t in ((r0, 0), (r1, 0), (r1, a), (r0, a))]
        c = o.addPoint(0, 0, za)
        l = [o.addLine(p[0], p[1]), o.addCircleArc(p[1], c, p[2]), o.addLine(p[2], p[3]), o.addCircleArc(p[3], c, p[0])]
        s = o.addPlaneSurface([o.addCurveLoop(l)]); return [e for e in o.extrude([(2, s)], 0, 0, zb - za) if e[0] == 3][0]
    air = wedge(Ri, Ro, 0, Zt); fe = wedge(r_i, r_o, z2, z3)
    if g.shape == "disc": mag = (3, o.addCylinder(g.r_mean, 0, z1, 0, 0, g.mag_h, g.mag_t / 2))
    else: mag = (3, o.addBox(g.r_mean - g.mag_r / 2, -g.mag_t / 2, z1, g.mag_r, g.mag_t, g.mag_h))
    cut = wedge(Ri, Ro, z1, z2); mag = o.intersect([mag], [cut])[0][0]
    o.fragment([air], [fe, mag]); o.synchronize()
    tags = {}
    for d, v in gmsh.model.getEntities(3):
        x, y, z = o.getCenterOfMass(3, v); m = o.getMass(3, v)
        r = math.hypot(x, y)
        if z2 < z < z3 and r_i < r < r_o and m < (r_o ** 2 - r_i ** 2) * a / 2 * g.iron_h * 1.01: tags[v] = 2
        elif z1 < z < z2 and abs(r - g.r_mean) < 3 and m < 1.02 * (math.pi * g.mag_t ** 2 / 8 if g.shape == "disc" else g.mag_r * g.mag_t / 2) * g.mag_h: tags[v] = 3
        else: tags[v] = 1
    for t in (1, 2, 3): gmsh.model.addPhysicalGroup(3, [v for v, k in tags.items() if k == t], t)
    assert sorted(tags.values()).count(2) == 1 and sorted(tags.values()).count(3) == 1, tags
    f = gmsh.model.mesh.field; b = f.add("Box")
    for k, v in dict(VIn=lc, VOut=8, XMin=r_i, XMax=r_o + 4, YMin=-1, YMax=60, ZMin=0, ZMax=z3 + 1, Thickness=15).items(): f.setNumber(b, k, v)
    f.setAsBackgroundMesh(b)
    for k in ("MeshSizeExtendFromBoundary", "MeshSizeFromPoints", "MeshSizeFromCurvature"): gmsh.option.setNumber("Mesh." + k, 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10); gmsh.option.setNumber("General.NumThreads", 6)
    gmsh.model.mesh.generate(3); gmsh.option.setNumber("Mesh.MshFileVersion", 2.2); gmsh.write(path); gmsh.finalize()
    m = meshio.read(path); tet = m.cells_dict["tetra"]; tag = m.cell_data_dict["gmsh:physical"]["tetra"]
    used = np.unique(tet); re = np.full(len(m.points), -1); re[used] = np.arange(len(used))
    M = MeshTet(m.points[used].T * 1e-3, re[tet].T)
    # skfem may reorder; recover tags through centroids
    from scipy.spatial import cKDTree
    cen = m.points[tet].mean(1) * 1e-3; _, idx = cKDTree(cen).query(M.p[:, M.t].mean(1).T); return M, tag[idx], a

def solve_fem(g, r_i, r_o, lc=1.5, verbose=True):
    t0 = time.time(); M, tag, a = mesh(g, r_i, r_o, lc)
    V = Basis(M, ElementTetP2(), intorder=3); th = lambda x: np.arctan2(x[1], x[0])
    D = V.get_dofs(lambda x: (abs(x[2]) < 1e-7) | (abs(th(x) - a) < 1e-6)).all()
    Br = np.zeros((3,) + V.X.shape[-1:] ) if False else None
    mag = (tag == 3)[:, None] * 1.0; fe = tag == 2
    @LinearForm
    def rhs(v, w): return w.br * grad(v)[2]
    @BilinearForm
    def K(u, v, w): return w.mu * dot(grad(u), grad(v))
    f = rhs.assemble(V, br=mag * g.Br * np.ones((1, V.X.shape[1])))
    mu = np.full((M.nelements, V.X.shape[1]), MU0); mu[fe] = 1000 * MU0
    from scipy.sparse.linalg import splu, cg, LinearOperator
    from scipy.sparse import diags
    x = np.zeros(V.N); I = V.complement_dofs(D); hist = []
    for it in range(25):
        A = K.assemble(V, mu=mu); Aii = A[I][:, I]
        if it == 0: lu = splu(Aii.tocsc(), permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0, options=dict(SymmetricMode=True)); 
        xi, info = cg(Aii, f[I], x0=x[I], M=LinearOperator(Aii.shape, lu.solve), rtol=1e-8, maxiter=300); assert info == 0
        d = np.linalg.norm(xi - x[I]) / np.linalg.norm(xi); x[I] = xi; hist.append(d)
        H = np.sqrt((V.interpolate(x).grad ** 2).sum(0)); mn = mu_of_H(H[fe]); mu[fe] = np.sqrt(mu[fe] * mn)
        if d < 1e-4: break
    G = V.interpolate(x).grad; B = -mu * G; B[2] += mag * g.Br
    Bfe = np.sqrt((B[:, fe] ** 2).sum(0)); vol = V.dx[fe]
    if verbose: print(f"  {M.nelements} tets, {V.N} dofs, {it+1} Picard its (last change {d:.1e}), {time.time()-t0:.1f} s")
    o = np.argsort(Bfe.ravel()); cw = np.cumsum(vol.ravel()[o]) / vol.sum()
    return dict(M=M, V=V, x=x, tag=tag, a=a, mu=mu, Bfe_max=float(Bfe.ravel()[o][np.searchsorted(cw, 0.999)]), Bfe_p95=float(Bfe.ravel()[o][np.searchsorted(cw, 0.95)]),
                energy_history=hist, dofs=int(V.N))

def probe_Bz(s, P_mm):
    """Bz in air at points (mm), z measured from the stator mid plane."""
    V = s["V"]; from skfem import MeshTet
    cells = s["M"].element_finder(mapping=V.mapping)(*(P_mm.T * 1e-3)); pts = V.mapping.invF((P_mm.T * 1e-3)[:, :, None], tind=cells)
    dz = np.zeros(len(P_mm))
    for i in range(V.Nbfun):
        gb = V.elem.gbasis(V.mapping, pts, i, tind=cells)[0].grad
        dz += s["x"][V.element_dofs[i, cells]] * gb[2, :, 0]
    return -MU0 * dz

def ke_from_fem(s, g, nz=3, nr=41, nq=10, nmax=1):
    c = coil_data(g); r = np.linspace(c["r_in"], c["r_out"], nr); th = (np.arange(nq) + .5) * s["a"] / nq
    x, w = np.polynomial.legendre.leggauss(nz); z = g.coil_h / 4 * (x + 1); w = w / 2          # symmetric half
    R, T, Z = np.meshgrid(r, th, z, indexing="ij")
    B = probe_Bz(s, np.stack([R * np.cos(T), R * np.sin(T), Z], -1).reshape(-1, 3)).reshape(R.shape) @ w
    b1 = 2 / nq * B @ np.cos(g.p * th)
    t2 = np.linspace(-np.pi / g.coils * 1.15, np.pi / g.coils * 1.15, 161); RR, T2 = np.meshgrid(r, t2, indexing="ij")
    dens = 1 - np.clip(_dist_outside(_hole_polygon(g), RR * np.cos(T2), RR * np.sin(T2)) / c["leg"], 0, 1)
    lam = np.trapezoid(b1 * np.trapezoid(dens * np.cos(g.p * T2), t2, axis=1) * r, r) * 1e-6
    return g.p * lam * c["turns"] * g.coil_per_phase

if __name__ == "__main__":
    sys.path.insert(0, os.path.join(HERE, "../03-Engineering")); from make_params import geom, P
    g = geom(); m = build(g); s = solve_fem(g, P["rotor"]["disc_bore"] / 2, P["rotor"]["disc_od"] / 2, lc=2.0); zc = float(probe_Bz(s, np.array([[g.r_mean, 0.01, 0.01]]))[0]); ke = float(ke_from_fem(s, g))
    r = dict(evidence="[SIM]", note="3-D nonlinear field against the image model of afpm_core.py; fundamental of the EMF, reference winding", B_midgap_T=dict(image_model=round(float(m.B_gap_pk), 4), fem=round(zc, 4), deviation_pct=round(100 * (zc / m.B_gap_pk - 1), 1)),
             ke_phase_peak_Vs_per_rad=dict(image_model=round(float(m.ke_ph_pk), 4), fem=round(ke, 4), deviation_pct=round(100 * (ke / m.ke_ph_pk - 1), 1)), steel_flux_density_T=dict(p95=round(float(s["Bfe_p95"]), 2), highest=round(float(s["Bfe_max"]), 2)))
    json.dump(r, open(os.path.join(HERE, "em_fem3d.json"), "w"), indent=1); print(json.dumps(r, indent=1))
