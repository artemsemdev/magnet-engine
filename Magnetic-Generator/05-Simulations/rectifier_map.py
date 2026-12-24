"""Dimensionless map of a 3-phase sinusoidal source (R, L) feeding a diode bridge on a stiff DC bus.   [SIM]
Units: E_pk = 1, R = 1. x = (V_bus + 2 Vd) / (sqrt(3) E_pk); q = w_e L / R.
Outputs per case: idc = I_dc R / E_pk, irms = I_rms R / E_pk. All cases are integrated at once (implicit, projected)."""
import os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
def run(X, Q, cycles=3, n=1440):
    x, q = [a.ravel() for a in np.meshgrid(X, Q, indexing="ij")]; h = (x * np.sqrt(3) / 2)[:, None]; q = np.maximum(q, .01)[:, None]; dth = 2 * np.pi / n; a = dth / q
    i = np.zeros((len(x), 3)); v = np.zeros_like(i); sdc = np.zeros(len(x)); srms = np.zeros(len(x)); sei = np.zeros(len(x)); ph = np.array([0, 2, 4]) * np.pi / 3
    for k in range(cycles * n):
        e = np.sin((k + 1) * dth - ph)[None]
        for it in range(200):
            vn = (e - v).mean(1, keepdims=True); j = (i + a * (e - v - vn)) / (1 + a); v2 = np.clip(v + .9 * (1 + a) / a * j, -h, h); d = np.abs(v2 - v).max(); v = v2
            if d < 1e-6: break
        vn = (e - v).mean(1, keepdims=True); i = (i + a * (e - v - vn)) / (1 + a)
        if k >= (cycles - 1) * n: sdc += np.abs(i).sum(1) / 2 / n; srms += (i ** 2).mean(1) / n; sei += (e * i).sum(1) / n
    s = (len(X), len(Q)); idc, irms, pin = sdc.reshape(s), np.sqrt(srms).reshape(s), sei.reshape(s)
    out = idc * (np.asarray(X)[:, None] * np.sqrt(3)); err = np.abs(pin - 3 * irms ** 2 - out).max()          # P_in = P_cu + P_dc(incl. diodes)
    return idc, irms, float(err)
if __name__ == "__main__":
    X = np.r_[np.linspace(.05, .7, 8), np.linspace(.75, 1.0, 26)]; Q = np.array([0, .25, .5, .75, 1, 1.5, 2, 3, 4.5])
    idc, irms, err = run(X, Q); json.dump(dict(evidence="[SIM]", x=X.round(5).tolist(), q=Q.tolist(), idc=idc.round(6).tolist(), irms=irms.round(6).tolist(), max_power_balance_error=err), open(os.path.join(HERE, "rectifier_map.json"), "w"))
    print("power balance error (of E^2/R):", err); print("x=.95,q=.5:", idc[np.argmin(abs(X - .95)), 2], irms[np.argmin(abs(X - .95)), 2])
