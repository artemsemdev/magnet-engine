"""Hypothesis: the Anker battery also charges from the mains in cheap hours (dynamic tariff).   [SIM]
Day-ahead prices of the German market (SMARD, Bundesnetzagentur, CC BY 4.0), hourly, 2024 to 2026. Best possible schedule for each window of 36 h, only prices known at noon of the day before are used. Solar from station records of other years at the same calendar date."""
import json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
HERE = os.path.dirname(os.path.abspath(__file__)); D = np.load(os.path.join(HERE, "weather/day_ahead_2024_2026.npz")); FIX, VAT = .188, 1.19      # EUR/kWh: grid fee, taxes, margin with VAT, ESTIMATE: brings the 2025 mean to about 0.29-0.30
def year(a):
    """One year, one case: linear program per day with 24 h horizon plus 12 h look-ahead. a = year, solar W array (8760), kWh a year, cap, pch, pac, tariff."""
    y, pv, kwh, cap, pch, pac, dyn = a; from anker_house import DAY as W, ETA_B, RES
    spot = D[str(y)][:8760] / 1000; p = FIX + VAT * spot if dyn else np.full(8760, a_fix); t = np.arange(8760); L = W[(t + 1) % 24] * (1 + .15 * np.cos(2 * np.pi * (t / 24 - 15) / 365.25)) / 8.766 * kwh; e = .5 * cap; buy = 0.; cost = 0.; base = float((L * p).sum() / 1000); grid_in = 0.
    for d in range(365):
        h0 = d * 24; H = min(36, 8760 - h0); l, g, q = np.minimum(L[h0:h0 + H], pac), pv[h0:h0 + H], p[h0:h0 + H]
        # x = [ch_pv, ch_grid(AC), dis(AC from battery), soc]; direct = min(pv use) treated as AC: u
        n = H; c = np.r_[np.zeros(n), q, -q, -q, np.zeros(n)] / 1000; c[5 * n - 1] = -.24 / 1000 * .85
        A = lil_matrix((n, 5 * n)); b = np.zeros(n)
        for i in range(n):
            A[i, 4 * n + i] = 1
            if i: A[i, 4 * n + i - 1] = -1
            A[i, i] = -ETA_B; A[i, n + i] = -ETA_B * .91; A[i, 2 * n + i] = 1.10 / ETA_B; b[i] = e if i == 0 else 0.
        Au = lil_matrix((3 * n, 5 * n)); bu = np.zeros(3 * n)
        for i in range(n):
            Au[i, i] = 1; Au[i, 3 * n + i] = 1.10; bu[i] = g[i]                 # solar: into battery or straight to the house
            Au[n + i, 2 * n + i] = 1; Au[n + i, 3 * n + i] = 1; bu[n + i] = l[i]    # not more than the house takes
            Au[2 * n + i, i] = 1; Au[2 * n + i, n + i] = .91; bu[2 * n + i] = pch
        r = linprog(c, A_ub=Au.tocsr(), b_ub=bu, A_eq=A.tocsr(), b_eq=b, bounds=[(0, None)] * n + [(0, 1200. if dyn else 0.)] * n + [(0, None)] * (2 * n) + [(RES * cap, cap)] * n, method="highs"); x = r.x; k = min(24, n)
        save = float((q[:k] * (x[2 * n:2 * n + k] + x[3 * n:3 * n + k] - x[n:n + k])).sum() / 1000); cost += save; grid_in += float(x[n:n + k].sum() / 1000); e = float(np.clip(x[4 * n + k - 1], RES * cap, cap))
    return dict(year=y, base_cost=base, saved=cost, charged_from_mains_kwh=grid_in)
a_fix = .33
if __name__ == "__main__":
    from anker_house import pv, S
    src = pv(35., 0.); jobs, names = [], []
    for nm, w, cap, pch in (("no modules, Solarbank 3", 0, 2688., 1800.), ("4 modules, Solarbank 3", 1760, 2688., 1800.), ("4 modules, Solarbank 4", 1760, 5024., 2500.)):
        for dyn in (False, True):
            if w == 0 and not dyn: continue
            for y in (2024, 2025, 2026):
                for st in ((2, 6) if w else (2,)): jobs.append((y, w * src[(8766 * (y - 2010)):(8766 * (y - 2010)) + 8760, st] if w else np.zeros(8760), 3500, cap, pch, 800., dyn)); names.append((nm, dyn))
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(year, jobs))
    out = {}
    for (nm, dyn), r in zip(names, R): out.setdefault(nm + (" + dynamic tariff" if dyn else " + fixed 0.33"), []).append(r)
    T = {k: dict(bill_without_system=round(np.mean([x["base_cost"] for x in v])), saved=round(np.mean([x["saved"] for x in v])), bill=round(np.mean([x["base_cost"] - x["saved"] for x in v])), charged_from_mains_kwh=round(np.mean([x["charged_from_mains_kwh"] for x in v]))) for k, v in out.items()}
    for k, v in T.items(): print(k, v)
    json.dump(dict(cases=T, mean_spot={y: round(float(D[str(y)].mean()), 1) for y in (2024, 2025, 2026)}, fixed_part=FIX, vat=VAT), open(os.path.join(HERE, "anker_tariff.json"), "w"), indent=1)
