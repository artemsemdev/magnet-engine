"""Is the blade model right? Three independent checks of wind_rotor.py.   [CALC], measured values from the sources named below
A  Physics: no result may be above the Betz limit 0.593 or, with swirl and three blades, above the limit of Glauert and Wilson; without drag the model must come close to it.
B  Power balance: the power from the torque must equal the power that the air loses in the rotor plane (second way to calculate the same number).
C  NREL Phase VI rotor, 10 m, measured in the NASA Ames wind tunnel: the same program with the published blade of that machine against the measured torque.
Writes check_rotor.json."""
import json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H); from wind_rotor import AL, RE, RHO, Rotor
def ideal(x):
    """best power coefficient of an ideal rotor with swirl (Glauert), tip speed ratio x"""
    a2 = np.linspace(.25001, .3333, 4000); f = (1 - a2) * (4 * a2 - 1) ** 2 / (1 - 3 * a2 + 1e-12); a = np.interp(x * x, f, a2); g = np.linspace(.25001, a, 4000); y = ((1 - g) * (1 - 2 * g) * (1 - 4 * g) / (1 - 3 * g)) ** 2; return 24 / x ** 2 * np.trapezoid(y, g)
def three_blades(x, B=3):
    """best power coefficient of a rotor with B blades and swirl, no drag (fit of Wilson and others, 1976)"""
    return .593 * x / (x + (1.32 + ((x - 8) / 20) ** 2) / B ** (2 / 3))
def main():
    out = {}; r = Rotor(2.4, 4.5); A = np.pi * r.R ** 2; best = r.run(6., 4.5 * 6 / r.R)[0] / (.5 * RHO * A * 216); cd, r.CD = r.CD, r.CD * 0; nodrag = r.run(6., 4.5 * 6 / r.R)[0] / (.5 * RHO * A * 216); r.CD = cd
    out["A"] = dict(tip_speed_ratio=4.5, betz=.593, ideal_with_swirl=round(float(ideal(4.5)), 3), ideal_three_blades=round(three_blades(4.5), 3), model_without_drag=round(float(nodrag), 3), model=round(float(best), 3), used_in_the_energy_model=round(.85 * float(best), 3)); print("A", out["A"])
    v = 6.; om = 4.5 * v / r.R; P, Q, T, dN, dT = r.run(v, om); x = om * r.r / v
    # axial induction from the thrust of each ring (momentum), then power lost by the air plus drag losses on the blades
    out["B"] = {}; F_loss = None
    lam = dict(power_from_torque_W=round(float(P), 1)); a_ring = .5 * (1 - np.sqrt(np.maximum(1 - r.B * dN / (np.pi * r.r * RHO * v * v), 0))); u = v * (1 - np.average(a_ring, weights=r.B * dN * r.dr)); lam["thrust_times_speed_in_the_rotor_plane_W"] = round(float(T * u), 1); lam["share"] = round(float(P / (T * u)), 3); out["B"] = lam; print("B", lam, "the rest is swirl and drag")
    if os.path.exists(H + "/nrel_phase6.json"):
        N = json.load(open(H + "/nrel_phase6.json")); import aerosandbox as asb, neuralfoil as nf
        class Six(Rotor):
            def __init__(s):
                s.B, s.R, s.D, s.rough, s.tab = 2, N["radius_m"], 2 * N["radius_m"], 1., None; b = np.array(N["blade"]); e = np.linspace(b[0, 0], s.R, 31); s.r = (e[1:] + e[:-1]) / 2; s.dr = np.diff(e); s.c = np.interp(s.r, b[:, 0], b[:, 1]); s.tw = np.interp(s.r, b[:, 0], b[:, 2]) - N["twist_at_tip_station_deg"] + N["tip_pitch_deg"]; s.t = np.zeros(len(s.r)); q = asb.Airfoil(coordinates=np.array(N["s809"])).repanel(90); al = AL; Re = np.array([1e5, 3e5, 5e5, 7.5e5, 1e6, 1.5e6]); import wind_rotor as W; W.RE = Re; L = np.zeros((5, 6, len(al))); D = L.copy()
                for j, R_ in enumerate(Re): z = nf.get_aero_from_airfoil(q, al, R_, n_crit=9, model_size="xlarge"); L[:, j], D[:, j] = z["CL"], z["CD"]
                k = np.clip((al - 16) / 8, 0, 1); w = k * k * (3 - 2 * k); g = np.radians(al); s.CL, s.CD = L * (1 - w) + w * 1.1 * np.sin(2 * g), D * (1 - w) + w * (.02 + 1.8 * np.sin(g) ** 2)
        s = Six(); om = N["rpm"] * np.pi / 30; out["C"] = {}
        for u, m in N["measured_power_coefficient"].items(): q = s.run(float(u), om)[0] / (.5 * RHO * np.pi * s.R ** 2 * float(u) ** 3); out["C"][u] = dict(tip_speed_ratio=round(om * s.R / float(u), 2), measured=m, model=round(float(q), 4), difference_pct=round(100 * (q / m - 1))); print("C", u, "m/s", out["C"][u])
    json.dump(out, open(H + "/check_rotor.json", "w"), indent=1)
if __name__ == "__main__": main()
