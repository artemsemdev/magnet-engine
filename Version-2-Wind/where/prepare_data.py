"""Turns the public raw data into the small files stations.npz, grid.npz and borders.json that where_in_germany.py reads. Needed only once, about 3 minutes after the download.
Use: prepare_data.py FOLDER. Missing raw files (about 850 MB) are downloaded into FOLDER first. Raw files are only read, never run.

Wind      Deutscher Wetterdienst (DWD), Climate Data Center, CC BY 4.0: hourly wind and strongest gust of every day at the stations, 1996 to 2025; wind map 200 m x 200 m of the years 1981 to 2000
Borders   (c) BKG 2026, dl-de/by-2-0, VG250 and VG2500; elevation (c) BKG 2026, dl-de/by-2-0, DGM200
Wind zone DIBt, "Zuordnung der Windzonen nach Verwaltungsgrenzen", June 2, 2022, copied by hand into zone() below"""
import io, json, os, re, struct, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np, pandas as pd
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None; H = os.path.dirname(os.path.abspath(__file__))
DWD = "https://opendata.dwd.de/climate_environment/CDC/"; HOUR = DWD + "observations_germany/climate/hourly/wind/historical/"; DAY = DWD + "observations_germany/climate/daily/kl/historical/"; GRID = DWD + "grids_germany/multi_annual/wind_parameters/resol_200x200/"; BKG = "https://daten.gdz.bkg.bund.de/produkte/"
FILES = {"vg250.zip": BKG + "vg/vg250_ebenen_1231/aktuell/vg250_12-31.utm32s.shape.ebenen.zip", "vg2500.zip": BKG + "vg/vg2500/aktuell/vg2500_12-31.utm32s.shape.zip", "dgm200.zip": BKG + "dgm/dgm200/aktuell/dgm200.utm32s.tiff.zip"} | {f: GRID + f for f in ("wind_wdat_geo_10m_BRD_200m.asc.zip", "wind_wdat_geo_60m_BRD_200m.asc.zip")}
X0, Y1, NX, NY = 280000, 6102000, 642, 867                                        # map of 1 km squares in UTM zone 32 (EPSG:25832), upper left corner

# ---- coordinates: latitude and longitude, UTM 32 and the older Gauss-Krueger grid of the wind map
GRS, BES = (6378137., 1 / 298.257222101), (6377397.155, 1 / 299.1528128)
def tm(lat, lon, a, f, k0, fe):
    n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64); al = [n / 2 - 2 * n ** 2 / 3 + 5 * n ** 3 / 16, 13 * n ** 2 / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]; p, l, e = np.radians(lat), np.radians(np.asarray(lon) - 9.), np.sqrt(f * (2 - f))
    t = np.sinh(np.arctanh(np.sin(p)) - e * np.arctanh(e * np.sin(p))); X, Y = np.arctan2(t, np.cos(l)), np.arctanh(np.sin(l) / np.sqrt(1 + t * t))
    return fe + k0 * A * (Y + sum(al[j] * np.cos(2 * (j + 1) * X) * np.sinh(2 * (j + 1) * Y) for j in range(3))), k0 * A * (X + sum(al[j] * np.sin(2 * (j + 1) * X) * np.cosh(2 * (j + 1) * Y) for j in range(3)))
def utm(lat, lon): return tm(lat, lon, *GRS, .9996, 5e5)
def lat_lon(x, y):
    a, f = GRS; n = f / (2 - f); A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64); b = [n / 2 - 2 * n ** 2 / 3 + 37 * n ** 3 / 96, n ** 2 / 48 + n ** 3 / 15, 17 * n ** 3 / 480]; d = [2 * n - 2 * n ** 2 / 3 - 2 * n ** 3, 7 * n ** 2 / 3 - 8 * n ** 3 / 5, 56 * n ** 3 / 15]; X, Y = y / (.9996 * A), (x - 5e5) / (.9996 * A)
    xi = X - sum(b[j] * np.sin(2 * (j + 1) * X) * np.cosh(2 * (j + 1) * Y) for j in range(3)); et = Y - sum(b[j] * np.cos(2 * (j + 1) * X) * np.sinh(2 * (j + 1) * Y) for j in range(3)); c = np.arcsin(np.sin(xi) / np.cosh(et))
    return np.degrees(c + sum(d[j] * np.sin(2 * (j + 1) * c) for j in range(3))), 9 + np.degrees(np.arctan2(np.sinh(et), np.cos(xi)))
def gk3(lat, lon):
    """to Gauss-Krueger zone 3, datum Potsdam (EPSG:31467), about 3 m exact"""
    a, f = GRS; e2 = f * (2 - f); p, l = np.radians(lat), np.radians(lon); N = a / np.sqrt(1 - e2 * np.sin(p) ** 2); X, Y, Z = N * np.cos(p) * np.cos(l) - 598.1, N * np.cos(p) * np.sin(l) - 73.7, N * (1 - e2) * np.sin(p) - 418.2
    s = np.pi / 648000; rx, ry, rz, q = .202 * s, .045 * s, -2.455 * s, 1 - 6.7e-6; X, Y, Z = q * (X + rz * Y - ry * Z), q * (Y - rz * X + rx * Z), q * (Z + ry * X - rx * Y); a, f = BES; e2 = f * (2 - f); r = np.hypot(X, Y); p = np.arctan2(Z, r * (1 - e2))
    for _ in range(4): p = np.arctan2(Z + e2 * a / np.sqrt(1 - e2 * np.sin(p) ** 2) * np.sin(p), r)
    return tm(np.degrees(p), np.degrees(np.arctan2(Y, X)), *BES, 1., 35e5)

# ---- readers
def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000: return
    for k in range(3):
        try: d = urllib.request.urlopen(url, timeout=120).read(); open(path, "wb").write(d); time.sleep(.2); return
        except OSError as e: err = e; time.sleep(3)
    print("not loaded:", url, err)
def dbf(b):
    n, hl, rl = struct.unpack("<IHH", b[4:12]); F, p = [], 32
    while b[p] != 13: F.append((b[p:p + 11].split(b"\0")[0].decode(), b[p + 16])); p += 32
    R = []
    for i in range(n):
        q, d = hl + i * rl + 1, {}
        for k, w in F: d[k] = b[q:q + w].decode("utf8", "replace").strip(); q += w
        R.append(d)
    return R
def shp(b):
    p, out = 100, []
    while p < len(b):
        n = struct.unpack(">I", b[p + 4:p + 8])[0] * 2; q = p + 8; p = q + n
        if struct.unpack("<I", b[q:q + 4])[0] == 0: out.append([]); continue
        a, m = struct.unpack("<II", b[q + 36:q + 44]); s = list(struct.unpack(f"<{a}I", b[q + 44:q + 44 + 4 * a])) + [m]; P = np.frombuffer(b, "<f8", 2 * m, q + 44 + 4 * a).reshape(-1, 2); out.append([P[s[i]:s[i + 1]] for i in range(a)])
    return out
def layer(z, name): n = next(x for x in z.namelist() if x.endswith(name + ".shp"))[:-4]; return dbf(z.read(n + ".dbf")), shp(z.read(n + ".shp"))
def area(r): return .5 * np.sum(r[:-1, 0] * r[1:, 1] - r[1:, 0] * r[:-1, 1])      # shapefile: outer rings turn clockwise, negative
def asc(folder, f):
    z = zipfile.ZipFile(f"{folder}/{f}"); a = pd.read_csv(z.open(next(x for x in z.namelist() if x.endswith(".asc"))), sep=r"\s+", skiprows=6, header=None, dtype=np.float32).to_numpy(); a[a <= 0] = np.nan; return a / 10

# ---- stations: hourly values -> how often which wind speed, by month and by direction; every speed is first carried from the height of the sensor to 10 m
VB, DB = np.arange(0, 45.01, .25), np.arange(0, 45.01, .5)
def meta(z, p): n = [x for x in z.namelist() if x.startswith(p) and x.endswith(".txt")]; return [[c.strip() for c in l.split(";")] for l in z.read(n[0]).decode("latin1").splitlines()[1:] if l.count(";") > 4] if n else []
def station(path):
    z = zipfile.ZipFile(path); d = pd.read_csv(z.open(next(x for x in z.namelist() if x.startswith("produkt"))), sep=";", usecols=[1, 3, 4], names=["t", "F", "D"], skiprows=1, skipinitialspace=True, dtype={"t": np.int64, "F": float, "D": float}); y = d.t // 1000000; d = d[(y >= 1996) & (y <= 2025)]
    if len(d) < 8766 * 8: return None
    day = (d.t // 100).to_numpy(); F, D, h, geo = d.F.to_numpy(), d.D.to_numpy(), np.full(len(d), np.nan), []
    for r in meta(z, "Metadaten_Geraete_Windgeschwindigkeit"):
        if re.fullmatch(r"[\d.]+", r[5]): h[(day >= int(r[6])) & (day <= int(r[7] or 99999999))] = float(r[5])
    for r in meta(z, "Metadaten_Geographie"): geo.append((float(r[2]), float(r[3]), float(r[1]), int(((day >= int(r[4])) & (day <= int(r[5] or 99999999))).sum()), r[6]))
    m = max(geo, key=lambda q: q[3]); moved = max((np.hypot((q[0] - m[0]) * 111.2, (q[1] - m[1]) * 71.5) for q in geo if q[3] > 8766), default=0); ok = (F >= 0) & (h > 1.5); v = F[ok] * np.log(200) / np.log(h[ok] / .05); mo, yr, dd = day[ok] // 100 % 100 - 1, day[ok] // 10000, D[ok]; g = (dd >= 5) & (dd <= 360)
    return dict(id=int(os.path.basename(path).split("_")[2]), name=m[4], lat=m[0], lon=m[1], elev=m[2], moved_km=round(moved, 2), sensor_m=float(np.average(h[ok])), hours=int(ok.sum()), month=np.stack([np.histogram(v[mo == k], VB)[0] for k in range(12)]).astype(np.uint16), direction=np.histogram2d(np.round(dd[g] / 10).astype(int) % 36, v[g], [np.arange(-.5, 36), DB])[0].astype(np.uint16), yearly=np.array([v[yr == q].mean() if (yr == q).sum() > 7000 else np.nan for q in range(1996, 2026)], np.float32))

def gusts(path):
    """strongest gust of every year, m/s, as measured at the height of the sensor"""
    if not os.path.exists(path): return np.full(30, np.nan, np.float32)
    z = zipfile.ZipFile(path); d = pd.read_csv(z.open(next(x for x in z.namelist() if x.startswith("produkt"))), sep=";", skipinitialspace=True); d.columns = [c.strip() for c in d.columns]; v = d.FX.where(d.FX > 0); y = d.MESS_DATUM // 10000
    return np.array([v[y == q].max() if v[y == q].notna().sum() > 300 else np.nan for q in range(1996, 2026)], np.float32)

# ---- official wind zones: 4, 3, and 2 for "2 or 1"
Z4N = "Wohlde Bergenhusen Stapel Norderstapel Süderstapel Erfde Meggerdorf Tielen".split()
def zone(ags, name, amt):
    k = ags[:5]
    if k in ("01054", "01051", "03452", "03462", "03455", "03352", "03402", "03405", "04012") or ags in ("01056025", "01055046"): return 4
    if k == "01059": return 4 if name in Z4N else 3
    if k in ("01001", "01058", "01056", "01061", "03451", "03458", "03356", "03403", "03401", "04011", "13003"): return 3
    if k == "01055": return 3 if name in ("Gremersdorf", "Neukirchen", "Heringsdorf", "Göhl", "Grube", "Dahme", "Kellenhusen (Ostsee)", "Kellenhusen", "Riepsdorf", "Großenbrode", "Heiligenhafen") else 2
    if k == "03461": return 4 if name.split()[0] in ("Butjadingen", "Stadland", "Nordenham,", "Nordenham", "Jade", "Ovelgönne", "Brake") else 3
    if k == "03359": return 4 if name.split()[0].split("/")[0] in ("Freiburg", "Balje", "Krummendeich", "Oederquart") else 3
    if k == "03457": return 4 if name in ("Borkum", "Lütje Hörn") or name.startswith("Lütje Hörn") else 3
    if k == "03357": return 3 if amt.split()[0] in ("Geestequelle", "Selsingen", "Tarmstedt", "Bremervörde,", "Bremervörde", "Gnarrenburg", "Zeven") else 2
    if k == "13074": return 2 if amt in ("Gadebusch", "Lützow-Lübstorf") else 3
    if k == "13072": return 2 if amt in ("Bützow Land", "Bützow-Land", "Güstrow-Land", "Güstrow", "Teterow", "Laage", "Krakow am See", "Mecklenburgische Schweiz", "Gnoien") else 3
    if k == "13073": return 4 if amt in ("West-Rügen", "Nord-Rügen", "Bergen auf Rügen") and name not in ("Gustow", "Poseritz", "Garz/Rügen") else 3
    return 2

# ---- borders with few points: common lines of two states are thinned out only once, so no gaps appear
def thin(P, tol):
    if len(P) < 3: return P
    a, b = P[0], P[-1]; d = b - a; L = np.hypot(*d); q = np.abs(d[0] * (P[:, 1] - a[1]) - d[1] * (P[:, 0] - a[0])) / L if L > 0 else np.hypot(*(P - a).T); i = int(np.argmax(q))
    return np.vstack([thin(P[:i + 1], tol)[:-1], thin(P[i:], tol)]) if q[i] > tol else np.array([a, b])
def outline(R, S, tol, smallest):
    rings = [(r["GEN"], g[:-1]) for r, parts in zip(R, S) if r["GF"] == "9" for g in parts if abs(area(g)) > smallest]; near = {}
    for _, g in rings:
        K = [tuple(np.round(q)) for q in g]
        for i, k in enumerate(K): near.setdefault(k, set()).update((K[i - 1], K[(i + 1) % len(K)]))
    out = []
    for n, g in rings:
        K = [tuple(np.round(q)) for q in g]; J = [i for i, k in enumerate(K) if len(near[k]) > 2] or [0]; J = J if len(J) > 1 else [J[0], (J[0] + len(K) // 2) % len(K)]; J.sort(); Q = []
        for a, b in zip(J, J[1:] + [J[0] + len(K)]):
            A = np.array([K[i % len(K)] for i in range(a, b + 1)]); f = tuple(A[0]) > tuple(A[-1]); T = thin(A[::-1] if f else A, tol); Q += [tuple(q) for q in (T[::-1] if f else T)[:-1]]
        if len(Q) > 2: out.append(dict(state=n, km=[[round(x / 1000, 1), round(y / 1000, 1)] for x, y in Q + Q[:1]]))
    return out

if __name__ == "__main__":
    D = sys.argv[1]; os.makedirs(D + "/st", exist_ok=True); [fetch(u, f"{D}/{f}") for f, u in FILES.items()]; T = []
    for s, a, b in sorted(set(re.findall(r"stundenwerte_FF_(\d{5})_(\d{8})_(\d{8})_hist\.zip", urllib.request.urlopen(HOUR, timeout=60).read().decode("latin1")))):
        if min(int(b[:4]), 2025) - max(int(a[:4]) + (a[4:] > "0701"), 1996) >= 11: T.append(f"stundenwerte_FF_{s}_{a}_{b}_hist.zip")
    with ThreadPoolExecutor(3) as p: list(p.map(lambda f: fetch(HOUR + f, f"{D}/st/{f}"), T))
    with Pool(6) as p: S = sorted((x for x in p.imap_unordered(station, [f"{D}/st/{f}" for f in T if os.path.exists(f"{D}/st/{f}")], 4) if x), key=lambda x: x["id"])
    K = {k[:5]: "tageswerte_KL_" + k for k in re.findall(r'"tageswerte_KL_([^"]+_hist\.zip)"', urllib.request.urlopen(DAY, timeout=60).read().decode("latin1"))}; K = {s["id"]: K[f"{s['id']:05d}"] for s in S if f"{s['id']:05d}" in K}
    with ThreadPoolExecutor(3) as p: list(p.map(lambda f: fetch(DAY + f, f"{D}/st/{f}"), K.values()))
    for s in S: s["gust"] = gusts(f"{D}/st/{K.get(s['id'], '-')}")
    print(len(S), "stations")
    # wind map, elevation and borders on the same 200 m squares, then 1 km
    x, y = np.meshgrid(X0 + 100 + 200 * np.arange(5 * NX), Y1 - 100 - 200 * np.arange(5 * NY)); gx, gy = gk3(*lat_lon(x, y)); c, r = ((gx - 3280000) // 200).astype(int), (4399 - (gy - 5230000) // 200).astype(int); ok = (c >= 0) & (c < 3250) & (r >= 0) & (r < 4400); W = {h: asc(D, f"wind_wdat_geo_{h}m_BRD_200m.asc.zip") for h in (10, 60)}
    U = {h: np.where(ok, W[h][r.clip(0, 4399), c.clip(0, 3249)], np.nan) for h in W}; block = lambda a: a.reshape(NY, 5, NX, 5).swapaxes(1, 2).reshape(NY, NX, 25); B = block(U[10]); ns = np.isfinite(B).sum(2); q = np.sort(np.where(np.isfinite(B), -B, np.inf), 2)[..., :13]; q[~np.isfinite(q)] = np.nan
    with np.errstate(all="ignore"): best, mean, w60 = -np.nanmean(q, 2), np.nanmean(B, 2), np.nanmean(block(U[60]), 2)
    z = zipfile.ZipFile(D + "/dgm200.zip"); e = np.asarray(Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(".tif"))))), np.float32); e = np.where(e < -500, np.nan, e)
    with np.errstate(all="ignore"): elev = np.nanmean(block(e), 2)
    z = zipfile.ZipFile(D + "/vg250.zip"); R, G = layer(z, "VG250_GEM"); n = next(x for x in z.namelist() if x.endswith("VG250_VWG.dbf")); amt = {q["ARS"]: q["GEN"] for q in dbf(z.read(n))}; kr = {q["ARS"]: q["GEN"] for q in dbf(z.read(next(x for x in z.namelist() if x.endswith("VG250_KRS.dbf"))))}
    M = Image.new("I", (NX, NY), 0); I = ImageDraw.Draw(M); J = sorted(((-abs(area(g)), i, g) for i, (q, parts) in enumerate(zip(R, G)) if q["GF"] == "4" for g in parts if area(g) < 0), key=lambda t: t[:2])
    for _, i, g in J: I.polygon([(float(a), float(b)) for a, b in zip((g[:, 0] - X0) / 1000 - .5, (Y1 - g[:, 1]) / 1000 - .5)], fill=i + 1)
    muni = np.asarray(M).astype(np.int32); use = np.unique(muni[muni > 0]); new = np.zeros(len(R) + 1, np.uint16); new[use] = np.arange(1, len(use) + 1); land = (muni > 0) & (ns >= 5); muni = np.where(land, new[muni], 0); ags = [R[i - 1]["AGS"] for i in use]; names = [R[i - 1]["GEN"] for i in use]; zo = np.array([0] + [zone(R[i - 1]["AGS"], R[i - 1]["GEN"], amt.get(R[i - 1]["ARS"][:9], "")) for i in use], np.uint8)
    f = lambda a, s: np.where(land & np.isfinite(a), np.round(np.nan_to_num(a) * s), 0)
    np.savez_compressed(H + "/grid.npz", wind10_best=f(best, 100).astype(np.uint16), wind10_mean=f(mean, 100).astype(np.uint16), wind60=f(w60, 100).astype(np.uint16), elevation=f(elev, 1).astype(np.int16), municipality=muni, ags=np.array([""] + ags), names=np.array([""] + names), zone=zo, district=np.array([f"{k}|{v}" for k, v in sorted(kr.items()) if len(k) == 5]))
    a = {k: np.array([s[k] for s in S]) for k in S[0]}; gx, gy = gk3(a["lat"], a["lon"]); c, r = ((gx - 3280000) // 200).astype(int).clip(0, 3249), (4399 - (gy - 5230000) // 200).astype(int).clip(0, 4399); a["map10"], a["map60"] = W[10][r, c], W[60][r, c]; ux, uy = utm(a["lat"], a["lon"]); a["x"], a["y"] = ux.astype(np.float32), uy.astype(np.float32)
    np.savez_compressed(H + "/stations.npz", **a)
    R, G = layer(zipfile.ZipFile(D + "/vg2500.zip"), "VG2500_LAN"); json.dump(dict(source="(c) BKG 2026, dl-de/by-2-0, simplified", unit="km, UTM zone 32", fine=outline(R, G, 400., 4e6), coarse=outline(R, G, 2200., 4e7)), open(H + "/borders.json", "w"), separators=(",", ":"))
    print("squares of land:", land.sum(), " zone 4:", (zo[muni] == 4).sum(), " zone 3:", (zo[muni] == 3).sum(), {f: round(os.path.getsize(f"{H}/{f}") / 1e6, 2) for f in ("grid.npz", "stations.npz", "borders.json")})
