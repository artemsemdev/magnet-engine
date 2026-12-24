"""Reads the project files for the page. Stops with a clear message when something is missing or does not fit.
No number is typed here that a project file already holds."""
import base64, contextlib, csv, hashlib, importlib.util, io, json, math, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); CACHE = os.path.join(HERE, "cache")
path = lambda p: os.path.join(ROOT, p)
def fail(msg): raise SystemExit("BUILD STOPPED: " + msg)
def need(p):
    if not os.path.exists(path(p)): fail(f"missing input {p}")
    return path(p)
def load(p):
    with open(need(p), encoding="utf-8") as f: return json.load(f)
def text(p):
    with open(need(p), encoding="utf-8") as f: return f.read()
def module(name, p):
    sys.path.insert(0, os.path.dirname(need(p))); sys.dont_write_bytecode = True; sp = importlib.util.spec_from_file_location(name, path(p)); m = importlib.util.module_from_spec(sp); sys.modules.setdefault(name, m)
    with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(m)
    return m
def rnd(o, n=7):
    if isinstance(o, dict): return {k: rnd(v, n) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [rnd(v, n) for v in o]
    if isinstance(o, np.ndarray): return rnd(o.tolist(), n)
    if isinstance(o, (float, np.floating)): return float(f"{float(o):.{n}g}") if math.isfinite(float(o)) else None
    return int(o) if isinstance(o, np.integer) else o
def digest(*files):
    h = hashlib.sha1()
    for f in files: h.update(open(f, "rb").read())
    return h.hexdigest()
def cached(name, key, make):
    f = os.path.join(CACHE, name)
    if os.path.exists(f):
        d = json.load(open(f))
        if d.get("key") == key: return d["data"]
    d = rnd(make(), 7); os.makedirs(CACHE, exist_ok=True); json.dump(dict(key=key, data=d), open(f, "w"), separators=(",", ":")); return d

# ---------------------------------------------------------------- energy for the house: more cases of 05-Simulations/anker_house.py
KWH, WATT, MODULES, GENS = [1500, 2000, 2500, 3000, 3500, 4500, 6000], [10, 25, 40, 55, 70, 85, 100], [2, 4], [0, 1, 2, 3]
CONTROL = [(4, 1, 47, 2750), (4, 2, 78, 5200), (2, 1, 18, 1750), (2, 3, 62, 4000), (4, 0, 0, 5200), (4, 3, 92, 2750)]          # never used for the table, only to measure the error of the interpolation
def _run(specs):
    A = module("anker_house", "05-Simulations/anker_house.py"); C = [dict(key="-".join(map(str, s)), name="", dev="SB4", kwh=s[3], **(dict(gens=s[1], gen_w=s[2]) if s[1] else {}), **A.SO(s[0])) for s in specs]
    return [(r["key"], dict(kwh=r["to_house_kwh"], lo=r["lowest"], hi=r["highest"], mon=r["monthly_kwh"])) for r in A.simulate(C)]
def _extra():
    """Share of every month in the yearly need, and a sunny noon in July: both from the model itself."""
    A = module("anker_house", "05-Simulations/anker_house.py"); t = np.arange(A.N); doy = (t / 24) % 365.25; b = A.DAY[(t + 1) % 24] * (1 + .15 * np.cos(2 * np.pi * (doy - 15) / 365.25)); m = np.minimum((doy / 30.4375).astype(int), 11); s = np.bincount(m, b); p = A.pv(35., 0.)[:A.N]
    return dict(need=(s / s.sum()).tolist(), sun_w=float(np.percentile(p[(m == 6) & (t % 24 == 11)], 75)) * 440 * 4)
def house_grid():
    from concurrent.futures import ProcessPoolExecutor
    files = [need("05-Simulations/" + f) for f in ("anker_house.py", "solar_yield.py", "weather/stations.npz", "weather/stations.json")]
    def make():
        S = [(m, g, w, k) for m in MODULES for k in KWH for g in GENS for w in (WATT if g else [0])] + CONTROL; n = 8; print(f"  simulating {len(S)} cases of anker_house.py, about 15 s", flush=True)
        with ProcessPoolExecutor(n) as ex: x = ex.submit(_extra); R = dict(q for part in ex.map(_run, [S[i::n] for i in range(n)]) for q in part); return dict(cases=R, **x.result())
    d = cached("house_grid.json", digest(*files) + json.dumps([KWH, WATT, MODULES, GENS, CONTROL]), make); H = load("05-Simulations/anker_house.json")["cases"]
    for k, key in {"two_modules": "2-0-0-3500", "sun_sb4": "4-0-0-3500", "house_2500": "4-0-0-2500", "house_4500": "4-0-0-4500", "sun_gen_40": "4-1-40-3500", "sun_gen_70": "4-1-70-3500", "sun_gen_100": "4-1-100-3500", "sun_gens_2": "4-2-100-3500", "sun_gens_3": "4-3-100-3500"}.items():
        if abs(d["cases"][key]["kwh"] - H[k]["to_house_kwh"]) > 1: fail(f"anker_house.json is older than anker_house.py: case {k} gives {d['cases'][key]['kwh']} instead of {H[k]['to_house_kwh']} kWh. Run 05-Simulations/anker_house.py again.")
    return d

# ---------------------------------------------------------------- routes of the energy flow: hidden curves of the Blender scene
def flow_paths():
    """Points in meters, y up as in glTF. Read from the curves "path <name>" of anker_system.blend; the result is cached, so Blender is only needed after a change of the scene."""
    b = need("08-Blender/anker_system.blend"); app = next((x for x in (os.environ.get("BLENDER", ""), "/Applications/Blender.app/Contents/MacOS/Blender") if x and os.path.exists(x)), None); f = os.path.join(CACHE, "flow_paths.json")
    if not app and os.path.exists(f): print("  Blender not found: routes of the energy flow come from the cache"); return json.load(open(f))["data"]
    code = "import bpy, json\nr = {}\nfor o in bpy.data.objects:\n  if o.type == 'CURVE' and o.name.startswith('path '): r[o.name[5:]] = [list(o.matrix_world @ p.co.to_3d()) for s in o.data.splines for p in s.points]\nprint('FLOWPATHS' + json.dumps(r))"
    def make():
        if not app: fail("the routes of the energy flow need Blender once")
        o = subprocess.run([app, "-b", b, "--python-expr", code], capture_output=True, text=True).stdout; m = re.search(r"^FLOWPATHS(.*)$", o, re.M)
        if not m: fail("no routes of the energy flow in anker_system.blend")
        return {k: [[round(q, 4) for q in (x, z, -y)] for x, y, z in v] for k, v in json.loads(m.group(1)).items()}
    return cached("flow_paths.json", digest(b), make)

def glb_json(p):
    b = open(need(p), "rb").read(); n = int.from_bytes(b[12:16], "little"); return json.loads(b[20:20 + n]), b

# ---------------------------------------------------------------- parts list and prices
def parts():
    R = [dict(r, qty=float(r["qty"]), unit_eur=float(r["unit_eur"]), estimate="ESTIMATE" in r["price_source"]) for r in csv.DictReader(open(need("13-Bill-of-Materials/bom-anker.csv"), encoding="utf-8"))]
    for r in R: r["total"] = r["qty"] * r["unit_eur"]
    return R
def costs(R):
    """Prices for 2 or 4 modules and 0 to 3 generators. Known from bom-anker.json: 4 modules, 1 and 2 generators. The rest is derived and marked."""
    B = load("13-Bill-of-Materials/bom-anker.json"); half = [r for r in R if r["block"] == "stage 1" and re.match(r"Solar module|Frame|Concrete slabs|Solar cable set", r["part"])]
    if len(half) != 4: fail("bom-anker.csv: modules, frames, slabs and cable sets not found in stage 1")
    s1 = sum(r["total"] for r in R if r["block"] == "stage 1"); box = sum(r["total"] for r in R if r["block"] == "stage 2 box")
    if abs(s1 - B["stage1"]) > 1 or abs(box - B["box"]) > .01: fail("bom-anker.csv and bom-anker.json do not match")
    spare = float(re.search(r"ESTIMATE (\d+) EUR a year", text("13-Bill-of-Materials/bom-anker.md")).group(1))
    return dict(stage1={"4": B["stage1"], "2": round(B["stage1"] - sum(r["total"] for r in half) / 2)}, gens=[0, B["stage2"], B["stage2_two"], 2 * B["stage2_two"] - B["stage2"]], bench=B["bench"], spare=spare, B=B)
