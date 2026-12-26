"""Reads a finished or running case of make_case.py: torque, power, head in front of the nozzle, water balance; draws the flow.
    python read_case.py DIR [DIR ...] [--from 2] [--picture FILE.png] [--title TEXT]
Mean values are taken from the given turn of the wheel to the end. head = pressure and speed of the water at the inlet, measured from the height of the shaft, as on the test rig."""
import argparse, glob, json, math, os, re
import numpy as np
G, RHO = 9.81, 998.
def table(d, name, file):
    """All rows of an OpenFOAM output file, also when the run was continued."""
    r = []
    for p in sorted(glob.glob(f"{d}/postProcessing/{name}/*/{file}"), key=lambda p: float(p.split("/")[-2])):
        for l in open(p):
            if not l.startswith("#"):
                v = re.sub(r"[()]", " ", l).split()
                try: r.append([float(x) for x in v])
                except ValueError: pass
    n = len(r[0]); a = np.array([x for x in r if len(x) == n]); _, i = np.unique(a[:, 0], return_index=True); return a[i]
def mean(a, t0):
    """Mean over time from t0 on; the time steps are not equal."""
    b = a[a[:, 0] >= t0]; w = np.gradient(b[:, 0]); return (b[:, 1:] * w[:, None]).sum(0) / w.sum()
def result(d, start=2.):
    c = json.load(open(d + "/case.json")); turn = 60 / c["rpm"]; W = c["width"]                       # the slice is 1 mm thick, so all sums times the width in mm
    m = table(d, "torque", "moment.dat"); i = table(d, "inlet", "surfaceFieldValue.dat"); v = table(d, "water", "volFieldValue.dat"); end = m[-1, 0]; t0 = start * turn
    if end < t0 + .5 * turn: t0 = max(0., end - turn)
    T = mean(m, t0)[2] * W; q = c["flow"]; y = {"A": 90.2, "B": 62.}[c["wheel"]] / 1000                # torque positive in the direction of rotation; height of the inlet above the shaft
    pi, ux, uy = mean(i, t0)[:3]; head = pi / RHO / G + y + (ux ** 2 + uy ** 2) / 2 / G; P = T * c["rpm"] * math.pi / 30
    per = [mean(m[(m[:, 0] >= k * turn) & (m[:, 0] < (k + 1) * turn)], 0)[2] * W for k in range(int(m[0, 0] / turn + .01), int(end / turn + 1e-6))]
    return dict(case=os.path.basename(d.rstrip("/")), wheel=c["wheel"], rpm=c["rpm"], flow_l_s=q, cells=c["cells"], turns=round(end / turn, 2), torque_nm=round(T, 3), torque_every_turn=[round(x, 3) for x in per], shaft_w=round(P, 1), head_m=round(head, 3), head_static_m=round(pi / RHO / G + y, 3), efficiency_of_this_head=round(P / (RHO * G * head * q / 1000), 3), water_inside_l=round(float(v[-1, 1]) * W * 1000, 3), water_out_l_s=round(q - float(v[-1, 1] - np.interp(t0, v[:, 0], v[:, 1])) * W * 1000 / (end - t0), 3))
def picture(d, path, title=None):
    import vtk, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from vtk.util.numpy_support import vtk_to_numpy as N
    open(d + "/c.foam", "w").close(); r = vtk.vtkPOpenFOAMReader(); r.SetFileName(d + "/c.foam"); r.SetCaseType(0 if glob.glob(d + "/processor0") else 1); r.UpdateInformation(); t = r.GetTimeValues(); r.UpdateTimeStep(t.GetValue(t.GetNumberOfValues() - 1)); r.CreateCellToPointOff(); r.Update()
    f = plt.figure(figsize=(8.6, 9), dpi=140); a = f.add_axes([.02, .09, .96, .86]); it = r.GetOutput().NewIterator(); it.InitTraversal(); from matplotlib.collections import PolyCollection; m = None
    while not it.IsDoneWithTraversal():
        g = it.GetCurrentDataObject()
        if g.IsA("vtkUnstructuredGrid") and g.GetNumberOfCells():
            X = N(g.GetPoints().GetData()); al = np.clip(N(g.GetCellData().GetArray("alpha.water")), 0, 1); U = np.linalg.norm(N(g.GetCellData().GetArray("U")), axis=1); cn = N(g.GetCells().GetConnectivityArray()); of = N(g.GetCells().GetOffsetsArray()); P = []
            mid = X[:, 2].mean()
            for k in range(len(of) - 1): c = cn[of[k]:of[k + 1]]; q = X[c][X[c][:, 2] < mid][:, :2]; w = q - q.mean(0); P.append(q[np.argsort(np.arctan2(w[:, 1], w[:, 0]))] * 1000)          # front face of the cell, corners in order
            col = plt.cm.viridis(np.clip(U / 7.5, 0, 1)); col[:, :3] = col[:, :3] * al[:, None] + (1 - al[:, None]) * np.array([.955, .96, .97]); a.add_collection(PolyCollection(P, facecolors=col, edgecolors=col, linewidths=.25))
        it.GoToNextItem()
    a.set_aspect("equal"); a.autoscale(); a.axis("off"); f.text(.03, .965, title or os.path.basename(d), fontsize=13, weight="bold"); s = plt.cm.ScalarMappable(plt.Normalize(0, 7.5), "viridis"); b = f.add_axes([.35, .055, .3, .016]); f.colorbar(s, cax=b, orientation="horizontal").set_label("speed of the water, m/s"); f.savefig(path, metadata={"Software": None}); plt.close(f)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("dirs", nargs="+"); ap.add_argument("--from", dest="start", type=float, default=2.); ap.add_argument("--picture"); ap.add_argument("--title"); a = ap.parse_args()
    for d in a.dirs: print(json.dumps(result(d, a.start)))
    if a.picture: picture(a.dirs[0], a.picture, a.title)
