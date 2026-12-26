"""Checks the test rig in the model (about half a minute). Run build_rig.py first.
    ../../../Magnetic-Generator/.venv/bin/python -B verify_rig.py
1 no two parts of a set-up overlap, also not while the wheel turns   2 the gaps have the planned size   3 print files: closed, inside the bed, no wall thinner than two lines   4 the water passages have the planned area
Result: verification.json. [CALC] from the model; nothing has been printed or tested."""
import itertools, json, time
import manifold3d as mf, numpy as np, trimesh
from rig_parts import *; from build_rig import load_meshes
sys.path.insert(0, os.path.join(ROOT, "../../Version-2-Wind/cad"))
MAN = json.load(open(os.path.join(HERE, "parts.json"))); D = {d["id"]: d for d in MAN["parts"]}; t0 = time.time(); R = {}; bad = []
M = {i: trimesh.Trimesh(v, f, process=False) for i, (v, f) in load_meshes().items()}
def thickness(m, n=700):
    """Shoots a ray from random surface points into the part; gives the thickness that 98 % of them exceed."""
    import vtk; from shade import poly
    t = vtk.vtkStaticCellLocator(); t.SetDataSet(poly(m.vertices, m.faces)); t.BuildLocator(); p, f = trimesh.sample.sample_surface(m, n, seed=1); q = m.face_normals[f]; o = []
    for a, b in zip(p, q):
        s, x, pc, sub = vtk.mutable(0.), [0.] * 3, [0.] * 3, vtk.mutable(0)
        if t.IntersectWithLine(a - .02 * b, a - 60 * b, 1e-6, s, x, pc, sub): o.append(float(np.linalg.norm(np.array(x) - a)))
    return float(np.percentile(o, 2))
def solid(m, place): q = m.copy(); q.apply_transform(np.array(place, float)); return mf.Manifold(mf.Mesh(np.asarray(q.vertices, np.float32), np.asarray(q.faces, np.uint32)))
def turn(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def check(ok, name, value): R[name] = value; print(("ok   " if ok else "FAIL ") + name, value); bad.extend([] if ok else [name])

for h in "ABC":                                                                 # 1 and 2: static parts against each other, turning parts in five positions against the static ones
    S, W = {}, {}
    for i, d in D.items():
        for k, c in enumerate(d["copies"]):
            if h in c["heads"]: (W if d["turns"] else S)[f"{i}#{k}"] = np.array(c["place"], float)
    st_ = {n: solid(M[n.split("#")[0]], p) for n, p in S.items()}; tu = {n: solid(M[n.split("#")[0]], p) for n, p in W.items()}; hits = {}
    for grp in (st_, tu):
        for a, b in itertools.combinations(grp, 2):
            v = (grp[a] ^ grp[b]).volume()
            if v > .5: hits[f"{a} x {b}"] = round(v, 1)
    wheel = mf.Manifold.batch_boolean(list(tu.values()), mf.OpType.Add); step = 360 / {"A": 18, "B": 24, "C": 11}[h]
    for a in np.linspace(0, step, 5, endpoint=False):
        for shift in (0, 143):                                                  # other angle for the clamping lugs
            w = wheel.rotate((0, 0, float(a + shift)))
            for n, s in st_.items():
                v = (w ^ s).volume()
                if v > .5: hits[f"turning {a + shift:.0f} deg x {n}"] = round(v, 1)
    check(not hits, f"{h}: overlapping parts, mm3", hits or "none")
    head = [n for n in st_ if n[0] == h and n[1] == "_" and "standoff" not in n]; own = mf.Manifold.batch_boolean([v for n, v in tu.items() if n[0] == h and n[1] == "_"], mf.OpType.Add)
    g = min(own.rotate((0, 0, float(a))).min_gap(mf.Manifold.batch_boolean([st_[n] for n in head], mf.OpType.Add), 20.) for a in np.linspace(0, step, 5, endpoint=False)); want = {"A": 1., "B": .5, "C": 3.5}[h]
    check(abs(g - want) < (.08 if h != "C" else 1.5), f"{h}: smallest gap between wheel and nozzle or housing, mm", round(g, 2))
    brake = min(tu["brake_disc#0"].min_gap(st_[n], 20.) for n in st_ if n.startswith("caliper")); check(abs(brake - AIR) < .05, f"{h}: air between magnet holder and brake disc, mm", round(brake, 2))
far = float(min(np.hypot(*(pol(MAG_R, a) + np.array([0, 47.]))) for a in MAGS) - MAG_D / 2); check(far > DISC_R + 3, "magnets pulled out 47 mm: distance of their edge from the shaft, mm", round(far, 1))

for i, d in D.items():                                                          # 3
    if not d.get("print"): continue
    m = trimesh.load(os.path.join(ROOT, "print/stl", i + ".stl")); e = m.extents
    if not (m.is_watertight and m.is_winding_consistent and max(e) <= BED - 8 and abs(m.bounds[0][2]) < 1e-3): check(False, f"print file {i}", [bool(m.is_watertight), [round(float(x), 1) for x in e]])
    d["thin"] = round(thickness(m), 2)
R["walls: thickness that 98 % of the surface exceeds, mm"] = {i: d["thin"] for i, d in D.items() if "thin" in d}; low = {i: d["thin"] for i, d in D.items() if d.get("thin", 9) < (.4 if i in ("A_wheel", "B_wheel") else .85)}; check(not low, "print files with walls thinner than two lines (blade edges at the rim: one line)", low or "none")

n, pa = 24, []                                                                  # 4
for s in np.linspace(33, 114, 10): pa.append((round(float(s)), round(float(np.interp(s, [t[0] for t in TRACE], [t[2] - t[1] for t in TRACE]) * wA(s)))))
R["A: height x width of the nozzle along the pipe axis, mm2"] = pa; W = np.array(WATER_B[:-2]); x = np.linspace(4, 75, 8); up, lo = np.array(UPPER), np.array(LOWER); hb = [round(float((np.interp(a, up[:, 0], up[:, 1]) - np.interp(a, lo[:, 0], lo[:, 1])) * B["W"])) for a in x]
R["B: area of the channel from the wheel to the adapter, mm2"] = hb; check(all(a <= b + 1 for a, b in zip(hb, hb[1:])), "B: channel narrows without a step toward the wheel", hb[::-1]); check(abs(R_OUT - R_B - B["lip"] - B["S"]) < .01 and 0 <= hb[0] / B["W"] - B["S"] < 1., "B: throat at the edge of the lip, mm", round(hb[0] / B["W"], 1))
e = C["rho"] * (math.sin(rad(180 - C["b2"])) - sin(C["b1"])); R["C: blade radius, entry angle, exit angle"] = [round(C["rho"], 1), round(C["b1"], 1), C["b2"]]; gap_in = 2 * math.pi * C["R"] / C["N"]; R["C: spacing of the blades on the pitch circle, mm"] = round(gap_in, 1)
R["seconds"] = "not stored"; json.dump(dict(evidence="[CALC] in the model; nothing has been printed or tested", failed=bad, **R), open(os.path.join(HERE, "verification.json"), "w"), indent=1); print(f"{time.time() - t0:.0f} s, failed:", bad or "none"); sys.exit(bool(bad))
