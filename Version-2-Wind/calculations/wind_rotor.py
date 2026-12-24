"""Rotor of the wind generator: blade shape and blade element momentum model.   Evidence: [CALC]
Airfoils SG6040 (root) to SG6043 (tip), M. Selig and P. Giguere, made for small wind turbines. Lift and drag from NeuralFoil with early transition, because printed blades are rough.
wind_rotor.py [diameter] [design tip speed ratio]   writes rotor.json: blade table, power, torque and thrust against the tip speed ratio."""
import json, os, sys, warnings
import numpy as np
warnings.filterwarnings("ignore"); H = os.path.dirname(os.path.abspath(__file__)); RHO, NU = 1.225, 1.46e-5
AL = np.arange(-6., 90.1, .5); RE = np.array([3e4, 6e4, 1e5, 1.6e5, 2.5e5, 4e5]); TC = np.linspace(0, 1, 5)                       # TC: 0 = SG6040, 1 = SG6043
def polars():
    """lift and drag tables [blend, Reynolds number, angle]; beyond 14 degrees the values of a flat plate are mixed in, above 22 degrees only these"""
    f = os.path.join(H, "polars.npz")
    if os.path.exists(f): z = np.load(f); return z["cl"], z["cd"]
    import aerosandbox as asb, neuralfoil as nf
    a, b = asb.Airfoil("sg6040").repanel(80), asb.Airfoil("sg6043").repanel(80); L = np.zeros((len(TC), len(RE), len(AL))); D = L.copy()
    for i, t in enumerate(TC):
        q = asb.Airfoil(coordinates=(1 - t) * a.coordinates + t * b.coordinates)
        for j, R in enumerate(RE): r = nf.get_aero_from_airfoil(q, AL, R, n_crit=5, xtr_upper=.3, xtr_lower=.6, model_size="xlarge"); L[i, j], D[i, j] = r["CL"], r["CD"]
    s = np.clip((AL - 14) / 8, 0, 1); w = s * s * (3 - 2 * s); x = np.radians(AL); L = L * (1 - w) + w * 1.1 * np.sin(2 * x); D = D * (1 - w) + w * (.02 + 1.8 * np.sin(x) ** 2); np.savez_compressed(f, cl=L, cd=D); return L, D
class Rotor:
    def __init__(s, D=2.4, tsr=6., B=3, hub=.13, n=24, cl=.95, cmin=.055, cmax=.19, rough=1.15):
        s.CL, s.CD = polars(); s.D, s.R, s.B, s.tsr = D, D / 2, B, tsr; e = np.linspace(hub, s.R, n + 1); s.r = (e[1:] + e[:-1]) / 2; s.dr = np.diff(e); x = tsr * s.r / s.R; ph = 2 / 3 * np.arctan(1 / x)
        s.ideal = 8 * np.pi * s.r / (B * cl) * (1 - np.cos(ph)); c = s.ideal; i7 = np.interp(.75 * s.R, s.r, c); s14 = (np.interp(.95 * s.R, s.r, c) - np.interp(.35 * s.R, s.r, c)) / (.6 * s.R)
        s.c = np.clip(i7 + s14 * .85 * (s.r - .75 * s.R), cmin, cmax); s.t = np.clip((s.r / s.R - .35) / .55, 0, 1); al = np.array([s.best(t, c * tsr * 8 / s.R * r / NU) for t, c, r in zip(s.t, s.c, s.r)]); s.tw = np.degrees(ph) - al; s.tw = np.minimum(s.tw, 24.); s.rough = rough; s.tab = None
    def pol(s, T, re, al):
        """trilinear"""
        def ix(g, v): v = np.clip(v, g[0], g[-1]); i = np.clip(np.searchsorted(g, v) - 1, 0, len(g) - 2); return i, (v - g[i]) / (g[i + 1] - g[i])
        i, a = ix(TC, T); j, b = ix(np.log(RE), np.log(np.maximum(re, 1.))); k, c = ix(AL, al); o = []
        for M in (s.CL, s.CD): o.append(sum(((1 - a) if p == 0 else a) * ((1 - b) if q == 0 else b) * ((1 - c) if r == 0 else c) * M[i + p, j + q, k + r] for p in (0, 1) for q in (0, 1) for r in (0, 1)))
        return o
    def best(s, t, re): cl, cd = s.pol(np.full(AL.shape, t), np.full(AL.shape, re), AL); m = (AL >= 0) & (AL < 10); return AL[m][np.argmax(cl[m] / cd[m])]
    def run(s, v, om, pitch=0.):
        """power, torque, thrust and the loads per meter for wind v and speed om (rad/s); momentum theory with tip loss and Glauert correction, solved for the inflow angle"""
        x = om * s.r / max(v, .1); sg = s.B * s.c / (2 * np.pi * s.r); lo, hi = np.full(s.r.shape, 1e-3), np.full(s.r.shape, np.pi / 2 - 1e-3); th = np.radians(s.tw + pitch)
        def f(ph):
            sn, cs = np.sin(ph), np.cos(ph); w = v * np.sqrt((x + .0) ** 2 + 1); cl, cd = s.pol(s.t, w * s.c / NU, np.degrees(ph - th)); cd = cd * s.rough; cn, ct = cl * cs + cd * sn, cl * sn - cd * cs
            F = 2 / np.pi * np.arccos(np.clip(np.exp(-s.B / 2 * (s.R - s.r) / (s.r * sn)), 0, 1)) * 2 / np.pi * np.arccos(np.clip(np.exp(-s.B / 2 * (s.r - s.r[0] + .02) / (s.r[0] * sn)), 0, 1)); F = np.maximum(F, .05)
            k = sg * cn / (4 * F * sn ** 2); g1 = 2 * F * k - (10 / 9 - F); g2 = np.maximum(2 * F * k - F * (4 / 3 - F), 1e-9); g3 = 2 * F * k - (25 / 9 - 2 * F); a = np.where(k <= 2 / 3, k / (1 + k), (g1 - np.sqrt(g2)) / np.where(abs(g3) < 1e-6, 1e-6, g3)); a = np.where(k < -.99, 0, a); kp = sg * ct / (4 * F * sn * cs); ap = np.where(abs(1 - kp) > 1e-6, kp / (1 - kp), 0.); ap = np.clip(ap, -.9, 3.)
            return sn / np.maximum(1 - a, 1e-3) - cs / (np.maximum(x, 1e-6) * (1 + ap)), a, ap, cn, ct
        for _ in range(44): mid = (lo + hi) / 2; q = f(mid)[0]; hi = np.where(q > 0, mid, hi); lo = np.where(q > 0, lo, mid)
        _, a, ap, cn, ct = f((lo + hi) / 2); w2 = (v * (1 - a)) ** 2 + (om * s.r * (1 + ap)) ** 2; dT, dN = .5 * RHO * w2 * s.c * ct, .5 * RHO * w2 * s.c * cn; Q = s.B * (dT * s.r * s.dr).sum(); return Q * om, Q, s.B * (dN * s.dr).sum(), dN, dT
    def table(s, V=np.array([2., 3, 4, 5, 6, 8, 10, 14]), X=np.concatenate([np.arange(.25, 2, .25), np.arange(2, 13.1, .25)])):
        """torque and thrust coefficients on a grid of wind speed and tip speed ratio, for fast use in the energy model"""
        if s.tab is None: A = np.pi * s.R ** 2; g = np.array([[s.run(v, x * v / s.R)[1:3] for x in X] for v in V]); q = .5 * RHO * A * V[:, None] ** 2; s.tab = (V, X, g[..., 0] / q / s.R, g[..., 1] / q)
        return s.tab
if __name__ == "__main__":
    D, T = (float(a) for a in (sys.argv[1:3] + ["2.4", "4.5"][len(sys.argv) - 1:])); r = Rotor(D, T); V, X, CQ, CT = r.table(); CP = CQ * X; t_ = .16 - .06 * r.t
    print(" r mm  chord  twist  thick(mm)  share of SG6043"); [print(f"{a * 1e3:5.0f} {c * 1e3:6.1f} {w:6.2f} {c * h * 1e3:7.1f} {s:8.2f}") for a, c, w, h, s in zip(r.r, r.c, r.tw, t_, r.t)]
    res = dict(evidence="[CALC] blade element momentum model, airfoil data from NeuralFoil, no wind tunnel test", diameter_m=D, blades=r.B, design_tip_speed_ratio=T, airfoil="SG6040 at the root, blending to SG6043 at 0.9 of the radius", stations=[dict(r_mm=round(a * 1e3, 1), chord_mm=round(c * 1e3, 1), twist_deg=round(w, 2), share_SG6043=round(s, 3), thickness_mm=round(c * h * 1e3, 1)) for a, c, w, h, s in zip(r.r, r.c, r.tw, t_, r.t)], curves={})
    for v in (3, 5, 8): i = list(V).index(v); k = CP[i].argmax(); f = X[np.where(CP[i] > 0)[0][-1]]; res["curves"][str(v)] = dict(tip_speed_ratio=X.tolist(), power=CP[i].round(4).tolist(), torque=CQ[i].round(4).tolist(), thrust=CT[i].round(4).tolist()); print(f"{v} m/s: best Cp {CP[i, k]:.3f} at {X[k]:.2f}, Ct there {CT[i, k]:.2f}, free running at {f:.1f}, start torque {CQ[i, 0] * .5 * RHO * np.pi * r.R ** 3 * v * v:.2f} N m"); res[f"at_{v}_m_s"] = dict(best_power_coefficient=round(float(CP[i, k]), 3), at_tip_speed_ratio=float(X[k]), thrust_coefficient=round(float(CT[i, k]), 2), free_running_tip_speed_ratio=float(f))
    json.dump(res, open(os.path.join(H, "rotor.json"), "w"), indent=1)
