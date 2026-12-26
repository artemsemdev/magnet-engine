"""Compares ram_sim.py with measured rams, without tuning anything to the results.   [CHECK]
Measured: W. M. Lansford, W. G. Dugan, An Analytical and Experimental Study of the Hydraulic Ram, University of Illinois Engineering Experiment Station Bulletin 326, 1941, tables 2 to 4 and constants of the example.
https://luk.staff.ugm.ac.id/bta/pdf/1941LansfordDugan-AnalyticalAndExperimentalStudyOfTheHydraulicRam.pdf
Writes check_ram.json, about 20 s."""
import json, math, os
import numpy as np
from ram_sim import ram
H_ = os.path.dirname(os.path.abspath(__file__)); FT, LB = .3048, .45359237
# head ft, wasted lb/min, pumped lb/min, Rankine efficiency %, cycle s
FOUR = dict(d=math.sqrt(.0884 * FT ** 2 * 4 / math.pi), L=55.5 * FT, wall=.0060, km=96 * FT / (2 * 9.81), H=9.0 * FT)
TWO = dict(d=math.sqrt(.0233 * FT ** 2 * 4 / math.pi), L=54.8 * FT, wall=.0039, km=817 * FT / (2 * 9.81), H=9.2 * FT)
SERIES = {
 "4 inch, valve shuts at 3.19 ft/s": (FOUR, 3.19, .117, [(23.5, 409, 146.2, 57.6, 1.25), (33.5, 438, 106.5, 66.1, 1.15), (43, 449, 81.3, 68.5, 1.105), (63, 452, 52, 69.1, 1.09), (83, 445, 37.9, 70, 1.095), (113, 412, 24.4, 68.3, 1.135), (150, 374, 15.1, 63.2, 1.175), (198, 322, 8.1, 52.9, 1.22)]),
 "4 inch, valve shuts at 2.25 ft/s": (FOUR, 2.25, .095, [(24, 267, 113.3, None, .945), (33.5, 291, 79, None, .86), (43, 296, 58.8, None, .835), (62.5, 290, 36.4, None, .825), (82.5, 267, 23.5, None, .845), (113, 250, 14.2, None, .9), (149, 220, 7.8, None, .945), (197, 187, 3.3, None, .99)]),
 "4 inch, valve shuts at 1.35 ft/s": (FOUR, 1.35, .080, [(24.5, 174, 72, 71.2, .675), (34.5, 184, 48.4, 74.6, .63), (44.5, 184, 34.5, 74.1, .61), (64, 160, 18.8, 71.9, .615), (85, 142, 11.1, 66, .645), (107, 126, 6.2, 53.7, .675), (127, 104, 2.9, 35.8, .695)]),
 "2 inch, valve shuts at 4.48 ft/s": (TWO, 4.48, .172, [(24.5, 176, 30.6, 28.9, 1.45), (34, 182.2, 25, 36.9, 1.44), (53, 185.2, 17.9, 46, 1.415), (83.5, 187.5, 12.2, 52.6, 1.385), (113.5, 185.2, 9.1, 55.7, 1.39), (149, 179.1, 6.5, 55.3, 1.43), (197, 172, 4.6, 54.5, 1.465)]),
 "2 inch, valve shuts at 2.93 ft/s": (TWO, 2.93, .172, [(29, 100, 22.4, 48.1, .92), (43.5, 105.5, 16.7, 60.8, .885), (63.5, 104.4, 11.5, 65, .885), (83.5, 102.1, 8.5, 67.2, .895), (113.5, 101.8, 6.2, 69.2, .9), (150, 87.7, 3.7, 65, .95), (197, 86.5, 2.6, 63, .945)]),
 "2 inch, valve shuts at 1.77 ft/s": (TWO, 1.77, .075, [(24.5, 54.6, 16.1, 48.7, .68), (34, 57.8, 12.3, 56.8, .65), (53, 58.3, 7.4, 60.3, .615), (73.5, 55.2, 5.2, 66.2, .615), (103.5, 50.4, 2.9, 58.8, .64), (139, 48.5, 2, 58.5, .66), (170, 44.9, 1.1, 45.5, .67)])}
if __name__ == "__main__":
    out = []; ALL = []
    for name, (g, v0, tc, rows) in SERIES.items():
        f = .02 if g is FOUR else .023; kw = 15.5 - 1.5 - f * g["L"] / g["d"]          # all losses together were measured: 15.5 velocity heads
        print(name)
        for h, Q, q, eff, cyc in rows:
            e_m = q * (h - g["H"] / FT) / (Q * g["H"] / FT); r = ram(g["L"], g["d"], g["H"], h * FT, v0 * FT, wall=g["wall"], f=f, k_waste=kw, km=g["km"], t_close=tc, t_open=tc)
            m = dict(series=name, head_m=round(h * FT, 1), ratio=round(h * FT / g["H"], 1), eff_measured=round(e_m, 3), eff_sim=round(r["eff_rankine"], 3), pumped_measured_l_s=round(q * LB / 60, 4), pumped_sim_l_s=round(r["delivered_l_s"], 4), wasted_measured_l_s=round(Q * LB / 60, 3), wasted_sim_l_s=round(r["waste_l_s"], 3), cycle_measured_s=cyc, cycle_sim_s=round(60 / r["beats_min"], 3) if r["beats_min"] else None); out.append(m)
            print(f"   head {m['head_m']:5.1f} m, {m['ratio']:4.1f} x supply: efficiency measured {e_m:.2f}  simulated {m['eff_sim']:.2f} | pumped {m['pumped_measured_l_s']:.3f} / {m['pumped_sim_l_s']:.3f} L/s | wasted {m['wasted_measured_l_s']:.2f} / {m['wasted_sim_l_s']:.2f} | cycle {cyc:.2f} / {m['cycle_sim_s']} s")
    use = [m for m in out if m["ratio"] <= 11]; r = np.array([m["eff_sim"] / m["eff_measured"] for m in use]); q = np.array([m["pumped_sim_l_s"] / m["pumped_measured_l_s"] for m in use])
    print(f"in the range of our use, delivery head up to 11 times the supply head, {len(use)} points: efficiency simulated / measured {r.mean():.2f} on average, {r.min():.2f} to {r.max():.2f}; pumped water {q.mean():.2f}, {q.min():.2f} to {q.max():.2f}")
    json.dump(dict(points=out, eff_ratio=[round(float(x), 2) for x in (r.mean(), r.min(), r.max())], pumped_ratio=[round(float(x), 2) for x in (q.mean(), q.min(), q.max())]), open(H_ + "/check_ram.json", "w"), indent=1)
