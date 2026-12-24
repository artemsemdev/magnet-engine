"""Generator model of the MG-40 with rectifier: voltage, current, losses, heat.  Energy balance and dynamics of the main winding on the solar input of the Anker.   [SIM], no physical test
stream_map.py, anker_mppt.py, free_running.py and winding_anker60.py import this model. The numbers scale from the 38 x 7 reference winding with VAR.
Inputs: 03-Engineering/design_params.json, rectifier_map.json, em_sim.json, mechanics.json; for the results also stream_map.json (working points).
Run from the project root after stream_map.py: .venv/bin/python -B 05-Simulations/system_sim.py      Output: 05-Simulations/system_sim.json"""
import json, math, os
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RI
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
J = lambda p: json.load(open(os.path.join(ROOT, p)))
P, EM, ME, MP = J("03-Engineering/design_params.json"), J("05-Simulations/em_sim.json"), J("05-Simulations/mechanics.json"), J("05-Simulations/rectifier_map.json")
D = P["derived"]; W = lambda r: np.asarray(r) * math.pi / 30; pp = P["magnets"]["count_per_rotor"] // 2
KE, R20, LS = D["ke_phase_peak_Vs_per_rad"], D["phase_resistance_20C_ohm"], EM["inductance"]["L_sync_phase_uH"] * 1e-6
VAR = dict(k=1.0, r=1.0)                                                          # EMF and resistance scale of the active winding against the reference
def use_winding(name): a, b = P["stator"], P["stator"]["winding_variants"][name]; VAR.update(k=b["turns"] / a["turns"], r=(b["turns"] / a["turns"]) * (a["strands"] / b["strands"]))
f_i, f_r = [RI((MP["x"], MP["q"]), np.array(MP[k]), bounds_error=False, fill_value=None) for k in ("idc", "irms")]
VD = .85; JR = ME["rotor"]["J_kgm2"] + 0.0009                       # V per diode of a silicon bridge module at 5 A, ESTIMATE; runner inertia ESTIMATE 0.0009 kg m2
R_T = lambda T: R20 * (1 + .00393 * (T - 20)); BR_T = lambda Tm: 1 - 0.0011 * (Tm - 20)     # N42 Br temperature coefficient about -0.11 %/K
TB = lambda rpm: 2 * ME["bearing"]["800"]["friction_Nm"]                                       # both bearings, ESTIMATE
def p_wind(rpm): return np.interp(rpm, [0, 400, 800, 1200, 1750], [0] + [ME["windage_W"][k] for k in ("400", "800", "1200", "1750")])
def p_eddy(rpm): return D["eddy_loss_W_at_1000rpm"] * (np.asarray(rpm) / 1000) ** 2

# ---------------- generator + rectifier steady state
def gen_at_v(rpm, v, Tcu=60., Tm=40.):
    """v may be a scalar or an array."""
    w = W(rpm); E = KE * VAR["k"] * BR_T(Tm) * w; R = R_T(Tcu) * VAR["r"]; v = np.asarray(v, float); x = np.clip((v + 2 * VD) / (math.sqrt(3) * E), .05, 1.0); q = np.full_like(x, pp * w * LS * VAR["k"] ** 2 / R)
    pt = np.stack([x, q], -1); i, ir = np.maximum(0., f_i(pt)) * E / R, np.maximum(0., f_r(pt)) * E / R
    if v.ndim == 0: v, i, ir = float(v), float(i.ravel()[0]), float(ir.ravel()[0])
    return dict(v=v, i=i, irms=ir, p_dc=v * i, p_cu=3 * ir ** 2 * R, p_diode=2 * VD * i)
def v_oc(rpm, Tm=40.): return math.sqrt(3) * KE * VAR["k"] * BR_T(Tm) * W(rpm) - 2 * VD
def gen_for_p(rpm, p_dc, Tcu=60., Tm=40.):
    """Highest DC voltage that delivers p_dc (stable side of the power curve); None when not reachable."""
    v0 = v_oc(rpm, Tm); vs = np.linspace(.12 * v0, v0, 60); ps = gen_at_v(rpm, vs, Tcu, Tm)["p_dc"]; k = int(ps.argmax())
    if p_dc > ps[k]: return None, float(ps[k])
    v = brentq(lambda u: gen_at_v(rpm, u, Tcu, Tm)["p_dc"] - p_dc, vs[k], v0, xtol=1e-6) if p_dc > 0 else v0
    return gen_at_v(rpm, v, Tcu, Tm), float(ps[k])

# ---------------- thermal network: coil - (epoxy) - gap air - housing - ambient
A_st, A_ro, A_ho = 2 * math.pi * (.103 ** 2 - .053 ** 2), 2 * math.pi * .1 ** 2, 2 * math.pi * .12 * .064 + 2 * math.pi * .12 ** 2 * .6
def thermal(p_cu, p_ed, p_other, rpm, Ta=25., k=1.0):
    Re = W(max(rpm, 30)) * .1 ** 2 / 1.6e-5; h = k * max(.333 * math.sqrt(Re) * .027 / .1, 6.); hs = k * 8.0
    r1 = .0006 / .25 / A_st + .5 * .0049 / .6 / A_st + 1 / h / A_st; r2 = 1 / h / A_ro; r3 = 1 / hs / A_ho       # ASA/epoxy skin, winding half height, film; rotor film; housing film
    pt = p_cu + p_ed + p_other; Tair = Ta + pt * r3; Tm = Tair + (p_cu + p_ed) * r2 * .5; return Tair + (p_cu + p_ed) * (r1 + r2 * .5), Tm, Tair
def steady(rpm, p_dc, Ta=25., k=1.0):
    """Energy balance from the shaft to the output of the rectifier, temperatures iterated. k scales the film coefficients of the cooling air."""
    Tc, Tm = 45., 35.
    for _ in range(60):
        s, pmax = gen_for_p(rpm, p_dc, Tc, Tm)
        if s is None: return dict(reachable=False, rpm=rpm, p_dc=p_dc, p_dc_max=pmax)
        pe, pb, pw = float(p_eddy(rpm)), float(TB(rpm) * W(rpm)), float(p_wind(rpm)); T2 = thermal(s["p_cu"], pe, pb + pw, rpm, Ta, k)
        if abs(T2[0] - Tc) < .01: break
        Tc, Tm = T2[0], T2[1]
    pin = s["p_dc"] + s["p_diode"] + s["p_cu"] + pe + pb + pw
    return dict(reachable=True, rpm=rpm, p_dc=s["p_dc"], torque_Nm=pin / float(W(rpm)), p_shaft=pin, v_dc=s["v"], i_dc=s["i"], p_copper=s["p_cu"], p_diode=s["p_diode"], p_eddy=pe, p_bearing=pb, p_windage=pw, efficiency=s["p_dc"] / pin, T_coil=Tc, T_magnet=Tm)

# ---------------- dynamics with constant water: linear torque line of an impulse turbine
def fr(w): return (TB(0) + (float(p_eddy(w * 30 / math.pi)) + float(p_wind(w * 30 / math.pi))) / max(w, .5)) if w > 1e-3 else 0.
GR = np.linspace(20, 1850, 90)
def torque_of(current):
    """Braking torque against speed for a DC side that draws current(v) at the voltage v."""
    T = []
    for r in GR:
        v0 = v_oc(r); vs = np.linspace(.02 * max(v0, .1), max(v0, .1), 240); g = gen_at_v(r, vs); d = g["i"] - np.array([current(v) for v in vs]); k = np.flatnonzero(d > 0)          # last voltage at which the generator gives more than the load takes
        T.append(float((g["p_dc"] + g["p_cu"] + g["p_diode"])[k[-1]] / W(r)) if v0 > 0 and k.size else 0.)
    return lambda w: float(np.interp(w * 30 / math.pi, GR, T, left=0.))
def sim(tend, src, load, w0=0., dt=.01):                                          # time steps are far below the mechanical time constant of seconds
    n = int(tend / dt); t = np.arange(n) * dt; w = np.zeros(n); x = w0
    for k in range(n): w[k] = x; x = max(0., x + dt * (src(t[k], x) - load(t[k], x) - (fr(x) if x > 0 else 0.)) / JR)
    return t, w * 30 / math.pi
def dynamics(rpm, p_shaft, v_dc, rpm_free):
    """Working point of the site: speed, shaft power, DC voltage held by the Anker, speed without load at the same water."""
    w0, wf = float(W(rpm)), float(W(rpm_free)); water = lambda x: p_shaft / w0 * (1 - x / wf) / (1 - w0 / wf); anker = torque_of(lambda v: 1e3 if v > v_dc else 0.); trip = torque_of(lambda v: max(0., v - 1.5) / 1.0); at = lambda t, r, s: float(r[np.searchsorted(t, s)])
    o = dict(model="constant water, the Anker holds the DC voltage of the working point; thyristor 1.5 V, trip resistor 1 ohm; J = %.4f kg m2" % JR); first = lambda t, c: float(t[np.argmax(c)]) if c.any() else None
    t, r = sim(40, lambda t, x: water(x), lambda t, x: anker(x)); o["start"] = dict(seconds_to_95pct_of_working_speed=first(t, r > .95 * r[-1]), working_rpm=float(r[-1])); wk = W(r[-1])
    t, r = sim(60, lambda t, x: water(x), lambda t, x: 0., w0=float(wk)); o["load_lost_water_on"] = dict(rpm_after_1s=at(t, r, 1), rpm_after_5s=at(t, r, 5), rpm_after_20s=at(t, r, 20), rpm_final=float(r[-1]), dc_V_final_magnets_25C=float(v_oc(r[-1], 25.)))
    t, r = sim(200, lambda t, x: 0., lambda t, x: anker(x), w0=float(wk)); o["water_shut_with_load"] = dict(seconds_until_the_voltage_is_too_low=first(t, v_oc(r) < v_dc), seconds_to_standstill=first(t, r < 5))
    t, r = sim(200, lambda t, x: 0., lambda t, x: 0., w0=W(rpm_free)); o["water_shut_from_free_running"] = dict(seconds_to_standstill=first(t, r < 5))
    t, r = sim(60, lambda t, x: water(x), lambda t, x: trip(x), w0=wf); q = gen_at_v(r[-1], np.linspace(.5, v_oc(r[-1]), 400)); k = int(np.argmin(np.abs(q["i"] - (q["v"] - 1.5)))); o["trip_with_water_on"] = dict(peak_torque_Nm=max(trip(x) for x in np.linspace(10, wf, 200)), rpm_final=float(r[-1]), dc_V_final=float(q["v"][k]), resistor_W=float(q["i"][k] ** 2))
    Rb = R_T(60) * VAR["r"]; Lq = LS * VAR["k"] ** 2; short = lambda x: 1.5 * (KE * VAR["k"] * x) ** 2 * Rb / (Rb ** 2 + (pp * x * Lq) ** 2) / max(x, 1e-6); xs = np.linspace(1, float(W(P["limits"]["max_runaway_rpm"])), 600); T = [short(x) for x in xs]
    o["dead_short_of_the_winding"] = dict(peak_torque_Nm=max(T), at_rpm=float(xs[int(np.argmax(T))] * 30 / math.pi), phase_A_rms_at_runaway=float(KE * VAR["k"] * xs[-1] / math.sqrt(Rb ** 2 + (pp * xs[-1] * Lq) ** 2) / math.sqrt(2)), note="load case for the stator clamp, 04-Calculations/assembly_checks.py")
    return o

def main():
    main_w = P["stator"]["main_winding"]; use_winding(main_w); SM = J("05-Simulations/stream_map.json"); ops = SM["operating"]; out = dict(evidence="[SIM]", winding=main_w, notes="Bearing drag, film coefficients, diode voltage and runner inertia are ESTIMATES. Working points from stream_map.json: %.0f m static drop, %.1f m net head." % (SM["static_drop_m"], SM["net_head_m"]))
    out["load_table"] = [steady(o["rpm"], o["dc_w"]) for o in ops]; top = ops[-1]
    out["coil_C_at_35C_air_100W"] = {f"cooling x {k}": steady(top["rpm"], top["dc_w"], 35., k)["T_coil"] for k in (.6, 1., 1.5)}
    b = out["load_table"][-1]; out["dynamics"] = dynamics(top["rpm"], b["p_shaft"], b["v_dc"], P["hydro"]["runaway_rpm"] * math.sqrt(SM["net_head_m"] / P["hydro"]["net_head_m"]))
    clean = lambda o: {k: clean(v) for k, v in o.items()} if isinstance(o, dict) else [clean(x) for x in o] if isinstance(o, (list, tuple)) else float(f"{o:.5g}") if isinstance(o, (float, np.floating)) else o
    json.dump(clean(out), open(os.path.join(HERE, "system_sim.json"), "w"), indent=1); print(json.dumps(clean(out), indent=1))
if __name__ == "__main__": main()
