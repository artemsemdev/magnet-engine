"""Power of the wind generator against wind speed, charging the 24 V buffer battery directly through a rectifier.   Evidence: [CALC]
The battery holds the voltage, so the rotor speed follows from the balance of torques. Writes power_curve.json.
REAL: share of the calculated rotor power that a real, slightly dirty, yawing rotor keeps, ESTIMATE; checked against field tests of similar machines."""
import json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H); from wind_rotor import Rotor, RHO
P = json.load(open(H + "/../design_params.json")); G, D = P["generator"], P["derived"]; REAL, VB, VD = .85, 26.5, 1.9; ALPHA = .00393
R_CABLE = 2 * .0178 * 35 / 6                                                                         # ohm seen on the DC side: 35 m, 6 mm2, two of three wires carry the current; VD: bridge 1.4 V and blocking diode 0.5 V
def furl(v):
    """wind that the rotor still sees when the tail has turned it away; from structure.json, else held at the furling wind"""
    f = H + "/structure.json"
    if os.path.exists(f):
        c = json.load(open(f)).get("furl_curve")
        if c: return np.interp(v, c["wind_m_s"], c["effective_m_s"])
    return np.minimum(v, P["storm"]["furl_starts_m_s"])
class Machine:
    def __init__(s, real=REAL, vb=VB, T=70., cd=1.15, real_v=None):
        s.r = Rotor(P["rotor"]["diameter"] / 1e3, P["rotor"]["tip_speed_ratio"], rough=cd); s.tv, s.tx, s.cq, s.ct = s.r.table(); s.ke, s.R = D["ke_phase_peak_Vs_per_rad"], D["phase_resistance_20C_ohm"] * (1 + ALPHA * (T - 20)); s.real, s.vb = real, vb
    def coef(s, tab, v, x):
        i = int(np.clip(np.searchsorted(s.tv, v) - 1, 0, len(s.tv) - 2)); f = np.clip((v - s.tv[i]) / (s.tv[i + 1] - s.tv[i]), 0, 1); return np.where(x <= s.tx[-1], np.interp(x, s.tx, tab[i]) * (1 - f) + np.interp(x, s.tx, tab[i + 1]) * f, -.5)
    def torque(s, v, om): return s.real * .5 * RHO * np.pi * s.r.R ** 3 * v * v * s.coef(s.cq, v, om * s.r.R / v)
    def current(s, om): return np.maximum((1.654 * s.ke * om - s.vb - VD) / (2 * s.R + R_CABLE), 0)
    def load(s, om): return 1.654 * s.ke * s.current(om) + .25 + .04 * (om / 31) ** 2 + D["eddy_loss_W_at_250rpm"] * (om * 9.549 / 250) ** 2 / np.maximum(om, 1)      # N m: generator; bearings and seals of the trailer hub with little grease, ESTIMATE; air drag; eddy currents
    def steady(s, v0):
        """first stable speed that the rotor reaches when it speeds up from a standstill"""
        v = float(furl(v0)); o = np.linspace(.5, 14 * max(v, .5) / s.r.R, 1600); d = s.torque(max(v, .3), o) - s.load(o); k = np.where((d[:-1] > 0) & (d[1:] <= 0))[0]
        if not len(k) or v < 1.5: return dict(wind=v0, seen=v, rpm=0., torque=0., dc_W=0., amp=0., coil_W=0., tsr=0., thrust_N=0., points=0)
        q = k[0]; om = o[q]; i = float(s.current(om)); return dict(wind=float(v0), seen=v, rpm=om * 9.549, torque=float(s.load(om)), dc_W=i * s.vb, amp=i, coil_W=2 * s.R * i * i, tsr=om * s.r.R / v, thrust_N=float(.5 * RHO * np.pi * s.r.R ** 2 * v * v * s.coef(s.ct, v, om * s.r.R / v)), points=int(len(k)))
def curve(**k): m = Machine(**k); V = np.arange(0, 42.1, .25); return V, [m.steady(v) for v in V]
if __name__ == "__main__":
    V, C = curve(); print("wind  seen   rpm  torque   A    W    coil W  tsr thrust stable points")
    for c in C[8:41:2]: print(f"{c['wind']:4.1f} {c['seen']:5.1f} {c['rpm']:6.0f} {c['torque']:6.1f} {c['amp']:5.1f} {c['dc_W']:5.0f} {c['coil_W']:6.0f} {c['tsr']:6.1f} {c['thrust_N']:5.0f}   {c['points']}")
    print("sensitivity, W at 4, 6, 8.5 m/s:"); [print(f"  {n:34s}", [round(Machine(**k).steady(v)["dc_W"]) for v in (4, 6, 8.5)]) for n, k in (("as designed", {}), ("rotor 70 % of the calculation", dict(real=.70)), ("rotor 100 %", dict(real=1.)), ("rough blades, drag x 1.35", dict(cd=1.35)), ("battery at 28 V", dict(vb=28.)), ("coils at 100 C", dict(T=100.)))]
    json.dump(dict(evidence="[CALC]", at="terminals of the 24 V buffer battery, " + str(VB) + " V", rotor_factor=REAL, curve=[{k: round(x, 2) if isinstance(x, float) else x for k, x in c.items()} for c in C]), open(H + "/power_curve.json", "w"), indent=1)
