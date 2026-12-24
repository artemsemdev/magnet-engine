"""Can the solar tracker of the Anker hold the magnet generator at its best point?   [SIM]
Water wheel, rotor inertia, generator and rectifier on a perturb-and-observe tracker. Anker does not publish its algorithm: 28 settings are tried, this is not a prediction.
Two assumptions for the lower limit of the input: it holds 16 V, or it switches off below 16 V and tries again after a pause."""
import json, math, os
import numpy as np
import system_sim as S, stream_map as M
HERE = os.path.dirname(os.path.abspath(__file__)); M.wind(24, 10)
J, NET, RPM = S.JR + .0004, 11. * M.PIPE, 30 / math.pi; W_RUN = M.NRUN * math.sqrt(NET) / RPM
V0, V1 = S.v_oc(900, 40.), S.v_oc(1700, 40.); K = (V1 - V0) / (800 / RPM); VD = K * 900 / RPM - V0; _g = S.gen_for_p(900., 100.)[0]; R = (V0 - _g["v"]) / _g["i"]; VMIN, VMAX, IMAX = 16., 60., 32.
DW = np.arange(0, 240.); DRAG = np.array([M.losses(max(w, 1.) * RPM) / max(w, 1.) for w in DW])
def wheel(w, pm): return 4 * pm / W_RUN * (1 - w / W_RUN)                    # torque; pm = best shaft power
def steady(pm):
    w = np.linspace(10, W_RUN, 2000); i = np.clip((wheel(w, pm) - np.interp(w, DW, DRAG)) / K, 0, None); v = K * w - VD - R * i; p = np.where(v > 0, v * i, 0); a = int(p.argmax()); return v, p, float(p[a]), float(v[a])
def track(pm, Tp, dv, hold, pause=5., t_end=200., dt=.002):
    Tp, dv = np.asarray(Tp, float), np.asarray(dv, float); n = Tp.size; w = np.full(n, .99 * W_RUN); vr = K * w - VD; d = -dv; pl = np.zeros(n); nt = Tp.copy(); E = np.zeros(n); on = np.ones(n, bool); wait = np.zeros(n); stops = np.zeros(n)
    for a in range(int(t_end / dt)):
        t = a * dt; i = np.where(on, np.clip((K * w - VD - vr) / R, 0, IMAX), 0.); p = vr * i; w = np.maximum(w + dt * (wheel(w, pm) - np.interp(w, DW, DRAG) - K * i) / J, 0); k = on & (t >= nt)
        if k.any(): d = np.where(k & (p < pl), -d, d); vr = np.where(k, vr + d, vr); pl = np.where(k, p, pl); nt = np.where(k, nt + Tp, nt)
        voc = K * w - VD; vr = np.where(on, np.minimum(np.minimum(vr, VMAX), np.maximum(voc, VMIN if hold else 0)), vr)
        if hold: vr = np.maximum(vr, VMIN)
        else:
            off = on & (vr < VMIN); stops += off; on &= ~off; wait = np.where(off, t + pause, wait); back = ~on & (t > wait) & (voc > 20.5); vr = np.where(back, voc, vr); on |= back; pl = np.where(back, 0, pl); d = np.where(back, -np.abs(d), d); nt = np.where(back, t + Tp, nt)
        if t > t_end / 2: E += p * dt
    return E / (t_end / 2), stops
if __name__ == "__main__":
    T, D = zip(*[(a, b) for a in (.02, .05, .1, .2, .5, 1., 2.) for b in (.1, .2, .5, 1.)]); out = dict(K=round(K, 4), R=round(R, 3), J=round(J, 4), cases={})
    for pm in (47.5, 117.4):
        v, p, pb, vb = steady(pm); c = dict(best_w=round(pb, 1), best_v=round(vb, 1), v90=[round(float(v[p > .9 * pb].min()), 1), round(float(v[p > .9 * pb].max()), 1)]); print(f"shaft {pm:.0f} W: best {pb:.0f} W at {vb:.1f} V, 90 % from {c['v90'][0]} to {c['v90'][1]} V")
        for name, hold, pause in (("input holds 16 V", True, 0), ("input stops below 16 V, 5 s pause", False, 5.), ("input stops below 16 V, 60 s pause", False, 60.)):
            e, s = track(pm, T, D, hold, pause); q = np.minimum(100 * e / pb, 100); c[name] = dict(lowest=round(q.min()), median=round(float(np.median(q))), highest=round(q.max()), settings_below_80=int((q < 80).sum()), grid=[dict(period_s=a, step_v=b, percent=round(float(x)), stops=int(y)) for a, b, x, y in zip(T, D, q, s)]); print("  ", name, {k: c[name][k] for k in ("lowest", "median", "highest", "settings_below_80")})
        out["cases"][f"{pb:.0f} W"] = c
    json.dump(out, open(os.path.join(HERE, "anker_mppt.json"), "w"), indent=1)
