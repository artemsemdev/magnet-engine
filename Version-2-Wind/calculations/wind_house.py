"""Wind generator, solar modules and the Anker battery supply a house. Hour by hour, 20 years, measured wind and sun of the same station at the same hour.   [SIM]
Same battery and house model as version 1 (Magnetic-Generator/05-Simulations/anker_house.py); the check at the end repeats two results of version 1. Writes wind_house.json, about 20 s."""
import json, os, sys
import numpy as np
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); V1 = H + "/../../Magnetic-Generator/05-Simulations"; sys.dont_write_bytecode = True; sys.path[:0] = [H, V1]; os.chdir(V1); import anker_house as A; os.chdir(H)
C = json.load(open(H + "/power_curve.json"))["curve"]; CV, CW = np.array([c["wind"] for c in C]), np.array([c["dc_W"] for c in C]); N = A.N
BUF, CONV, CMAX, OWN, UP = .97, .88, 280., 5., .95                                                   # buffer battery, isolated converter and its limit in W, own use of controller, brake relay and converter in W, share of the time it runs: all ESTIMATE
PLACES = {"open field": .03, "farm with hedges": .10, "village": .40}; HUB = 8.5                      # roughness length in m, usual table values
ST = [s for s in A.S if s + "_wind" in A.Z.files]
def wind(s, z0, hub=HUB):
    """measured wind of the station (open land, 0.05 m) carried to 60 m and down to the hub over the ground of the place"""
    z = float(A.I[s]["wind_heights"][-1][0]); u = A.Z[s + "_wind"][:N].astype(float); f = np.log(60 / .05) / np.log(z / .05) * np.log(hub / z0) / np.log(60 / z0); return u * f
def dc(u, scale=1.):
    p = np.interp(np.nan_to_num(u, nan=0.), CV, CW) * scale * BUF; p[np.isnan(u)] = np.nan; m = np.nanmean(p); p = np.where(np.isnan(p), m, p); return np.minimum(p, CMAX / CONV) * CONV * UP - OWN
@njit(cache=False)
def house(pv, g, base, mon, kwh, pac, cap, pch, idle, lo, ainv, pon, eb):
    e = .5 * cap; out_m = np.zeros(12); own = exp = low = 0.
    for h in range(len(pv)):
        L = base[h] * kwh; ac = min(L, pac); d = pv[h] + g[h]; s = d - ainv * ac - pon; ch = min(min(max(s, 0.), pch), (cap - e) / eb); av = max(e - lo, 0.) * eb; dis = min(max(-s, 0.), av); o = ac if s >= 0 else max(d + dis - pon, 0.) / ainv
        if o < 5.: ch = min(max(d - idle, 0.), (cap - e) / eb); dis = 0.; own += max(idle - d, 0.); o = 0.
        else: exp += min(max((max(s, 0.) - ch) / ainv, 0.), pac - o)
        e += ch * eb - dis / eb; out_m[mon[h]] += o; low += e <= lo + .01 * cap
    return out_m, own, exp, low
t = np.arange(N); doy = (t / 24) % 365.25; BASE = A.DAY[(t + 1) % 24] * (1 + .15 * np.cos(2 * np.pi * (doy - 15) / 365.25)) / 8.766; MON = np.minimum((doy / 30.4375).astype(int), 11); DEV = A.DEV["SB4"]
def case(modules, g, s, res=A.RES):
    p = np.minimum(440. * modules * A.pv(35., 0.)[:N, A.S.index(s)], DEV["pv"]) if modules else np.zeros(N); m, own, exp, low = house(p, g, BASE, MON, 3500., 800., DEV["cap"], DEV["pch"], DEV["idle"], res * DEV["cap"], A.A_INV, A.P_ON, A.ETA_B); y = N / 8766; k = m * A.PEAKS / y / 1000; return k, own / y / 1000, exp / y / 1000, low / N
if __name__ == "__main__":
    R = {}; Z0 = np.zeros(N); sun = {s: case(4, Z0, s) for s in ST}
    print("place, station               m/s   at buffer  to Anker | wind alone  4 modules  together   gain   Dec gain")
    for pl, z0 in PLACES.items():
        for s in ST:
            u = wind(s, z0); g = dc(u); raw = np.nanmean(np.interp(u, CV, CW)[~np.isnan(u)]) * 8.766; w, b = case(0, g, s), case(4, g, s); f = lambda q: q[0].sum() - q[1]; r = dict(mean_wind=round(float(np.nanmean(u)), 2), at_buffer_kwh=round(raw), to_anker_kwh=round(g.mean() * 8.766), wind_alone=round(f(w)), sun_alone=round(f(sun[s])), together=round(f(b)), wind_adds=round(f(b) - f(sun[s])), december_adds=round(float(b[0][11] - sun[s][0][11])), monthly_sun=[round(float(x)) for x in sun[s][0]], monthly_together=[round(float(x)) for x in b[0]])
            R[f"{pl}|{s}"] = r; print(f"{pl:18s}{s:14s}{r['mean_wind']:5.1f}{raw:9.0f}{r['to_anker_kwh']:10d}  |{r['wind_alone']:8d}{r['sun_alone']:11d}{r['together']:11d}{r['wind_adds']:8d}{r['december_adds']:9d}")
    chk = [round(float(np.mean([(lambda q: q[0].sum() - q[1])(case(4, Z0, s)) for s in A.S]))), round(float(np.mean([(lambda q: q[0].sum() - q[1])(case(4, (100 * A.TRACK - A.AUX) * A.on_times()[:, A.S.index(s)], s)) for s in A.S])))]; print("check against version 1 (1,297 and 1,803):", chk)
    mean = {pl: {k: round(float(np.mean([R[f"{pl}|{s}"][k] for s in ST]))) for k in ("at_buffer_kwh", "wind_alone", "wind_adds", "together", "december_adds")} for pl in PLACES}; print(mean)
    by = {}                                                                              # the same five stations, wind scaled to a given yearly mean: what counts is the mean wind at hub height
    for want in (3., 3.5, 4., 4.5, 5., 5.5, 6.):
        q = []
        for s in ST: u = wind(s, .03); u = u * want / np.nanmean(u); b = case(4, dc(u), s); q.append((np.nanmean(np.interp(u, CV, CW)[~np.isnan(u)]) * 8.766, b[0].sum() - b[1] - (sun[s][0].sum() - sun[s][1])))
        by[str(want)] = dict(at_buffer_kwh=round(float(np.mean([x[0] for x in q]))), wind_adds=round(float(np.mean([x[1] for x in q])))); print(f"mean wind {want} m/s: at the buffer {by[str(want)]['at_buffer_kwh']} kWh, the house gains {by[str(want)]['wind_adds']} kWh a year")
    masts = {str(h): round(float(np.mean([(lambda b: b[0].sum() - b[1])(case(4, dc(wind(s, .03, h)), s)) - (sun[s][0].sum() - sun[s][1]) for s in ST]))) for h in (6.5, 8.5, 11., 13.5)}; print("open field, hub height in m -> gain", masts)
    json.dump(dict(evidence="[SIM] hour by hour, 20 years, 5 stations", hub_m=HUB, assumptions=dict(buffer=BUF, converter=CONV, converter_limit_W=CMAX, own_use_W=OWN, running_share=UP), places=R, mean=mean, by_mean_wind=by, by_hub_height=masts, check_version_1=chk), open(H + "/wind_house.json", "w"), indent=1)
