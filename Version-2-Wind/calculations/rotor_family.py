"""Which rotor is best for this machine? Slow and wide against fast and slender, 2.4 m diameter, the same generator size, the same wind.   [CALC], [SIM] for the yearly energy
For every design the winding is chosen anew, so that each rotor gets its best generator. Also the upper limit of physics for ANY shape at a given tip speed ratio (Betz, Glauert).
Noise: Lw = 50 log10(tip speed) + 10 log10(diameter) - 4 dB (rule of thumb of Hagg, ESTIMATE). Writes rotor_family.json and rotor_family.png, about 40 s."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H)
import wind_power as W; from wind_rotor import RHO, Rotor
from check_rotor import ideal
E0, R0 = W.D["ke_phase_peak_Vs_per_rad"], W.D["phase_resistance_20C_ohm"]
def weather(): import wind_house as WH; return [WH.wind(s, .03) for s in WH.ST]
def one(a):
    B, tsr, U = a; m = W.Machine(); m.r = Rotor(2.4, tsr, B=B, cmax=.19 if tsr >= 4 else .60, cmin=.05, cl=.95); m.tv, m.tx, m.cq, m.ct = m.r.table(X=np.concatenate([np.arange(.1, 2, .15), np.arange(2, 13.1, .25)])); cp = m.cq * m.tx; i = list(m.tv).index(6.); k = int(cp[i].argmax()); V = np.arange(0, 25.1, .5); best = None
    for cut in np.arange(.55, 1.76, .1):                                                               # charging starts at this share of the best speed for 4 m/s
        s = (28.4 / (1.654 * E0)) / (cut * m.tx[k] * 4 / m.r.R); m.ke, m.R = E0 * s, R0 * 1.196 * s * s; c = [m.steady(v) for v in V]; p = np.array([q["dc_W"] for q in c]); e = np.mean([np.nanmean(np.interp(u[~np.isnan(u)], V, p)) for u in U]) * 8.766
        if best is None or e > best[0]: best = (e, c)
    c8 = best[1][16]; tip = c8["rpm"] / 9.549 * 1.2; area = float(B * (m.r.c * m.r.dr).sum()); lw = 50 * np.log10(max(tip, 1)) + 10 * np.log10(2.4) - 4
    return dict(blades=B, tip_speed_ratio=tsr, best_cp=round(float(cp[i, k]), 3), physical_limit_cp=round(float(ideal(tsr)), 3), start_torque_Nm_at_3ms=round(float(m.cq[1, 0] * .5 * RHO * np.pi * 1.2 ** 3 * 9 * .85), 2), kWh_per_year=round(float(best[0])), rpm_at_8ms=round(c8["rpm"]), torque_at_8ms=round(c8["torque"], 1), coil_heat_W_at_8ms=round(c8["coil_W"]), tip_speed_at_8ms=round(tip, 1), noise_source_dBA=round(float(lw)), noise_30m_dBA=round(float(lw - 20 * np.log10(31) - 11 + 3)), blade_area_m2=round(area, 2), solidity=round(area / 4.52, 2), parked_force_N_at_45ms=round(float(.5 * RHO * 45 ** 2 * 1.3 * min(area, 4.52))))
if __name__ == "__main__":
    U = weather(); L = [(B, t, U) for B, t in ((3, 1.5), (6, 1.5), (3, 2.), (6, 2.), (5, 2.5), (3, 3.), (5, 3.), (3, 3.5), (5, 3.5), (3, 4.), (4, 4.), (3, 4.5), (3, 5.), (3, 6.), (2, 6.), (3, 7.))]
    with ProcessPoolExecutor(6) as X: R = list(X.map(one, L))
    print("blades TSR  best Cp  limit  start Nm  kWh/a  rpm8  Nm8  coil W  tip m/s  dB(A) 30 m  area m2  storm N")
    for r in R: print(f"{r['blades']:4d}{r['tip_speed_ratio']:6.1f}{r['best_cp']:8.3f}{r['physical_limit_cp']:8.3f}{r['start_torque_Nm_at_3ms']:9.2f}{r['kWh_per_year']:7d}{r['rpm_at_8ms']:6d}{r['torque_at_8ms']:6.1f}{r['coil_heat_W_at_8ms']:7d}{r['tip_speed_at_8ms']:8.1f}{r['noise_30m_dBA']:9d}{r['blade_area_m2']:11.2f}{r['parked_force_N_at_45ms']:9d}")
    json.dump(dict(evidence="[SIM] five stations, 20 years, open field, hub 8.5 m, at the buffer battery", limits={str(x): round(float(ideal(x)), 3) for x in (.5, 1., 1.5, 2., 3., 4., 4.5, 5., 6., 7.)}, designs=R), open(H + "/rotor_family.json", "w"), indent=1)
