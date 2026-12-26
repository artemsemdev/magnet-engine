"""Builds all files of the test rig (about 15 seconds):
    ../../../Magnetic-Generator/.venv/bin/python -B build_rig.py            all parts
    ../../../Magnetic-Generator/.venv/bin/python -B build_rig.py id1 id2    only the named parts
Results: step/ (every part), ../print/stl and ../print/3mf (printed parts, lying as they are printed), parts.json, test_rig.glb (the three set-ups side by side), ../print/print-settings.csv, ../print/README.md
Evidence: sizes and masses are [CALC] from the model. Nothing has been printed or tested."""
import csv, json, re, time, zipfile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np, trimesh
from rig_parts import *
PRT = os.path.join(ROOT, "print"); OUT = dict(step=os.path.join(HERE, "step"), stl=os.path.join(PRT, "stl"), mf=os.path.join(PRT, "3mf"))
FLOW, LINE, START = 9.0, .45, .25                                               # mm3/s average with travel, line width mm, hours to heat up: ESTIMATE

def triangles(shape, tol, ang):
    """Same result as shape.tessellate, read by index: the iterator of the library costs 9 ms per face on macOS."""
    from OCP.BRep import BRep_Tool; from OCP.TopLoc import TopLoc_Location; from OCP.TopAbs import TopAbs_REVERSED
    shape.mesh(tol, ang); V, F, k = [], [], 0
    for f in shape.Faces():
        L = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f.wrapped, L); M = L.Transformation(); turned = f.wrapped.Orientation() == TopAbs_REVERSED
        for i in range(1, t.NbNodes() + 1): p = t.Node(i).Transformed(M); V.append((p.X(), p.Y(), p.Z()))
        for i in range(1, t.NbTriangles() + 1): q = t.Triangle(i); a, b, c = q.Value(1), q.Value(2), q.Value(3); F.append((k + a, k + c, k + b) if turned else (k + a, k + b, k + c))
        k = len(V); F[-t.NbTriangles():] = [tuple(j - 1 for j in x) for x in F[-t.NbTriangles():]]
    return V, F
def mesh(shape, tol, ang):
    m = trimesh.Trimesh(*triangles(shape, tol, ang), process=True); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); return m
def matrix(loc): t = loc.wrapped.Transformation(); return [[round(t.Value(r, c), 9) + 0.0 for c in range(1, 5)] for r in range(1, 4)] + [[0, 0, 0, 1]]
def plastic(m, q, vol):
    """Volume of plastic from walls, closed layers at top and bottom, and infill."""
    if q["infill"] >= 100: return vol
    flat = np.abs(m.face_normals[:, 2]) > .7; shell = min(.95 * vol, m.area_faces[flat].sum() * q["top_bottom"] * q["layer"] + m.area_faces[~flat].sum() * LINE * q["walls"]); return shell + (vol - shell) * q["infill"] / 100
def steep(m):
    """Area in cm2 that hangs over by more than 50 degrees without anything below it, bed excluded."""
    n, z = m.face_normals, m.triangles_center[:, 2]; return float(m.area_faces[(n[:, 2] < -math.sin(rad(50))) & (z > .3)].sum() / 100)
def write_3mf(path, m, name):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices); t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    model = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">{name}</metadata><resources><object id="1" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object></resources><build><item objectid="1" transform="1 0 0 0 1 0 0 0 1 {BED / 2:g} {BED / 2:g} 0"/></build></model>'
    files = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
             "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>', "3D/3dmodel.model": model}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:                 # fixed dates: a new run gives the same file
        for n, s in files.items(): i = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, s)
def write_step(s, path, name):
    s.exportStep(path, write_pcurves=False); t = open(path).read(); head = f"HEADER;\nFILE_DESCRIPTION(('{name}'),'2;1');\nFILE_NAME('{name}.step','2026-12-25T00:00:00',('Artem Semenov'),(''),'CadQuery','CadQuery','');\nFILE_SCHEMA"
    t, n = re.subn(r"HEADER;.*?FILE_SCHEMA", lambda m: head, t, count=1, flags=re.S); t = re.sub(r"'Open CASCADE STEP translator[^']*'", f"'{name}'", t); assert n == 1 and "Open CASCADE" not in t, path; open(path, "w").write(t)
def build(i):
    p = REG[i]; s = p.fn(); m = mesh(s, p.tol, p.ang); q = mesh(s.moved(p.print_loc) if p.print_loc else s, p.tol, p.ang); write_step(s, os.path.join(OUT["step"], i + ".step"), i); b = m.bounds; vol = float(m.volume)
    d = dict(id=i, name=p.name, material=p.mat, purpose=p.purpose, qty=p.qty, turns=p.moves, size_mm=[round(float(x), 1) for x in b[1] - b[0]], volume_cm3=round(vol / 1000, 2), valid=bool(s.isValid()), solids=len(s.Solids()), closed_mesh=bool(m.is_watertight), copies=[dict(heads=x["heads"], place=matrix(x["loc"])) for x in p.inst])
    if p.prnt:
        c = q.bounds; q.apply_translation([-(c[0][0] + c[1][0]) / 2, -(c[0][1] + c[1][1]) / 2, -c[0][2]]); q.export(os.path.join(OUT["stl"], i + ".stl")); write_3mf(os.path.join(OUT["mf"], i + ".3mf"), q, i)
        dep = plastic(q, p.prnt, vol); d["print"] = dict(p.prnt, size_mm=[round(float(x), 1) for x in q.extents], mass_g=round(dep / 1000 * p.rho, 1), time_h=round(dep / FLOW / 3600 + START, 1), steep_overhang_cm2=round(steep(q), 1), closed_mesh=bool(q.is_watertight))
    return d, np.asarray(m.vertices), np.asarray(m.faces)
COLOR = lambda i, p: [110, 115, 135] if i.startswith("magnet") else [205, 210, 215] if i == "brake_disc" else [219, 189, 140] if i == "board" else [153, 158, 168] if not p.prnt else [64, 140, 204] if p.moves else [235, 120, 41]
def glb(path, parts, meshes):
    """All three set-ups side by side, 1.3 m apart, in meters; every shape is stored once, in mm."""
    from trimesh.visual.material import PBRMaterial
    sc = trimesh.Scene(); S = np.diag([.001, .001, .001, 1.])
    for d in parts:
        i = d["id"]
        if not d["copies"]: continue
        m = trimesh.Trimesh(*meshes[i], process=False); m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(baseColorFactor=COLOR(i, REG[i]) + [255], metallicFactor=.1, roughnessFactor=.6, doubleSided=False, name=i))
        for k, c in enumerate(d["copies"]):
            for h in c["heads"]: X = np.eye(4); X[0, 3] = 1.3 * "ABC".index(h); sc.add_geometry(m, geom_name=i, node_name=f"{h}/{i}/{k}", transform=X @ S @ np.array(c["place"], float))
    sc.export(path)
def load_meshes(): g = trimesh.load(os.path.join(HERE, "test_rig.glb")).geometry; return {i: (np.asarray(m.vertices, float), np.asarray(m.faces)) for i, m in g.items()}
README = """# Print files for the test rig

**Nothing has been printed yet.** Shape, fit and closed surfaces were checked in the model only `[CALC]`.

![All printed parts as they lie on the bed](../images/printed_parts.png)

[stl](stl) and [3mf](3mf) hold one file per part, in mm, already in print position, for a bed of 256 x 256 x 256 mm. No supports. All settings: [print-settings.csv](print-settings.csv). The parts come from [rig_parts.py](../cad/rig_parts.py): change sizes there, not in the files.

## Print these first

1. **`B_standoff`, one piece.** An M6 rod must pass. It tells you that the holes are not too small.
2. **`bearing_block`.** A bearing 6001 must slide in with hand pressure and must not rattle.
3. **`B_front_disc`.** The 12 mm shaft must slide through. When the M5 screw is tight, you must not be able to turn the disc by hand.

## Parts

| File | Pieces | Walls | Infill | Position on the bed | Size, mm | Mass, g each | Time, h each |
|---|---:|---:|---:|---|---|---:|---:|
{rows}

**Together: {n} pieces, {mass:.1f} kg of PETG, about {time:.0f} h (ESTIMATE).** Wheel A needs {tA:.0f} h, B {tB:.0f} h, C {tC:.0f} h, the common parts {t0:.0f} h.

Material: PETG, because it shrinks little and the gap at wheel B is only 0.5 mm. Layer 0.20 mm, line 0.45 mm. Mass and time are formulas for a fast printer ({flow:g} mm³/s); take the values of your slicer.

## What decides the quality

| Part | What matters | Accept |
|---|---|---|
| `A_wheel`, `B_wheel` | Measure the outside diameter in three directions | 100.0 mm, +0.1 / -0.3 |
| `B_body`, `B_adapter` | The channel is as smooth as a finger can feel. Printed lines are allowed, steps are not | Filled and sanded where layers have shifted |
| `C_nozzle` | The mouth decides how much water flows | 30.0 ±0.2 mm, round, no blob at the edge. Write down what you measure: 0.2 mm change the water by 1.3 % |
| `C_blade` | All eleven from one spool, one print | Weights within 0.5 g of each other |
| `caliper_inner`, `caliper_outer` | Floor in front of the magnets | 1.4 ±0.1 mm |
"""
def tables(parts):
    pr = [d for d in parts if d.get("print")]
    with open(os.path.join(PRT, "print-settings.csv"), "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow("part file qty material size_mm orientation layer_mm walls infill_pct infill_type supports brim_mm notes mass_g_each time_h_each".split())
        for d in pr: q = d["print"]; w.writerow([d["name"], d["id"] + ".3mf", d["qty"], d["material"], " x ".join(f"{x:g}" for x in q["size_mm"]), q["orient"], f"{q['layer']:.2f}", q["walls"], q["infill"], q["pattern"], q["supports"], q["brim"], q["notes"], q["mass_g"], q["time_h"]])
    group = lambda d: d["id"][0] if d["id"][1] == "_" else "0"; rows = []; T_ = {k: sum(d["qty"] * d["print"]["time_h"] for d in pr if group(d) == k) for k in "0ABC"}
    for k, h in (("0", "Common parts: bearing and brake"), ("A", "Wheel A, copy of the published wheel"), ("B", "Wheel B, new nozzle"), ("C", "Wheel C, Turgo")): rows += [f"| **{h}** | | | | | | | |"] + [f"| [`{d['id']}`](stl/{d['id']}.stl) | {d['qty']} | {d['print']['walls']} | {d['print']['infill']}% | {d['print']['orient']} | {' x '.join(f'{x:.0f}' for x in d['print']['size_mm'])} | {d['print']['mass_g']:.0f} | {d['print']['time_h']:.1f} |" for d in pr if group(d) == k]
    open(os.path.join(PRT, "README.md"), "w").write(README.format(rows="\n".join(rows), n=sum(d["qty"] for d in pr), mass=sum(d["qty"] * d["print"]["mass_g"] for d in pr) / 1000, time=sum(T_.values()), t0=T_["0"], tA=T_["A"], tB=T_["B"], tC=T_["C"], flow=FLOW))
def main():
    t0 = time.time(); [os.makedirs(d, exist_ok=True) for d in OUT.values()]; f = os.path.join(HERE, "parts.json"); only = sys.argv[1:]; old = {d["id"]: d for d in json.load(open(f))["parts"]} if only else {}
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as ex: res = list(ex.map(build, only or REG))
    new = {d["id"]: d for d, _, _ in res}; meshes = {**(load_meshes() if only else {}), **{d["id"]: (v, f) for d, v, f in res}}
    parts = [{**old, **new}[i] for i in REG]; glb(os.path.join(HERE, "test_rig.glb"), parts, meshes)
    json.dump(dict(evidence="[CALC] from the model; nothing has been printed or tested", units="mm, g", coordinates="z = shaft axis, z = 0 wet face of the board, z toward the wheel, x to the right, y up; place = 4 x 4 matrix, part to assembly; heads = set-ups A, B, C in which the copy is present", parts=parts), open(f, "w"), indent=1); tables(parts)
    for k, e in (("step", ".step"), ("stl", ".stl"), ("mf", ".3mf")):
        for f in os.listdir(OUT[k]):
            if f.endswith(e) and (f[:-len(e)] not in REG or (k != "step" and not REG[f[:-len(e)]].prnt)): os.remove(os.path.join(OUT[k], f))
    bad = [d["id"] for d in parts if not (d["valid"] and d["solids"] == 1 and d["closed_mesh"] and d.get("print", {}).get("closed_mesh", True))]
    for d in parts:
        if d.get("print"): q = d["print"]; print(f"{d['id']:16s} {d['qty']:3d} x {q['mass_g']:6.1f} g {q['time_h']:5.1f} h  {q['size_mm']}  steep {q['steep_overhang_cm2']} cm2")
    print(f"{len(new)} of {len(parts)} parts, {time.time() - t0:.0f} s; not one closed valid solid:", bad or "none"); assert not bad
if __name__ == "__main__": main()
