"""Writes a case for one half of a wheel in three dimensions: from the middle of the wheel through the disc to the side wall.
    python make_half.py A 495 --flow 3.6667 --out DIR [--start SLICE_CASE] [--side 1.0] [--fine 2.7] [--turns 4] [--cores 2]
What the slice of make_case.py leaves out and this model has: the nozzle of A that widens from 45 to 80 mm, the disc of the wheel, the slit between disc and side wall where water slips past the blades.
--start takes the water from the last saved moment of a finished slice, so that the run begins close to its steady state. All results count twice (two halves)."""
import argparse, glob, json, math, os
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import reverse_cuthill_mckee
import make_case as M
P = M.P
LAYERS = {"A": [6., 6., 5.5, 5., 4.5, 4., 3.5, 2.5, 1.8, 1.2], "B": [2.6, 2.4, 2.2, 1.9, 1.5, 1.1, .8]}          # layers from the middle to the disc, mm; together half the width of the wheel
def levels(which, side, n_disc=4, n_side=4):
    """Heights of the layers and the group of every layer: 0 blades, 1 edge of the disc, 2 slit between disc and side wall."""
    g = getattr(P, which); water = LAYERS[which]; assert abs(sum(water) - g["W"] / 2) < 1e-9; disc = (g["back"] + g["front"]) / 2          # the two discs differ by 1 or 2 mm; the model has their mean
    t = water + [disc / n_disc] * n_disc + [side / n_side] * n_side; return np.concatenate([[0.], np.cumsum(t)]), [0] * len(water) + [1] * n_disc + [2] * n_side
def build(which, d, fine, side):
    g = getattr(P, which); X, cells, zone, edge = M.mesh(which, fine, solid=True); zone = np.array(zone); z, group = levels(which, side); n, L = len(X), len(group); R1, R = g["R1"], g["R1"] + g["gap"]
    C = np.array([X[q].mean(0) for q in cells]); r = np.hypot(*C.T); nozzle = (zone == 0) & (r > R) & (C[:, 1] > (0. if which == "A" else np.where(C[:, 0] < 0, 0., 28.))); open_ = (r > 58.) & ~nozzle if which == "B" else np.zeros(len(C), bool)          # housing B is open beside the wheel
    there = [zone != 2, ((zone == 1) & (r > R1)) | ((zone == 0) & ~nozzle), ~nozzle]                    # which cells exist in the three groups of layers
    has = np.array([there[j] for j in group]); num = np.full(has.shape, -1); num[has] = np.arange(has.sum())
    side_of = {}
    for c, q in enumerate(cells):
        for a, b in zip(q, q[1:] + q[:1]): side_of.setdefault(frozenset((a, b)), []).append((c, a, b))
    inner, outer = [], {p: [] for p in ("inlet", "outlet", "walls", "rotor", "AMI_rotor", "AMI_stator", "middle")}
    def put(c, e, f, patch):                                                                            # f points from c to e
        if e < 0: outer[patch].append((c, f))
        elif c < e: inner.append((c, e, f))
        else: inner.append((e, c, f[::-1]))
    for k in range(L):
        lo, hi = k * n, (k + 1) * n; N = num[k]
        for key, v in side_of.items():
            name = edge.get(key)
            if len(v) == 2 and N[v[0][0]] >= 0 and N[v[1][0]] >= 0: put(N[v[0][0]], N[v[1][0]], (v[0][1] + lo, v[0][2] + lo, v[0][2] + hi, v[0][1] + hi), None)
            else:
                for c, a, b in v:
                    if N[c] >= 0: put(N[c], -1, (a + lo, b + lo, b + hi, a + hi), name if len(v) == 1 else "rotor" if zone[c] else "walls")
        for c, q in enumerate(cells):
            if N[c] < 0: continue
            up = num[k + 1][c] if k + 1 < L else -1; put(N[c], up, tuple(i + hi for i in q), None if up >= 0 else "outlet" if k + 1 == L and open_[c] else "walls" if k + 1 == L or not zone[c] else "rotor")
            if k == 0 or num[k - 1][c] < 0: put(N[c], -1, tuple(i + lo for i in q[::-1]), "middle" if k == 0 else "rotor" if zone[c] else "walls")
    # number the cells so that neighbors lie close together
    m = has.sum(); a = np.array([f[:2] for f in inner]); near = coo_matrix((np.ones(2 * len(a)), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), shape=(m, m)).tocsr(); order = reverse_cuthill_mckee(near, symmetric_mode=True); new = np.empty(m, int); new[order] = np.arange(m)
    inner = sorted(((new[c], new[e], f) if new[c] < new[e] else (new[e], new[c], f[::-1]) for c, e, f in inner), key=lambda f: f[:2]); faces = [(c, f) for c, _, f in inner]; b = []
    for p, l in outer.items():
        t = {"inlet": "patch", "outlet": "patch", "middle": "symmetryPlane"}.get(p, "cyclicAMI" if p.startswith("AMI") else "wall"); x = f"\n        neighbourPatch {'AMI_stator' if p == 'AMI_rotor' else 'AMI_rotor'};\n        transform noOrdering;\n        lowWeightCorrection 0.2;" if t == "cyclicAMI" else ""
        b.append(f"    {p}\n    {{\n        type {t};{x}\n        nFaces {len(l)};\n        startFace {len(faces)};\n    }}"); faces += sorted(((new[c], f) for c, f in l), key=lambda f: f[0])
    # points; in the nozzle the layers follow its real width
    s = X[:, 0] * math.cos(math.radians(30)) + X[:, 1] * math.sin(math.radians(30)); squeeze = np.where((s > 31.) & (np.hypot(*X.T) > R + 1e-3) & (X[:, 1] > 0), [P.wA(max(v, 31.)) / P.A["W"] for v in s], 1.) if which == "A" else np.ones(n)
    used = np.unique([i for _, f in faces for i in f]); idx = np.full(n * (L + 1), -1); idx[used] = np.arange(len(used)); pts = [(X[i % n, 0], X[i % n, 1], z[i // n] * (squeeze[i % n] if i // n <= len(LAYERS[which]) else 1.)) for i in used]
    o = os.path.join(d, "constant/polyMesh/"); M.write(o + "points", "vectorField", f"{len(pts)}\n(\n" + "\n".join(f"({x / 1000:.9g} {y / 1000:.9g} {w / 1000:.9g})" for x, y, w in pts) + "\n)")
    M.write(o + "faces", "faceList", f"{len(faces)}\n(\n" + "\n".join(f"{len(f)}({' '.join(str(idx[i]) for i in f)})" for _, f in faces) + "\n)"); M.write(o + "owner", "labelList", f"{len(faces)}\n(\n" + "\n".join(str(c) for c, _ in faces) + "\n)")
    M.write(o + "neighbour", "labelList", f"{len(inner)}\n(\n" + "\n".join(str(e) for _, e, _ in inner) + "\n)"); M.write(o + "boundary", "polyBoundaryMesh", f"{len(b)}\n(\n" + "\n".join(b) + "\n)")
    lay, col = np.nonzero(has); lay, col = lay[order], col[order]; rot = np.nonzero(zone[col] > 0)[0]
    M.write(o + "cellZones", "regIOobject", f"1\n(\nrotor\n{{\n    type cellZone;\n    cellLabels List<label>\n{len(rot)}\n(\n" + "\n".join(map(str, rot)) + "\n);\n}\n)")
    return C[col], (z[lay] + z[lay + 1]) / 2, {p: len(l) for p, l in outer.items()}
def last_state(d):
    """Cell centers and fields of the last saved moment of a slice; the wheel must stand where it started (whole turns)."""
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy as N
    open(d + "/c.foam", "w").close(); r = vtk.vtkPOpenFOAMReader(); r.SetFileName(d + "/c.foam"); r.SetCaseType(0); r.UpdateInformation(); t = r.GetTimeValues(); r.UpdateTimeStep(t.GetValue(t.GetNumberOfValues() - 1)); r.CreateCellToPointOff(); r.Update(); it = r.GetOutput().NewIterator(); it.InitTraversal(); C, F = [], []
    turns = t.GetValue(t.GetNumberOfValues() - 1) * json.load(open(d + "/case.json"))["rpm"] / 60; assert abs(turns - round(turns)) < 1e-3, turns
    while not it.IsDoneWithTraversal():
        g = it.GetCurrentDataObject()
        if g.IsA("vtkUnstructuredGrid") and g.GetNumberOfCells(): f = vtk.vtkCellCenters(); f.SetInputData(g); f.Update(); C.append(N(f.GetOutput().GetPoints().GetData())[:, :2] * 1000); F.append([N(g.GetCellData().GetArray(k)) for k in ("alpha.water", "U", "p_rgh", "k", "omega")])
        it.GoToNextItem()
    return np.vstack(C), {k: np.concatenate([f[i] for f in F]) for i, k in enumerate(("alpha.water", "U", "p_rgh", "k", "omega"))}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("wheel", choices="AB"); ap.add_argument("rpm", type=float); ap.add_argument("--flow", type=float, required=True, help="L/s of the whole wheel"); ap.add_argument("--out", required=True); ap.add_argument("--start"); ap.add_argument("--side", type=float, default=1., help="slit between disc and side wall, mm"); ap.add_argument("--fine", type=float, default=2.7); ap.add_argument("--turns", type=float, default=4.); ap.add_argument("--cores", type=int, default=2); ap.add_argument("--co", type=float, default=3.); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); C, h, faces = build(a.wheel, a.out, a.fine, a.side); a.width = getattr(P, a.wheel)["W"]; info = M.write_case(a.out, a, 31. if a.wheel == "A" else P.Y1 - P.Y0, ("middle", "symmetryPlane"))
    f = a.out + "/0/U"; t = open(f).read(); import re; t = re.sub(r"volumetricFlowRate constant [0-9.e+-]+", f"volumetricFlowRate constant {a.flow / 2000:.8g}", t); assert f"{a.flow / 2000:.8g}" in t; open(f, "w").write(t)
    run = open(a.out + "/run.sh").read().replace("renumberMesh -overwrite > log.renumber 2>&1; ", "")
    if a.start:
        from scipy.spatial import cKDTree
        X, F = last_state(a.start); near = cKDTree(X).query(C)[1]; run = run.replace("setFields > log.setFields 2>&1; ", "")
        for k, v in F.items():
            f = f"{a.out}/0/{k}"; t = open(f).read(); v = v[near]; body = "\n".join("(" + " ".join(f"{x:.6g}" for x in (*u[:2], 0.)) + ")" if v.ndim == 2 else f"{u:.6g}" for u in v); u0 = t.split("internalField uniform ")[1].split(";")[0]
            t = t.replace(f"internalField uniform {u0};", f"internalField nonuniform List<{'vector' if v.ndim == 2 else 'scalar'}>\n{len(v)}\n(\n{body}\n);").replace("value $internalField;", f"value uniform {u0};"); open(f, "w").write(t)
    open(a.out + "/run.sh", "w").write(run); info = dict(vars(a), width=2., cells=len(C), faces=faces, model="half", **info); json.dump(info, open(a.out + "/case.json", "w"), indent=1); print(json.dumps(info))
