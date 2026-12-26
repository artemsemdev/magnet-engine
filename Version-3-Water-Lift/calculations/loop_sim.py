"""Closed water loop: extra solar modules pump water into a tank at 11 m, it falls through the magnet generator of version 1 and charges the Anker.
Compared with the same extra modules connected straight to the Anker. Hour by hour, 20 years, 14 station records.   [SIM]
House and battery model of versions 1 and 2. Writes loop_sim.json, about 40 s."""
import json, os, sys
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); R = H + "/../.."; sys.dont_write_bytecode = True
sys.path[:0] = [R + "/Version-2-Wind/calculations", R + "/Magnetic-Generator/05-Simulations"]
import wind_house as W; os.chdir(H); A = W.A; N = A.N
G, DROP, Q = 9.81, 11., 2.2                        # m, L/s of the generator of version 1
LIFT = 11.5                                        # m the pump has to overcome: 11 m and 0.5 m of friction
PUMP = .50                                         # electricity to lifted water: Lorentz PS2-600, 49 % at 8 m3/h and 13 m (data sheet curve); no pump of this size found that is clearly better
REAL = dict(pump=PUMP, gen=100 / (Q * G * DROP), track=A.TRACK, own=5.)
IDEAL = dict(pump=1., gen=1., track=1., own=0.)    # no losses at all: the limit no machine can pass

@njit(cache=False)
def loop(pv, sun_need, vol, pump_wh_m3, gen_wh_m3, gens, night):
    """pv: W of the extra modules; vol: tank in m3; returns W into the Anker per hour, water moved, water-equivalent solar energy that found no room"""
    x, moved, lost = 0., 0., 0.; out = np.zeros(len(pv)); qmax = gens * 2.2 * 3.6
    for h in range(len(pv)):
        up = pv[h] / pump_wh_m3                    # m3 the pump could lift in this hour
        want = qmax if (not night or sun_need[h]) else 0.
        down = min(want, x + up); x2 = x + up - down
        if x2 > vol:                               # tank full: the generator helps, the rest of the sun is not used
            down2 = min(qmax, down + x2 - vol); x2 -= down2 - down; down = down2
            if x2 > vol: lost += (x2 - vol) * pump_wh_m3; up -= x2 - vol; x2 = vol
        x = x2; moved += up; out[h] = down * gen_wh_m3
    return out, moved, lost

def run(name, vol, gens=1, extra=4, p=REAL):
    pump_wh, gen_wh = G * LIFT * 1000 / 3600 / p["pump"], G * DROP * 1000 / 3600 * p["gen"]
    if p is IDEAL: pump_wh = G * DROP * 1000 / 3600
    best = None
    for night in (False, True):
        T, M, L = [], [], []
        for k, s in enumerate(A.S):
            base = np.minimum(440. * 4 * A.pv(35., 0.)[:N, k], W.DEV["pv"]); e = 440. * extra * A.pv(35., 0.)[:N, k]
            need = base < W.BASE * 3500.; g, moved, lost = loop(e, need, vol, pump_wh, gen_wh, gens, night); run_ = g > 0
            g = np.where(run_, np.maximum(g * p["track"] - p["own"] * gens, 0), 0); b = W.case(4, g, s); T.append(b[0].sum() - b[1]); M.append(moved / N * 8766); L.append(lost / N * 8.766)
        r = dict(name=name, tank_m3=vol, generators=gens, night_only=night, gain_kwh=round(float(np.mean(T) - BASE), 1), water_m3_a=round(float(np.mean(M))), unused_sun_kwh=round(float(np.mean(L))))
        if best is None or r["gain_kwh"] > best["gain_kwh"]: best = r
    return best

if __name__ == "__main__":
    Z0 = np.zeros(N); f = lambda q: q[0].sum() - q[1]
    BASE = float(np.mean([f(W.case(4, Z0, s)) for s in A.S])); EIGHT = float(np.mean([f(W.case(8, Z0, s)) for s in A.S]))
    dc = float(np.mean([440. * 4 * A.pv(35., 0.)[:N, k].mean() * 8.766 for k in range(len(A.S))])); print(f"house with 4 modules {BASE:.0f} kWh, with 8 modules {EIGHT:.0f} kWh: 4 more modules give {EIGHT - BASE:.0f} kWh; they make {dc:.0f} kWh of DC")
    out = [run(f"tank {v:g} m3", v) for v in (.5, 1., 5., 10., 50., 200.)] + [run("tank 1 m3, 4 generators", 1., 4), run("tank 10 m3, 4 generators", 10., 4), run("tank 200 m3, 4 generators", 200., 4)]
    out += [run("no losses at all, tank 1 m3, 4 generators", 1., 4, p=IDEAL), run("no losses at all, tank 200 m3, 4 generators", 200., 4, p=IDEAL)]
    for r in out: print(f"{r['name']:46s} house gains {r['gain_kwh']:6.0f} kWh a year, {100 * r['gain_kwh'] / (EIGHT - BASE):4.0f} % of the direct way; water {r['water_m3_a']:7,d} m3; night only {r['night_only']}")
    # grid electricity at cheap hours, 2024 to 2026
    Zp = np.load(R + "/Magnetic-Generator/05-Simulations/weather/day_ahead_2024_2026.npz"); d = np.concatenate([Zp[k].ravel()[:Zp[k].size // 24 * 24] for k in sorted(Zp.files)]).reshape(-1, 24) / 1000.      # EUR/kWh
    eta = PUMP * DROP / LIFT * REAL["gen"]; rows = {}
    for nm, retail in (("bare exchange price", d), ("what a house pays", .188 + 1.19 * d)):
        win = np.sort(retail[~np.isnan(retail).any(1)], 1); gain = np.maximum(win[:, -4:].mean(1) * eta - win[:, :4].mean(1), 0); rows[nm] = dict(days_with_gain_pct=round(100 * float(np.mean(gain > 0)), 1), gain_eur_per_kwh_pumped=round(float(np.nanmean(gain)), 4))
    print("mains pump in the 4 cheapest hours, generator in the 4 most expensive hours, efficiency there and back", round(eta, 3), rows)
    json.dump(dict(evidence="[SIM] hour by hour, 20 years, 14 station records", base_kwh=round(BASE), four_more_modules_kwh=round(EIGHT - BASE), modules_dc_kwh=round(dc), pump=PUMP, lift_m=LIFT, generator=round(REAL["gen"], 3), there_and_back=round(eta, 3), cases=out, mains=rows, wh_per_m3=round(G * DROP * 1000 / 3600, 1), electric_wh_per_m3=round(100 / (Q * 3.6), 1)), open(H + "/loop_sim.json", "w"), indent=1)
