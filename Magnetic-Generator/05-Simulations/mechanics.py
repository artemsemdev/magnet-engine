"""Mechanical checks: disc deflection under magnetic pull, centrifugal load, printed cage, shaft critical speed,
bearing life and friction, unbalance, containment.    Evidence: [CALC] closed form, [SIM] for the FEM parts."""
import os, sys, json, math
os.environ.setdefault("OMP_NUM_THREADS", "4")
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from scipy.sparse.linalg import splu
from skfem import *
from skfem.helpers import *
P = json.load(open(os.path.join(HERE, "../03-Engineering/design_params.json"))); D = P["derived"]
AL = json.load(open(os.path.join(HERE, "../04-Calculations/materials/allowables.json")))
W = lambda rpm: rpm * math.pi / 30
R, M, S, B = P["rotor"], P["magnets"], P["stator"], P["bearings"]

def axisym(r0, r1, h, E, nu, rho, rpm, p_ax=None, fix_r=None, extra_rho=None, nr=60, nz=6):
    """Axisymmetric linear elasticity (r, z), P2. Body force rho w^2 r, optional axial traction p_ax(r) on z = h (Pa), clamped z at r <= fix_r on z = 0."""
    m = MeshQuad.init_tensor(np.linspace(r0, r1, nr + 1), np.linspace(0, h, nz + 1)); V = Basis(m, ElementVector(ElementQuad2()), intorder=4)
    lam, mu = E * nu / (1 + nu) / (1 - 2 * nu), E / 2 / (1 + nu); w2 = W(rpm) ** 2
    @BilinearForm
    def K(u, v, w):
        r = w.x[0]; g, k = grad(u), grad(v); et, ft = u[0] / r, v[0] / r; tr = g[0, 0] + g[1, 1] + et; tk = k[0, 0] + k[1, 1] + ft
        return (lam * tr * tk + 2 * mu * (g[0, 0] * k[0, 0] + g[1, 1] * k[1, 1] + et * ft + .5 * (g[0, 1] + g[1, 0]) * (k[0, 1] + k[1, 0]))) * r
    @LinearForm
    def F(v, w): return (rho + (extra_rho(w.x[0]) if extra_rho else 0)) * w2 * w.x[0] ** 2 * v[0]
    f = F.assemble(V)
    if p_ax:
        T = FacetBasis(m, V.elem, facets=m.facets_satisfying(lambda x: abs(x[1] - h) < 1e-9))
        f = f + LinearForm(lambda v, w: p_ax(w.x[0]) * v[1] * w.x[0]).assemble(T)
    d = V.get_dofs(lambda x: (x[0] <= (fix_r or r0) + 1e-9) & (abs(x[1]) < 1e-9)).all(["u^2"]) if fix_r else V.get_dofs(lambda x: (abs(x[0] - r0) < 1e-9) & (abs(x[1]) < 1e-9)).all(["u^2"])
    u = solve(*condense(K.assemble(V), f, D=d)); q = V.interpolate(u); g = q.grad; r = V.global_coordinates().value[0]
    er, ez, et, gz = g[0, 0], g[1, 1], np.asarray(q)[0] / r, g[0, 1] + g[1, 0]; tr = er + ez + et
    sr, sz, st, tz = lam * tr + 2 * mu * er, lam * tr + 2 * mu * ez, lam * tr + 2 * mu * et, mu * gz
    vm = np.sqrt(.5 * ((sr - sz) ** 2 + (sz - st) ** 2 + (st - sr) ** 2) + 3 * tz ** 2)
    nod = u[V.nodal_dofs]; return dict(vm=float(vm.max()) / 1e6, hoop=float(st.max()) / 1e6, ur_max=float(abs(nod[0]).max()) * 1e6, uz_max=float(abs(nod[1]).max()) * 1e6)

out = {"evidence": "[CALC]/[SIM]; no physical test"}
# --- rotor masses
rho_fe, ro, ri, t = 7850, R["disc_od"] / 2e3, R["disc_bore"] / 2e3, R["disc_thickness"] / 1e3
m_disc = math.pi * (ro ** 2 - ri ** 2) * t * rho_fe; m_mag = D["mass_magnets_kg"] / 2
asa = AL["ASA"]; rc_o, rc_i, tc = R["cage_od"] / 2e3, R["cage_id"] / 2e3, R["cage_thickness"] / 1e3
A_pock = 16 * math.pi * (M["pocket_diameter"] / 2e3) ** 2
m_cage = asa["density_kg_m3"] * (math.pi * (rc_o ** 2 - rc_i ** 2) * tc - A_pock * M["thickness"] / 1e3)
m_hw = 0.16 + 0.13 + 0.076 + 0.147 + 0.128     # sprocket, taper bush, collars, bolts and sleeves; shaft (itemized after audit finding N-04)
rm = M["center_radius"] / 1e3
J = 2 * (0.5 * m_disc * (ro ** 2 + ri ** 2) + m_mag * (rm ** 2 + (M["diameter"] / 4e3) ** 2) + 0.5 * m_cage * (rc_o ** 2 + rc_i ** 2)) + 3.5e-4
m_rot = 2 * (m_disc + m_mag + m_cage) + m_hw
out["rotor"] = dict(m_disc_kg=m_disc, m_magnets_per_rotor_kg=m_mag, m_cage_kg=m_cage, m_total_kg=m_rot, J_kgm2=J, energy_J={str(n): .5 * J * W(n) ** 2 for n in (800, 1200, 1750, 2500)},
                    rim_speed_mps={str(n): W(n) * ro for n in (800, 1200, 1750, 2500)})
# --- steel disc: magnetic pull (smeared over the magnet band) + spin; supported on the spacer circle
Fm = D["axial_attraction_N"]; r1, r2 = rm - .0125, rm + .0125; p = Fm / math.pi / (r2 ** 2 - r1 ** 2)
band = lambda r: (r > r1) * (r < r2) * (2 * m_mag / 2 / (math.pi * (r2 ** 2 - r1 ** 2) * t))
s0 = axisym(ri, ro, t, 210e9, .3, rho_fe, 0, lambda r: -p * (r > r1) * (r < r2), R["spacer_pcd"] / 2e3)
s1 = axisym(ri, ro, t, 210e9, .3, rho_fe, 2500, lambda r: -p * (r > r1) * (r < r2), R["spacer_pcd"] / 2e3, band)
a, b = ro, ri; hand = (3 + .3) / 4 * rho_fe * W(2500) ** 2 * (a ** 2 + (1 - .3) / (3 + .3) * b ** 2) / 1e6
out["steel_disc"] = dict(static_deflection_um=s0["uz_max"], static_vm_MPa=s0["vm"], vm_2500rpm_MPa=s1["vm"], yield_MPa=235, safety_factor=235 / s1["vm"], spin_only_hoop_closed_form_MPa=hand,
                         fem_spin_only_hoop_MPa=axisym(ri, ro, t, 210e9, .3, rho_fe, 2500)["hoop"])
# --- magnets: centrifugal force and retention
mg = M["mass_g"] / 1e3; Fc = {n: mg * W(n) ** 2 * rm for n in (800, 1200, 1750, 2500)}
mu0 = 4e-7 * math.pi
# pull to its own steel disc vs. pull across the gap: per magnet across-gap force
Fgap = Fm / 16
hold = 107.9                                    # N, supplier rating S-25-07-N 11 kg on thick steel, direct contact
out["magnet_retention"] = dict(centrifugal_N={str(k): v for k, v in Fc.items()}, across_gap_pull_N=Fgap, supplier_holding_force_N=hold,
    friction_only_N=.15 * (hold - Fgap), pocket_wall_bearing_MPa_2500=Fc[2500] / (M["diameter"] * M["thickness"]), allow_creep_xy_MPa=asa["allow_creep_xy_MPa"],
    note="the pocket wall carries the full centrifugal load without counting glue or friction")
# --- printed cage as a spinning ring that also carries the magnets (worst case: no screws, no glue)
s2 = axisym(rc_i, rc_o, tc, asa["E_MPa"] * 1e6 * .6, asa["nu"], asa["density_kg_m3"], 2500, None, None, lambda r: (r > r1) * (r < r2) * (m_mag / (math.pi * (r2 ** 2 - r1 ** 2) * tc)))
s2b = axisym(rc_i, rc_o, tc, asa["E_MPa"] * 1e6 * .6, asa["nu"], asa["density_kg_m3"], 1200, None, None, lambda r: (r > r1) * (r < r2) * (m_mag / (math.pi * (r2 ** 2 - r1 ** 2) * tc)))
lig = 2.4        # stress concentration of the ligaments between pockets: pitch/ligament area ratio, ESTIMATE on the safe side
out["printed_cage"] = dict(hoop_1200_MPa=s2b["hoop"], hoop_2500_MPa=s2["hoop"], ligament_factor_EST=lig, peak_1200_MPa=lig * s2b["hoop"], peak_2500_MPa=lig * s2["hoop"],
    allow_creep_60C_MPa=asa["allow_creep_xy_MPa"], allow_short_MPa=asa["allow_short_xy_MPa"], radial_growth_2500_um=s2["ur_max"])
def cage_2d(speeds, h=.4, carried=1.0):
    """Free cage in the plane, plane stress, P2: half a period of 45 deg (two pockets share one screw slot), the pocket wall carries the share "carried" of the magnet force (cosine pressure): 1 = no glue, 0 = the glue joint on the steel holds the magnets. Added after audit pass 3, finding C-13."""
    import gmsh
    pr, ra, ri_, rq, sl, half = M["pocket_diameter"] / 2, M["center_radius"], R["cage_id"] / 2, R["cage_screw_radius"], .5, math.radians(M["pole_pitch_deg"] / 2); ro_ = R["cage_od"] / 2
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); o = gmsh.model.occ
    P_ = [o.addPoint(r * math.cos(a), r * math.sin(a), 0) for r, a in ((ri_, -half), (ro_, -half), (ro_, half), (ri_, half))]; c0 = o.addPoint(0, 0, 0)
    face = o.addPlaneSurface([o.addCurveLoop([o.addLine(P_[0], P_[1]), o.addCircleArc(P_[1], c0, P_[2]), o.addLine(P_[2], P_[3]), o.addCircleArc(P_[3], c0, P_[0])])]); cut = [(2, o.addDisk(ra, 0, 0, pr, pr))]
    s_ = o.addRectangle(rq - sl / 2, -1.7, 0, sl, 3.4); cut2 = [(2, s_)] + [(2, o.addDisk(rq + k * sl / 2, 0, 0, 1.7, 1.7)) for k in (-1, 1)]; o.rotate(cut2, 0, 0, 0, 0, 0, 1, half); o.cut([(2, face)], cut + cut2); o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 90); gmsh.model.mesh.generate(2)
    t_, xyz, _ = gmsh.model.mesh.getNodes(); idx = {int(k): i for i, k in enumerate(t_)}; et, _, en = gmsh.model.mesh.getElements(2); tri = np.array([idx[int(k)] for k in en[list(et).index(2)]]).reshape(-1, 3); X = np.array(xyz).reshape(-1, 3)[:, :2]; gmsh.finalize()
    u_, inv = np.unique(tri, return_inverse=True); m = MeshTri(X[u_].T, inv.reshape(-1, 3).T); V = Basis(m, ElementVector(ElementTriP2()), intorder=4); E_, n_ = asa["E_MPa"], asa["nu"]; la, mu = E_ * n_ / (1 - n_ ** 2), E_ / 2 / (1 + n_)
    K = BilinearForm(lambda u, v, w: la * (grad(u)[0, 0] + grad(u)[1, 1]) * (grad(v)[0, 0] + grad(v)[1, 1]) + 2 * mu * ddot(sym_grad(u), sym_grad(v))).assemble(V)
    for a in (-half, half):                                                     # symmetry planes: no movement across them (penalty)
        n = (-math.sin(a), math.cos(a)); fb = FacetBasis(m, V.elem, facets=m.facets_satisfying(lambda x: abs(x[0] * n[0] + x[1] * n[1]) < 1e-6, boundaries_only=True)); K = K + BilinearForm(lambda u, v, w: 1e8 * (u[0] * n[0] + u[1] * n[1]) * (v[0] * n[0] + v[1] * n[1])).assemble(fb)
    wall = FacetBasis(m, V.elem, facets=m.facets_satisfying(lambda x: (abs(np.hypot(x[0] - ra, x[1]) - pr) < .02) & (x[0] > ra), boundaries_only=True)); res = {}
    for rpm in speeds:
        w2 = W(rpm) ** 2; Fm_ = carried * M["mass_g"] / 1e3 * w2 * ra / 1e3; p0 = 2 * Fm_ / math.pi / pr / M["thickness"]
        f = LinearForm(lambda v, w: asa["density_kg_m3"] * 1e-12 * w2 * (w.x[0] * v[0] + w.x[1] * v[1])).assemble(V) + LinearForm(lambda v, w: p0 * np.maximum(w.x[0] - ra, 0) / pr * ((w.x[0] - ra) / pr * v[0] + w.x[1] / pr * v[1])).assemble(wall)
        g = V.interpolate(solve(K, f)).grad; ex, ey, xy = g[0, 0], g[1, 1], (g[0, 1] + g[1, 0]) / 2; sx, sy = la * (ex + ey) + 2 * mu * ex, la * (ex + ey) + 2 * mu * ey; s1 = (sx + sy) / 2 + np.sqrt(((sx - sy) / 2) ** 2 + (2 * mu * xy) ** 2)
        res[str(rpm)] = float(s1.max())
    return res
fe = cage_2d((800, 1200, 1730, 1750, 2500))
out["printed_cage"].update(fe2d_peak_MPa=fe, fe2d_peak_magnets_bonded_MPa=cage_2d((1750,), carried=0.), allow_creep_40C_MPa=asa["allow_creep_xy_40C_MPa"], fe2d_note="2-D FE of the free cage, magnets carried by the pocket wall only. USE THESE VALUES; hoop and peak above are the older ring model with an estimated factor, which is too low (audit pass 3, C-13). "
    + f"Runaway at 1,750 rpm gives {fe['1750']:.1f} MPa: below the one-year limit at 40 C ({asa['allow_creep_xy_40C_MPa']:.1f}) and the short-term limit ({asa['allow_short_xy_MPa']:.1f}), but above the one-year limit at 60 C ({asa['allow_creep_xy_60C_MPa']:.1f}). Temperatures, allowed duration and highest head: free_running.json.")
# --- shaft: FE beam (Euler-Bernoulli), two bearings, rotor + overhung runner
E, rho = 210e9, 7850; d = P["shaft"]["diameter"] / 1e3; I, A = math.pi * d ** 4 / 64, math.pi * d ** 2 / 4
def critical(m_run, k_b=2e7, stiff_hub=True):
    z = np.unique(np.concatenate([np.linspace(P["shaft"]["z_bottom"], P["shaft"]["z_top"], 72), [B["z_lower"], B["z_upper"], P["hydro"]["z_runner"], -16.5, 16.5]])) / 1e3
    n = len(z); K = np.zeros((2 * n, 2 * n)); Mm = np.zeros_like(K)
    for i in range(n - 1):
        L = z[i + 1] - z[i]; mid = (z[i] + z[i + 1]) / 2; e = 30 if stiff_hub and abs(mid) < .010 else 1
        k = E * I * e / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
        mm = rho * A * L / 420 * np.array([[156, 22 * L, 54, -13 * L], [22 * L, 4 * L * L, 13 * L, -3 * L * L], [54, 13 * L, 156, -22 * L], [-13 * L, -3 * L * L, -22 * L, 4 * L * L]])
        ix = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]; K[np.ix_(ix, ix)] += k; Mm[np.ix_(ix, ix)] += mm
    at = lambda q: 2 * int(np.argmin(abs(z - q / 1e3)))
    for zb in (B["z_lower"], B["z_upper"]): K[at(zb), at(zb)] += k_b
    md = m_disc + m_mag + m_cage
    for q in (-16.5, 16.5): Mm[at(q), at(q)] += md; Mm[at(q) + 1, at(q) + 1] += J / 4      # diametral inertia, no gyroscopic stiffening
    Mm[at(P["hydro"]["z_runner"]), at(P["hydro"]["z_runner"])] += m_run
    from scipy.linalg import eigh
    w = np.sqrt(np.abs(eigh(K, Mm, eigvals_only=True)[:3])); return [float(x * 30 / math.pi) for x in w]
out["critical_speed_rpm"] = dict(with_0p25kg_runner=critical(.25), without_runner=critical(0.0), soft_printed_seat_1e6N_m=critical(.25, 1e6), note="first bending modes, no gyroscopic effect")
# --- bearings: SKF-type life, friction (constant coefficient model) at 800 rpm
def bearing(rpm, Fr, Fa):
    P0 = max(Fr, .56 * Fr + 1.6 * Fa); L10 = (B["C_N"] / P0) ** 3 * 1e6 / 60 / rpm
    return dict(equiv_load_N=P0, L10h_h=L10, friction_Nm=.0015 * math.hypot(Fr, Fa) * B["bore"] / 2e3 + 0.0065, note="0.0065 N.m grease and shield drag per bearing, ESTIMATE (range 0.002-0.013)")
Wt = m_rot * 9.81; out["bearing"] = {str(n): bearing(n, 25., Wt + 30) for n in (400, 800, 1200)}
# --- unbalance
out["unbalance"] = {f"{g}_g_at_90mm": {str(n): g / 1e3 * .09 * W(n) ** 2 for n in (800, 1200, 1750)} for g in (0.5, 2, 5)}
out["balance_G6p3_residual_gmm_at_1200"] = 6.3 / W(1200) * m_rot * 1e3
# --- containment: one magnet released at 2500 rpm vs 1 mm polycarbonate (energy only)
out["containment"] = dict(magnet_energy_J={str(n): .5 * mg * (W(n) * rm) ** 2 for n in (1200, 1750, 2500)}, note="impact strength of the window must be confirmed by a drop test")
# --- windage of two discs, both faces (turbulent/laminar disc in housing) 
def windage(rpm):
    w = W(rpm); nu = 1.6e-5; Re = w * ro ** 2 / nu; Cm = 2.67 / math.sqrt(Re) if Re < 1.5e5 else .0622 / Re ** .2
    return 4 * .5 * Cm / 2 * 1.2 * w ** 3 * ro ** 5 * 1.0
out["windage_W"] = {str(n): windage(n) for n in (400, 800, 1200, 1750)}
def rd(o): return {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else ([rd(x) for x in o] if isinstance(o, list) else (float(f"{o:.4g}") if isinstance(o, float) else o))
json.dump(rd(out), open(os.path.join(HERE, "mechanics.json"), "w"), indent=1); print(json.dumps(rd(out), indent=1))
