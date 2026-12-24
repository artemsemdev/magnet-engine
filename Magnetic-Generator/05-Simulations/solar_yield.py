"""Solar yield on measured radiation (German weather service, DWD, CC BY 4.0).   [SIM]
weather/stations.npz: hourly global and diffuse radiation, daily temperature and snow, hourly wind; 8 stations, 14 records of 20 years."""
import json, os
import numpy as np
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weather"); Z = np.load(W + "/stations.npz"); I = json.load(open(W + "/stations.json"))

def fill(x):
    """Missing hours. More than 3 days in a row with more than 2 hours missing: the same calendar days of the nearest year of this station that has data (a straight line would carry winter light through whole summers). Short gaps: straight line between the same hour of the nearest measured days."""
    d = x.astype(float).copy().reshape(-1, 24); miss = np.isnan(d).sum(1) > 2; n = len(d); run_ = np.flatnonzero(np.diff(np.r_[0, miss.astype(int), 0])).reshape(-1, 2)
    for a, b in run_:
        if b - a <= 3: continue
        for i in range(a, b):
            j = next((j for k in range(1, 20) for j in (i + round(k * 365.25), i - round(k * 365.25)) if 0 <= j < n and not miss[j]), None)
            if j is not None: d[i] = d[j]
    for h in range(24):
        m = np.isnan(d[:, h])
        if m.any(): d[m, h] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), d[~m, h]) if (~m).any() else 0.
    return d.ravel()

def erbs(g, cz):
    """Diffuse part from the clearness index (Erbs 1982), only where the station has no diffuse measurement."""
    k = np.clip(g / np.maximum(1361 * cz, 25), 0, 1); return g * np.where(k <= .22, 1 - .09 * k, np.where(k <= .8, .9511 - .1604 * k + 4.388 * k ** 2 - 16.638 * k ** 3 + 12.336 * k ** 4, .165))

def station(s, tilt=70., az=0., horizon=0.):
    """Battery power per kWp, W, and the daily snow cover."""
    i = I[s]; n = Z[s + "_ghi"].size; t = np.datetime64(f"{i['years'][0]}-01-01T00:30") + np.arange(n) * np.timedelta64(60, "m") + Z[s + "_off"].astype(int) * np.timedelta64(1, "m"); doy = (t - t.astype("datetime64[Y]")) / np.timedelta64(1, "D"); hr = (t - t.astype("datetime64[D]")) / np.timedelta64(1, "m")
    g = 2 * np.pi * doy / 365.25; dec = .006918 - .399912 * np.cos(g) + .070257 * np.sin(g) - .006758 * np.cos(2 * g) + .000907 * np.sin(2 * g); eot = 229.18 * (.000075 + .001868 * np.cos(g) - .032077 * np.sin(g) - .014615 * np.cos(2 * g) - .040849 * np.sin(2 * g))
    la, b, a = np.radians(i["lat"]), np.radians(tilt), np.radians(az); num = den = 0.
    for q in (-25, -15, -5, 5, 15, 25):                                              # hour means from six instants
        ha = np.radians((hr + q + eot + 4 * i["lon"]) / 4 - 180); sz = np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.cos(ha); x, y = np.cos(dec) * np.sin(ha), np.cos(dec) * np.cos(ha) * np.sin(la) - np.sin(dec) * np.cos(la); up = sz > max(np.sin(np.radians(horizon)), 1e-3); den = den + np.clip(sz, 0, None) / 6; num = num + np.where(up, np.clip(sz * np.cos(b) + np.sin(b) * (y * np.cos(a) + x * np.sin(a)), 0, None), 0) / 6
    G, D = fill(Z[s + "_ghi"]), Z[s + "_dhi"].astype(float); D = np.where(np.isnan(D), erbs(G, den), D); D = np.minimum(D, G); beam = np.minimum((G - D) * np.minimum(np.where(den > .03, num / np.maximum(den, .03), 0), 12), 1000)
    E = beam + D * (1 + np.cos(b)) / 2 * (1 - .5 * np.sin(np.radians(horizon))) + G * .2 * (1 - np.cos(b)) / 2; Td = Z[s + "_tday"].astype(float); Td = np.where(np.isnan(Td), 10 - 9 * np.cos(2 * np.pi * (np.arange(Td.size) % 365.25 - 15) / 365.25), Td); Tc = np.repeat(Td, 24) + .028 * E
    P = E * np.clip(1 + .04 * np.log(np.maximum(E, 1) / 1000), .7, 1) * (1 - .0035 * (Tc - 25)) * .88 * .95; sn = np.nan_to_num(Z[s + "_snow"].astype(float)); fresh = np.r_[False, np.diff(sn) >= 2]; return P, np.repeat(fresh, 24)      # at 60-70 degrees fresh snow of 2 cm or more covers the modules for that day
