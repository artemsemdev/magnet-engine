"""Map of Germany for the page, 1 km grid: wind, gain, class, region and town of every square, wind roses of the stations.
Uses the functions of where/where_in_germany.py and compares the result with where/summary.json and where/regions.csv. About 4 s."""
import csv, json, os, re, sys
import numpy as np
from collect import ROOT, fail, need, path


def build(D):
    sys.path.insert(0, os.path.join(ROOT, "where"))
    for f in ("where_in_germany.py", "grid.npz", "stations.npz", "borders.json"): need("where/" + f, "where/prepare_data.py")
    here = os.getcwd()
    try: import where_in_germany as W
    except Exception as e: fail(f"where/where_in_germany.py cannot be loaded: {type(e).__name__}: {e}")
    finally: os.chdir(here)
    J, N = D["G"], D["G"]["numbers"]; E, G, MONTH, more, sun4, sun_months = W.house_curve(); V = np.nan_to_num(W.V)
    gain = np.where(W.LAND, np.interp(W.energy(V, W.ELEV), E, G), 0.)
    # the same numbers as in the files? Up to 3 kWh or 1 % is rounding
    old = "where/summary.json is older than the power curve or the parts list. Run where/where_in_germany.py again"
    off = sum(abs(np.nanmedian(W.V[r * 10:r * 10 + 10, c * 10:c * 10 + 10]) - v) > .051 or abs(np.median(gain[r * 10:r * 10 + 10, c * 10:c * 10 + 10][W.LAND[r * 10:r * 10 + 10, c * 10:c * 10 + 10]]) - g) > max(3, .01 * g) for c, r, v, g, _ in J["cells"]["rows"])
    if off: fail(f"{off} of {len(J['cells']['rows'])} squares of the map differ. {old}")
    rows = list(csv.DictReader(open(need("where/regions.csv"), encoding="utf-8"))); by = {r["region"]: r for r in rows}; region = np.zeros(W.M.shape, np.uint8); R = []
    if {n for n, *_ in W.REGIONS} != set(by): fail("where/regions.csv has other regions than where_in_germany.py. Run it again")
    say = {b["name"]: b["sentence"] for b in J["best"]}
    order = sorted(W.REGIONS, key=lambda q: list(by).index(q[0]))
    for k, (name, keys, lo, hi) in enumerate(order):
        m = W.region(name, keys, lo, hi); r = by[name]
        if abs(float(np.median(W.V[m])) - float(r["wind"])) > .051 or abs(int(r["km2"]) - int(m.sum())) > 0: fail(f"region {name}: {old}")
        region[m] = k + 1; y, x = np.where(m)
        R.append(dict(name=name, state=r["state"], km2=int(r["km2"]), wind=float(r["wind"]), top=float(r["wind_best_tenth"]), gain=int(r["gain_kwh"]), gain_top=int(r["gain_best_tenth_kwh"]), save=int(r["saves_eur"]), back=r["payback_years"], back_top=r["payback_best_tenth_years"], rule=r["rule"], verdict=r["verdict"], text=say.get(name, ""), x=round(float(np.median(x)) + .5, 1), y=round(float(np.median(y)) + .5, 1)))
    best = [r["region"] for r in J["ten_best"]]
    if [r["name"] for r in R][:len(best)] != best: fail("where/regions.csv and the ten best regions of summary.json are in a different order. Run where/where_in_germany.py again")
    # stations with a wind rose
    st = []
    for i in np.where(W.USE)[0]:
        if W.S["direction"][i].sum() < 1e5: continue
        r = W.rose(i); st.append(dict(name=re.sub(r"\s*\(.*?\)$", "", str(W.S["name"][i])), x=round(float(W.S["x"][i]) / 1000 - 280, 1), y=round(6102 - float(W.S["y"][i]) / 1000, 1), wind=round(float(W.MEAN10[i] * W.F), 1), time=[round(100 * float(q), 1) for q in r[0]], energy=[round(100 * float(q), 1) for q in r[1]]))
    if len(st) < 100: fail("fewer than 100 wind roses in where/stations.npz")
    # towns: number in the grid -> name and district
    dist = dict(str(q).split("|", 1) for q in W.A["district"]); used = np.unique(W.M[W.LAND]); new = np.zeros(int(W.M.max()) + 1, np.uint16); new[used] = np.arange(1, len(used) + 1)
    towns = "\n".join(f"{W.A['names'][i]}|{dist.get(str(W.A['ags'][i])[:5], '')}" for i in used)
    grids = dict(wind=np.round(V * 30).astype(np.uint8), gain=np.round(gain).astype("<u2"), kind=np.where(W.LAND, W.KIND, 255).astype(np.uint8), region=region, town=new[W.M].astype("<u2"))
    grids["wind"][~W.LAND] = 0; blob = bytearray(); at = {}
    for k in ("gain", "town", "wind", "kind", "region"): at[k] = len(blob); blob.extend(grids[k].tobytes())
    at["names"] = len(blob); blob.extend(towns.encode())
    lines = [[[round(x - 280, 1), round(6102 - y, 1)] for x, y in s["km"]] for s in json.load(open(path("where/borders.json"), encoding="utf-8"))["coarse"]]
    city = []
    for n, la, lo, side in W.CITY: x, y = W.xy(la, lo); city.append([n, round(float(x) - 280, 1), round(6102 - float(y), 1), side])
    # gain by mean wind, month by month: the table behind the calculator
    want = D["W"]["by_mean_wind"]; table = []
    for v, g in zip(MONTH, G[1:]):
        k = str(float(v)); table.append(dict(wind=float(v), gain=round(float(g), 1), months=[round(float(x), 1) for x in MONTH[v]]))
        if k in want and abs(want[k]["wind_adds"] - g) > 1.5: fail(f"gain at {k} m/s: {want[k]['wind_adds']} in wind_house.json, {g:.0f} now. Run calculations/wind_house.py again")
    return dict(size=[int(x) for x in W.M.shape[::-1]], at=at, regions=R, best=len(best), stations=st, lines=lines, cities=city, classes=J["cells"]["classes"], limits=list(W.CLASS)), bytes(blob), dict(table=table, sun=[round(float(x), 1) for x in sun_months], more_solar=round(more), sun_year=round(sun4))


if __name__ == "__main__":
    import collect, gzip
    m, b, t = build(collect.project()); print(len(b), "bytes, packed", len(gzip.compress(b, 9)), "|", len(m["stations"]), "stations,", len(m["regions"]), "regions,", len(json.dumps(m)), "bytes of text"); print(t); print(m["regions"][0], m["stations"][0])
