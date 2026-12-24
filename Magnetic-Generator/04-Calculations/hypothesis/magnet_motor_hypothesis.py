"""Test of the "permanent magnets alone keep a rotor turning" hypothesis.

Run:  .venv/bin/python 04-Calculations/hypothesis/magnet_motor_hypothesis.py
Writes JSON, CSV and PNG files next to this script. All results are [SIM] or [CALC].

Three all-magnet "motor" geometries are swept through a full revolution. The torque is
computed in three independent ways, and the potential energy in a fourth:
  A. magnetic surface charge, Gauss-Legendre quadrature over the magnet faces (own code)
  B. magpylib.getFT, dipole cells with a finite-difference field gradient (library code)
  C. Maxwell stress tensor on a closed cylinder in the air gap (own code, geometry a only)
  U. interaction energy  U = - integral(M_rotor . B_stator) dV  (own code)
None of the torque methods uses U, so  T = -dU/dtheta  is a real check, not an identity in code.

Model limits: rigid magnetization (recoil permeability 1.00 instead of about 1.05), no iron
except in the separate hysteresis test, room temperature, perfectly rigid parts.
Units are SI (m, N, N*m, J, T) unless a name says otherwise.
"""
import csv
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import magpylib as magpy
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as R

HERE = Path(__file__).resolve().parent
MU0 = magpy.mu_0
BR = 1.30          # T, N42 nominal remanence (datasheet range 1.28-1.32 T)
BLOCK = (0.010, 0.020, 0.020)   # radial, tangential, axial size of a 20x20x10 mm block
N_REF = 720        # reference angular steps per revolution (0.5 deg)
# Gauss points per edge in the reference run: (faces, volume). Geometry c needs more because its
# torque is a tiny 35th-harmonic remainder of forces that almost cancel.
GL_REF = {"a_v_gate": (8, 6), "b_halbach_tilted": (8, 6), "c_5_vs_7": (14, 10)}

# getFT cells (radial, tangential, axial). Near-cubic cells matter: for a cube the leading
# midpoint error cancels because each component of B satisfies Laplace's equation.
CELLS = {"a_v_gate": ((1, 1, 1), (1, 2, 2), (2, 4, 4), (4, 8, 8)),
         "b_halbach_tilted": ((1, 1, 2), (2, 3, 4), (3, 4, 5), (5, 6, 8)),
         "c_5_vs_7": ((1, 1, 1), (1, 2, 2), (2, 4, 4), (4, 8, 8))}


# --------------------------------------------------------------------------- geometry
def magnet(r, phi_deg, z, dim, m_angle_deg, body_tilt_deg=0.0):
    """One block. m_angle_deg: magnetization direction in the xy plane, global frame."""
    phi = np.deg2rad(phi_deg)
    body = phi_deg + body_tilt_deg
    a = np.deg2rad(m_angle_deg - body)
    return dict(pos=(r * np.cos(phi), r * np.sin(phi), z), rot_deg=body, dim=dim,
                J=(BR * np.cos(a), BR * np.sin(a), 0.0))


def geometry_a():
    """V-gate with a spiral ramp: 18 station pairs over 330 deg, attracting a one-magnet rotor."""
    n, span = 18, 330.0
    rotor = [magnet(0.050, 0, 0, BLOCK, 0)]
    stator = []
    for i in range(n):
        s = i / (n - 1)
        phi, r, z = span * s, 0.079 - 0.010 * s, 0.030 - 0.019 * s
        stator += [magnet(r, phi, sgn * z, BLOCK, phi) for sgn in (1, -1)]
    return rotor, stator


def geometry_b():
    """External-field Halbach rotor (16 blocks, 4 pole pairs) in an uneven ring tilted by 40 deg."""
    dim = (0.012, 0.015, 0.020)
    rotor = [magnet(0.045, p, 0, dim, -3 * p) for p in np.arange(16) * 22.5]
    phis = np.cumsum([0, 31, 35, 39, 43, 47, 51, 55])      # the last spacing is 59 deg
    stator = [magnet(0.068, p, 0, BLOCK, p + 180 + 40, 40) for p in phis]
    return rotor, stator


def geometry_c():
    """Unequal counts: 5 rotor magnets against 7 stator magnets, all repelling."""
    rotor = [magnet(0.050, p, 0, BLOCK, p) for p in np.arange(5) * 72.0]
    stator = [magnet(0.066, p, 0, BLOCK, p + 180) for p in np.arange(7) * 360 / 7]
    return rotor, stator


GEOMS = {
    "a_v_gate": ("(a) V-gate with spiral ramp", geometry_a),
    "b_halbach_tilted": ("(b) Halbach rotor, tilted uneven ring", geometry_b),
    "c_5_vs_7": ("(c) 5 rotor vs 7 stator magnets", geometry_c),
}


def as_collection(blocks):
    return magpy.Collection([
        magpy.magnet.Cuboid(dimension=b["dim"], polarization=b["J"], position=b["pos"],
                            orientation=R.from_euler("z", b["rot_deg"], degrees=True))
        for b in blocks])


# --------------------------------------------------------------------------- quadrature
def surface_charges(blocks, n):
    """Points and magnetic charges q = (M.n) dA on all charged faces, in A*m."""
    x, w = np.polynomial.legendre.leggauss(n)
    pts, q = [], []
    for b in blocks:
        rot = R.from_euler("z", b["rot_deg"], degrees=True)
        h = np.array(b["dim"]) / 2
        for ax in range(3):
            if abs(b["J"][ax]) < 1e-12:
                continue
            i, j = [k for k in range(3) if k != ax]
            u, v = np.meshgrid(x, x, indexing="ij")
            wt = np.outer(w, w).ravel() * h[i] * h[j]
            for sgn in (1, -1):
                p = np.zeros((n * n, 3))
                p[:, ax], p[:, i], p[:, j] = sgn * h[ax], u.ravel() * h[i], v.ravel() * h[j]
                pts.append(rot.apply(p) + b["pos"])
                q.append(sgn * b["J"][ax] / MU0 * wt)
    return np.concatenate(pts), np.concatenate(q)


def volume_moments(blocks, n):
    """Points and dipole moments M dV for the energy integral."""
    x, w = np.polynomial.legendre.leggauss(n)
    g = np.stack(np.meshgrid(x, x, x, indexing="ij"), -1).reshape(-1, 3)
    wt = np.einsum("i,j,k->ijk", w, w, w).ravel()
    pts, m = [], []
    for b in blocks:
        rot = R.from_euler("z", b["rot_deg"], degrees=True)
        h = np.array(b["dim"]) / 2
        pts.append(rot.apply(g * h) + b["pos"])
        m.append(np.outer(wt * h.prod(), rot.apply(b["J"]) / MU0))
    return np.concatenate(pts), np.concatenate(m)


def rotz(v, th):
    """Rotate vectors v (n,3) by every angle in th -> (len(th), n, 3)."""
    c, s = np.cos(th)[:, None], np.sin(th)[:, None]
    return np.stack([c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1],
                     np.broadcast_to(v[:, 2], (len(th), len(v)))], -1)


def field(coll, p):
    return coll.getB(p.reshape(-1, 3)).reshape(p.shape)


def charge_force_torque(rotor, stator_coll, th, n, dz=0.0):
    """Method A. Force (N) and torque about the axis (N*m) on the rotor. dz shifts the stator."""
    p0, q = surface_charges(rotor, n)
    F, T = [], []
    for block in np.array_split(th, max(1, len(th) * len(q) // 60000)):
        p = rotz(p0, block)
        f = q[None, :, None] * field(stator_coll, p - np.array([0, 0, dz]))
        F.append(f.sum(1))
        T.append(np.cross(p, f).sum(1))
    return np.concatenate(F), np.concatenate(T)


def energy(rotor, stator_coll, th, n):
    p0, m0 = volume_moments(rotor, n)
    U = []
    for block in np.array_split(th, max(1, len(th) * len(p0) // 60000)):
        U.append(-(rotz(m0, block) * field(stator_coll, rotz(p0, block))).sum((1, 2)))
    return np.concatenate(U)


# --------------------------------------------------------------------------- parallel tasks
def task_reference(key):
    rotor, stator = GEOMS[key][1]()
    th = np.arange(N_REF) * 2 * np.pi / N_REF
    coll = as_collection(stator)
    nf, nv = GL_REF[key]
    F, T = charge_force_torque(rotor, coll, th, nf)
    return key, F, T[:, 2], energy(rotor, coll, th, nv)


def task_charge_mesh(key, n, n_ang):
    rotor, stator = GEOMS[key][1]()
    th = np.arange(n_ang) * 2 * np.pi / n_ang
    return key, n, charge_force_torque(rotor, as_collection(stator), th, n)[1][:, 2]


def task_getft(key, cells, n_ang):
    """Method B: magpylib's own force/torque routine."""
    rotor, stator = GEOMS[key][1]()
    th = np.arange(n_ang) * 360.0 / n_ang
    out = []
    for block in np.array_split(th, 12):
        coll = as_collection(rotor)
        coll.rotate_from_angax(block, "z", anchor=(0, 0, 0), start=0)
        out.append(magpy.getFT(as_collection(stator), coll, pivot=(0, 0, 0),
                               meshing=cells, squeeze=False)[1][0, :, 0, 2])
    return key, cells, np.concatenate(out)


def task_getft_checks():
    """Two checks of method B on geometry a: finite-difference step, and Newton's third law."""
    rotor, stator = geometry_a()
    S = as_collection(stator)
    rows = []
    for eps in (1e-3, 1e-4, 1e-5):
        c = as_collection(rotor)
        c.rotate_from_angax(np.arange(180) * 2.0, "z", anchor=(0, 0, 0), start=0)
        W, A = loop_work(magpy.getFT(S, c, pivot=(0, 0, 0), meshing=(2, 4, 4), eps=eps, squeeze=False)[1][0, :, 0, 2])
        rows.append(dict(fd_step_m=eps, work_J=W, relative_residual=abs(W) / A))
    on_rotor = float(charge_force_torque(rotor, S, np.deg2rad([340.0]), 8)[1][0, 2])
    c = as_collection(rotor)
    c.rotate_from_angax(340.0, "z", anchor=(0, 0, 0))
    on_stator = float(magpy.getFT(c, S, pivot=(0, 0, 0), meshing=(4, 8, 8))[1][2])
    return rows, dict(theta_deg=340.0, torque_on_rotor_Nm=on_rotor, torque_on_stator_Nm=on_stator)


def task_maxwell(n_phi, n_z, n_ang, rs=0.060, half=0.070):
    """Method C: T = closed-surface integral of r * B_phi * B_n / mu0, with the TOTAL field."""
    rotor, stator = geometry_a()
    phi = (np.arange(n_phi) + 0.5) * 2 * np.pi / n_phi
    x, w = np.polynomial.legendre.leggauss(n_z)
    P, N, W = [], [], []
    ph, z = np.meshgrid(phi, x * half, indexing="ij")
    P.append(np.stack([rs * np.cos(ph), rs * np.sin(ph), z], -1).reshape(-1, 3))
    N.append(np.stack([np.cos(ph), np.sin(ph), 0 * ph], -1).reshape(-1, 3))
    W.append(np.broadcast_to(w * half * rs * 2 * np.pi / n_phi, ph.shape).ravel())
    n_r = max(4, n_z // 2)
    xr, wr = np.polynomial.legendre.leggauss(n_r)
    rr = (xr + 1) * rs / 2
    ph, r2 = np.meshgrid(phi, rr, indexing="ij")
    for sgn in (1, -1):
        P.append(np.stack([r2 * np.cos(ph), r2 * np.sin(ph), 0 * ph + sgn * half], -1).reshape(-1, 3))
        N.append(np.tile([0.0, 0.0, sgn], (ph.size, 1)))
        W.append(np.broadcast_to(wr * rs / 2 * rr * 2 * np.pi / n_phi, ph.shape).ravel())
    P, N, W = map(np.concatenate, (P, N, W))
    Bs = as_collection(stator).getB(P)
    rot = as_collection(rotor)
    T = []
    for a in np.arange(n_ang) * 2 * np.pi / n_ang:
        ca, sa = np.cos(a), np.sin(a)
        Q = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
        B = Bs + rot.getB(P @ Q) @ Q.T
        r_bphi = P[:, 0] * B[:, 1] - P[:, 1] * B[:, 0]
        T.append((W * r_bphi * (B * N).sum(1)).sum() / MU0)
    return n_phi, n_z, np.array(T)


def run(task):
    return task[0], globals()[task[0]](*task[1])


# --------------------------------------------------------------------------- analysis helpers
def loop_work(T):
    """Work over one revolution (periodic trapezoid) and the integral of |T|."""
    h = 2 * np.pi / len(T)
    return float(T.sum() * h), float(np.abs(T).sum() * h)


def periodic_spline(y):
    th = np.linspace(0, 2 * np.pi, len(y) + 1)
    return CubicSpline(th, np.r_[y, y[0]], bc_type="periodic")


def analyze(F, T, U):
    th = np.arange(len(T)) * 2 * np.pi / len(T)
    sT, sU = periodic_spline(T), periodic_spline(U)
    W, A = loop_work(T)
    roots = np.unique(np.round(np.mod(sT.roots(extrapolate=False), 2 * np.pi), 9))
    slope = sT(roots, 1)
    cum = sT.antiderivative()(th)
    wells = {"stable": roots[slope < 0], "unstable": roots[slope > 0]}
    fwd = np.where(T > 0, T, 0).sum() * 2 * np.pi / len(T)
    return dict(
        peak_torque_Nm=float(np.abs(T).max()), max_positive_torque_Nm=float(T.max()),
        max_negative_torque_Nm=float(T.min()),
        fraction_of_revolution_positive_torque=float((T > 0).mean()),
        work_while_torque_positive_J=float(fwd), work_while_torque_negative_J=float(W - fwd),
        work_per_revolution_J=W, integral_abs_torque_J=A, relative_residual=abs(W) / A,
        energy_swing_J=float(U.max() - U.min()),
        max_dev_cumwork_vs_energy_J=float(np.abs(cum - (U[0] - U)).max()),
        rms_dev_T_vs_minus_dU_Nm=float(np.sqrt(np.mean((T + sU(th, 1)) ** 2))),
        max_radial_force_N=float(np.hypot(F[:, 0], F[:, 1]).max()),
        mean_radial_force_N=float(np.hypot(F[:, 0], F[:, 1]).mean()),
        max_axial_force_N=float(np.abs(F[:, 2]).max()),
        n_stable=len(wells["stable"]), n_unstable=len(wells["unstable"]),
        stable_equilibria_deg=[round(float(np.rad2deg(r)), 2) for r in wells["stable"]],
        unstable_equilibria_deg=[round(float(np.rad2deg(r)), 2) for r in wells["unstable"]],
    ), cum


# --------------------------------------------------------------------------- extra tests
def switched_gate(ref):
    """Moving magnets: pull the stator away axially at the sticking point, then put it back."""
    rotor, stator = geometry_a()
    coll = as_collection(stator)
    U = ref["U"]
    i0, i1 = int(U.argmax()), int(U.argmin())
    th0, th1 = i0 * 2 * np.pi / N_REF, i1 * 2 * np.pi / N_REF
    if th1 < th0:
        th1 += 2 * np.pi
    x, w = np.polynomial.legendre.leggauss(80)
    LIFT = 0.150

    def turn(a, b, dz):
        th = (a + b) / 2 + (b - a) / 2 * x
        return float((charge_force_torque(rotor, coll, th, 6, dz)[1][:, 2] * w).sum() * (b - a) / 2)

    def lift(theta, a, b):
        # Force on the stator is minus the force on the rotor; this is the work the magnets
        # do on the stator carriage as it moves from dz=a to dz=b.
        zs = (a + b) / 2 + (b - a) / 2 * x
        f = [-charge_force_torque(rotor, coll, np.array([theta]), 6, z)[0][0, 2] for z in zs]
        return float((np.array(f) * w).sum() * (b - a) / 2)

    legs = [("Rotor turns along the ramp", turn(th0, th1, 0.0)),
            ("Stator pulled away at the well", lift(th1, 0.0, LIFT)),
            ("Rotor passes the gate, stator away", turn(th1, th0 + 2 * np.pi, LIFT)),
            ("Stator pushed back in", lift(th0, LIFT, 0.0))]
    return dict(lift_mm=LIFT * 1e3, theta_start_deg=float(np.rad2deg(th0)),
                theta_well_deg=float(np.rad2deg(th1)),
                work_done_by_magnets_J={k: v for k, v in legs},
                sum_J=float(sum(v for _, v in legs)))


def hysteresis_test():
    """Soft-iron slug on the rotor instead of a magnet, with a vector play (dry-friction) model.

    Anhysteretic curve of a sphere: M = Ms * tanh(3|H|/Ms) along H. kappa is the pinning field.
    """
    _, stator = geometry_a()
    n = 7200
    th = np.arange(n) * 2 * np.pi / n
    p = np.stack([0.050 * np.cos(th), 0.050 * np.sin(th), 0 * th + 0.004], -1)
    H = as_collection(stator).getB(p) / MU0
    vol, Ms = 4e-6, 1.6e6                    # m^3, A/m (ESTIMATE for mild steel)
    rows = []
    for kappa in (0.0, 100.0, 1000.0, 5000.0):
        hr = H[0].copy()
        M = np.zeros_like(H)
        Hr = np.zeros_like(H)
        for lap in range(2):                 # the first lap removes the virgin state
            for i in range(n):
                d = H[i] - hr
                L = np.sqrt(d @ d)
                if L > kappa:
                    hr = hr + d * (1 - kappa / L)
                Hr[i] = hr
                a = np.sqrt(hr @ hr)
                M[i] = Ms * np.tanh(3 * a / Ms) * hr / a
        Hn, Mn = np.roll(H, -1, 0), np.roll(M, -1, 0)
        work = MU0 * vol * ((M + Mn) / 2 * (Hn - H)).sum()
        heat = MU0 * vol * (((H - Hr) + np.roll(H - Hr, -1, 0)) / 2 * (Mn - M)).sum()
        exch = MU0 * vol * np.abs(((M + Mn) / 2 * (Hn - H)).sum(1)).sum()
        rows.append(dict(pinning_field_A_per_m=kappa, work_per_revolution_J=float(work),
                         hysteresis_heat_J=float(heat), integral_abs_work_J=float(exch)))
    return dict(slug_volume_cm3=4.0, Ms_A_per_m=Ms, rows=rows)


def magnet_energy():
    n, vol = 32, 0.020 * 0.020 * 0.010
    V = n * vol
    E_day = 40.0 * 86400
    out = dict(n_magnets=n, volume_total_cm3=V * 1e6, demand_40W_24h_J=E_day, grades={})
    for g, bh in (("N42", 326e3), ("N52", 401e3)):   # mid-range (BH)max, see 02-magnet-technologies.md
        e = bh / 2 * V
        out["grades"][g] = dict(BHmax_kJ_m3=bh / 1e3, stored_J=e, seconds_at_40W=e / 40,
                                demand_over_stored=E_day / e)
    ceiling = BR ** 2 / (2 * MU0) * V
    out["ceiling_Br2_over_2mu0_J"] = ceiling
    out["ceiling_seconds_at_40W"] = ceiling / 40
    out["demand_over_ceiling"] = E_day / ceiling
    return out


def dynamics(ref, only):
    """One time-domain case. Rotor: 1 magnet, counterweight, printed disc, two 608 bearings."""
    sT, sU = periodic_spline(ref["T"]), periodic_spline(ref["U"])
    Fr = periodic_spline(np.hypot(ref["F"][:, 0], ref["F"][:, 1]))
    # Rotor inertia: 1 magnet + equal counterweight at r = 50 mm, printed disc R55 x 8 mm (PETG).
    m_mag = 7500 * 4e-6
    m_disc = 1270 * np.pi * 0.055 ** 2 * 0.008
    J = 2 * m_mag * 0.050 ** 2 + 0.5 * m_disc * 0.055 ** 2
    weight = (2 * m_mag + m_disc + 0.05) * 9.81        # 50 g shaft, ESTIMATE
    mu_b, d_b = 0.0015, 0.008                          # deep groove ball bearing, 8 mm bore (608)
    M_seal = 0.5e-3                                    # N*m, two shielded 608, ESTIMATE
    c_visc = 2.0e-6                                    # N*m*s, windage + grease, ESTIMATE
    c_el = 40.0 / (2 * np.pi * 600 / 60) ** 2          # Lenz brake: 40 W at 600 rpm

    def rhs(t, y, load):
        th, w = y[0], y[1]
        a = np.mod(th, 2 * np.pi)
        T_mag = float(sT(a))
        T_c = 0.5 * mu_b * d_b * (weight + float(Fr(a))) + M_seal
        T_f = T_c * np.tanh(w / 0.05) + c_visc * w
        T_e = c_el * w if load else 0.0
        return [w, (T_mag - T_f - T_e) / J, T_f * w, T_e * w]

    barrier = float(ref["U"].max() - ref["U"].min())
    w_kick = float(np.sqrt(2 * 3 * barrier / J))       # kick energy = 3 x the energy swing
    th_rest = np.deg2rad(60.0)
    cases = {"rest": (th_rest, 0.0, False, 60.0), "kick": (th_rest, w_kick, False, 120.0),
             "kick_loaded": (th_rest, w_kick, True, 2.0)}
    out, traces = dict(
        inertia_kg_m2=J, bearing="2 x 608: M = 0.5*mu*P*d with mu = 0.0015, plus 0.5 mN*m drag (ESTIMATE)",
        c_electrical_Nms=c_el, energy_swing_J=barrier, kick_speed_rpm=w_kick * 30 / np.pi,
        time_constant_with_load_s=J / c_el, cases={}), {}
    for name, (th0, w0, load, t_end) in [(only, cases[only])]:
        def slow(t, y, load=load):
            return abs(y[1]) - 0.02 if t > 0.05 and abs(float(sT(np.mod(y[0], 2 * np.pi)))) < 1e-3 else 1.0
        slow.terminal = True
        sol = solve_ivp(rhs, (0, t_end), [th0, w0, 0, 0], args=(load,), method="LSODA",
                        rtol=1e-8, atol=1e-10, max_step=5e-3, events=slow)
        th, w, Qf, Qe = sol.y
        E = 0.5 * J * w ** 2 + sU(np.mod(th, 2 * np.pi))
        out["cases"][name] = dict(
            start_deg=float(np.rad2deg(th0)), start_rpm=w0 * 30 / np.pi,
            kinetic_in_J=0.5 * J * w0 ** 2, potential_released_J=float(sU(th[0] % (2 * np.pi)) - sU(th[-1] % (2 * np.pi))),
            friction_heat_J=float(Qf[-1]), electrical_energy_J=float(Qe[-1]),
            kinetic_left_J=float(0.5 * J * w[-1] ** 2),
            balance_error_J=float(E[0] - E[-1] - Qf[-1] - Qe[-1]),
            revolutions=float((th[-1] - th[0]) / (2 * np.pi)), max_rpm=float(np.abs(w).max() * 30 / np.pi),
            stop_time_s=float(sol.t[-1]), final_angle_deg=float(np.rad2deg(th[-1]) % 360),
            stopped=bool(sol.status == 1))
        traces[name] = np.c_[sol.t, th, w, Qf, Qe, E]
    return out, traces


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    keys = list(GEOMS)
    tasks = [("task_reference", (k,)) for k in keys]
    tasks += [("task_getft", (k, c, 180)) for k in keys for c in CELLS[k]]
    tasks += [("task_charge_mesh", (k, n, 180)) for k in keys for n in (1, 2, 3, 4, 6, 8, 10)]
    tasks += [("task_maxwell", (p, z, 180)) for p, z in ((24, 10), (48, 20), (72, 30), (96, 40), (144, 60), (216, 90))]
    tasks.append(("task_getft_checks", ()))
    ref, getft, charge, maxwell = {}, {}, {}, []
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name, res in ex.map(run, tasks):
            if name == "task_reference":
                ref[res[0]] = dict(F=res[1], T=res[2], U=res[3])
            elif name == "task_getft":
                getft.setdefault(res[0], {})[res[1]] = res[2]
            elif name == "task_charge_mesh":
                charge.setdefault(res[0], {})[res[1]] = res[2]
            elif name == "task_getft_checks":
                fd_rows, newton = res
            else:
                maxwell.append(res)
    print(f"field sweeps done in {time.time() - t0:.1f} s")

    out = dict(evidence="SIM", magpylib=magpy.__version__, Br_T=BR, reference_steps=N_REF,
               reference_gauss_points_per_edge_faces_volume=GL_REF, geometries={}, convergence={})
    cums = {}
    for k in keys:
        r = ref[k]
        rotor, stator = GEOMS[k][1]()
        res, cums[k] = analyze(r["F"], r["T"], r["U"])
        out["geometries"][k] = dict(title=GEOMS[k][0], n_rotor=len(rotor), n_stator=len(stator), **res)
        T4 = r["T"][:: N_REF // 180]
        rms = float(np.sqrt(np.mean(T4 ** 2)))
        steps = []
        for sub in (72, 60, 40, 30, 20, 15, 10, 8, 5, 4, 2, 1):
            W, A = loop_work(r["T"][::sub])
            steps.append(dict(step_deg=sub * 360 / N_REF, work_J=W, relative_residual=abs(W) / res["integral_abs_torque_J"]))

        def table(d, label):
            rows = []
            for m, T in d.items():
                W, A = loop_work(T)
                rows.append({label: list(m) if isinstance(m, tuple) else m, "peak_torque_Nm": float(np.abs(T).max()),
                             "rms_error_vs_reference": float(np.sqrt(np.mean((T - T4) ** 2)) / rms),
                             "work_J": W, "relative_residual": abs(W) / A})
            return rows
        out["convergence"][k] = dict(angular_step=steps, magpylib_getFT=table(getft[k], "cells"),
                                     surface_charge=table(charge[k], "gauss_points_per_edge"))
    T4 = ref["a_v_gate"]["T"][:: N_REF // 180]
    rows = []
    for p, z, T in maxwell:
        W, A = loop_work(T)
        rows.append(dict(n_phi=p, n_z=z, peak_torque_Nm=float(np.abs(T).max()),
                         rms_error_vs_reference=float(np.sqrt(np.mean((T - T4) ** 2) / np.mean(T4 ** 2))),
                         work_J=W, relative_residual=abs(W) / A))
    out["convergence"]["a_v_gate"]["maxwell_stress"] = rows
    out["convergence"]["a_v_gate"]["magpylib_fd_step"] = fd_rows
    out["newton_third_law_check"] = newton
    a = ref["a_v_gate"]
    traces = {}
    with ProcessPoolExecutor(max_workers=5) as ex:
        dyn = [ex.submit(dynamics, a, c) for c in ("rest", "kick", "kick_loaded")]
        gate, iron = ex.submit(switched_gate, a), ex.submit(hysteresis_test)
        out["switched_gate"], out["soft_iron_hysteresis"] = gate.result(), iron.result()
        out["magnet_energy"] = magnet_energy()
        for d in dyn:
            res, tr = d.result()
            cases = out.setdefault("dynamics", res)["cases"]
            cases.update(res["cases"])
            traces.update(tr)

    deg = np.arange(N_REF) * 360 / N_REF
    for k in keys:
        r = ref[k]
        with open(HERE / f"{k}.csv", "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["theta_deg", "Fx_N", "Fy_N", "Fz_N", "T_surface_charge_Nm", "U_J", "cumulative_work_J"])
            wr.writerows([[f"{v:.9g}" for v in row] for row in np.c_[deg, r["F"], r["T"], r["U"], cums[k]]])
    for name, tr in traces.items():
        keep = tr[:: max(1, len(tr) // 2000)]
        with open(HERE / f"dynamics_{name}.csv", "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["t_s", "theta_rad", "omega_rad_s", "friction_heat_J", "electrical_energy_J", "kinetic_plus_potential_J"])
            wr.writerows([[f"{v:.7g}" for v in row] for row in keep])
    out["runtime_s"] = round(time.time() - t0, 1)
    (HERE / "results.json").write_text(json.dumps(out, indent=2))
    import plots
    plots.make_all(HERE, out, {k: dict(ref[k], cum=cums[k], getft=getft[k][CELLS[k][-1]]) for k in keys}, traces,
                   {k: GEOMS[k][1]() for k in keys})
    print(json.dumps({k: {a: b for a, b in v.items() if "equilibria" not in a} for k, v in out["geometries"].items()}, indent=1))
    print(f"total {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
