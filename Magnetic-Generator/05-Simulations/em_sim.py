"""Electromagnetic simulation of the generator with its main winding.   [SIM]
1 inductance of the 38 x 7 reference (Neumann filaments with steel images), scaled with turns^2   2 EMF waveform over 0-360 deg from flux linkage
3 rectifier time-domain simulation (3-phase, R-L, diode bridge, DC bus)   4 torque over 0-360 deg two ways:
  (a) sum(e*i)/omega and (b) direct Lorentz force on the coil wires   5 field maps and plots."""
import os, sys, json, math
os.environ.setdefault("OMP_NUM_THREADS", "4")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../03-Engineering"), os.path.join(HERE, "../04-Calculations")]
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from make_params import geom, P as PRM
from afpm_core import build, b_field, coil_data, hole_width, _hole_polygon, MU0
g = geom(); c = build(g).coil; N = c["turns"]; W = lambda r: r * math.pi / 30; MW = PRM["stator"]["winding_variants"][PRM["stator"]["main_winding"]]; m = build(geom(turns=MW["turns"], strands=MW["strands"])); VD = .85      # V per diode of a silicon bridge module, ESTIMATE
PLT = os.path.join(HERE, "plots"); os.makedirs(PLT, exist_ok=True)
C = dict(ink="#1f2933", grid="#d9dee3", a="#2f6fb0", b="#c8553d", c="#3a8f6b", d="#8a6d3b")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": C["grid"], "axes.edgecolor": C["ink"], "figure.dpi": 150})

def turn_path(s, ds=1.0, arc=8):
    """Closed path of the turn at offset s (mm) outside the hole polygon, coil 0 on the +x axis."""
    P = _hole_polygon(g); out = []
    for i in range(4):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % 4]
        n1 = (p1 - p0)[::-1] * [1, -1] / np.linalg.norm(p1 - p0); n2 = (p2 - p1)[::-1] * [1, -1] / np.linalg.norm(p2 - p1)
        a1, a2 = math.atan2(n1[1], n1[0]), math.atan2(n2[1], n2[0]); a2 += 2 * math.pi * (a2 < a1)
        for a in np.linspace(a1, a2, arc): out.append(p1 + s * np.array([math.cos(a), math.sin(a)]))
    out = np.array(out); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([out, out[:1]]), axis=0), axis=1))]
    q = np.linspace(0, d[-1], int(d[-1] / ds) + 1)[:-1]; cl = np.vstack([out, out[:1]])
    return np.stack([np.interp(q, d, cl[:, k]) for k in (0, 1)], 1)

def inductance(nw=5, nh=3, ds=1.5, images=3):
    S = (np.arange(nw) + .5) / nw * c["leg"]; Z = ((np.arange(nh) + .5) / nh - .5) * g.coil_h; D = g.gap_mm + 2 * g.mag_h
    loops = [(turn_path(s, ds), z) for s in S for z in Z]
    def seg(p): q = np.roll(p, -1, 0); return (p + q) / 2, q - p
    def M(p1, z1, p2, z2, same):
        a, da = seg(p1); b, db = seg(p2); r2 = ((a[:, None] - b[None]) ** 2).sum(-1) + (z1 - z2) ** 2
        gmr2 = (0.2235 * (c["leg"] / nw + g.coil_h / nh)) ** 2 if same else 0.0            # geometric mean radius of a filament cell
        return 1e-7 * ((da @ db.T) / np.sqrt(r2 + gmr2)).sum() * 1e-3
    rot = lambda p, k: p @ np.array([[math.cos(k), math.sin(k)], [-math.sin(k), math.cos(k)]])
    def avg(k, im):
        tot = 0.0
        for i, (p, z) in enumerate(loops):
            for j, (q, y) in enumerate(loops):
                y2 = y if im % 2 == 0 else -y
                tot += M(p, z, rot(q, k * 2 * math.pi / g.coils), y2 + im * D, k == 0 and im == 0 and i == j)
        return tot / len(loops) ** 2
    L0 = avg(0, 0); Li = sum(avg(0, s * k) for k in range(1, images + 1) for s in (1, -1))
    M1 = avg(1, 0) + avg(1, 1) + avg(1, -1); M2 = avg(2, 0) + avg(2, 1) + avg(2, -1)
    ncp = g.coil_per_phase; Ls = N ** 2 * (L0 + Li); Lm1, Lm2 = N ** 2 * M1, N ** 2 * M2
    # coil neighbors A B C A: +/-1 and +/-2 belong to the other phases; synchronous L = ncp*(L - (M1+M2)) for balanced currents
    return dict(L_coil_air_uH=N ** 2 * L0 * 1e6, L_coil_with_steel_uH=Ls * 1e6, M_neighbor_uH=Lm1 * 1e6, M_next_uH=Lm2 * 1e6, L_sync_phase_uH=ncp * (Ls - Lm1 - Lm2) * 1e6)

def lam_phase(th, ph): return sum(l * np.cos(n * (g.p * th - ph)) for l, n in zip(m.lam_h, m.ns))
def emf(th, w, ph): return w * g.p * sum(n * l * np.sin(n * (g.p * th - ph)) for l, n in zip(m.lam_h, m.ns))
PH = np.array([0, 2 * np.pi / 3, 4 * np.pi / 3])        # 30 deg mech * 8 pole pairs = 240 deg electrical: sequence A, C, B is equivalent

def rectifier(rpm, vbus, L, R, vd=VD, revs=1.0, steps=4000):
    """Star source with R, L into an ideal-knee diode bridge on a stiff bus. State: phase currents. Bridge voltages follow current sign with smooth knee."""
    w = W(rpm); T = revs * 2 * np.pi / w; dt = T / (steps * revs * g.p / 4); n = int(T / dt); i = np.zeros(3); I = np.zeros((n, 3)); Td = np.zeros(n); Idc = np.zeros(n); E = np.zeros((n, 3)); th = np.arange(n) * dt * w
    a = dt / L; h = vbus / 2 + vd
    for k in range(n):
        e = emf(th[k], w, PH); E[k] = e
        # implicit step: L di/dt = e - R i - v_leg - v_n, with v_leg in [-h, h] by complementarity (sign of i); solve by projected iteration
        v = np.sign(i) * h; v = np.where(np.abs(i) < 1e-9, np.clip(e, -h, h), v)
        for _ in range(30):
            vn = (e - v).mean() - R * i.mean(); inew = (i + a * (e - v - vn)) / (1 + a * R)
            v2 = np.clip(v + 0.7 / a * inew, -h, h)
            if np.abs(v2 - v).max() < 1e-7: break
            v = v2
        i = inew - inew.mean(); I[k] = i; Idc[k] = np.abs(i).sum() / 2; Td[k] = (e * i).sum() / w
    return th, E, I, Idc, Td

def lorentz_torque(th, i_abc, turns_w=6, turns_h=3):
    """Direct integral of r x (I dl x B) over the coil wires, with the rotor at angle th. Independent of the flux-linkage route."""
    S = (np.arange(turns_w) + .5) / turns_w * c["leg"]; Z = ((np.arange(turns_h) + .5) / turns_h - .5) * g.coil_h + g.mag_h + g.gap_mm / 2; T = 0.0
    for k in range(g.coils):
        ph = k % 3; a = 2 * np.pi * k / g.coils
        for s in S:
            p = turn_path(s, 1.5); q = np.roll(p, -1, 0); mid, dl = (p + q) / 2, q - p
            rot = np.array([[math.cos(a - th), -math.sin(a - th)], [math.sin(a - th), math.cos(a - th)]]); mr, dr = mid @ rot.T, dl @ rot.T
            for z in Z:
                Bz = b_field(g, np.c_[mr, np.full(len(mr), z)])[:, 2]
                T += -(i_abc[ph] * MW["turns"] / turns_w / turns_h) * (Bz * (mr * dr).sum(1)).sum() * 1e-6           # z torque of dl x Bz: -(r . dl) Bz
    return T

if __name__ == "__main__":
    res = {"evidence": "[SIM]", "winding": MW, "inductance_is_for_turns": N}; ind = inductance(); res["inductance"] = ind; L = ind["L_sync_phase_uH"] * 1e-6 * (MW["turns"] / N) ** 2; print(ind)
    # electrical position of each coil: coil k sits at k*30 deg mech -> k*240 deg electrical
    th360 = np.radians(np.linspace(0, 360, 1441)); w8 = W(796); R = m.R(60)
    e0 = np.stack([emf(th360, w8, p) for p in PH], 1); res["emf_rms_phase_796"] = float(np.sqrt((e0[:-1] ** 2).mean(0))[0]); res["emf_thd"] = float(np.sqrt(((m.ns[1:] * m.lam_h[1:]) ** 2).sum()) / m.lam_h[0])
    waves = {}
    for name, rpm, pdc in (("40W", 822, 40.), ("70W", 851, 70.), ("100W", 865, 100.)):                                       # DC power and speed: working points of stream_map.json
        # find the bus voltage that gives pdc
        lo, hi = m.vdc0(rpm) * .6, m.vdc0(rpm)
        for _ in range(12):
            vb = (lo + hi) / 2; th, E, I, Idc, Td = rectifier(rpm, vb, L, R, revs=.25, steps=1200); k = len(th) // 2; p = vb * Idc[k:].mean()
            lo, hi = (vb, hi) if p > pdc else (lo, vb)
        th, E, I, Idc, Td = rectifier(rpm, vb, L, R, revs=1.0, steps=1200); s = len(th) // 8
        Irms = np.sqrt((I[s:] ** 2).mean(0)).mean(); pcu = 3 * Irms ** 2 * R; pdc_r = vb * Idc[s:].mean()
        res["rect_" + name] = dict(rpm=rpm, V_bus=vb, I_dc=float(Idc[s:].mean()), P_dc=pdc_r, I_phase_rms=float(Irms), P_copper=float(pcu), P_diode=float(2 * VD * Idc[s:].mean()), T_em_mean=float(Td[s:].mean()),
                                   T_ripple_pp_pct=float((Td[s:].max() - Td[s:].min()) / Td[s:].mean() * 100), balance_error_W=float(Td[s:].mean() * W(rpm) - pcu - pdc_r - 2 * VD * Idc[s:].mean()),
                                   P_copper_dc_formula=float(2 * R * Idc[s:].mean() ** 2))
        waves[name] = (th, E, I, Idc, Td, vb); print(name, {a: round(b, 3) for a, b in res["rect_" + name].items()})
    # torque cross-check at several rotor angles with sinusoidal test currents in phase with EMF (2 A peak)
    chk = []
    for t in np.radians([1.0, 6.3, 13.7, 20.1, 33.3]):
        e = np.array([emf(t, 1.0, k * 2 * np.pi * g.p / g.coils) for k in range(3)]); i = 2 * e / m.ke_ph_pk
        chk.append((float(np.degrees(t)), float((e * i).sum()), float(lorentz_torque(t, i))))
    res["torque_check_flux_vs_lorentz_Nm"] = chk; print("torque flux-route vs Lorentz:", [(round(a, 1), round(b, 4), round(x, 4)) for a, b, x in chk])
    # ---- plots
    f, ax = plt.subplots(3, 1, figsize=(9, 8.2), constrained_layout=True); th, E, I, Idc, Td, vb = waves["100W"]; d = np.degrees(th); s = (d >= 90) & (d <= 180)
    for k, (n, col) in enumerate(zip("ABC", (C["a"], C["b"], C["c"]))): ax[0].plot(d[s], E[s, k], color=col, lw=1.6, label=f"Phase {n}"); ax[1].plot(d[s], I[s, k], color=col, lw=1.6)
    ax[0].set(ylabel="EMF (V)", title="Phase EMF at 865 rpm (one quarter turn, two pole pairs)"); ax[0].legend(ncol=3, frameon=False, loc="upper right"); ax[1].set(ylabel="Current (A)", title="Phase current into the diode bridge at 100 W DC")
    ax[2].axhline(0, color=C["ink"], lw=1.2, label="No load: 0 N·m (no iron in the stator, no cogging)"); s2 = d >= 45
    for n, col in (("40W", C["c"]), ("70W", C["a"]), ("100W", C["b"])): ax[2].plot(np.degrees(waves[n][0])[s2], -waves[n][4][s2], color=col, lw=1.0, label=f"{n[:-1]} W DC")
    ax[2].set(ylabel="Torque on rotor (N·m)", xlabel="Rotor angle (deg)", title="Electromagnetic torque over the turn: always braking under load (Lenz)", ylim=(None, .15)); ax[2].legend(ncol=2, frameon=False, fontsize=8.5, loc="lower center"); f.savefig(os.path.join(PLT, "em_waveforms_torque.png")); plt.close(f)
    r = np.linspace(-108, 108, 200); X, Y = np.meshgrid(r, r); Bm = b_field(g, np.c_[X.ravel(), Y.ravel(), np.full(X.size, g.mag_h + g.gap_mm / 2)], images=1)[:, 2].reshape(X.shape)
    f, ax = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True); im = ax[0].imshow(Bm, extent=[-108, 108, -108, 108], origin="lower", cmap="RdBu_r", vmin=-.55, vmax=.55); ax[0].grid(False)
    for k in range(g.coils):
        a = 2 * np.pi * k / g.coils; Rm = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        for s in (0, c["leg"]): p = turn_path(s) @ Rm.T; ax[0].plot(*np.vstack([p, p[:1]]).T, color="#222", lw=.7)
    ax[0].set(title="Axial flux density in the stator mid plane, coil outlines in black", xlabel="x (mm)", ylabel="y (mm)", aspect="equal"); f.colorbar(im, ax=ax[0], label="Bz (T)")
    t = np.linspace(-22.5, 22.5, 160); z = np.linspace(.3, 28.7, 90); Tm, Zm = np.meshgrid(np.radians(t), z); B = b_field(g, np.c_[(78 * np.cos(Tm)).ravel(), (78 * np.sin(Tm)).ravel(), Zm.ravel()])
    Bt = (-B[:, 0] * np.sin(Tm).ravel() + B[:, 1] * np.cos(Tm).ravel()).reshape(Tm.shape); Bz = B[:, 2].reshape(Tm.shape); x = np.radians(t) * 78; mag = np.hypot(Bt, Bz)
    im = ax[1].pcolormesh(x, z - 14.5, mag, cmap="viridis", shading="auto", vmax=.9); ax[1].streamplot(x, z - 14.5, Bt, Bz, color="w", linewidth=.6, density=1.3, arrowsize=.8); ax[1].grid(False)
    ax[1].axhspan(-5.5, 5.5, fill=False, ec="w", lw=1.2, ls="--"); ax[1].set(title="Unrolled section at r = 78 mm: field lines and |B|, stator dashed", xlabel="Tangential position (mm)", ylabel="z (mm)"); f.colorbar(im, ax=ax[1], label="|B| (T)"); f.savefig(os.path.join(PLT, "em_field_maps.png")); plt.close(f)
    json.dump(res, open(os.path.join(HERE, "em_sim.json"), "w"), indent=1)
