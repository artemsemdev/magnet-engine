"""An Anker battery supplies the house; solar modules and magnet generators charge it. All hypotheses in one run.   [SIM]
Hour by hour, 20 years, 14 station records of the German weather service. All cases run together as columns of one array (about 15 s).
Loss model fitted to published test measurements: 91 % solar to socket (smartzone.de, Solarbank 3 Pro), 83.5 % solar-battery-socket at 800 W and 71.6 % at 150 W (energiemagazin.com), Solarbank 4 Pro 81.5 % mains-battery-mains and 16 W own use (energienerds.de)."""
import json, os, sys
import numpy as np
from solar_yield import station, I, Z
HERE = os.path.dirname(os.path.abspath(__file__)); S = list(I); N = 175000
A_INV, P_ON, ETA_B, RES = 1.06, 15., .93, .10                    # inverter DC = 1.06 x AC + 15 W; battery one way; reserve set in the app
TRACK, UPTIME, AUX = .92, .90, 5.                                 # AUX: W for the water valve and its controller, ESTIMATE; tracker on the generator: 88 % (fast) to 100 % (slow), anker_mppt.py; generator running time, ESTIMATE
PRICE, PRICE_LOW, PEAKS = .33, .28, .965                          # EUR/kWh saved: BDEW 2026 mean 37.0 ct without the base fee, ESTIMATE; cheap new contract, ESTIMATE; hourly means hide short peaks: minus 3.5 % (audit pass 4)
DAY = np.array([.55, .47, .43, .42, .44, .55, .82, 1.03, 1.08, 1.05, 1.03, 1.10, 1.22, 1.12, 1.00, .95, 1.00, 1.22, 1.50, 1.62, 1.52, 1.28, 1.00, .75]); DAY = DAY / DAY.mean()      # shape of a household day, ESTIMATE
DEV = {"SB3": dict(cap=2688., pch=1800., pv=3600., idle=9.5), "SB3+1": dict(cap=5376., pch=3600., pv=3600., idle=12.), "SB4": dict(cap=5024., pch=2500., pv=5000., idle=16.), "SB4+1": dict(cap=10048., pch=5000., pv=5000., idle=20.), "SB4+5": dict(cap=30144., pch=5000., pv=5000., idle=36.)}      # Solarbank 3 Pro or 4 Pro, + extra batteries; idle of the stacks ESTIMATE
_pv = {}
def pv(tilt, az):
    if (tilt, az) not in _pv:
        c = [np.where(f, 0, P) for P, f in (station(s, tilt=tilt, az=az) for s in S)]; k = min(map(len, c)); _pv[tilt, az] = np.stack([x[:k] for x in c], 1) / 1000.
    return _pv[tilt, az]

def on_times():
    """Generator stops, the same for all generators of a site: 10 % of the time in blocks of 3 days (low water, cleaning, repair) and every day with a mean air temperature below 0 degrees (intake shut, pipe empty)."""
    r = np.random.default_rng(0).random(N // 72 + 1) < UPTIME; run = np.repeat(r, 72)[:N, None]; frost = np.stack([np.repeat(np.nan_to_num(Z[s + "_tday"].astype(float), nan=5.) < 0, 24)[:N] for s in S], 1); return run & ~frost

def simulate(cases):
    m, K, ON = len(S), len(cases), on_times(); par = lambda f: np.repeat([float(f(c)) for c in cases], m); P, G = np.zeros((N, K * m)), np.zeros((N, K * m))
    for k, c in enumerate(cases):
        x = sum((w * pv(t, a)[:N] for w, t, a in c.get("arrays", [])), np.zeros((N, m))); P[:, k * m:k * m + m] = np.minimum(x, DEV[c["dev"]]["pv"])
        if c.get("gens"): G[:, k * m:k * m + m] = (c["gens"] * c["gen_w"] * TRACK - AUX) * ON
    cap, pch, idle = (par(lambda c, k=k: DEV[c["dev"]][k]) for k in ("cap", "pch", "idle")); pac, kwh = par(lambda c: c.get("pac", 800)), par(lambda c: c.get("kwh", 3500)); lo = par(lambda c: c.get("res", RES)) * cap; low = np.zeros(K * m)
    t = np.arange(N); doy = (t / 24) % 365.25; base = DAY[(t + 1) % 24] * (1 + .15 * np.cos(2 * np.pi * (doy - 15) / 365.25)) / 8.766; mon = np.minimum((doy / 30.4375).astype(int), 11)
    e = .5 * cap; H = np.zeros((12, K * m)); X, short, own, chg = (np.zeros(K * m) for _ in range(4)); flat = par(lambda c: c.get("flat_w", 0)); empty = np.zeros(K * m)
    for h in range(N):
        L = np.where(flat > 0, flat, base[h] * kwh); ac = np.minimum(L, pac); dc = P[h] + G[h]; s = dc - A_INV * ac - P_ON
        ch = np.minimum(np.clip(s, 0, pch), (cap - e) / ETA_B); av = np.maximum(e - lo, 0) * ETA_B; dis = np.minimum(np.clip(-s, 0, None), av); out = np.where(s >= 0, ac, np.maximum(dc + dis - P_ON, 0) / A_INV)
        rest = out < 5.; ch = np.where(rest, np.minimum(np.maximum(dc - idle, 0), (cap - e) / ETA_B), ch); dis = np.where(rest, 0, dis); out = np.where(rest, 0, out)
        e = e + ch * ETA_B - dis / ETA_B; H[mon[h]] += out; X += np.where(rest, 0, np.clip((np.maximum(s, 0) - ch) / A_INV, 0, pac - out)); short += out < .98 * L; low += e <= lo + .01 * cap; own += np.where(rest, np.maximum(idle - dc, 0), 0)
    y = N / 8766; R = []
    for k, c in enumerate(cases):
        q = slice(k * m, k * m + m); v = H[:, q] * (1. if c.get("flat_w") else PEAKS) / y / 1000; use = own[q].mean() / y / 1000; T = v.sum(0) - own[q] / y / 1000; kw = c["flat_w"] * 8.766 if c.get("flat_w") else c.get("kwh", 3500)
        R.append(dict(key=c["key"], name=c["name"], device=c["dev"], modules=c.get("n", 0), generators=c.get("gens", 0), generator_w=c.get("gen_w", 0) if c.get("gens") else 0, to_house_kwh=round(T.mean()), lowest=round(T.min()), highest=round(T.max()), share_pct=round(100 * T.mean() / kw), export_kwh=round(X[q].mean() / y / 1000), own_use_from_mains_kwh=round(use), january_kwh_day=round(float(v[0].mean() / 30.4), 1), july_kwh_day=round(float(v[6].mean() / 30.4), 1), december_kwh_day=round(float(v[11].mean() / 30.4), 1), hours_with_mains=round(short[q].mean() / y), hours_at_reserve_pct=round(100 * low[q].mean() / N), monthly_kwh=[round(float(z)) for z in v.mean(1)], saving_eur=round(T.mean() * PRICE), saving_low_eur=round(T.mean() * PRICE_LOW)))
    return R

def SO(n, tilt=35., az=0.): return dict(n=n, arrays=[(440. * n, tilt, az)])
def cases():
    C = [dict(key="sun_sb4", name="4 modules, Solarbank 4", dev="SB4", **SO(4)), dict(key="sun_sb3", name="4 modules, Solarbank 3", dev="SB3", **SO(4)), dict(key="sun_sb3_2", name="4 modules, Solarbank 3 and one more battery", dev="SB3+1", **SO(4)), dict(key="sun_sb4_2", name="4 modules, Solarbank 4 and one more battery", dev="SB4+1", **SO(4))]
    C += [dict(key=f"tilt_{int(t)}", name=f"4 modules, {int(t)} degrees", dev="SB4", **SO(4, t)) for t in (20., 50., 70., 90.)] + [dict(key="east_west", name="2 modules east, 2 west", dev="SB4", n=4, arrays=[(880., 35., -90.), (880., 35., 90.)]), dict(key="two_modules", name="2 modules", dev="SB4", **SO(2))]
    C += [dict(key=f"gen_{g}", name=f"1 generator, {g} W", dev="SB4", gens=1, gen_w=g) for g in (40, 70, 100)] + [dict(key=f"gens_{q}", name=f"{q} generators, 100 W each", dev="SB4", gens=q, gen_w=100) for q in (2, 3, 4)]
    C += [dict(key=f"sun_gen_{g}", name=f"4 modules + 1 generator, {g} W", dev="SB4", gens=1, gen_w=g, **SO(4)) for g in (40, 70, 100)] + [dict(key=f"sun_gens_{q}", name=f"4 modules + {q} generators, 100 W each", dev="SB4", gens=q, gen_w=100, **SO(4)) for q in (2, 3)]
    C += [dict(key=f"reserve_{int(100 * r)}", name=f"4 modules, {int(100 * r)} % reserve", dev="SB4", res=r, **SO(4)) for r in (.2, .3, .5)] + [dict(key="sun_gen_100_reserve_30", name="4 modules + 1 generator, 100 W, 30 % reserve", dev="SB4", res=.3, gens=1, gen_w=100, **SO(4))]
    C += [dict(key="big", name="11 modules, 2,500 W", dev="SB4", pac=2500, **SO(11)), dict(key="big_2", name="11 modules, 2 batteries, 2,500 W", dev="SB4+1", pac=2500, **SO(11)), dict(key="big_6", name="11 modules, 6 batteries, 2,500 W", dev="SB4+5", pac=2500, **SO(11))]
    C += [dict(key=f"house_{k}", name=f"4 modules, house {k:,} kWh", dev="SB4", kwh=k, **SO(4)) for k in (2500, 4500)]
    C += [dict(key=f"island_{w}_{n}", name=f"no mains, {w} W day and night, {n} modules, {d}", dev=d, flat_w=w, pac=2500, **SO(n, 70.)) for w, n, d in ((100, 4, "SB4"), (100, 11, "SB4+1"), (100, 11, "SB4+5"))] + [dict(key="island_100_g", name="no mains, 100 W day and night, 4 modules + 2 generators", dev="SB4", flat_w=100, pac=2500, gens=2, gen_w=100, **SO(4))]
    return C

def outage():
    h = lambda d, part: {str(w): round(DEV[d]["cap"] * part * ETA_B / (A_INV * w + P_ON), 1) for w in (40, 100, 200, 400, 800)}      # hours for a load in W
    return dict(SB3=h("SB3", .9), SB4=h("SB4", .9), SB4_reserve={str(r): h("SB4", r / 100 - .05) for r in (10, 20, 30, 50)})      # full battery; only the reserve left, down to 5 %, ESTIMATE

if __name__ == "__main__":
    R = simulate(cases())
    for r in R: print(f"{r['name']:60s} {r['to_house_kwh']:5d} kWh ({r['lowest']}-{r['highest']}) {r['share_pct']:3d} %  Dec {r['december_kwh_day']:4.1f} Jul {r['july_kwh_day']:4.1f}  export {r['export_kwh']:5d}  mains {r['hours_with_mains']:5d} h  {r['saving_eur']} EUR")
    o = outage(); print(o); json.dump(dict(cases={r["key"]: r for r in R}, outage_hours=o, house_kwh=3500, model=dict(inverter_factor=A_INV, inverter_on_w=P_ON, battery_one_way=ETA_B, reserve=RES, devices=DEV, tracker=TRACK, uptime=UPTIME, water_stop_w=AUX, frost_days_pct=round(100 * float(1 - on_times().mean() / UPTIME)), price=PRICE, price_low=PRICE_LOW, peaks=PEAKS, day_shape=[round(float(x), 3) for x in DAY])), open(os.path.join(HERE, "anker_house.json"), "w"), indent=1)
