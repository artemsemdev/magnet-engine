"""Hypothesis: the magnet generator with a wind rotor charges the Anker battery. Measured hourly wind of 5 stations, 20 years.   [SIM]"""
import json, math, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "weather"); Z = np.load(A + "/stations.npz"); I = json.load(open(A + "/stations.json")); out = {}
CP, ETA, CUT = .30, .78, 3.0      # small rotor ESTIMATE; generator, rectifier, tracker ESTIMATE; start wind speed
def factor(z, z0, hub=10.): u60 = math.log(60 / .05) / math.log(z / .05); return u60 * math.log(hub / z0) / math.log(60 / z0)      # station on open land -> 60 m -> hub height above local roughness
for site, z0 in (("open field, 10 m mast", .05), ("village garden, 10 m mast", .5)):
    for d, pmax in ((1.5, 60.), (2.5, 200.)):
        r = {}
        for s, i in I.items():
            if s + "_wind" not in Z.files: continue
            u = Z[s + "_wind"].astype(float); u = u[~np.isnan(u)] * factor(float(i["wind_heights"][-1][0]), z0); p = np.where(u < CUT, 0, np.minimum(.5 * 1.225 * math.pi / 4 * d * d * u ** 3 * CP * ETA, pmax)); r[s] = (round(float(u.mean()), 1), round(float(p.mean()) * 8.766))
        out[f"{site}, rotor {d} m, at most {pmax:.0f} W"] = r; print(site, d, "m:", {k: f"{a} m/s {b} kWh/a DC" for k, (a, b) in r.items()})
json.dump(out, open(os.path.join(H, "anker_wind.json"), "w"), indent=1)
